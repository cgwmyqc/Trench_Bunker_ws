import math

import rclpy
from geometry_msgs.msg import Point
from rclpy.node import Node
from sensor_msgs.msg import PointCloud2
from sensor_msgs_py import point_cloud2
from visualization_msgs.msg import Marker, MarkerArray


class VoxelObstacleMap(Node):
    def __init__(self):
        super().__init__("trench_voxel_obstacle_map")
        self.declare_parameter("input_topic", "/obstacle/cloud_collision")
        self.declare_parameter("marker_topic", "/obstacle/voxel_markers")
        self.declare_parameter("resolution_m", 0.08)
        self.declare_parameter("stale_time_sec", 1.0)
        self.declare_parameter("publish_rate_hz", 10.0)
        self.declare_parameter("marker_stride", 1)

        self.resolution = float(self.get_parameter("resolution_m").value)
        self.stale = float(self.get_parameter("stale_time_sec").value)
        self.marker_stride = max(int(self.get_parameter("marker_stride").value), 1)
        self.voxels = {}
        self.frame_id = "base_link"
        self.marker_pub = self.create_publisher(MarkerArray, self.get_parameter("marker_topic").value, 2)
        self.create_subscription(PointCloud2, self.get_parameter("input_topic").value, self._cloud_cb, 5)
        rate = float(self.get_parameter("publish_rate_hz").value)
        self.create_timer(1.0 / max(rate, 1.0), self._timer_cb)

    def _cloud_cb(self, msg):
        now = self.get_clock().now()
        self.frame_id = msg.header.frame_id or self.frame_id
        for p in point_cloud2.read_points(msg, field_names=("x", "y", "z"), skip_nans=True):
            x, y, z = float(p[0]), float(p[1]), float(p[2])
            if not all(math.isfinite(v) for v in (x, y, z)):
                continue
            idx = (
                int(math.floor(x / self.resolution)),
                int(math.floor(y / self.resolution)),
                int(math.floor(z / self.resolution)),
            )
            self.voxels[idx] = now

    def _timer_cb(self):
        now = self.get_clock().now()
        self.voxels = {
            idx: stamp
            for idx, stamp in self.voxels.items()
            if (now - stamp).nanoseconds * 1e-9 <= self.stale
        }
        markers = MarkerArray()
        marker = Marker()
        marker.header.stamp = now.to_msg()
        marker.header.frame_id = self.frame_id
        marker.ns = "occupied_voxels"
        marker.id = 0
        marker.type = Marker.CUBE_LIST
        marker.action = Marker.ADD
        marker.scale.x = self.resolution
        marker.scale.y = self.resolution
        marker.scale.z = self.resolution
        marker.color.r = 1.0
        marker.color.g = 0.25
        marker.color.b = 0.05
        marker.color.a = 0.55
        for i, idx in enumerate(self.voxels):
            if i % self.marker_stride:
                continue
            p = Point()
            p.x = (idx[0] + 0.5) * self.resolution
            p.y = (idx[1] + 0.5) * self.resolution
            p.z = (idx[2] + 0.5) * self.resolution
            marker.points.append(p)
        markers.markers.append(marker)
        self.marker_pub.publish(markers)


def main(args=None):
    rclpy.init(args=args)
    node = VoxelObstacleMap()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
