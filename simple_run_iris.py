from isaacsim import SimulationApp

simulation_app = SimulationApp({"headless" : False})

import carb
import omni.timeline 
from isaacsim.core.api import World


#导入Pegasus的API
from pegasus.simulator.params import ROBOTS,SIMULATION_ENVIRONMENTS
from pegasus.simulator.logic.state import State
from pegasus.simulator.logic.backends.px4_mavlink_backend import PX4MavlinkBackend, PX4MavlinkBackendConfig
from pegasus.simulator.logic.backends.ros2_backend import ROS2Backend
from pegasus.simulator.logic.vehicles.multirotor import Multirotor, MultirotorConfig
from pegasus.simulator.logic.interface.pegasus_interface import PegasusInterface
from pegasus.simulator.logic.graphical_sensors.monocular_camera import MonocularCamera
from pegasus.simulator.logic.graphical_sensors.lidar import Lidar


import numpy as np
import os.path
from scipy.spatial.transform import Rotation

class PegasusApp:

    def __init__(self):

        #创建时间线
        self.timeline = omni.timeline.get_timeline_interface()


        #创将pegasus接口
        self.pg = PegasusInterface()

        #创建世界
        self.pg._world = World(**self.pg._world_settings)

        self.world = self.pg.world

        #加载仿真环境
        self.pg.load_environment(SIMULATION_ENVIRONMENTS["Default Environment"])

        #创建多旋翼配置
        config_multirotor = MultirotorConfig()
        config_multirotor.graphical_sensors = [
            MonocularCamera(
                "front_camera",
                {
                    "position": np.array([0.15, 0.0, 0.0]),
                    "frequency": 30,
                    "resolution": (1920, 1200),
                    "depth": True,
                    "orientation": np.array([0, 0.0, 180]),
                }
            ),
            Lidar(
                "lidar",
                {
                    "position": np.array([0.0, 0.0, 0.15]),
                    "frequency": 10,
                    "sensor_configuration": "OS0",
                    "variant": "OS0_REV7_128ch10hz1024res",
                    "show_render": True,                    
                }
            )
        ]
        #设置参数
        mavlink_config = PX4MavlinkBackendConfig(
            
                {
                    "vehicle_id": 0,
                    "px4_autolaunch": True,
                    "px4_dir": self.pg.px4_path,
                    "px4_vehicle_model": self.pg.px4_default_airframe 
                    # CHANGE this line to 'iris' if using PX4 version bellow v1.14
                }
        )

        config_multirotor.backends = [
            PX4MavlinkBackend(mavlink_config),
            ROS2Backend(vehicle_id=0, num_rotors=4, config={
                "namespace": "drone",
                "pub_graphical_sensors": True,
                "pub_lidar": False,
                "pub_tf": True,
                "lidar_position": [0.0, 0.0, 0.15],
            })
        ]

        #创建多旋翼对象
        Multirotor("/World/quadrotor",ROBOTS["Iris"],0,[0,0,0.07],
            Rotation.from_euler('XYZ',[0,0,0],degrees=True).as_quat(),config = config_multirotor)

        #重置世界
        self.world.reset()

        self.stop_sim : bool = False

        return 
    

    def run(self):

        self.timeline.play() #播放时间线

        while(simulation_app.is_running() and self.stop_sim == False):

            #推进世界状态
            self.world.step(render = True)  

        carb.log_warn("PegasusApp: Simulation stopped.")
        self.timeline.stop() #停止时间线
        simulation_app.close() #关闭应用程序
        return 

def main():

    pg_app = PegasusApp() #创建Pegasus应用程序实例
    pg_app.run() #运行Pegasus应用程序

    return 


if __name__ == "__main__":
    main()