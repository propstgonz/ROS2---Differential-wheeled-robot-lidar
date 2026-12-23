"""Mapa con slam_toolbox + RViz. Lanzar con sim.launch.py ya en marcha."""
from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    config = Path(get_package_share_directory('diffbot')) / 'config'
    slam = Path(get_package_share_directory('slam_toolbox')) / 'launch'
    sim_time = LaunchConfiguration('use_sim_time')

    return LaunchDescription([
        DeclareLaunchArgument('use_sim_time', default_value='true',
                              description='false en el robot real'),
        DeclareLaunchArgument('rviz', default_value='true', choices=['true', 'false']),
        IncludeLaunchDescription(
            str(slam / 'online_async_launch.py'),
            launch_arguments={
                'slam_params_file': str(config / 'slam.yaml'),
                'use_sim_time': sim_time,
            }.items()),
        Node(package='rviz2', executable='rviz2', arguments=['-d', str(config / 'slam.rviz')],
             parameters=[{'use_sim_time': sim_time}],
             condition=IfCondition(LaunchConfiguration('rviz'))),
    ])
