# BUNKER MINI + MID360 建图导航使用说明

本文档说明当前项目如何使用项目内置的 Livox ROS Driver2、Lightning-LM、BUNKER MINI 底盘和 3D 避障导航栈。所有命令默认在 Jetson AGX Orin 上执行，工作空间路径为：

```bash
cd /home/hit/Cheng/Trench_Bunker_ws
```

## 1. 当前项目结构

关键包如下：

```text
src/third_party/livox_ros_driver2     # 项目专用 MID360 驱动
src/third_party/lightning-lm          # 建图/定位算法
src/third_party/bunker_ros2           # BUNKER MINI ROS2 底盘驱动
src/third_party/ugv_sdk               # AgileX UGV SDK
src/trench_bringup                    # 本项目启动文件、参数、路线
src/trench_route_manager              # 路线图、A*、返航和等待状态机
src/trench_3d_safety_filter           # 最终速度安全过滤
```

### 1.1 当前项目状态

截至 2026-07-22，当前工程状态如下：

```text
已通过: colcon build --symlink-install --cmake-args -DROS_EDITION=ROS2 -DDISTRO_ROS=humble
已通过: colcon test-result --verbose -> 91 tests, 0 errors, 0 failures
MID360: /livox/lidar 默认给 Lightning-LM 使用 CustomMsg
避障:  /livox/lidar_pc2 由 CustomMsg 转换得到 PointCloud2
建图:  默认 use_base_driver=false，可用遥控器低速走图
底盘:  bunker_base_node 曾出现 stack smashing detected，需要单独排查
```

因此当前优先流程是：

```text
先验证 MID360 -> 再建图 -> 再定位 -> 再示教 -> 最后接入底盘自动导航
```

MID360 配置文件使用：

```text
src/third_party/livox_ros_driver2/config/MID360_config.json
```

当前配置约定：

```text
AGX Orin 主机 IP: 192.168.1.2
MID360 雷达 IP:  192.168.1.88
点云 topic:      /livox/lidar
IMU topic:       /livox/imu
Lightning 点云:  livox_ros_driver2/msg/CustomMsg
避障点云:        /livox/lidar_pc2, sensor_msgs/msg/PointCloud2
frame_id:        livox_frame
Livox 外参:      JSON 内 x/y/z 单位为 mm，当前 z=400
```

## 2. 编译

Livox ROS Driver2 官方仓库需要显式指定 ROS2/Humble 构建参数。本项目推荐统一使用下面命令：

```bash
cd /home/hit/Cheng/Trench_Bunker_ws
colcon build --symlink-install --cmake-args -DROS_EDITION=ROS2 -DDISTRO_ROS=humble
source install/setup.bash
```

如果第一次编译失败，先确认 Livox SDK 已安装：

```bash
ls /usr/local/lib/liblivox_lidar_sdk_shared.so
ls /usr/local/include/livox_lidar_api.h
```

当前机器已检测到这两个文件，说明 Livox SDK 已经存在。

## 3. MID360 网络检查

先确认连接 MID360 的网口名称：

```bash
ip addr
```

假设网口名是 `eth0`，配置主机 IP。这里必须和 `MID360_config.json` 里的 `host_net_info` 一致，当前项目配置为 `192.168.1.2`：

```bash
sudo ip addr add 192.168.1.2/24 dev eth0
sudo ip link set eth0 up
ping 192.168.1.88
```

如果提示 IP 已存在，可以先查看当前地址，不需要重复添加。

## 4. 单独启动 MID360

```bash
source install/setup.bash
ros2 launch trench_bringup livox_mid360.launch.py xfer_format:=0
```

另开终端检查：

```bash
source install/setup.bash
ros2 topic list | grep livox
ros2 topic hz /livox/lidar
ros2 topic hz /livox/imu
ros2 topic echo /livox/imu --once
```

检查点云类型：

```bash
ros2 topic info /livox/lidar
```

单独 RViz 看点云时，`xfer_format:=0` 期望看到：

```text
Type: sensor_msgs/msg/PointCloud2
```

如果要验证 Lightning-LM 建图/定位使用的 Livox 原生格式：

```bash
ros2 launch trench_bringup livox_mid360.launch.py xfer_format:=1
ros2 topic info /livox/lidar
```

期望看到：

```text
Type: livox_ros_driver2/msg/CustomMsg
```

## 5. CAN 底盘检查

BUNKER MINI 使用 Jetson 原生 SocketCAN `can0`：

```bash
sudo ip link set can0 down || true
sudo ip link set can0 up type can bitrate 500000
ip -details link show can0
candump can0
```

能看到 CAN 帧后再启动 ROS2 底盘驱动。真车测试前必须保证遥控器和急停可用。

## 6. 建图：遥控器低速走一圈

建图会启动：

```text
MID360 driver
Lightning-LM run_slam_online
robot_state_publisher
```

启动：

```bash
source install/setup.bash
ros2 launch trench_bringup mapping.launch.py \
  use_livox_driver:=true \
  livox_xfer_format:=1 \
  use_base_driver:=false
```

`use_base_driver:=false` 表示建图阶段不启动 `bunker_base_node`，你可以直接用遥控器低速开车建图。当前底盘驱动曾出现 `stack smashing detected`，因此建图阶段先隔离底盘 ROS 驱动更稳。

建图启动后，可以使用遥控器控制小车在房间或地沟内低速行驶。建议按下面方式采图：

```text
直线速度: 0.05 ~ 0.10 m/s
转弯速度: 更低速，避免快速原地甩动
路线: 尽量闭合，最后回到接近起点的位置
覆盖: 墙面、转角、门口、岔路、典型障碍物都要被 MID360 扫到
```

建图只负责生成 Lightning-LM 地图，不负责录入巡检路径点。路径点示教在定位稳定后单独执行。

保存地图：

```bash
ros2 service call /lightning/save_map lightning/srv/SaveMap "{map_id: trench_map_001}"
```

地图默认保存到 Lightning-LM 当前运行目录下的：

```text
data/trench_map_001/
```

里面通常包含：

```text
global.pcd
map.pgm
map.yaml
index.txt
分块 pcd 文件
```

## 7. 定位

定位前需要确认 `src/trench_bringup/config/lightning_livox_trench.yaml` 中：

```yaml
system:
  map_path: ./data/trench_map_001/
```

启动定位：

```bash
source install/setup.bash
ros2 launch trench_bringup localization.launch.py \
  use_livox_driver:=true \
  livox_xfer_format:=1 \
  use_base_driver:=false
```

检查定位输出：

```bash
ros2 topic echo /llm/pose --once
ros2 topic echo /llm/localization_status --once
ros2 run tf2_ros tf2_echo map base_link
```

`/llm/localization_status.ok` 为 `true` 时，才允许进入自动导航。

## 8. 路径点示教

示教前必须先完成建图，并确认定位稳定。启动示教：

```bash
source install/setup.bash
ros2 launch trench_bringup teach_route.launch.py \
  use_livox_driver:=true \
  livox_xfer_format:=1 \
  use_base_driver:=false
```

检查定位：

```bash
ros2 topic echo /llm/pose --once
ros2 topic echo /llm/localization_status --once
```

`/llm/localization_status.ok` 为 `true` 后，再用遥控器移动小车并调用示教服务录点。

### 8.1 指定路径巡检示教

这种模式用于“按示教点顺序巡检，到最后一个点后原地掉头，按原路径返回本次启动位置”。

```bash
ros2 service call /trench_route_teach/begin trench_msgs/srv/BeginRouteTeach \
  "{route_file: '/home/hit/Cheng/Trench_Bunker_ws/src/trench_bringup/routes/inspection_room.yaml', route_name: 'inspection_room', mode: 'inspection', overwrite: true}"
```

遥控车到第一个巡检点后录入：

```bash
ros2 service call /trench_route_teach/add_waypoint trench_msgs/srv/AddRouteWaypoint \
  "{waypoint_id: 'P0_start', action: 'none', wait_sec: 0.0, tolerance_xy: 0.2, tolerance_yaw: 0.3, set_as_goal: false}"
```

遥控车到第二个、第三个巡检点后继续录入：

```bash
ros2 service call /trench_route_teach/add_waypoint trench_msgs/srv/AddRouteWaypoint \
  "{waypoint_id: 'P1_check', action: 'inspect', wait_sec: 2.0, tolerance_xy: 0.2, tolerance_yaw: 0.3, set_as_goal: false}"

ros2 service call /trench_route_teach/add_waypoint trench_msgs/srv/AddRouteWaypoint \
  "{waypoint_id: 'P2_end', action: 'none', wait_sec: 0.0, tolerance_xy: 0.2, tolerance_yaw: 0.3, set_as_goal: false}"
```

录入完成并保存 route 文件：

```bash
ros2 service call /trench_route_teach/finish std_srvs/srv/Trigger "{}"
```

### 8.2 起点到终点自动寻径示教

这种模式用于“只指定终点，系统基于示教路线图 A* 找最近合理路径，到终点后原地掉头并自动返回本次启动位置”。

```bash
ros2 service call /trench_route_teach/begin trench_msgs/srv/BeginRouteTeach \
  "{route_file: '/home/hit/Cheng/Trench_Bunker_ws/src/trench_bringup/routes/goal_room.yaml', route_name: 'goal_room', mode: 'goal', overwrite: true}"
```

遥控车沿所有可通行路线录入关键节点。每个岔路、转角、门口、绕障通道都建议录点：

```bash
ros2 service call /trench_route_teach/add_waypoint trench_msgs/srv/AddRouteWaypoint \
  "{waypoint_id: 'P0_start', action: 'none', wait_sec: 0.0, tolerance_xy: 0.2, tolerance_yaw: 0.3, set_as_goal: false}"

ros2 service call /trench_route_teach/add_waypoint trench_msgs/srv/AddRouteWaypoint \
  "{waypoint_id: 'P1_mid', action: 'none', wait_sec: 0.0, tolerance_xy: 0.2, tolerance_yaw: 0.3, set_as_goal: false}"

ros2 service call /trench_route_teach/add_waypoint trench_msgs/srv/AddRouteWaypoint \
  "{waypoint_id: 'P2_goal', action: 'none', wait_sec: 0.0, tolerance_xy: 0.2, tolerance_yaw: 0.3, set_as_goal: true}"
```

如果现场有闭环或分支路线，可以把两个已录入点显式连起来：

```bash
ros2 service call /trench_route_teach/connect_edge trench_msgs/srv/ConnectRouteEdge \
  "{from_id: 'P2_goal', to_id: 'P0_start', speed_limit: 0.16, bidirectional: true, enabled: true, risk_cost: 0.0}"
```

保存：

```bash
ros2 service call /trench_route_teach/finish std_srvs/srv/Trigger "{}"
```

取消本次录制：

```bash
ros2 service call /trench_route_teach/cancel std_srvs/srv/Trigger "{}"
```

生成的 route 文件结构如下：

```yaml
route:
  frame_id: map
  name: inspection_room
  mode: inspection
  behavior: out_and_back
  home_node: P0_start
  goal_node: P2_end
  blocked_edge_timeout_sec: 10.0
  patrol_sequence: [P0_start, P1_check, P2_end]
  nodes:
    - id: P0_start
      pose: [0.0, 0.0, 0.0, 0.0]
      tolerance_xy: 0.20
    - id: P1_check
      pose: [2.0, 0.0, 0.0, 0.0]
      tolerance_xy: 0.20
    - id: P2_end
      pose: [4.0, 0.0, 0.0, 0.0]
      tolerance_xy: 0.20
  edges:
    - from: P0_start
      to: P1_check
      distance: 2.0
      bidirectional: true
      enabled: true
    - from: P1_check
      to: P2_end
      distance: 2.0
      bidirectional: true
      enabled: true
```

## 9. 指定路径巡检导航

启动完整导航栈，传入示教生成的 `inspection` route 文件：

```bash
source install/setup.bash
ros2 launch trench_bringup autonomy_3d_avoid.launch.py \
  use_livox_driver:=true \
  livox_xfer_format:=1 \
  can_interface:=can0 \
  route_file:=src/trench_bringup/routes/inspection_room.yaml
```

开始任务：

```bash
ros2 service call /trench_route/start std_srvs/srv/Trigger "{}"
```

系统会记录本次启动时小车当前位置，执行：

```text
当前位置 -> P0_start -> P1_check -> P2_end -> 原地掉头 -> P1_check -> P0_start -> 启动位置
```

暂停、继续、停止：

```bash
ros2 service call /trench_route/pause std_srvs/srv/Trigger "{}"
ros2 service call /trench_route/resume std_srvs/srv/Trigger "{}"
ros2 service call /trench_route/stop std_srvs/srv/Trigger "{}"
```

## 10. 起点到终点自动寻径导航

启动完整导航栈，传入示教生成的 `goal` route 文件：

```bash
source install/setup.bash
ros2 launch trench_bringup autonomy_3d_avoid.launch.py \
  use_livox_driver:=true \
  livox_xfer_format:=1 \
  can_interface:=can0 \
  route_file:=src/trench_bringup/routes/goal_room.yaml
```

开始任务：

```bash
ros2 service call /trench_route/start std_srvs/srv/Trigger "{}"
```

系统会自动从当前位置吸附到最近路线图节点，A* 到 `goal_node`，到达终点后原地掉头，再 A* 返回本次启动位置。

也可以临时指定某个目标节点：

```bash
ros2 service call /trench_route/set_goal trench_msgs/srv/SetGoal \
  "{goal_id: 'P2_goal', use_pose: false}"
```

## 11. 返航与等待

返航：

```bash
ros2 service call /trench_route/return_home std_srvs/srv/Trigger "{}"
```

状态含义：

```text
RUNNING        正常巡检
TURN_AT_END    到达终点后原地掉头
WAIT_OBSTACLE  局部障碍导致等待
RETURN_HOME    正在返航
RETURN_TURN    回到启动位置并对齐最终朝向
WAIT_BLOCKED   目标不可达且返航也不可达，原地等待
LOC_LOST       定位丢失，安全停车
SENSOR_STALE   点云超时，安全停车
ESTOP          软件急停或底盘异常
```

速度链路为：

```text
/local_planner/cmd_vel_raw
  -> /cmd_vel_safe
  -> bunker_adapter
  -> /cmd_vel
  -> bunker_ros2
  -> can0
```

任何节点都不应该绕过 `/cmd_vel_safe` 直接向 `/cmd_vel` 发速度。当障碍无法绕过时，系统应优先重规划；目标不可达时返航；返航也不可达时原地等待。

## 12. 软件急停

触发软件急停：

```bash
ros2 service call /bunker_adapter/estop std_srvs/srv/Trigger "{}"
```

复位软件急停：

```bash
ros2 service call /bunker_adapter/reset_estop std_srvs/srv/Trigger "{}"
```

注意：软件急停不能替代硬件急停。真车测试必须保证硬件急停可用。

## 13. 常见问题

### 13.1 `/livox/lidar` 没有数据

检查：

```bash
ping 192.168.1.88
ros2 launch trench_bringup livox_mid360.launch.py
ros2 topic list | grep livox
```

确认 `MID360_config.json` 中 `host_net_info` 的 IP 都是当前主机网口 IP。当前项目配置是 `192.168.1.2`，不要让网口 IP 和配置文件不一致。

### 13.2 `/livox/lidar` 类型不对

建图、定位和导航中的 Lightning-LM 需要：

```text
livox_ros_driver2/msg/CustomMsg
```

因此 `mapping.launch.py`、`localization.launch.py`、`teach_route.launch.py`、`autonomy_3d_avoid.launch.py` 默认使用：

```text
livox_xfer_format:=1
```

3D 避障链路需要 `PointCloud2`，由转换节点发布到：

```text
/livox/lidar_pc2
```

如果只是单独用 RViz 看 MID360 点云，可以启动：

```bash
ros2 launch trench_bringup livox_mid360.launch.py xfer_format:=0
```

### 13.3 Lightning-LM 没有定位

检查：

```bash
ros2 topic hz /livox/lidar
ros2 topic hz /livox/lidar_pc2
ros2 topic hz /livox/imu
ros2 topic echo /llm/localization_status
```

并确认 `lightning_livox_trench.yaml` 里的 `system.map_path` 指向已保存地图目录。

如果日志出现：

```text
Error LiDAR Type
Too few input point cloud
```

优先检查 `/livox/lidar` 是否是 `livox_ros_driver2/msg/CustomMsg`，并确认 `lightning_livox_trench.yaml` 中：

```yaml
common:
  livox_lidar_topic: /livox/lidar
fasterlio:
  lidar_type: 1
```

### 13.4 底盘不动

检查：

```bash
candump can0
ros2 topic echo /cmd_vel_safe
ros2 topic echo /cmd_vel
ros2 topic echo /bunker_status
```

如果 `/cmd_vel_safe` 有速度但 `/cmd_vel` 没有，检查 `bunker_adapter` 是否 ESTOP 或命令超时。

### 13.5 安全层一直停车

检查：

```bash
ros2 topic echo /safety/state
ros2 topic hz /obstacle/cloud_collision
ros2 topic echo /llm/localization_status
```

常见原因：

```text
点云超时
定位 ok=false
前方 0.35m 内存在障碍
planner 没有输出 raw cmd
```

### 13.6 `display.launch.py` 提示找不到 `xacro`

如果运行：

```bash
ros2 launch trench_description display.launch.py
```

提示：

```text
No such file or directory: 'xacro'
```

安装依赖：

```bash
sudo apt update
sudo apt install ros-humble-xacro ros-humble-joint-state-publisher ros-humble-robot-state-publisher
source /opt/ros/humble/setup.bash
source install/setup.bash
```
