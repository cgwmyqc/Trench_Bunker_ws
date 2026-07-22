import math

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import PointCloud2
from sensor_msgs_py import point_cloud2
from trench_msgs.msg import CorridorBounds


class CorridorEstimator(Node):
    def __init__(self):
        super().__init__("trench_corridor_estimator")
        self.declare_parameter("input_cloud_topic", "/obstacle/cloud_collision")
        self.declare_parameter("output_topic", "/corridor/bounds")
        self.declare_parameter("horizon_m", 3.0)
        self.declare_parameter("ds_m", 0.2)
        self.declare_parameter("default_left_m", 0.6)
        self.declare_parameter("default_right_m", -0.6)
        self.declare_parameter("robot_half_width_m", 0.34)
        self.declare_parameter("safety_margin_m", 0.10)
        self.declare_parameter("obstacle_slice_m", 0.15)
        self.declare_parameter("cloud_timeout_sec", 0.5)
        self.declare_parameter("publish_rate_hz", 10.0)

        self.points = []
        self.last_cloud_time = None
        self.pub = self.create_publisher(CorridorBounds, self.get_parameter("output_topic").value, 10)
        self.create_subscription(PointCloud2, self.get_parameter("input_cloud_topic").value, self._cloud_cb, 5)
        rate = float(self.get_parameter("publish_rate_hz").value)
        self.create_timer(1.0 / max(rate, 1.0), self._timer_cb)

    def _cloud_cb(self, msg):
        self.last_cloud_time = self.get_clock().now()
        self.points = [
            (float(p[0]), float(p[1]), float(p[2]))
            for p in point_cloud2.read_points(msg, field_names=("x", "y", "z"), skip_nans=True)
            if all(math.isfinite(float(v)) for v in p[:3])
        ]

    def _timer_cb(self):
        now = self.get_clock().now()
        horizon = float(self.get_parameter("horizon_m").value)
        ds = float(self.get_parameter("ds_m").value)
        default_left = float(self.get_parameter("default_left_m").value)
        default_right = float(self.get_parameter("default_right_m").value)
        half_width = float(self.get_parameter("robot_half_width_m").value)
        margin = float(self.get_parameter("safety_margin_m").value)
        slice_m = float(self.get_parameter("obstacle_slice_m").value)
        timeout = float(self.get_parameter("cloud_timeout_sec").value)

        msg = CorridorBounds()
        msg.header.stamp = now.to_msg()
        msg.header.frame_id = "base_link"
        stale = self.last_cloud_time is None or (now - self.last_cloud_time).nanoseconds * 1e-9 > timeout
        samples = max(int(horizon / ds) + 1, 1)
        for i in range(samples):
            s = i * ds
            left = default_left
            right = default_right
            valid = not stale
            for x, y, _z in self.points:
                if abs(x - s) > slice_m:
                    continue
                if y >= 0.0:
                    left = min(left, y - half_width - margin)
                else:
                    right = max(right, y + half_width + margin)
            if left <= right:
                valid = False
            msg.s.append(float(s))
            msg.left_bound.append(float(left))
            msg.right_bound.append(float(right))
            msg.left_clearance.append(float(max(left, 0.0)))
            msg.right_clearance.append(float(max(-right, 0.0)))
            msg.valid.append(bool(valid))
        msg.state = "STALE" if stale else "OK"
        self.pub.publish(msg)


def main(args=None):
    rclpy.init(args=args)
    node = CorridorEstimator()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
