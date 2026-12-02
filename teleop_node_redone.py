import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Joy
from geometry_msgs.msg import TwistStamped

class TeleopNode(Node):

    def __init__(self):
        super().__init__('teleop_node')

        # Subscribe to joystick messages
        self.joy_sub = self.create_subscription(Joy, '/joy', self.joy_callback, 10)
        # Publish velocity commands
        self.cmd_pub = self.create_publisher(TwistStamped, '/cmd_vel', 10)

        # Gamepad mapping
        self.mapping = {
            'deadman': 4, 'emergency': 1, 'reset': 3, # LB, B, Y
            'linear': 1, 'angular': 0,                # Left joy-stick
            'vertical_dpad': 7, 'horizontal_dpad': 6  # D-Pad
        }

        # Velocity settings: [current, increment, minimum, maximum]
        self.linear = [0.5, 0.1, 0.1, 2.0]
        self.angular = [1.0, 0.2, 0.2, 2.0]

        # D-pad speed adjustment mapping
        self.dpad_changes = {
            'up': (self.linear, 1),'down': (self.linear, -1),
            'right': (self.angular, 1),'left': (self.angular, -1)
        }

        # Emergency stop latch and previous button states
        self.emergency_stopped = False
        self.previous_reset_button = 0
        self.previous_dpad = dict.fromkeys(
            ['up', 'down', 'left', 'right'], False
        )

        self.get_logger().info(
            'Teleop started!\n'
            'LB: Hold to move | B: Emergency stop | Y: Reset\n'
            'D-pad UP/DOWN: Adjust linear speed\n'
            'D-pad LEFT/RIGHT: Adjust angular speed'
        )

    def joy_callback(self, msg):
        cmd = TwistStamped()
        cmd.header.stamp = self.get_clock().now().to_msg()
        cmd.header.frame_id = 'base_link'
        m = self.mapping

        # Validate joystick message
        if (len(msg.buttons) <= max(m[k] for k in ('deadman', 'emergency', 'reset'))
                or len(msg.axes) <= max(m[k] for k in ('linear', 'angular', 'vertical_dpad', 'horizontal_dpad'))):
            self.cmd_pub.publish(cmd)
            return

        # Emergency stop ------------------------
        emergency = msg.buttons[m['emergency']]
        reset = msg.buttons[m['reset']]

        if emergency:
            if not self.emergency_stopped:
                self.get_logger().error('EMERGENCY STOP ACTIVATED!')
            self.emergency_stopped = True

        elif self.emergency_stopped and reset and not self.previous_reset:
            self.emergency_stopped = False
            self.get_logger().warn('Emergency stop RESET using Y!')

        self.previous_reset = bool(reset)

        if self.emergency_stopped:
            self.previous_dpad = dict.fromkeys(self.previous_dpad, False)
            self.cmd_pub.publish(cmd)
            return

        # D-pad speed adjustment ----------------
        vertical = msg.axes[m['vertical_dpad']]
        horizontal = msg.axes[m['horizontal_dpad']]

        dpad = {
            'up': vertical < -0.5, 'down': vertical > 0.5,
            'left': horizontal < -0.5, 'right': horizontal > 0.5
        }

        for direction, (speed, change) in self.dpad_changes.items():
            if dpad[direction] and not self.previous_dpad[direction]:
                speed[0] = max(speed[2], min(speed[0] + change * speed[1], speed[3]))
                self.get_logger().info(f'{label} speed: {speed[0]:.2f}')

        self.previous_dpad = dpad

        # Deadman switch and robot movement ------
        if msg.buttons[m['deadman']]:
            cmd.twist.linear.x = (self.linear[0] * msg.axes[m['linear']])
            cmd.twist.angular.z = (self.angular[0] * msg.axes[m['angular']])

        self.cmd_pub.publish(cmd)

def main(args=None):
    rclpy.init(args=args)
    node = TeleopNode()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('Teleop shutting down...')

    finally:
        # Stop robot when shutting down
        if rclpy.ok():
            stop_cmd = TwistStamped()
            stop_cmd.header.stamp = node.get_clock().now().to_msg()
            stop_cmd.header.frame_id = 'base_link'

            node.cmd_pub.publish(stop_cmd)

        node.destroy_node()

        if rclpy.ok():
            rclpy.shutdown()

if __name__ == '__main__':
    main()
