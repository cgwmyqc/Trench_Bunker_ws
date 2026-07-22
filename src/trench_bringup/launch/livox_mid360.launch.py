from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def livox_config_path(*parts):
    return PathJoinSubstitution([FindPackageShare("livox_ros_driver2"), *parts])


def generate_launch_description():
    config_file = LaunchConfiguration("config_file")
    xfer_format = LaunchConfiguration("xfer_format")
    publish_freq = LaunchConfiguration("publish_freq")
    frame_id = LaunchConfiguration("frame_id")

    return LaunchDescription(
        [
            DeclareLaunchArgument(
                "config_file",
                default_value=livox_config_path("config", "MID360_config.json"),
                description="Project-local MID360 JSON config.",
            ),
            DeclareLaunchArgument("xfer_format", default_value="0"),
            DeclareLaunchArgument("publish_freq", default_value="10.0"),
            DeclareLaunchArgument("frame_id", default_value="livox_frame"),
            Node(
                package="livox_ros_driver2",
                executable="livox_ros_driver2_node",
                name="livox_lidar_publisher",
                output="screen",
                parameters=[
                    {
                        "xfer_format": ParameterValue(xfer_format, value_type=int),
                        "multi_topic": 0,
                        "data_src": 0,
                        "publish_freq": ParameterValue(publish_freq, value_type=float),
                        "output_data_type": 0,
                        "frame_id": ParameterValue(frame_id, value_type=str),
                        "lvx_file_path": "/tmp/livox_unused.lvx",
                        "user_config_path": ParameterValue(config_file, value_type=str),
                        "cmdline_input_bd_code": "livox0000000001",
                    }
                ],
            ),
        ]
    )
