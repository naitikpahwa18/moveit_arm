import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch.conditions import IfCondition, UnlessCondition
from launch_ros.actions import Node
from moveit_configs_utils import MoveItConfigsBuilder
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():

    is_sim_arg = DeclareLaunchArgument(
        "is_sim", default_value="True",
        description="Whether to run the robot in simulation or on the real hardware."
    )

    use_python_arg = DeclareLaunchArgument(
        "use_python", default_value="False",
        description="Whether to use the Python MoveIt 2 interface."
    )

    is_sim = LaunchConfiguration("is_sim")
    use_python = LaunchConfiguration("use_python")

    # With the `robot_description` we set the directory of our urdf file and with the `robot_description_semantic` we set the directory of our srdf file.
    # Then configure robot's execution of the trajectories using trajectory_execution.
    moveit_config = (
        MoveItConfigsBuilder("manipulator", package_name="manipulator_moveit")
        .robot_description(file_path=os.path.join(get_package_share_directory("manipulator_description"), "urdf", "manipulator.urdf.xacro"))
        .robot_description_semantic(file_path=os.path.join(get_package_share_directory("manipulator_moveit"), "config", "manipulator.srdf"))
        .trajectory_execution(file_path=os.path.join(get_package_share_directory("manipulator_moveit"), "config", "moveit_controllers.yaml"))
        .moveit_cpp(file_path=os.path.join(get_package_share_directory("manipulator_moveit"), "config", "planning_python_api.yaml"))
        .to_moveit_configs()
    )

    task_server_node_py = Node(
        package="manipulator_remote",
        executable="task_server.py",
        condition=IfCondition(use_python),
        parameters=[moveit_config.to_dict(), {"use_sim_time": is_sim}],
    )

    # C++ node does not receive MoveIt config, so it must load MoveIt internally.
    task_server_node_cpp = Node(
        package="manipulator_remote",
        executable="task_server_node",
        condition=UnlessCondition(use_python),
        parameters=[moveit_config.to_dict(), {"use_sim_time": is_sim}],
    )

    alexa_interface_node = Node(
        package="manipulator_remote",
        executable="alexa_interface.py",
        parameters=[{"use_sim_time": is_sim}],
    )

    return LaunchDescription([
        is_sim_arg,
        use_python_arg,
        task_server_node_py,
        task_server_node_cpp,
        alexa_interface_node,
    ])


