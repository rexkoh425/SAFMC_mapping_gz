Multi-Drone ToF Mapping (ROS 2 Jazzy + Gazebo gz-sim 8 / Harmonic)

Dependencies:
  sudo apt install ros-jazzy-desktop ros-jazzy-ros-gz-bridge ros-jazzy-ros-gz-sim python3-colcon-common-extensions

Build:
  source /opt/ros/jazzy/setup.bash
  cd mdm_ws
  colcon build --symlink-install
  source install/setup.bash

Run (single):
  ros2 launch mdm_bringup sim_one_drone.launch.py

Run (three):
  ros2 launch mdm_bringup sim_three_drones.launch.py
