#!/usr/bin/env python3
import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess, SetEnvironmentVariable
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    use_sim_time = LaunchConfiguration('use_sim_time', default='true')
    desc_share = get_package_share_directory('mdm_description')
    world = os.path.join(desc_share, 'worlds', 'room_world.sdf')
    bridge_yaml = os.path.join(get_package_share_directory('mdm_bringup'), 'config', 'bridge_three.yaml')
    rviz_cfg = os.path.join(get_package_share_directory('mdm_bringup'), 'rviz', 'mdm.rviz')

    return LaunchDescription([
        DeclareLaunchArgument('use_sim_time', default_value='true'),
        SetEnvironmentVariable(name='GZ_SIM_RESOURCE_PATH', value=os.path.join(desc_share, 'models')),
        ExecuteProcess(cmd=['gz', 'sim', '-r', world], output='screen'),
        ExecuteProcess(cmd=['ros2', 'run', 'ros_gz_bridge', 'parameter_bridge', '--ros-args', '--params-file', bridge_yaml], output='screen'),
        Node(package='mdm_control', executable='wander', name='wander_drone_1', output='screen',
             parameters=[{'robot_name':'drone_1', 'use_sim_time': use_sim_time}]),
        Node(package='mdm_control', executable='wander', name='wander_drone_2', output='screen',
             parameters=[{'robot_name':'drone_2', 'use_sim_time': use_sim_time}]),
        Node(package='mdm_control', executable='wander', name='wander_drone_3', output='screen',
             parameters=[{'robot_name':'drone_3', 'use_sim_time': use_sim_time}]),
        Node(package='mdm_mapping', executable='mapper', name='mapper', output='screen',
             parameters=[{'robots':['drone_1','drone_2','drone_3'], 'resolution':0.05, 'width':500, 'height':500, 'origin_x':-12.5, 'origin_y':-12.5, 'use_sim_time': use_sim_time}]),
        Node(package='rviz2', executable='rviz2', name='rviz2', arguments=['-d', rviz_cfg],
             output='screen', parameters=[{'use_sim_time': use_sim_time}]),
    ])
