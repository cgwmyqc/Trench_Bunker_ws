import math

import rclpy
from geometry_msgs.msg import PoseStamped, TransformStamped
from rclpy.duration import Duration
from rclpy.node import Node
from rclpy.time import Time
from tf2_ros import Buffer, TransformBroadcaster, TransformException, TransformListener
from trench_msgs.msg import LocalizationStatus


def q_normalize(q):
    x, y, z, w = q
    n = math.sqrt(x * x + y * y + z * z + w * w)
    if n <= 1e-12:
        return (0.0, 0.0, 0.0, 1.0)
    return (x / n, y / n, z / n, w / n)


def q_conjugate(q):
    x, y, z, w = q
    return (-x, -y, -z, w)


def q_multiply(a, b):
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return q_normalize(
        (
            aw * bx + ax * bw + ay * bz - az * by,
            aw * by - ax * bz + ay * bw + az * bx,
            aw * bz + ax * by - ay * bx + az * bw,
            aw * bw - ax * bx - ay * by - az * bz,
        )
    )


def q_rotate(q, v):
    vq = (v[0], v[1], v[2], 0.0)
    rq = q_multiply(q_multiply(q, vq), q_conjugate(q))
    return (rq[0], rq[1], rq[2])


def yaw_from_q(q):
    x, y, z, w = q
    return math.atan2(2.0 * (w * z + x * y), 1.0 - 2.0 * (y * y + z * z))


def angle_diff(a, b):
    return math.atan2(math.sin(a - b), math.cos(a - b))


def from_msg(tf_msg):
    t = tf_msg.transform.translation
    r = tf_msg.transform.rotation
    return (t.x, t.y, t.z), q_normalize((r.x, r.y, r.z, r.w))


def inverse_tf(t, q):
    qi = q_conjugate(q)
    rt = q_rotate(qi, (-t[0], -t[1], -t[2]))
    return rt, qi


def compose_tf(a_t, a_q, b_t, b_q):
    rb = q_rotate(a_q, b_t)
    return (a_t[0] + rb[0], a_t[1] + rb[1], a_t[2] + rb[2]), q_multiply(a_q, b_q)


class LocalizationBridge(Node):
    def __init__(self):
        super().__init__("llm_localization_bridge")
        self.declare_parameter("map_frame", "map")
        self.declare_parameter("odom_frame", "odom")
        self.declare_parameter("base_frame", "base_link")
        self.declare_parameter("pose_topic", "/llm/pose")
        self.declare_parameter("status_topic", "/llm/localization_status")
        self.declare_parameter("publish_rate_hz", 30.0)
        self.declare_parameter("timeout_sec", 0.5)
        self.declare_parameter("max_position_jump_m", 1.0)
        self.declare_parameter("max_yaw_jump_rad", 0.8)
        self.declare_parameter("broadcast_map_to_odom", True)

        self.map_frame = self.get_parameter("map_frame").value
        self.odom_frame = self.get_parameter("odom_frame").value
        self.base_frame = self.get_parameter("base_frame").value
        rate_hz = float(self.get_parameter("publish_rate_hz").value)
        self.timeout = float(self.get_parameter("timeout_sec").value)
        self.max_position_jump = float(self.get_parameter("max_position_jump_m").value)
        self.max_yaw_jump = float(self.get_parameter("max_yaw_jump_rad").value)
        self.broadcast_map_to_odom = bool(self.get_parameter("broadcast_map_to_odom").value)

        self.tf_buffer = Buffer(cache_time=Duration(seconds=5.0))
        self.tf_listener = TransformListener(self.tf_buffer, self)
        self.tf_broadcaster = TransformBroadcaster(self)
        self.pose_pub = self.create_publisher(PoseStamped, self.get_parameter("pose_topic").value, 10)
        self.status_pub = self.create_publisher(
            LocalizationStatus, self.get_parameter("status_topic").value, 10
        )
        self.prev_t = None
        self.prev_yaw = None
        self.create_timer(1.0 / max(rate_hz, 1.0), self._timer_cb)

    def _timer_cb(self):
        status = LocalizationStatus()
        status.header.stamp = self.get_clock().now().to_msg()
        status.header.frame_id = self.map_frame
        try:
            map_base = self.tf_buffer.lookup_transform(
                self.map_frame, self.base_frame, Time(), timeout=Duration(seconds=0.01)
            )
            t_mb, q_mb = from_msg(map_base)
            age = (self.get_clock().now() - Time.from_msg(map_base.header.stamp)).nanoseconds * 1e-9
            pos_jump = 0.0
            yaw_jump = 0.0
            yaw = yaw_from_q(q_mb)
            if self.prev_t is not None:
                pos_jump = math.dist(t_mb, self.prev_t)
                yaw_jump = abs(angle_diff(yaw, self.prev_yaw))
            self.prev_t = t_mb
            self.prev_yaw = yaw

            if self.broadcast_map_to_odom:
                self._publish_map_to_odom(t_mb, q_mb, map_base.header.stamp)
            self._publish_pose(t_mb, q_mb, map_base.header.stamp)

            status.ok = (
                age <= self.timeout
                and pos_jump <= self.max_position_jump
                and yaw_jump <= self.max_yaw_jump
            )
            status.quality_score = 1.0 if status.ok else 0.0
            status.position_jump_m = float(pos_jump)
            status.yaw_jump_rad = float(yaw_jump)
            status.cloud_age_sec = float(max(age, 0.0))
            status.state = "OK" if status.ok else "UNHEALTHY"
            status.reason = "tracking" if status.ok else "timeout_or_pose_jump"
        except TransformException as exc:
            status.ok = False
            status.quality_score = 0.0
            status.position_jump_m = 0.0
            status.yaw_jump_rad = 0.0
            status.cloud_age_sec = float("inf")
            status.state = "NO_TF"
            status.reason = str(exc)
        self.status_pub.publish(status)

    def _publish_map_to_odom(self, t_mb, q_mb, stamp):
        try:
            odom_base = self.tf_buffer.lookup_transform(
                self.odom_frame, self.base_frame, Time(), timeout=Duration(seconds=0.005)
            )
        except TransformException:
            return
        t_ob, q_ob = from_msg(odom_base)
        t_bo, q_bo = inverse_tf(t_ob, q_ob)
        t_mo, q_mo = compose_tf(t_mb, q_mb, t_bo, q_bo)
        out = TransformStamped()
        out.header.stamp = stamp
        out.header.frame_id = self.map_frame
        out.child_frame_id = self.odom_frame
        out.transform.translation.x = t_mo[0]
        out.transform.translation.y = t_mo[1]
        out.transform.translation.z = t_mo[2]
        out.transform.rotation.x = q_mo[0]
        out.transform.rotation.y = q_mo[1]
        out.transform.rotation.z = q_mo[2]
        out.transform.rotation.w = q_mo[3]
        self.tf_broadcaster.sendTransform(out)

    def _publish_pose(self, t_mb, q_mb, stamp):
        pose = PoseStamped()
        pose.header.stamp = stamp
        pose.header.frame_id = self.map_frame
        pose.pose.position.x = t_mb[0]
        pose.pose.position.y = t_mb[1]
        pose.pose.position.z = t_mb[2]
        pose.pose.orientation.x = q_mb[0]
        pose.pose.orientation.y = q_mb[1]
        pose.pose.orientation.z = q_mb[2]
        pose.pose.orientation.w = q_mb[3]
        self.pose_pub.publish(pose)


def main(args=None):
    rclpy.init(args=args)
    node = LocalizationBridge()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
