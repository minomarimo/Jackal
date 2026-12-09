from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    robot_ns = LaunchConfiguration('robot_ns')

    args = [
        DeclareLaunchArgument(
            'robot_ns', default_value='j100_0408',
            description='Robot namespace (check with `ros2 topic list`)'),
        DeclareLaunchArgument(
            'joy_device_id', default_value='1',
            description='Gamepad index (0 = /dev/input/js1)'),
    ]

    # Reads the gamepad and publishes /<robot_ns>/joy
    joy = Node(
        package='joy',
        executable='joy_node',
        name='joy_node',
        namespace=robot_ns,
        parameters=[{
            'device_id': LaunchConfiguration('joy_device_id'),
            'deadzone': 0.1,
            'autorepeat_rate': 20.0,
        }],
    )

    # Converts /<robot_ns>/joy into /<robot_ns>/cmd_vel (TwistStamped)
    teleop = Node(
        package='teleop_twist_joy',
        executable='teleop_node',
        name='teleop_twist_joy',
        namespace=robot_ns,
        remappings=[('cmd_vel', '/cmd_vel'),],
        parameters=[{
            'publish_stamped_twist': True,   # Jazzy Jackal expects TwistStamped
            'frame': 'base_link',
            'require_enable_button': True,   # deadman switch
            'enable_button': 4,              # LB: hold to move (slow)
            'enable_turbo_button': 5,        # RB: hold for fast
            'axis_linear.x': 1,              # left stick up/down
            'axis_angular.yaw': 0,           # left stick left/right
            'scale_linear.x': 0.3,
            'scale_linear_turbo.x': 1.0,
            'scale_angular.yaw': 0.8,
            'scale_angular_turbo.yaw': 1.5,
        }],
    )

    return LaunchDescription(args + [joy, teleop])