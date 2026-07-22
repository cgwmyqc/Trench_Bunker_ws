import math
from pathlib import Path

import rclpy
import yaml
from geometry_msgs.msg import PoseStamped
from rclpy.node import Node
from std_srvs.srv import Trigger
from trench_msgs.srv import AddRouteWaypoint, BeginRouteTeach, ConnectRouteEdge


def quat_to_yaw(q):
    return math.atan2(
        2.0 * (q.w * q.z + q.x * q.y),
        1.0 - 2.0 * (q.y * q.y + q.z * q.z),
    )


def pose_to_list(pose):
    return [
        round(float(pose.pose.position.x), 4),
        round(float(pose.pose.position.y), 4),
        round(float(pose.pose.position.z), 4),
        round(float(quat_to_yaw(pose.pose.orientation)), 4),
    ]


def edge_distance(a, b):
    return round(math.hypot(float(a[0]) - float(b[0]), float(a[1]) - float(b[1])), 4)


class RouteTeachNode(Node):
    def __init__(self):
        super().__init__("trench_route_teach")
        self.declare_parameter("pose_topic", "/llm/pose")
        self.declare_parameter("default_output_dir", "src/trench_bringup/routes")
        self.declare_parameter("default_speed_limit", 0.16)
        self.declare_parameter("default_tolerance_xy", 0.2)
        self.declare_parameter("default_tolerance_yaw", 0.3)

        self.current_pose = None
        self.recording = False
        self.route_file = Path()
        self.route_name = ""
        self.route_mode = "inspection"
        self.nodes = []
        self.edges = []
        self.patrol_sequence = []
        self.goal_node = ""

        self.create_subscription(PoseStamped, self.get_parameter("pose_topic").value, self._pose_cb, 10)
        self.create_service(BeginRouteTeach, "/trench_route_teach/begin", self._begin_cb)
        self.create_service(AddRouteWaypoint, "/trench_route_teach/add_waypoint", self._add_waypoint_cb)
        self.create_service(ConnectRouteEdge, "/trench_route_teach/connect_edge", self._connect_edge_cb)
        self.create_service(Trigger, "/trench_route_teach/finish", self._finish_cb)
        self.create_service(Trigger, "/trench_route_teach/cancel", self._cancel_cb)

    def _pose_cb(self, msg):
        self.current_pose = msg

    def _begin_cb(self, request, response):
        mode = request.mode.strip() or "inspection"
        if mode not in ("inspection", "goal"):
            response.success = False
            response.message = "mode must be inspection or goal"
            return response

        route_file = request.route_file.strip()
        if not route_file:
            output_dir = Path(str(self.get_parameter("default_output_dir").value)).expanduser()
            name = request.route_name.strip() or "trench_teach_route"
            route_file = str(output_dir / f"{name}.yaml")
        path = Path(route_file).expanduser()
        if path.exists() and not request.overwrite:
            response.success = False
            response.message = f"{path} exists; set overwrite=true to replace it"
            return response

        self.recording = True
        self.route_file = path
        self.route_name = request.route_name.strip() or path.stem
        self.route_mode = mode
        self.nodes = []
        self.edges = []
        self.patrol_sequence = []
        self.goal_node = ""
        response.success = True
        response.message = f"recording {mode} route to {path}"
        return response

    def _add_waypoint_cb(self, request, response):
        if not self.recording:
            response.success = False
            response.message = "not recording; call /trench_route_teach/begin first"
            return response
        if self.current_pose is None:
            response.success = False
            response.message = "no /llm/pose received"
            return response

        waypoint_id = request.waypoint_id.strip() or self._auto_waypoint_id()
        if self._node_by_id(waypoint_id) is not None:
            response.success = False
            response.message = f"waypoint {waypoint_id} already exists"
            return response

        tolerance_xy = request.tolerance_xy if request.tolerance_xy > 0.0 else float(self.get_parameter("default_tolerance_xy").value)
        tolerance_yaw = request.tolerance_yaw if request.tolerance_yaw > 0.0 else float(self.get_parameter("default_tolerance_yaw").value)
        node = {
            "id": waypoint_id,
            "pose": pose_to_list(self.current_pose),
            "tolerance_xy": round(float(tolerance_xy), 4),
            "tolerance_yaw": round(float(tolerance_yaw), 4),
            "action": request.action.strip() or "none",
            "wait_sec": round(float(request.wait_sec), 3),
        }
        self.nodes.append(node)
        self.patrol_sequence.append(waypoint_id)
        if request.set_as_goal:
            self.goal_node = waypoint_id

        if len(self.nodes) >= 2:
            prev = self.nodes[-2]
            self.edges.append(self._make_edge(prev["id"], node["id"], True, True, 0.0))

        response.success = True
        response.waypoint_id = waypoint_id
        response.message = f"added {waypoint_id}"
        return response

    def _connect_edge_cb(self, request, response):
        if not self.recording:
            response.success = False
            response.message = "not recording; call /trench_route_teach/begin first"
            return response
        from_id = request.from_id.strip()
        to_id = request.to_id.strip()
        if self._node_by_id(from_id) is None or self._node_by_id(to_id) is None:
            response.success = False
            response.message = "from_id and to_id must both exist"
            return response
        if from_id == to_id:
            response.success = False
            response.message = "from_id and to_id must be different"
            return response
        if any(edge["from"] == from_id and edge["to"] == to_id for edge in self.edges):
            response.success = True
            response.message = f"edge {from_id}->{to_id} already exists"
            return response

        speed_limit = request.speed_limit if request.speed_limit > 0.0 else float(self.get_parameter("default_speed_limit").value)
        self.edges.append(
            self._make_edge(
                from_id,
                to_id,
                bool(request.bidirectional),
                bool(request.enabled),
                float(request.risk_cost),
                speed_limit=speed_limit,
            )
        )
        response.success = True
        response.message = f"connected {from_id}->{to_id}"
        return response

    def _finish_cb(self, _request, response):
        if not self.recording:
            response.success = False
            response.message = "not recording"
            return response
        if not self.nodes:
            response.success = False
            response.message = "no waypoints recorded"
            return response
        if self.route_mode == "goal" and not self.goal_node:
            self.goal_node = self.nodes[-1]["id"]

        route = {
            "route": {
                "frame_id": "map",
                "name": self.route_name,
                "mode": self.route_mode,
                "behavior": "out_and_back",
                "home_node": self.nodes[0]["id"],
                "goal_node": self.goal_node,
                "blocked_edge_timeout_sec": 10.0,
                "patrol_sequence": list(self.patrol_sequence),
                "nodes": self.nodes,
                "edges": self.edges,
            }
        }
        self.route_file.parent.mkdir(parents=True, exist_ok=True)
        with self.route_file.open("w", encoding="utf-8") as f:
            yaml.safe_dump(route, f, allow_unicode=True, sort_keys=False)

        saved_path = self.route_file
        self._reset()
        response.success = True
        response.message = f"saved {saved_path}"
        return response

    def _cancel_cb(self, _request, response):
        self._reset()
        response.success = True
        response.message = "recording canceled"
        return response

    def _auto_waypoint_id(self):
        if not self.nodes:
            return "P0_start"
        return f"P{len(self.nodes)}"

    def _node_by_id(self, node_id):
        for node in self.nodes:
            if node["id"] == node_id:
                return node
        return None

    def _make_edge(self, from_id, to_id, bidirectional, enabled, risk_cost, speed_limit=None):
        from_node = self._node_by_id(from_id)
        to_node = self._node_by_id(to_id)
        if speed_limit is None:
            speed_limit = float(self.get_parameter("default_speed_limit").value)
        return {
            "from": from_id,
            "to": to_id,
            "distance": edge_distance(from_node["pose"], to_node["pose"]),
            "speed_limit": round(float(speed_limit), 4),
            "bidirectional": bool(bidirectional),
            "enabled": bool(enabled),
            "risk_cost": round(float(risk_cost), 4),
        }

    def _reset(self):
        self.recording = False
        self.route_file = Path()
        self.route_name = ""
        self.route_mode = "inspection"
        self.nodes = []
        self.edges = []
        self.patrol_sequence = []
        self.goal_node = ""


def main(args=None):
    rclpy.init(args=args)
    node = RouteTeachNode()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
