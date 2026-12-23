"""Gazebo + robot + puente a ROS. headless:=true para lanzarlo sin ventana."""
from pathlib import Path

import xacro
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.substitutions import LaunchConfiguration, PythonExpression
from launch_ros.actions import Node


def generate_launch_description():
    share = Path(get_package_share_directory('diffbot'))
    urdf = xacro.process_file(str(share / 'urdf' / 'diffbot.urdf.xacro')).toxml()
    flags = PythonExpression([
        "'-r -s --headless-rendering ' if '", LaunchConfiguration('headless'),
        "' == 'true' else '-r '"])

    return LaunchDescription([
        DeclareLaunchArgument('headless', default_value='false', choices=['true', 'false']),
        IncludeLaunchDescription(
            str(Path(get_package_share_directory('ros_gz_sim')) / 'launch' / 'gz_sim.launch.py'),
            launch_arguments={
                'gz_args': [flags, str(share / 'worlds' / 'room.sdf')],
                'on_exit_shutdown': 'true',
            }.items()),
        Node(package='robot_state_publisher', executable='robot_state_publisher',
             parameters=[{'robot_description': urdf, 'use_sim_time': True}]),
        Node(package='ros_gz_sim', executable='create',
             arguments=['-topic', 'robot_description', '-name', 'diffbot', '-z', '0.06']),
        Node(package='ros_gz_bridge', executable='parameter_bridge',
             arguments=[  # [ = Gazebo -> ROS,  ] = ROS -> Gazebo
                 '/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock',
                 '/scan@sensor_msgs/msg/LaserScan[gz.msgs.LaserScan',
                 '/odom@nav_msgs/msg/Odometry[gz.msgs.Odometry',
                 '/tf@tf2_msgs/msg/TFMessage[gz.msgs.Pose_V',
                 '/joint_states@sensor_msgs/msg/JointState[gz.msgs.Model',
                 '/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist',
             ]),
    ])
