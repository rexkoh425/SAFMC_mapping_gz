from setuptools import setup
setup(
    name='mdm_bringup',
    version='0.1.0',
    packages=['mdm_bringup'],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/mdm_bringup']),
        ('share/mdm_bringup/launch', ['launch/sim_one_drone.launch.py', 'launch/sim_three_drones.launch.py']),
        ('share/mdm_bringup/config', ['config/bridge_one.yaml','config/bridge_three.yaml']),
        ('share/mdm_bringup/rviz', ['rviz/mdm.rviz']),
        ('share/mdm_bringup', ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
)
