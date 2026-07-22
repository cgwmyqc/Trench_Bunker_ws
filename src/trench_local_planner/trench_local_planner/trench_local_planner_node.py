import math

import rclpy
from geometry_msgs.msg import PoseStamped, Twist
from nav_msgs.msg import Path
from rclpy.node import Node
from trench_msgs.msg import CorridorBounds, RouteState


def yaw_from_orientation(q):
    return math.atan2(2.0 * (q.w * q.z + q.x * q.y), 1.0 - 2.0 * (q.y * q.y + q.z * q.z))


def angle_diff(a, b):
    return math.atan2(math.sin(a - b), math.cos(a - b))


class LocalPlanner(Node):
    def __init__(self):
        super().__init__("trench_local_planner")
        self.declare_parameter("pose_topic", "/llm/pose")
        self.declare_parameter("path_topic", "/route/global_path")
        self.declare_parameter("route_state_topic", "/route/state")
        self.declare_parameter("corridor_topic", "/corridor/bounds")
        self.declare_parameter("cmd_topic", "/local_planner/cmd_vel_raw")
        self.declare_parameter("control_rate_hz", 20.0)
        self.declare_parameter("normal_speed_mps", 0.16)
        self.declare_parameter("avoid_speed_mps", 0.06)
        self.declare_parameter("max_yaw_rate_radps", 0.45)
        self.declare_parameter("lookahead_m", 0.8)
        self.declare_parameter("heading_gain", 1.4)
        self.declare_parameter("corridor_center_gain", 0.8)
        self.declare_parameter("turn_xy_tolerance_m", 0.2)
        self.declare_parameter("turn_yaw_tolerance_rad", 0.25)
        self.declare_parameter("yaw_align_gain", 1.2)

        self.pose = None
        self.path = None
        self.route_state = None
        self.corridor = None
        self.cmd_pub = self.create_publisher(Twist, self.get_parameter("cmd_topic").value, 10)
        self.create_subscription(PoseStamped, self.get_parameter("pose_topic").value, self._pose_cb, 10)
        self.create_subscription(Path, self.get_parameter("path_topic").value, self._path_cb, 10)
        self.create_subscription(RouteState, self.get_parameter("route_state_topic").value, self._route_state_cb, 10)
        self.create_subscription(CorridorBounds, self.get_parameter("corridor_topic").value, self._corridor_cb, 10)
        rate = float(self.get_parameter("control_rate_hz").value)
        self.create_timer(1.0 / max(rate, 1.0), self._timer_cb)

    def _pose_cb(self, msg):
        self.pose = msg

    def _path_cb(self, msg):
        self.path = msg

    def _route_state_cb(self, msg):
        self.route_state = msg

    def _corridor_cb(self, msg):
        self.corridor = msg

    def _timer_cb(self):
        cmd = Twist()
        if not self._route_running() or self.pose is None or self.path is None or not self.path.poses:
            self.cmd_pub.publish(cmd)
            return
        if self.corridor is not None and (self.corridor.state != "OK" or not any(self.corridor.valid[:5])):
            self.cmd_pub.publish(cmd)
            return

        target = self._lookahead_target()
        if target is None:
            self.cmd_pub.publish(cmd)
            return

        px = self.pose.pose.position.x
        py = self.pose.pose.position.y
        yaw = yaw_from_orientation(self.pose.pose.orientation)
        dx = target.pose.position.x - px
        dy = target.pose.position.y - py
        target_distance = math.hypot(dx, dy)
        if target_distance <= float(self.get_parameter("turn_xy_tolerance_m").value):
            target_heading = yaw_from_orientation(target.pose.orientation)
            yaw_error = angle_diff(target_heading, yaw)
            if abs(yaw_error) > float(self.get_parameter("turn_yaw_tolerance_rad").value):
                max_w = float(self.get_parameter("max_yaw_rate_radps").value)
                cmd.angular.z = max(
                    min(float(self.get_parameter("yaw_align_gain").value) * yaw_error, max_w),
                    -max_w,
                )
                self.cmd_pub.publish(cmd)
                return
            self.cmd_pub.publish(cmd)
            return

        target_heading = math.atan2(dy, dx)
        heading_error = angle_diff(target_heading, yaw)

        corridor_offset = self._corridor_center_offset()
        speed = float(self.get_parameter("normal_speed_mps").value)
        if abs(corridor_offset) > 0.05:
            speed = min(speed, float(self.get_parameter("avoid_speed_mps").value))
        w = (
            float(self.get_parameter("heading_gain").value) * heading_error
            + float(self.get_parameter("corridor_center_gain").value) * corridor_offset
        )
        max_w = float(self.get_parameter("max_yaw_rate_radps").value)
        cmd.linear.x = max(min(speed, float(self.get_parameter("normal_speed_mps").value)), 0.0)
        cmd.angular.z = max(min(w, max_w), -max_w)
        self.cmd_pub.publish(cmd)

    def _route_running(self):
        if self.route_state is None:
            return False
        return self.route_state.mode in (
            "RUNNING",
            "TURN_AT_END",
            "RETURN_HOME",
            "RETURN_TURN",
            "AVOIDING",
            "REPLAN",
        )

    def _lookahead_target(self):
        lookahead = float(self.get_parameter("lookahead_m").value)
        px = self.pose.pose.position.x
        py = self.pose.pose.position.y
        best = self.path.poses[-1]
        for pose in self.path.poses:
            if math.hypot(pose.pose.position.x - px, pose.pose.position.y - py) >= lookahead:
                best = pose
                break
        return best

    def _corridor_center_offset(self):
        if self.corridor is None or not self.corridor.valid:
            return 0.0
        for i, valid in enumerate(self.corridor.valid):
            if valid and i < len(self.corridor.left_bound) and i < len(self.corridor.right_bound):
                return 0.5 * (float(self.corridor.left_bound[i]) + float(self.corridor.right_bound[i]))
        return 0.0


def main(args=None):
    rclpy.init(args=args)
    node = LocalPlanner()
    try:
        rclpy.spin(node)
    finally:
        node.cmd_pub.publish(Twist())
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
