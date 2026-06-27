from isaacsim import SimulationApp #导入Isaac Sim应用程序类

simulation_app = SimulationApp({"headless": False})      #创建一个Isaac Sim应用程序实例


from isaacsim.core.api import World #导入世界类
from isaacsim.core.api.objects import DynamicCuboid #导入动态立方体类
import numpy as np       #导入NumPy库

world:World = World() #创建一个世界实例
print("World created successfully!") #打印创建成功信息
world.scene.add_default_ground_plane() #在场景中添加默认的地面平面

#在场景中添加一个动态立方体对象，并将其命名为"fancy_cube"，设置位置、大小和颜色
#返回一个DynamicCuboid对象，并将其赋值给变量fancy_cube


fancy_cube: DynamicCuboid = world.scene.add(
    DynamicCuboid(
        prim_path = "/World/fancy_cube",
        name = "fancy_cube",
        position = np.array([0.0, 0.0, 1.0]),
        scale = np.array([0.5, 0.5, 0.5]),
        color = np.array([1.0, 0.0, 0.0]),
    )
)

#添加完毕后，重置世界以应用更改
world.reset()

for i in range(500):
    position,orientation = fancy_cube.get_world_pose() #获取动态立方体的世界位置和姿态
    linear_velocity = fancy_cube.get_linear_velocity() #获取线速度

    #打印
    #保留1位小数
    position = np.round(position, 1)
    orientation = np.round(orientation, 1)
    linear_velocity = np.round(linear_velocity, 1)
    print(f"Step {i}: Position: {position}, Orientation: {orientation}, Linear Velocity: {linear_velocity}")

    #推进
    world.step(render = True) #推进世界状态，并渲染场景


simulation_app.close() #关闭应用程序 