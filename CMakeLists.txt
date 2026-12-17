cmake_minimum_required(VERSION 3.8)
project(nero_urdf)

find_package(ament_cmake REQUIRED)

install(DIRECTORY
  meshes
  realsense_d435i
  urdf
  launch
  rviz
  docs
  DESTINATION share/${PROJECT_NAME}
)

install(FILES
  nero.xml
  scene.xml
  README.md
  LICENSE
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
