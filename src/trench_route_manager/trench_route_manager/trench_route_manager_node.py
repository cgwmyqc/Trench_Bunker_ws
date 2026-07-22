import heapq
import math
from pathlib import Path

import rclpy
import yaml
from geometry_msgs.msg import PoseStamped
from nav_msgs.msg import Path as RosPath
from rclpy.node import Node
from std_srvs.srv import Trigger
from trench_msgs.msg import RouteState, SafetyState
from trench_msgs.srv import SetGoal, SetRoute


RUNTIME_START = "__runtime_start"
RUNTIME_START_RETURN = "__runtime_start_return"
TURN_AT_END = "__turn_at_end"


def normalize_angle(angle):
    return math.atan2(math.sin(angle), math.cos(angle))


def yaw_to_quat(yaw):
    return (0.0, 0.0, math.sin(yaw * 0.5), math.cos(yaw * 0.5))


def quat_to_yaw(q):
    return math.atan2(
        2.0 * (q.w * q.z + q.x * q.y),
        1.0 - 2.0 * (q.y * q.y + q.z * q.z),
    )


def pose_from_list(values, frame_id, stamp):
    pose = PoseStamped()
    pose.header.frame_id = frame_id
    pose.header.stamp = stamp
    pose.pose.position.x = float(values[0])
    pose.pose.position.y = float(values[1])
    pose.pose.position.z = float(values[2]) if len(values) > 2 else 0.0
    yaw = float(values[3]) if len(values) > 3 else 0.0
    qx, qy, qz, qw = yaw_to_quat(yaw)
    pose.pose.orientation.x = qx
    pose.pose.orientation.y = qy
    pose.pose.orientation.z = qz
    pose.pose.orientation.w = qw
    return pose


def pose_stamped_to_list(pose):
    return [
        float(pose.pose.position.x),
        float(pose.pose.position.y),
        float(pose.pose.position.z),
        float(quat_to_yaw(pose.pose.orientation)),
    ]


class RouteManager(Node):
    def __init__(self):
        super().__init__("trench_route_manager")
        self.declare_parameter("route_file", "")
        self.declare_parameter("pose_topic", "/llm/pose")
        self.declare_parameter("safety_topic", "/safety/state")
        self.declare_parameter("state_topic", "/route/state")
        self.declare_parameter("path_topic", "/route/global_path")
        self.declare_parameter("goal_topic", "/route/current_goal")
        self.declare_parameter("autostart", False)
        self.declare_parameter("goal_reached_xy_m", 0.2)
        self.declare_parameter("goal_reached_yaw_rad", 0.25)
        self.declare_parameter("blocked_edge_timeout_sec", 10.0)
        self.declare_parameter("publish_rate_hz", 5.0)

        self.frame_id = "map"
        self.route_mode = "inspection"
        self.behavior = "out_and_back"
        self.home_node = ""
        self.goal_node = ""
        self.patrol_sequence = []
        self.nodes = {}
        self.edges = []
        self.adj = {}
        self.blocked_edges = set()

        self.sequence = []
        self.sequence_modes = []
        self.current_index = 0
        self.mode = "IDLE"
        self.previous_operational_mode = "RUNNING"
        self.action = "none"
        self.current_pose = None
        self.last_safety = None
        self.obstacle_since = None
        self.runtime_start_pose = None

        self.path_pub = self.create_publisher(RosPath, self.get_parameter("path_topic").value, 10)
        self.goal_pub = self.create_publisher(PoseStamped, self.get_parameter("goal_topic").value, 10)
        self.state_pub = self.create_publisher(RouteState, self.get_parameter("state_topic").value, 10)
        self.create_subscription(PoseStamped, self.get_parameter("pose_topic").value, self._pose_cb, 10)
        self.create_subscription(SafetyState, self.get_parameter("safety_topic").value, self._safety_cb, 10)

        self.create_service(Trigger, "/trench_route/start", self._start_cb)
        self.create_service(Trigger, "/trench_route/pause", self._pause_cb)
        self.create_service(Trigger, "/trench_route/resume", self._resume_cb)
        self.create_service(Trigger, "/trench_route/stop", self._stop_cb)
        self.create_service(Trigger, "/trench_route/return_home", self._return_home_cb)
        self.create_service(SetRoute, "/trench_route/set_route", self._set_route_cb)
        self.create_service(SetGoal, "/trench_route/set_goal", self._set_goal_cb)

        route_file = self.get_parameter("route_file").value
        if route_file:
            self._load_route(route_file)
            if bool(self.get_parameter("autostart").value):
                self.mode = "RUNNING"

        rate = float(self.get_parameter("publish_rate_hz").value)
        self.create_timer(1.0 / max(rate, 1.0), self._timer_cb)

    def _load_route(self, route_file):
        path = Path(route_file).expanduser()
        with path.open("r", encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}
        route = data.get("route", data)
        self.frame_id = route.get("frame_id", "map")
        self.route_mode = route.get("mode", "inspection")
        self.behavior = route.get("behavior", "out_and_back")
        self.home_node = route.get("home_node", "")
        self.goal_node = route.get("goal_node", "")
        self.nodes = {n["id"]: n for n in route.get("nodes", route.get("waypoints", []))}
        self.edges = route.get("edges", [])
        self.patrol_sequence = list(route.get("patrol_sequence", self.nodes.keys()))
        self.blocked_edges = set()
        self.sequence = list(self.patrol_sequence)
        self.sequence_modes = ["RUNNING"] * len(self.sequence)
        self.current_index = 0
        self._build_adj()
        self.get_logger().info(
            f"Loaded {self.route_mode} route {path} with {len(self.nodes)} nodes and {len(self.edges)} edges"
        )

    def _build_adj(self):
        self.adj = {node_id: [] for node_id in self.nodes}
        for edge in self.edges:
            if not edge.get("enabled", True):
                continue
            a = edge["from"]
            b = edge["to"]
            if a not in self.nodes or b not in self.nodes:
                continue
            if self._edge_key(a, b) in self.blocked_edges:
                continue
            cost = self._edge_cost(edge)
            self.adj.setdefault(a, []).append((b, cost))
            if edge.get("bidirectional", True):
                self.adj.setdefault(b, []).append((a, cost))

    def _edge_cost(self, edge):
        distance = edge.get("distance")
        if distance is None:
            a = self.nodes[edge["from"]]["pose"]
            b = self.nodes[edge["to"]]["pose"]
            distance = math.hypot(float(a[0]) - float(b[0]), float(a[1]) - float(b[1]))
        return float(distance) + float(edge.get("risk_cost", 0.0))

    def _a_star(self, start, goal):
        if start not in self.nodes or goal not in self.nodes:
            return []
        open_heap = [(0.0, start)]
        came_from = {}
        g_score = {start: 0.0}
        while open_heap:
            _, current = heapq.heappop(open_heap)
            if current == goal:
                return self._reconstruct(came_from, current)
            for neighbor, cost in self.adj.get(current, []):
                tentative = g_score[current] + cost
                if tentative < g_score.get(neighbor, float("inf")):
                    came_from[neighbor] = current
                    g_score[neighbor] = tentative
                    heapq.heappush(open_heap, (tentative + self._heuristic(neighbor, goal), neighbor))
        return []

    def _heuristic(self, a, b):
        pa = self.nodes[a]["pose"]
        pb = self.nodes[b]["pose"]
        return math.hypot(float(pa[0]) - float(pb[0]), float(pa[1]) - float(pb[1]))

    @staticmethod
    def _reconstruct(came_from, current):
        out = [current]
        while current in came_from:
            current = came_from[current]
            out.append(current)
        return list(reversed(out))

    def _nearest_node(self, pose, include_transient=False):
        candidates = [node_id for node_id in self.nodes if include_transient or not node_id.startswith("__")]
        if pose is None or not candidates:
            return ""
        px = pose.pose.position.x
        py = pose.pose.position.y
        return min(
            candidates,
            key=lambda node_id: math.hypot(px - float(self.nodes[node_id]["pose"][0]), py - float(self.nodes[node_id]["pose"][1])),
        )

    def _pose_cb(self, msg):
        self.current_pose = msg

    def _safety_cb(self, msg):
        self.last_safety = msg
        if self._mode_is_operational() and msg.level in ("STOP", "ESTOP", "SENSOR_STALE", "LOC_LOST"):
            self.previous_operational_mode = self.mode
            self.mode = "WAIT_OBSTACLE" if msg.level == "STOP" else msg.level
            if msg.level == "STOP" and self.obstacle_since is None:
                self.obstacle_since = self.get_clock().now()
        elif self.mode == "WAIT_OBSTACLE" and msg.level == "OK":
            self.mode = self.previous_operational_mode
            self.obstacle_since = None

    def _start_cb(self, _request, response):
        if self.current_pose is None:
            response.success = False
            response.message = "no /llm/pose; localization must be running before route start"
            return response
        if not self.nodes:
            response.success = False
            response.message = "no route loaded"
            return response

        if self.route_mode == "goal":
            success, message = self._start_goal_route(self.goal_node)
        else:
            success, message = self._start_inspection_route()
        response.success = success
        response.message = message
        return response

    def _pause_cb(self, _request, response):
        self.previous_operational_mode = self.mode
        self.mode = "PAUSED"
        response.success = True
        response.message = "paused"
        return response

    def _resume_cb(self, _request, response):
        self.mode = self.previous_operational_mode if self.sequence else "ERROR"
        response.success = bool(self.sequence)
        response.message = "resumed" if self.sequence else "no route loaded"
        return response

    def _stop_cb(self, _request, response):
        self.mode = "IDLE"
        response.success = True
        response.message = "stopped"
        return response

    def _return_home_cb(self, _request, response):
        success, message = self._plan_return_home()
        response.success = success
        response.message = message
        return response

    def _set_route_cb(self, request, response):
        try:
            if request.route_file:
                self._load_route(request.route_file)
            if request.use_graph and request.start_id and request.goal_id:
                route = self._a_star(request.start_id, request.goal_id)
                if not route:
                    response.success = False
                    response.message = "no graph path"
                    self.mode = "WAIT_BLOCKED"
                    return response
                self._set_out_and_back_sequence(route, "RUNNING")
            response.success = True
            response.message = "route set"
        except Exception as exc:
            response.success = False
            response.message = str(exc)
        return response

    def _set_goal_cb(self, request, response):
        goal = request.goal_id
        if request.use_pose:
            goal = self._nearest_node(request.goal_pose)
        success, message = self._start_goal_route(goal)
        response.success = success
        response.message = message
        return response

    def _start_inspection_route(self):
        patrol = [node_id for node_id in self.patrol_sequence if node_id in self.nodes and not node_id.startswith("__")]
        if not patrol:
            return False, "inspection route has no patrol_sequence"
        self._capture_runtime_start()
        end_node = patrol[-1]
        self._make_turn_node(TURN_AT_END, self.nodes[end_node]["pose"])
        sequence = [RUNTIME_START] + patrol + [TURN_AT_END] + list(reversed(patrol[:-1])) + [RUNTIME_START_RETURN]
        modes = (
            ["RUNNING"] * (1 + len(patrol))
            + ["TURN_AT_END"]
            + ["RETURN_HOME"] * len(patrol[:-1])
            + ["RETURN_TURN"]
        )
        self._set_sequence(sequence, modes)
        return True, f"inspection out-and-back started with {len(patrol)} waypoints"

    def _start_goal_route(self, goal):
        if not goal or goal not in self.nodes:
            return False, "goal_node is empty or unknown"
        if self.current_pose is None:
            return False, "no /llm/pose"
        self._capture_runtime_start()
        route_to_goal = self._a_star(RUNTIME_START, goal)
        if not route_to_goal:
            self.mode = "WAIT_BLOCKED"
            return False, "goal is unreachable; waiting"
        self._set_out_and_back_sequence(route_to_goal, "RUNNING")
        return True, f"planned {' -> '.join(route_to_goal)} and return home"

    def _set_out_and_back_sequence(self, route_to_goal, outbound_mode):
        goal = route_to_goal[-1]
        self._make_turn_node(TURN_AT_END, self.nodes[goal]["pose"])
        route_back = self._a_star(goal, RUNTIME_START) if RUNTIME_START in self.nodes else list(reversed(route_to_goal))
        if route_back:
            return_nodes = route_back[1:-1] + ([RUNTIME_START_RETURN] if RUNTIME_START_RETURN in self.nodes else route_back[-1:])
        else:
            return_nodes = list(reversed(route_to_goal[:-1]))
        sequence = route_to_goal + [TURN_AT_END] + return_nodes
        modes = [outbound_mode] * len(route_to_goal) + ["TURN_AT_END"] + ["RETURN_HOME"] * len(return_nodes)
        if return_nodes and return_nodes[-1] == RUNTIME_START_RETURN:
            modes[-1] = "RETURN_TURN"
        self._set_sequence(sequence, modes)

    def _plan_return_home(self):
        if self.current_pose is None:
            self.mode = "WAIT_BLOCKED"
            return False, "no /llm/pose; waiting"
        if self.runtime_start_pose is None:
            self._capture_runtime_start()
        start = self._nearest_node(self.current_pose)
        target = RUNTIME_START if RUNTIME_START in self.nodes else self.home_node
        if not start or not target:
            self.mode = "WAIT_BLOCKED"
            return False, "home is unreachable; waiting"
        route = self._a_star(start, target)
        if route:
            if target == RUNTIME_START and RUNTIME_START_RETURN in self.nodes:
                route = route[:-1] + [RUNTIME_START_RETURN]
            modes = ["RETURN_HOME"] * len(route)
            if route and route[-1] == RUNTIME_START_RETURN:
                modes[-1] = "RETURN_TURN"
            self._set_sequence(route, modes)
            return True, f"returning via {' -> '.join(route)}"
        self.mode = "WAIT_BLOCKED"
        return False, "home is unreachable; waiting"

    def _capture_runtime_start(self):
        self.runtime_start_pose = pose_stamped_to_list(self.current_pose)
        self.nodes[RUNTIME_START] = {
            "id": RUNTIME_START,
            "pose": list(self.runtime_start_pose),
            "tolerance_xy": self.get_parameter("goal_reached_xy_m").value,
            "tolerance_yaw": self.get_parameter("goal_reached_yaw_rad").value,
            "action": "runtime_start",
        }
        self.nodes[RUNTIME_START_RETURN] = {
            "id": RUNTIME_START_RETURN,
            "pose": list(self.runtime_start_pose),
            "tolerance_xy": self.get_parameter("goal_reached_xy_m").value,
            "tolerance_yaw": self.get_parameter("goal_reached_yaw_rad").value,
            "action": "return_start",
            "require_yaw": True,
        }
        self._build_adj()
        nearest = self._nearest_node(self.current_pose)
        if nearest:
            distance = self._distance_between(RUNTIME_START, nearest)
            self.adj.setdefault(RUNTIME_START, []).append((nearest, distance))
            self.adj.setdefault(nearest, []).append((RUNTIME_START, distance))

    def _make_turn_node(self, node_id, source_pose):
        turn_pose = list(source_pose)
        yaw = float(turn_pose[3]) if len(turn_pose) > 3 else 0.0
        if len(turn_pose) < 4:
            turn_pose += [0.0] * (4 - len(turn_pose))
        turn_pose[3] = normalize_angle(yaw + math.pi)
        self.nodes[node_id] = {
            "id": node_id,
            "pose": turn_pose,
            "tolerance_xy": self.get_parameter("goal_reached_xy_m").value,
            "tolerance_yaw": self.get_parameter("goal_reached_yaw_rad").value,
            "action": "turn",
            "require_yaw": True,
        }

    def _set_sequence(self, sequence, modes):
        self.sequence = sequence
        self.sequence_modes = modes
        self.current_index = 0
        self.obstacle_since = None
        self.mode = self.sequence_modes[0] if self.sequence_modes else "ERROR"
        self.previous_operational_mode = self.mode

    def _timer_cb(self):
        self._handle_obstacle_timeout()
        self._advance_if_reached()
        self._publish_path()
        self._publish_goal()
        self._publish_state()

    def _handle_obstacle_timeout(self):
        if self.mode != "WAIT_OBSTACLE" or self.obstacle_since is None:
            return
        elapsed = (self.get_clock().now() - self.obstacle_since).nanoseconds * 1e-9
        if elapsed < float(self.get_parameter("blocked_edge_timeout_sec").value):
            return
        prev_node = self.sequence[self.current_index - 1] if self.current_index > 0 and self.current_index <= len(self.sequence) else ""
        goal = self._current_goal_node()
        if prev_node and goal:
            self.blocked_edges.add(self._edge_key(prev_node, goal))
            self._build_adj()
        success, _ = self._plan_return_home()
        if not success:
            self.mode = "WAIT_BLOCKED"

    def _advance_if_reached(self):
        if not self._mode_is_operational() or self.current_pose is None:
            return
        goal = self._current_goal_node()
        if not goal or goal not in self.nodes:
            return
        if not self._goal_reached(goal):
            return
        self.current_index += 1
        if self.current_index >= len(self.sequence):
            self.mode = "FINISHED"
            return
        self.mode = self.sequence_modes[self.current_index]
        self.previous_operational_mode = self.mode
        self.action = self.nodes.get(self._current_goal_node(), {}).get("action", "none")

    def _goal_reached(self, goal):
        node = self.nodes[goal]
        gp = node["pose"]
        dist = math.hypot(self.current_pose.pose.position.x - float(gp[0]), self.current_pose.pose.position.y - float(gp[1]))
        tol = float(node.get("tolerance_xy", self.get_parameter("goal_reached_xy_m").value))
        if dist > tol:
            return False
        if not node.get("require_yaw", False):
            return True
        target_yaw = float(gp[3]) if len(gp) > 3 else 0.0
        yaw_error = abs(normalize_angle(target_yaw - quat_to_yaw(self.current_pose.pose.orientation)))
        yaw_tol = float(node.get("tolerance_yaw", self.get_parameter("goal_reached_yaw_rad").value))
        return yaw_error <= yaw_tol

    def _current_goal_node(self):
        if not self.sequence or self.current_index >= len(self.sequence):
            return ""
        return self.sequence[self.current_index]

    def _publish_path(self):
        msg = RosPath()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = self.frame_id
        current = self._current_goal_node()
        node_ids = [current] if self.nodes.get(current, {}).get("require_yaw", False) else self.sequence[self.current_index :]
        for node_id in node_ids:
            if node_id in self.nodes:
                msg.poses.append(pose_from_list(self.nodes[node_id]["pose"], self.frame_id, msg.header.stamp))
        self.path_pub.publish(msg)

    def _publish_goal(self):
        goal = self._current_goal_node()
        if not goal or goal not in self.nodes:
            return
        self.goal_pub.publish(pose_from_list(self.nodes[goal]["pose"], self.frame_id, self.get_clock().now().to_msg()))

    def _publish_state(self):
        msg = RouteState()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = self.frame_id
        msg.mode = self.mode
        msg.current_waypoint_id = self._current_goal_node()
        msg.current_index = int(self.current_index)
        msg.distance_to_goal = float("inf")
        msg.heading_error = 0.0
        msg.action = self.action
        if self.current_pose is not None and msg.current_waypoint_id in self.nodes:
            gp = self.nodes[msg.current_waypoint_id]["pose"]
            dx = float(gp[0]) - self.current_pose.pose.position.x
            dy = float(gp[1]) - self.current_pose.pose.position.y
            msg.distance_to_goal = float(math.hypot(dx, dy))
            if self.nodes[msg.current_waypoint_id].get("require_yaw", False) and msg.distance_to_goal <= float(
                self.get_parameter("goal_reached_xy_m").value
            ):
                target_heading = float(gp[3]) if len(gp) > 3 else 0.0
            else:
                target_heading = math.atan2(dy, dx)
            msg.heading_error = float(normalize_angle(target_heading - quat_to_yaw(self.current_pose.pose.orientation)))
        self.state_pub.publish(msg)

    def _mode_is_operational(self):
        return self.mode in ("RUNNING", "TURN_AT_END", "RETURN_HOME", "RETURN_TURN", "AVOIDING", "REPLAN")

    def _distance_between(self, a, b):
        pa = self.nodes[a]["pose"]
        pb = self.nodes[b]["pose"]
        return math.hypot(float(pa[0]) - float(pb[0]), float(pa[1]) - float(pb[1]))

    @staticmethod
    def _edge_key(a, b):
        return tuple(sorted((a, b)))


def main(args=None):
    rclpy.init(args=args)
    node = RouteManager()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
