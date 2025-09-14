import sys
if sys.prefix == '/home/rexkoh425/gazebo-slam-prototype/.pixi/envs/jazzy':
    sys.real_prefix = sys.prefix
    sys.prefix = sys.exec_prefix = '/home/rexkoh425/gazebo-slam-prototype/mdm_ws/install/mdm_mapping'
