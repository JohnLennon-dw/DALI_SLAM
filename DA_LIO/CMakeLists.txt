cmake_minimum_required(VERSION 3.16)
project(da_lio)

SET(CMAKE_BUILD_TYPE "Debug")

ADD_COMPILE_OPTIONS(-std=c++17 )
ADD_COMPILE_OPTIONS(-std=c++17 )
set( CMAKE_CXX_FLAGS "-std=c++17 -O3" )

add_definitions(-DROOT_DIR=\"${CMAKE_CURRENT_SOURCE_DIR}/\")

set(CMAKE_C_FLAGS "${CMAKE_C_FLAGS} -fexceptions" )
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -std=c++17 -pthread -std=c++0x -std=c++17 -fexceptions")

message("Current CPU archtecture: ${CMAKE_SYSTEM_PROCESSOR}")
if(CMAKE_SYSTEM_PROCESSOR MATCHES "(x86)|(X86)|(amd64)|(AMD64)" )
  include(ProcessorCount)
  ProcessorCount(N)
  message("Processer number:  ${N}")
  if(N GREATER 4)
    add_definitions(-DMP_EN)
    add_definitions(-DMP_PROC_NUM=3)
    message("core for MP: 3")
  elseif(N GREATER 3)
    add_definitions(-DMP_EN)
    add_definitions(-DMP_PROC_NUM=2)
    message("core for MP: 2")
  else()
    add_definitions(-DMP_PROC_NUM=1)
  endif()
else()
  add_definitions(-DMP_PROC_NUM=1)
endif()

find_package(OpenMP QUIET)
set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} ${OpenMP_CXX_FLAGS}")
set(CMAKE_C_FLAGS "${CMAKE_C_FLAGS}   ${OpenMP_C_FLAGS}")

find_package(PythonLibs REQUIRED)
find_path(MATPLOTLIB_CPP_INCLUDE_DIRS "matplotlibcpp.h")

find_package(ament_cmake REQUIRED)
set(ros_deps rclcpp sensor_msgs nav_msgs geometry_msgs std_msgs visualization_msgs tf2_ros livox_ros_driver2 pcl_conversions builtin_interfaces)
foreach(dep IN LISTS ros_deps)
  find_package(${dep} REQUIRED)
endforeach()

find_package(Eigen3 REQUIRED)
find_package(PCL 1.8 REQUIRED)
find_package(Boost REQUIRED COMPONENTS timer filesystem) #GTSAM require
find_package(GTSAM REQUIRED)
find_package(Ceres REQUIRED)

message(Eigen: ${EIGEN3_INCLUDE_DIR})

include_directories(
	${EIGEN3_INCLUDE_DIR}
  ${PCL_INCLUDE_DIRS}
  ${CERES_INCLUDE_DIRS}
  ${GTSAM_INCLUDE_DIR}
  ${PYTHON_INCLUDE_DIRS}
  include)

# The internal Pose6D record is defined in common_lib.h, not published.
# ROS1 bag readers in include/io.cpp are not referenced by this online frontend;
# keep them on disk for the frozen ROS1 backend/reference, but do not link them.
add_library(basic_odom include/registration.cpp include/common_pt_operations.cpp)
target_link_libraries(basic_odom gtsam tbb ${PCL_LIBRARIES} Boost::filesystem Boost::timer -lstdc++fs ${CERES_LIBRARIES})
add_executable(da_lio src/laserMapping.cpp include/ikd-Tree/ikd_Tree.cpp src/preprocess.cpp)
ament_target_dependencies(da_lio ${ros_deps})
target_link_libraries(da_lio ${PYTHON_LIBRARIES} basic_odom)
target_include_directories(da_lio PRIVATE ${PYTHON_INCLUDE_DIRS})
install(TARGETS da_lio DESTINATION lib/${PROJECT_NAME})
install(DIRECTORY config DESTINATION share/${PROJECT_NAME})
install(PROGRAMS scripts/ros1_config_to_ros2.py DESTINATION lib/${PROJECT_NAME})
ament_package()
