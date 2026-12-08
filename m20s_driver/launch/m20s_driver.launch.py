from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, GroupAction
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node, PushRosNamespace
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    """Launch the M20 S driver under its namespace."""
    args = [
        DeclareLaunchArgument('namespace', default_value='m20s'),
        DeclareLaunchArgument(
            'params_file',
            default_value=PathJoinSubstitution(
                [FindPackageShare('m20s_driver'), 'config', 'm20s_driver.yaml'])),
        DeclareLaunchArgument('robot_ip', default_value='10.21.33.103'),
        DeclareLaunchArgument('transport', default_value='tls', description='tls | tcp'),
    ]

    driver = Node(
        package='m20s_driver',
        executable='m20s_driver_node',
        name='m20s_driver',
        output='screen',
        emulate_tty=True,
        parameters=[
            LaunchConfiguration('params_file'),
            {
                'robot_ip': LaunchConfiguration('robot_ip'),
                'transport': LaunchConfiguration('transport'),
            },
        ],
    )

    return LaunchDescription(args + [
        GroupAction([PushRosNamespace(LaunchConfiguration('namespace')), driver]),
    ])
