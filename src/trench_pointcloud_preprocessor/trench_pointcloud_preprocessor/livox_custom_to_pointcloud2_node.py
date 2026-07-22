import math

import rclpy
from livox_ros_driver2.msg import CustomMsg
from rclpy.node import Node
from sensor_msgs.msg import PointCloud2
from sensor_msgs_py import point_cloud2


class LivoxCustomToPointCloud2(Node):
    def __init__(self):
        super().__init__("livox_custom_to_pointcloud2")
        self.declare_parameter("input_topic", "/livox/lidar")
        self.declare_parameter("output_topic", "/livox/lidar_pc2")
        self.declare_parameter("frame_id", "")
        self.declare_parameter("stride", 1)

        self.frame_id = str(self.get_parameter("frame_id").value)
        self.stride = max(int(self.get_parameter("stride").value), 1)
        self.pub = self.create_publisher(PointCloud2, self.get_parameter("output_topic").value, 5)
        self.create_subscription(CustomMsg, self.get_parameter("input_topic").value, self._cloud_cb, 5)

    def _cloud_cb(self, msg):
        points = []
        for i, point in enumerate(msg.points):
            if i % self.stride:
                continue
            x = float(point.x)
            y = float(point.y)
            z = float(point.z)
            if not all(math.isfinite(v) for v in (x, y, z)):
                continue
            points.append((x, y, z))

        header = msg.header
        if self.frame_id:
            header.frame_id = self.frame_id
        self.pub.publish(point_cloud2.create_cloud_xyz32(header, points))


def main(args=None):
    rclpy.init(args=args)
    node = LivoxCustomToPointCloud2()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
