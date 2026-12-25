cmake_minimum_required(VERSION 3.8)
project(try)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# Find dependencies
find_package(ament_cmake REQUIRED)
find_package(ament_cmake_python REQUIRED)
find_package(rclcpp REQUIRED)
find_package(rclpy REQUIRED)
find_package(std_msgs REQUIRED)

if(BUILD_TESTING)
  find_package(ament_lint_auto REQUIRED)

  # Skip copyright checks if no copyright/license
  # declaration has been added to all source files.
  set(ament_cmake_copyright_FOUND TRUE)

  # Skip cpplint checks if no copyright/license
  # declaration has been added to all source files.
  set(ament_cmake_cpplint_FOUND TRUE)

  ament_lint_auto_find_test_dependencies()
endif()

ament_python_install_package(${PROJECT_NAME})

install(
  PROGRAMS
    scripts/hello_world.py
  DESTINATION lib/${PROJECT_NAME}
)

install(
  DIRECTORY
    models
    worlds
    launch
    config
    images
    urdf
    rviz
  DESTINATION share/${PROJECT_NAME}
)

ament_package()