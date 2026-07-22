cmake_minimum_required(VERSION 3.8)
project(trench_bringup)

find_package(ament_cmake REQUIRED)

install(DIRECTORY config launch routes rviz
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
