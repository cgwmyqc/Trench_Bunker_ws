from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def bringup_path(*parts):
    return PathJoinSubstitution([FindPackageShare("trench_bringup"), *parts])


def generate_launch_description():
    route_file = LaunchConfiguration("route_file")
    return LaunchDescription(
        [
            DeclareLaunchArgument("route_file", default_value=bringup_path("routes", "trench_route_default.yaml")),
            Node(package="trench_route_manager", executable="trench_route_manager_node", parameters=[{"route_file": route_file}]),
            Node(package="trench_pointcloud_preprocessor", executable="trench_pointcloud_preprocessor_node", parameters=[bringup_path("config", "obstacle_filter.yaml")]),
            Node(package="trench_voxel_obstacle_map", executable="trench_voxel_obstacle_map_node", parameters=[bringup_path("config", "voxel_map.yaml")]),
            Node(package="trench_corridor_estimator", executable="trench_corridor_estimator_node", parameters=[bringup_path("config", "corridor_estimator.yaml")]),
            Node(package="trench_local_planner", executable="trench_local_planner_node", parameters=[bringup_path("config", "local_planner.yaml")]),
            Node(package="trench_3d_safety_filter", executable="trench_3d_safety_filter_node", parameters=[bringup_path("config", "safety_filter.yaml")]),
        ]
    )
