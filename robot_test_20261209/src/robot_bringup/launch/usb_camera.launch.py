#!/usr/bin/env python3
"""
USB camera launch file for the Clearpath Jackal (ROS 2 Humble / Jazzy).

Requires the usb_cam driver on the robot's onboard PC:
    sudo apt install ros-$ROS_DISTRO-usb-cam

Usage:
    ros2 launch usb_camera.launch.py
    ros2 launch usb_camera.launch.py namespace:=j100_0941 video_device:=/dev/video2
"""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    args = [
        # Robot namespace: use your unit's serial (manual examples: j100_0408 / j100_0941)
        DeclareLaunchArgument('namespace', default_value='j100_0408'),
        DeclareLaunchArgument('video_device', default_value='/dev/video0'),
        DeclareLaunchArgument('image_width', default_value='640'),
        DeclareLaunchArgument('image_height', default_value='480'),
        DeclareLaunchArgument('framerate', default_value='30.0'),
        # 'yuyv' is the safest default; use 'mjpeg2rgb' for MJPEG cameras
        DeclareLaunchArgument('pixel_format', default_value='yuyv'),
        DeclareLaunchArgument('frame_id', default_value='usb_camera_link'),
        DeclareLaunchArgument('parent_frame', default_value='base_link'),
        # Camera pose relative to parent_frame (metres / radians) - adjust to your mount
        DeclareLaunchArgument('x', default_value='0.15'),
        DeclareLaunchArgument('y', default_value='0.0'),
        DeclareLaunchArgument('z', default_value='0.20'),
        DeclareLaunchArgument('roll', default_value='0.0'),
        DeclareLaunchArgument('pitch', default_value='0.0'),
        DeclareLaunchArgument('yaw', default_value='0.0'),
    ]

    camera_node = Node(
        package='usb_cam',
        executable='usb_cam_node_exe',
        name='usb_cam',
        namespace=LaunchConfiguration('namespace'),
        output='screen',
        parameters=[{
            'video_device': LaunchConfiguration('video_device'),
            'image_width': LaunchConfiguration('image_width'),
            'image_height': LaunchConfiguration('image_height'),
            'framerate': LaunchConfiguration('framerate'),
            'pixel_format': LaunchConfiguration('pixel_format'),
            'frame_id': LaunchConfiguration('frame_id'),
            'camera_name': 'usb_camera',
        }],
        # Publishes under /<namespace>/usb_camera/...
        remappings=[
            ('image_raw', 'usb_camera/image_raw'),
            ('camera_info', 'usb_camera/camera_info'),
        ],
    )

    # Static TF so the camera appears in the Jackal's namespaced TF tree
    # (the Jackal uses /<namespace>/tf and /<namespace>/tf_static).
    static_tf = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='usb_camera_static_tf',
        namespace=LaunchConfiguration('namespace'),
        arguments=[
            '--x', LaunchConfiguration('x'),
            '--y', LaunchConfiguration('y'),
            '--z', LaunchConfiguration('z'),
            '--roll', LaunchConfiguration('roll'),
            '--pitch', LaunchConfiguration('pitch'),
            '--yaw', LaunchConfiguration('yaw'),
            '--frame-id', LaunchConfiguration('parent_frame'),
            '--child-frame-id', LaunchConfiguration('frame_id'),
        ],
        remappings=[('/tf_static', 'tf_static'), ('/tf', 'tf')],
    )

    return LaunchDescription(args + [camera_node, static_tf])