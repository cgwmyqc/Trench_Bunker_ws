import math

import rclpy
from geometry_msgs.msg import Twist
from rclpy.node import Node
from std_msgs.msg import String
from std_srvs.srv import Trigger


class BunkerAdapter(Node):
    def __init__(self):
        super().__init__("bunker_adapter")
        self.declare_parameter("input_topic", "/cmd_vel_safe")
        self.declare_parameter("output_topic", "/cmd_vel")
        self.declare_parameter("status_topic", "/bunker_adapter/state")
        self.declare_parameter("max_linear_mps", 0.25)
        self.declare_parameter("max_angular_radps", 0.5)
        self.declare_parameter("cmd_timeout_sec", 0.3)
        self.declare_parameter("publish_rate_hz", 30.0)

        self.input_topic = self.get_parameter("input_topic").value
        self.output_topic = self.get_parameter("output_topic").value
        status_topic = self.get_parameter("status_topic").value
        self.max_linear = float(self.get_parameter("max_linear_mps").value)
        self.max_angular = float(self.get_parameter("max_angular_radps").value)
        self.cmd_timeout = float(self.get_parameter("cmd_timeout_sec").value)
        rate_hz = float(self.get_parameter("publish_rate_hz").value)

        self.estop_active = False
        self.last_cmd_time = None
        self.last_cmd = Twist()
        self.last_state = ""

        self.cmd_pub = self.create_publisher(Twist, self.output_topic, 10)
        self.state_pub = self.create_publisher(String, status_topic, 10)
        self.create_subscription(Twist, self.input_topic, self._cmd_cb, 10)
        self.create_service(Trigger, "~/estop", self._estop_cb)
        self.create_service(Trigger, "~/reset_estop", self._reset_estop_cb)
        self.create_timer(1.0 / max(rate_hz, 1.0), self._timer_cb)

        self.get_logger().info(
            f"Forwarding {self.input_topic} to {self.output_topic} with watchdog {self.cmd_timeout:.2f}s"
        )

    def _cmd_cb(self, msg: Twist):
        self.last_cmd_time = self.get_clock().now()
        self.last_cmd = self._clamp(msg)

    def _estop_cb(self, _request, response):
        self.estop_active = True
        self._publish_stop()
        response.success = True
        response.message = "software estop active"
        return response

    def _reset_estop_cb(self, _request, response):
        self.estop_active = False
        self.last_cmd_time = None
        self.last_cmd = Twist()
        response.success = True
        response.message = "software estop reset"
        return response

    def _timer_cb(self):
        now = self.get_clock().now()
        if self.estop_active:
            self._publish_stop("ESTOP")
            return
        if self.last_cmd_time is None:
            self._publish_stop("IDLE")
            return
        age = (now - self.last_cmd_time).nanoseconds * 1e-9
        if age > self.cmd_timeout:
            self._publish_stop("CMD_TIMEOUT")
            return
        self.cmd_pub.publish(self.last_cmd)
        self._publish_state("RUNNING")

    def _clamp(self, msg: Twist) -> Twist:
        out = Twist()
        out.linear.x = self._finite_clamp(msg.linear.x, -self.max_linear, self.max_linear)
        out.linear.y = 0.0
        out.linear.z = 0.0
        out.angular.x = 0.0
        out.angular.y = 0.0
        out.angular.z = self._finite_clamp(msg.angular.z, -self.max_angular, self.max_angular)
        return out

    @staticmethod
    def _finite_clamp(value, low, high):
        if not math.isfinite(value):
            return 0.0
        return min(max(value, low), high)

    def _publish_stop(self, state="STOP"):
        self.cmd_pub.publish(Twist())
        self._publish_state(state)

    def _publish_state(self, state):
        if state == self.last_state:
            return
        self.last_state = state
        msg = String()
        msg.data = state
        self.state_pub.publish(msg)


def main(args=None):
    rclpy.init(args=args)
    node = BunkerAdapter()
    try:
        rclpy.spin(node)
    finally:
        node._publish_stop("SHUTDOWN")
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
