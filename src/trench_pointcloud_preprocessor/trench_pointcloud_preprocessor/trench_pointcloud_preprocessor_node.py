import math

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import PointCloud2
from sensor_msgs_py import point_cloud2
from std_msgs.msg import String


class PointCloudPreprocessor(Node):
    def __init__(self):
        super().__init__("trench_pointcloud_preprocessor")
        self.declare_parameter("input_topic", "/livox/lidar")
        self.declare_parameter("output_topic", "/obstacle/cloud_collision")
        self.declare_parameter("stats_topic", "/obstacle/filter_stats")
        self.declare_parameter("target_frame", "base_link")
        self.declare_parameter("x_min", -0.6)
        self.declare_parameter("x_max", 4.0)
        self.declare_parameter("y_min", -1.5)
        self.declare_parameter("y_max", 1.5)
        self.declare_parameter("z_min", 0.03)
        self.declare_parameter("z_max", 1.2)
        self.declare_parameter("self_x_min", -0.45)
        self.declare_parameter("self_x_max", 0.45)
        self.declare_parameter("self_y_min", -0.35)
        self.declare_parameter("self_y_max", 0.35)
        self.declare_parameter("self_z_min", -0.1)
        self.declare_parameter("self_z_max", 0.8)
        self.declare_parameter("stride", 2)

        self.bounds = {
            "x_min": float(self.get_parameter("x_min").value),
            "x_max": float(self.get_parameter("x_max").value),
            "y_min": float(self.get_parameter("y_min").value),
            "y_max": float(self.get_parameter("y_max").value),
            "z_min": float(self.get_parameter("z_min").value),
            "z_max": float(self.get_parameter("z_max").value),
        }
        self.self_bounds = {
            "x_min": float(self.get_parameter("self_x_min").value),
            "x_max": float(self.get_parameter("self_x_max").value),
            "y_min": float(self.get_parameter("self_y_min").value),
            "y_max": float(self.get_parameter("self_y_max").value),
            "z_min": float(self.get_parameter("self_z_min").value),
            "z_max": float(self.get_parameter("self_z_max").value),
        }
        self.stride = max(int(self.get_parameter("stride").value), 1)
        self.output_frame = self.get_parameter("target_frame").value

        self.pub = self.create_publisher(PointCloud2, self.get_parameter("output_topic").value, 5)
        self.stats_pub = self.create_publisher(String, self.get_parameter("stats_topic").value, 5)
        self.create_subscription(PointCloud2, self.get_parameter("input_topic").value, self._cloud_cb, 5)

    def _cloud_cb(self, msg):
        points = []
        raw_count = 0
        kept_count = 0
        for i, p in enumerate(point_cloud2.read_points(msg, field_names=("x", "y", "z"), skip_nans=True)):
            raw_count += 1
            if i % self.stride:
                continue
            x, y, z = float(p[0]), float(p[1]), float(p[2])
            if not all(math.isfinite(v) for v in (x, y, z)):
                continue
            if not self._inside((x, y, z), self.bounds):
                continue
            if self._inside((x, y, z), self.self_bounds):
                continue
            points.append((x, y, z))
            kept_count += 1
        header = msg.header
        header.frame_id = self.output_frame if self.output_frame else msg.header.frame_id
        self.pub.publish(point_cloud2.create_cloud_xyz32(header, points))
        stat = String()
        stat.data = f"raw={raw_count} kept={kept_count}"
        self.stats_pub.publish(stat)

    @staticmethod
    def _inside(p, bounds):
        x, y, z = p
        return (
            bounds["x_min"] <= x <= bounds["x_max"]
            and bounds["y_min"] <= y <= bounds["y_max"]
            and bounds["z_min"] <= z <= bounds["z_max"]
        )


def main(args=None):
    rclpy.init(args=args)
    node = PointCloudPreprocessor()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
