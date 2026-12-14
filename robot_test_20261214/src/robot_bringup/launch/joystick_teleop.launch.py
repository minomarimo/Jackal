from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():

    teleop = Node(
        package='teleop_twist_joy',
        executable='teleop_node',
        name='teleop_twist_joy',
        namespace='j100_0408',
        remappings=[
            ('joy', '/j100_0408/joy'),
            ('cmd_vel', '/joy_teleop/cmd_vel'),
        ],
        parameters=[{
            'publish_stamped_twist': True,
            'frame': 'base_link',
            'require_enable_button': True,
            'enable_button': 4,
            'enable_turbo_button': 5,
            'axis_linear.x': 1,
            'axis_angular.yaw': 0,
            'scale_linear.x': 0.3,
            'scale_linear_turbo.x': 1.0,
            'scale_angular.yaw': 0.8,
            'scale_angular_turbo.yaw': 1.5,
        }],
    )

    return LaunchDescription([teleop])
