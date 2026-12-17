# ROS 2 启动示例：robot_state_publisher + joint_state_publisher_gui + RViz2
# 用法：
#   ros2 launch nero_urdf display.launch.py
#   ros2 launch nero_urdf display.launch.py use_gui:=false
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import Command, LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    pkg_share = FindPackageShare("nero_urdf")
    urdf_path = PathJoinSubstitution([pkg_share, "urdf", "nero_with_gripper_d435i.urdf"])
    rviz_config = PathJoinSubstitution([pkg_share, "rviz", "display.rviz"])

    use_gui = LaunchConfiguration("use_gui")
    use_rviz = LaunchConfiguration("use_rviz")

    return LaunchDescription(
        [
            DeclareLaunchArgument("use_gui", default_value="true",
                                 description="Start joint_state_publisher_gui"),
            DeclareLaunchArgument("use_rviz", default_value="true",
                                 description="Start RViz2"),
            Node(
                package="robot_state_publisher",
                executable="robot_state_publisher",
                output="screen",
                parameters=[
                    {
                        "robot_description": ParameterValue(
                            Command(["cat ", urdf_path]), value_type=str
                        )
                    }
                ],
            ),
            Node(
                package="joint_state_publisher_gui",
                executable="joint_state_publisher_gui",
                condition=IfCondition(use_gui),
            ),
            Node(
                package="rviz2",
                executable="rviz2",
                arguments=["-d", rviz_config],
                condition=IfCondition(use_rviz),
                output="screen",
            ),
        ]
    )
