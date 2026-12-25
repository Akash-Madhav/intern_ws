import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, SetEnvironmentVariable
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    pkg_share = get_package_share_directory('try')
    ros_gz_sim_share = get_package_share_directory('ros_gz_sim')

    default_world = os.path.join(pkg_share, 'worlds', 'empty_world.sdf')
    xacro_file = os.path.join(pkg_share, 'urdf', 'robot.urdf.xacro')
    bridge_config = os.path.join(pkg_share, 'config', 'gz_bridge.yaml')
    rviz_config = os.path.join(pkg_share, 'rviz', 'bot.rviz')
    models_dir = os.path.join(pkg_share, 'models')

    # Ensure model:// URIs (e.g. test_box) resolve regardless of launch CWD
    existing_gz_path = os.environ.get('GZ_SIM_RESOURCE_PATH', '')
    gz_resource_path = (
        f'{models_dir}:{existing_gz_path}' if existing_gz_path else models_dir
    )

    world = LaunchConfiguration('world')
    use_rviz = LaunchConfiguration('use_rviz')
    spawn_x = LaunchConfiguration('x')
    spawn_y = LaunchConfiguration('y')
    spawn_z = LaunchConfiguration('z')

    robot_description = ParameterValue(
        Command(['xacro ', xacro_file]),
        value_type=str,
    )

    set_gz_resource_path = SetEnvironmentVariable(
        name='GZ_SIM_RESOURCE_PATH',
        value=gz_resource_path,
    )

    declare_world = DeclareLaunchArgument(
        'world',
        default_value=default_world,
        description='Full path to Gazebo SDF world file (e.g. empty_world.sdf or my_world.sdf)',
    )

    declare_use_rviz = DeclareLaunchArgument(
        'use_rviz',
        default_value='true',
        description='Launch RViz2 with preconfigured bot.rviz',
    )

    declare_x = DeclareLaunchArgument('x', default_value='0.0', description='Robot spawn X (m)')
    declare_y = DeclareLaunchArgument('y', default_value='0.0', description='Robot spawn Y (m)')
    declare_z = DeclareLaunchArgument('z', default_value='0.1', description='Robot spawn Z (m)')

    # Robot State Publisher
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[{
            'robot_description': robot_description,
            'use_sim_time': True,
        }],
    )

    # Gazebo Harmonic Simulation
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(ros_gz_sim_share, 'launch', 'gz_sim.launch.py')
        ),
        launch_arguments={
            'gz_args': ['-r -v4 ', world],
            'on_exit_shutdown': 'true',
        }.items(),
    )

    # Spawn robot entity from /robot_description
    spawn_entity = Node(
        package='ros_gz_sim',
        executable='create',
        output='screen',
        arguments=[
            '-topic', 'robot_description',
            '-name', 'my_bot',
            '-x', spawn_x,
            '-y', spawn_y,
            '-z', spawn_z,
        ],
    )

    # Gazebo <-> ROS 2 Bridge (clock, cmd_vel, odom, tf, joint_states, camera_info, scan)
    gz_bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        output='screen',
        parameters=[{
            'config_file': bridge_config,
            'use_sim_time': True,
        }],
    )

    # Dedicated image bridge for efficient camera streaming
    gz_image_bridge = Node(
        package='ros_gz_image',
        executable='image_bridge',
        output='screen',
        arguments=['/camera/image_raw'],
        parameters=[{'use_sim_time': True}],
    )

    # RViz2
    rviz2 = Node(
        package='rviz2',
        executable='rviz2',
        output='screen',
        arguments=['-d', rviz_config],
        parameters=[{'use_sim_time': True}],
        condition=IfCondition(use_rviz),
    )

    return LaunchDescription([
        set_gz_resource_path,
        declare_world,
        declare_use_rviz,
        declare_x,
        declare_y,
        declare_z,
        robot_state_publisher,
        gazebo,
        spawn_entity,
        gz_bridge,
        gz_image_bridge,
        rviz2,
    ])
