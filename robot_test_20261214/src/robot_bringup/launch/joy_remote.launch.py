from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    args = [
        DeclareLaunchArgument(
            'joy_device_id', default_value='0',
            description='Gamepad index (0 = first controller)'),
    ]

    # Reads the gamepad and publishes to the robot's built-in teleop input.
    joy = Node(
        package='joy',
        executable='joy_node',
        name='joy_node_remote',          # distinct from any joy_node on the robot
        remappings=[('joy', '/joy_teleop/joy')],
        parameters=[{
            'device_id': LaunchConfiguration('joy_device_id'),
            'deadzone': 0.1,
            'autorepeat_rate': 20.0,
        }],
    )

    return LaunchDescription(args + [joy])