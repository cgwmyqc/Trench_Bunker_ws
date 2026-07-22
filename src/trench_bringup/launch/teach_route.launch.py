from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess
from launch.conditions import IfCondition
from launch.substitutions import Command, LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def bringup_path(*parts):
    return PathJoinSubstitution([FindPackageShare("trench_bringup"), *parts])


def description_path(*parts):
    return PathJoinSubstitution([FindPackageShare("trench_description"), *parts])


def livox_config_path(*parts):
    return PathJoinSubstitution([FindPackageShare("livox_ros_driver2"), *parts])


def generate_launch_description():
    use_rviz = LaunchConfiguration("use_rviz")
    use_livox_driver = LaunchConfiguration("use_livox_driver")
    use_base_driver = LaunchConfiguration("use_base_driver")
    can_interface = LaunchConfiguration("can_interface")
    lightning_config = LaunchConfiguration("lightning_config")
    livox_config = LaunchConfiguration("livox_config")
    livox_xfer_format = LaunchConfiguration("livox_xfer_format")
    robot_description = {
        "robot_description": Command(["xacro ", description_path("urdf", "bunker_mini_trench.urdf.xacro")])
    }
    return LaunchDescription(
        [
            DeclareLaunchArgument("platform", default_value="agx_orin"),
            DeclareLaunchArgument("can_interface", default_value="can0"),
            DeclareLaunchArgument("use_livox_driver", default_value="true"),
            DeclareLaunchArgument("use_base_driver", default_value="false"),
            DeclareLaunchArgument("use_rviz", default_value="false"),
            DeclareLaunchArgument("livox_xfer_format", default_value="1"),
            DeclareLaunchArgument("livox_config", default_value=livox_config_path("config", "MID360_config.json")),
            DeclareLaunchArgument("lightning_config", default_value=bringup_path("config", "lightning_livox_trench.yaml")),
            Node(
                package="livox_ros_driver2",
                executable="livox_ros_driver2_node",
                name="livox_lidar_publisher",
                output="screen",
                condition=IfCondition(use_livox_driver),
                parameters=[
                    {
                        "xfer_format": ParameterValue(livox_xfer_format, value_type=int),
                        "multi_topic": 0,
                        "data_src": 0,
                        "publish_freq": 10.0,
                        "output_data_type": 0,
                        "frame_id": "livox_frame",
                        "lvx_file_path": "/tmp/livox_unused.lvx",
                        "user_config_path": ParameterValue(livox_config, value_type=str),
                        "cmdline_input_bd_code": "livox0000000001",
                    }
                ],
            ),
            Node(package="robot_state_publisher", executable="robot_state_publisher", parameters=[robot_description]),
            Node(
                package="bunker_base",
                executable="bunker_base_node",
                parameters=[{"port_name": can_interface, "is_bunker_mini": True, "odom_topic_name": "odom"}],
                output="screen",
                condition=IfCondition(use_base_driver),
            ),
            Node(
                package="bunker_adapter",
                executable="bunker_adapter_node",
                parameters=[bringup_path("config", "bunker_adapter.yaml")],
                condition=IfCondition(use_base_driver),
            ),
            ExecuteProcess(cmd=["ros2", "run", "lightning", "run_loc_online", "--config", lightning_config], output="screen"),
            Node(package="llm_localization_bridge", executable="llm_localization_bridge_node", output="screen"),
            Node(package="trench_route_manager", executable="route_teach_node", output="screen"),
            Node(package="rviz2", executable="rviz2", condition=IfCondition(use_rviz)),
        ]
    )
