from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from ament_index_python.packages import get_package_share_directory

import os


def generate_launch_description():

    sick_launch_file = os.path.join(
        get_package_share_directory('sick_scan_xd'),
        'launch',
        'sick_tim_5xx.launch.py'
    )

    sick_lidar = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(sick_launch_file),
        launch_arguments={
            'hostname': '192.168.0.1',
        }.items()
    )

    return LaunchDescription([
        sick_lidar
    ])
