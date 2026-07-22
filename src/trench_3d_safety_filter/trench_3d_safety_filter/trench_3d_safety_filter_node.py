import math

import rclpy
from geometry_msgs.msg import Twist
from rclpy.node import Node
from sensor_msgs.msg import PointCloud2
from sensor_msgs_py import point_cloud2
from trench_msgs.msg import LocalizationStatus, SafetyState


class SafetyFilter(Node):
    def __init__(self):
        super().__init__("trench_3d_safety_filter")
        self.declare_parameter("raw_cmd_topic", "/local_planner/cmd_vel_raw")
        self.declare_parameter("safe_cmd_topic", "/cmd_vel_safe")
        self.declare_parameter("cloud_topic", "/obstacle/cloud_collision")
        self.declare_parameter("localization_topic", "/llm/localization_status")
        self.declare_parameter("state_topic", "/safety/state")
        self.declare_parameter("frequency_hz", 30.0)
        self.declare_parameter("cloud_timeout_sec", 0.3)
        self.declare_parameter("cmd_timeout_sec", 0.3)
        self.declare_parameter("localization_timeout_sec", 0.5)
        self.declare_parameter("slow_down_m", 1.2)
        self.declare_parameter("stop_m", 0.35)
        self.declare_parameter("normal_max_mps", 0.25)
        self.declare_parameter("slow_max_mps", 0.10)
        self.declare_parameter("max_w_radps", 0.50)
        self.declare_parameter("front_width_m", 0.55)
        self.declare_parameter("side_width_m", 1.0)

        self.raw_cmd = Twist()
        self.last_cmd_time = None
        self.last_cloud_time = None
        self.last_loc_time = None
        self.localization_ok = False
        self.front_min = float("inf")
        self.left_min = float("inf")
        self.right_min = float("inf")

        self.cmd_pub = self.create_publisher(Twist, self.get_parameter("safe_cmd_topic").value, 10)
        self.state_pub = self.create_publisher(SafetyState, self.get_parameter("state_topic").value, 10)
        self.create_subscription(Twist, self.get_parameter("raw_cmd_topic").value, self._cmd_cb, 10)
        self.create_subscription(PointCloud2, self.get_parameter("cloud_topic").value, self._cloud_cb, 5)
        self.create_subscription(LocalizationStatus, self.get_parameter("localization_topic").value, self._loc_cb, 10)
        rate = float(self.get_parameter("frequency_hz").value)
        self.create_timer(1.0 / max(rate, 1.0), self._timer_cb)

    def _cmd_cb(self, msg):
        self.raw_cmd = msg
        self.last_cmd_time = self.get_clock().now()

    def _cloud_cb(self, msg):
        self.last_cloud_time = self.get_clock().now()
        front_width = float(self.get_parameter("front_width_m").value)
        side_width = float(self.get_parameter("side_width_m").value)
        front_min = float("inf")
        left_min = float("inf")
        right_min = float("inf")
        for p in point_cloud2.read_points(msg, field_names=("x", "y", "z"), skip_nans=True):
            x, y, z = float(p[0]), float(p[1]), float(p[2])
            if not all(math.isfinite(v) for v in (x, y, z)) or z < 0.02:
                continue
            if x >= 0.0 and abs(y) <= front_width:
                front_min = min(front_min, x)
            if x >= -0.2 and x <= side_width:
                if y > 0.0:
                    left_min = min(left_min, math.hypot(x, y))
                elif y < 0.0:
                    right_min = min(right_min, math.hypot(x, y))
        self.front_min = front_min
        self.left_min = left_min
        self.right_min = right_min

    def _loc_cb(self, msg):
        self.last_loc_time = self.get_clock().now()
        self.localization_ok = bool(msg.ok)

    def _timer_cb(self):
        now = self.get_clock().now()
        state = SafetyState()
        state.header.stamp = now.to_msg()
        state.header.frame_id = "base_link"
        state.front_min_distance = float(self.front_min if math.isfinite(self.front_min) else 999.0)
        state.left_min_distance = float(self.left_min if math.isfinite(self.left_min) else 999.0)
        state.right_min_distance = float(self.right_min if math.isfinite(self.right_min) else 999.0)
        state.predicted_collision_time = -1.0

        cmd = self._clamp(self.raw_cmd, float(self.get_parameter("normal_max_mps").value))
        level = "OK"
        reason = "clear"
        overridden = False

        if self._stale(self.last_cmd_time, float(self.get_parameter("cmd_timeout_sec").value)):
            cmd = Twist()
            level = "STOP"
            reason = "cmd_timeout"
            overridden = True
        elif self._stale(self.last_cloud_time, float(self.get_parameter("cloud_timeout_sec").value)):
            cmd = Twist()
            level = "SENSOR_STALE"
            reason = "cloud_timeout"
            overridden = True
        elif self._stale(self.last_loc_time, float(self.get_parameter("localization_timeout_sec").value)) or not self.localization_ok:
            cmd = Twist()
            level = "LOC_LOST"
            reason = "localization_unhealthy"
            overridden = True
        elif self.front_min <= float(self.get_parameter("stop_m").value):
            cmd = Twist()
            level = "STOP"
            reason = "front_obstacle_stop"
            overridden = True
        elif self.front_min <= float(self.get_parameter("slow_down_m").value):
            cmd = self._clamp(cmd, float(self.get_parameter("slow_max_mps").value))
            level = "SLOW"
            reason = "front_obstacle_slow"
            overridden = True

        state.safe = level in ("OK", "SLOW")
        state.cmd_overridden = overridden
        state.level = level
        state.reason = reason
        self.cmd_pub.publish(cmd)
        self.state_pub.publish(state)

    def _stale(self, stamp, timeout):
        if stamp is None:
            return True
        return (self.get_clock().now() - stamp).nanoseconds * 1e-9 > timeout

    def _clamp(self, cmd, max_v):
        out = Twist()
        max_w = float(self.get_parameter("max_w_radps").value)
        out.linear.x = min(max(float(cmd.linear.x), -max_v), max_v) if math.isfinite(cmd.linear.x) else 0.0
        out.angular.z = min(max(float(cmd.angular.z), -max_w), max_w) if math.isfinite(cmd.angular.z) else 0.0
        return out


def main(args=None):
    rclpy.init(args=args)
    node = SafetyFilter()
    try:
        rclpy.spin(node)
    finally:
        node.cmd_pub.publish(Twist())
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
