cmake_minimum_required(VERSION 3.10)
project(mdm_description)
find_package(ament_cmake REQUIRED)
install(DIRECTORY models worlds
  DESTINATION share/${PROJECT_NAME}
)
ament_package()
