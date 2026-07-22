from launch import LaunchDescription
from launch.substitutions import Command, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    robot_description = {
        "robot_description": Command(
            [
                "xacro ",
                PathJoinSubstitution(
                    [FindPackageShare("trench_description"), "urdf", "bunker_mini_trench.urdf.xacro"]
                ),
            ]
        )
    }
    return LaunchDescription(
        [
            Node(package="robot_state_publisher", executable="robot_state_publisher", parameters=[robot_description]),
            Node(package="joint_state_publisher", executable="joint_state_publisher"),
            Node(package="rviz2", executable="rviz2", arguments=["-d", PathJoinSubstitution([FindPackageShare("trench_description"), "rviz", "robot_debug.rviz"])]),
        ]
    )
