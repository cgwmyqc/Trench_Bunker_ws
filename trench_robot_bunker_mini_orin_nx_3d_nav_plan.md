# 地沟巡检机器人建图定位导航与 3D 动态避障落地执行方案

**项目代号**：`trench_robot_3d_nav`  
**目标平台**：松灵 AgileX BUNKER MINI + Jetson AGX Orin + 原生 SocketCAN `can0` + MID360 + Lightning-LM  
**目标系统**：ROS 2 Humble / Ubuntu 22.04 / JetPack 6.x  
**文档用途**：交给 Codex / 开发人员按阶段实现工程代码、Launch、参数、测试脚本与验收工具。  
**核心原则**：安全优先，能绕则低速绕，绕不过去必须停车等待/报警/人工接管；不允许为了“看起来智能”而牺牲防碰撞可靠性。

> 2026-07-11 实施更新：当前工程已从“Orin NX 单平台规划”调整为“Jetson AGX Orin 默认、多平台 profile 可切换”的 ROS2 工程主干。首版设备切换通过 `trench_bringup/config/platforms/{agx_orin,orin_nano,rk3588}.yaml` 与 launch 参数完成；底盘控制默认使用 Jetson 原生 `can0`，不把官方 USB-CAN 脚本作为主链路。

> 2026-07-11 示教导航更新：建图、示教、导航拆成三个阶段。建图时用遥控器低速闭合采图；建图完成后进入定位模式，通过 `/trench_route_teach/*` 服务录入路径点并生成 route YAML；导航支持“指定路径巡检往返”和“路线图 A* 到终点后返航”两种任务，二者都会记录本次启动位置作为返航终点。

> 2026-07-22 MID360 输入链路更新：Lightning-LM 建图/定位恢复使用 Livox `CustomMsg`，`/livox/lidar` 由 `livox_xfer_format:=1` 发布；3D 避障通过 `livox_custom_to_pointcloud2_node` 转换得到 `/livox/lidar_pc2`。建图、定位、示教默认 `use_base_driver:=false`，先隔离当前 `bunker_base_node` 的 `stack smashing detected` 问题。

---

## 0. 关键结论

对地沟巡检任务，推荐采用以下方案：

```text
Lightning-LM 三维建图/重复定位
+ BUNKER MINI 底盘 CAN/ROS2 闭环控制
+ Jetson AGX Orin 原生 SocketCAN can0
+ 固定巡检路径点/拓扑路线
+ 路线图 A* 全局规划
+ MID360 实时局部 3D 点云障碍物感知
+ 自研 3D 体素局部地图
+ 自适应通行走廊估计
+ 自研局部轨迹采样规划器
+ 独立 3D 安全过滤器
+ 必要时再接 Nav2 MPPI 作为替代/增强
```

不建议第一版直接做：

```text
纯强化学习端到端导航
纯 2D Nav2 导航
只依赖固定 ±0.2m/±0.3m 横向限制
只靠 Lightning-LM 做导航
```

原因：地沟两侧墙壁上挂有线缆、支架和凸出物，很多障碍物是三维的，不能简单投影成普通二维障碍；地沟宽度也不是固定的，必须依靠实时局部点云和静态地图共同计算当前可通行空间。

---

## 1. 硬件与软件基线

### 1.1 硬件基线

| 模块 | 型号/作用 | 开发注意事项 |
|---|---|---|
| 底盘 | 松灵 AgileX BUNKER MINI | 履带差速，CAN 控制，优先使用官方 `bunker_ros2` / `ugv_sdk` |
| 主控 | Jetson AGX Orin | 当前默认开发平台；首版通过平台 YAML/launch 参数切换到 Orin Nano 或 RK3588 |
| 激光雷达 | Livox MID360 | 同时供 Lightning-LM 定位和 3D 避障使用，需要拆分点云处理链路 |
| IMU | MID360 内置或外置 IMU | 与 Lightning-LM 时间同步；必要时参与 odom 融合 |
| CAN | Jetson AGX Orin 原生 `can0` | 首版主链路使用 SocketCAN `can0`，500K 波特率；USB-CAN 仅作为故障对照 |
| 网络 | 千兆以太网/工业无线 | MID360 推荐有线以太网接 Jetson；远程图传与控制后续独立规划 |

> 注意：BUNKER MINI 不同版本/销售渠道的尺寸、载荷、速度参数存在差异。开发代码中不得写死尺寸，必须通过 `robot_geometry.yaml` 配置，并以实测外形为准。

### 1.2 软件基线

```text
Ubuntu 22.04
ROS 2 Humble
JetPack 6.x
SocketCAN can0 / can-utils
Livox ROS Driver 2
Lightning-LM
AgileX bunker_ros2 / ugv_sdk
PCL
Eigen
tf2
rosbag2
RViz2
可选：Nav2
```

### 1.3 参考资料

- AgileX BUNKER MINI 官方产品页：说明其为小型履带移动机器人，支持 CAN、开放 SDK 与外部传感器扩展。
- AgileX `bunker_ros2`：官方/开源 ROS2 package，支持 `Bunker_mini`，包含 `bunker_base` 和 `bunker_msgs`。
- NVIDIA Jetson Orin NX 8GB：官方规格表列出 Orin NX 8GB 属于 Jetson Orin NX 系列；JetPack 6.2 以后支持 Orin NX 的 40W / MAXN SUPER 模式。
- Nav2 MPPI / Collision Monitor 文档：MPPI 可基于 costmap 与 footprint 做局部轨迹评价；Collision Monitor 可绕过规划器做独立安全监控。

---

## 2. 系统目标与非目标

### 2.1 第一阶段必须达到的目标

```text
1. BUNKER MINI 可通过 ROS2 `/cmd_vel_safe -> bunker_adapter -> /cmd_vel -> bunker_ros2 -> can0` 稳定低速运动。
2. Lightning-LM 可完成地沟三维建图。
3. Lightning-LM 可加载已有地图实现重复定位。
4. 可人工标注巡检路径点并自动沿路线低速巡检。
5. 可基于示教点/拓扑边形成路线图，并用 A* 从起点到终点寻找最近合理路径。
6. MID360 实时点云可检测 3D 障碍物，包括：
   - 前方地面杂物
   - 人/移动物体
   - 墙边凸出线缆
   - 低垂线缆/横杆
   - 支架/接头盒
7. 当前方或侧向 3D 包络存在碰撞风险时，机器人能减速/停车。
8. 当前局部空间允许时，机器人能低速小范围绕行。
9. 当前局部空间不允许绕行时，机器人必须重规划；若目标不可达则返航；若返航也不可达则原地等待/报警。
```

### 2.2 第一阶段非目标

```text
1. 不做完全自由空间全局导航。
2. 不做纯强化学习控制。
3. 不要求所有障碍物都能绕过去。
4. 不要求复杂语义理解作为安全主逻辑。
5. 不要求机器人在未知地沟中完全自主探索。
```

---

## 3. 推荐总体架构

```text
                      MID360 CustomMsg + IMU
                                  │
                    ┌─────────────┴─────────────┐
                    │                           │
                    ▼                           ▼
        ┌─────────────────────┐      ┌─────────────────────────┐
        │ Lightning-LM         │      │ trench_pointcloud_       │
        │ 建图/定位             │      │ preprocessor             │
        └──────────┬──────────┘      └───────────▲─────────────┘
                   │                             │
                   │                  ┌──────────┴─────────────┐
                   │                  │ livox_custom_to_        │
                   │                  │ pointcloud2             │
                   │                  └──────────▲─────────────┘
                   │                             │
                   ▼                             ▼
        ┌─────────────────────┐      ┌─────────────────────────┐
        │ llm_localization_    │      │ trench_voxel_obstacle_   │
        │ bridge               │      │ map                     │
        └──────────┬──────────┘      └───────────┬─────────────┘
                   │                             │
                   ▼                             ▼
        ┌─────────────────────┐      ┌─────────────────────────┐
        │ map→odom / pose      │      │ 3D 局部体素地图           │
        └──────────┬──────────┘      └───────────┬─────────────┘
                   │                             │
                   ▼                             ▼
        ┌─────────────────────┐      ┌─────────────────────────┐
        │ trench_route_manager │─────▶│ trench_corridor_         │
        │ 巡检路径点/拓扑路线    │      │ estimator                │
        └──────────┬──────────┘      └───────────┬─────────────┘
                   │                             │
                   └─────────────┬───────────────┘
                                 ▼
                      ┌─────────────────────┐
                      │ trench_local_planner │
                      │ 3D 轨迹采样局部规划   │
                      └──────────┬──────────┘
                                 ▼
                      ┌─────────────────────┐
                      │ trench_3d_safety_    │
                      │ filter               │
                      └──────────┬──────────┘
                                 ▼
                      ┌─────────────────────┐
                      │ bunker_adapter /     │
                      │ bunker_ros2          │
                      └──────────┬──────────┘
                                 ▼
                           BUNKER MINI
```

---

## 4. 核心设计原则

### 4.1 不使用固定横向限制作为避障依据

不能写死：

```text
中心线左侧最多 +0.3m
中心线右侧最多 -0.3m
```

正确方式是：

```text
巡检中心线只提供参考方向；
实际可通行空间由静态地图 + 实时 3D 点云 + 机器人 3D 包络动态计算；
局部规划器在当前动态可行驶走廊内搜索可行轨迹。
```

### 4.2 3D 感知，2D/2.5D 运动规划，3D 碰撞检测

BUNKER MINI 是地面履带机器人，运动自由度主要是：

```text
x, y, yaw
```

但障碍物可能分布在三维空间：

```text
x, y, z
```

因此本项目采用：

```text
感知：3D 点云
地图：局部 3D 体素地图
规划：地面 2D 轨迹采样
碰撞检测：机器人 3D 包络扫掠检测
```

### 4.3 先避停，再绕行

开发顺序必须是：

```text
3D 检测 → 3D 避停 → 自适应通行宽度 → 低速小范围绕行
```

不能一开始就做复杂绕行。

---

## 5. ROS2 工作空间与包结构

当前工作空间：

```bash
cd /home/hit/Cheng/Trench_Bunker_ws
```

已采用的包结构：

```text
trench_robot_ws/src/
├── third_party/
│   ├── bunker_ros2/                  # AgileX BUNKER ROS2 driver
│   ├── ugv_sdk/                      # AgileX/WestonRobot UGV SDK
│   └── lightning-lm/                 # Lightning-LM 源码，含 livox_ros_driver 子目录
│
├── trench_msgs/                      # 自定义消息
├── trench_description/               # URDF/xacro/mesh/tf_static
├── trench_bringup/                   # 总启动文件和参数
├── bunker_adapter/                   # BUNKER 驱动适配/话题重映射/安全接口
├── llm_localization_bridge/          # Lightning-LM 位姿/TF 适配
├── trench_route_manager/             # 巡检路径点任务管理
├── trench_pointcloud_preprocessor/   # 点云预处理
├── trench_voxel_obstacle_map/        # 局部 3D 体素地图
├── trench_corridor_estimator/        # 自适应通行走廊估计
├── trench_local_planner/             # 局部轨迹采样规划器
├── trench_3d_safety_filter/          # 独立 3D 安全过滤器
├── trench_tools/                     # 路径标注、地图转换、调试工具
└── trench_tests/                     # 单元测试、回放测试、验收脚本
```

### 5.1 当前已落地的首版工程主干

```text
trench_msgs
  - LocalizationStatus / CorridorBounds / SafetyState / RouteState
  - SetRoute / SetGoal
  - BeginRouteTeach / AddRouteWaypoint / ConnectRouteEdge

bunker_adapter
  - /cmd_vel_safe -> /cmd_vel
  - watchdog、限速、/bunker_adapter/estop、/bunker_adapter/reset_estop

llm_localization_bridge
  - 监听 Lightning-LM 的 map->base_link
  - 结合 odom->base_link 发布 map->odom
  - 发布 /llm/pose 与 /llm/localization_status

trench_route_manager
  - 读取 route graph YAML
  - 支持 `/trench_route_teach/begin/add_waypoint/connect_edge/finish/cancel` 示教生成 route 文件
  - 支持指定路径巡检：正向逐点、末点原地掉头、反向返回本次启动位置
  - 支持路线图 A*：当前位置吸附到路线图、到 goal_node、末点掉头、A* 返回本次启动位置
  - 支持 RUNNING / TURN_AT_END / RETURN_HOME / RETURN_TURN / WAIT_OBSTACLE / WAIT_BLOCKED 等状态

trench_pointcloud_preprocessor
  - livox_custom_to_pointcloud2_node: /livox/lidar CustomMsg -> /livox/lidar_pc2 PointCloud2
  - 点云 crop、自车包络剔除、stride 下采样
  - 输出 /obstacle/cloud_collision

trench_voxel_obstacle_map
  - 短时局部 voxel 占据与衰减
  - 输出 /obstacle/voxel_markers

trench_corridor_estimator
  - 根据碰撞点云估计前方左右可通行边界
  - 输出 /corridor/bounds

trench_local_planner
  - 路径跟踪 + corridor gating
  - 输出 /local_planner/cmd_vel_raw

trench_3d_safety_filter
  - 独立检查点云超时、定位失效、命令超时、前方障碍距离
  - 输出 /cmd_vel_safe 与 /safety/state
```

> 当前避障链路是可编译、可联调的保守首版。点云坐标变换、复杂地面分割、完整 3D OBB 扫掠碰撞和高性能体素查询后续建议按相同接口替换为 C++ 实现。

---

## 6. TF 坐标系规范

必须统一 TF 树：

```text
map
 └── odom
      └── base_link
           ├── base_footprint
           ├── livox_frame
           ├── imu_link
           └── sensor_mount_frame
```

### 6.1 TF 职责划分

| TF | 发布者 | 说明 |
|---|---|---|
| `map -> odom` | `llm_localization_bridge` | Lightning-LM 定位修正 |
| `odom -> base_link` | `bunker_adapter` 或 `robot_localization` | 底盘轮速/IMU里程计 |
| `base_link -> livox_frame` | `trench_description` | 静态外参 |
| `base_link -> imu_link` | `trench_description` | 静态外参 |

### 6.2 关键要求

```text
1. 所有点云进入避障链路前，必须能 tf2 转换到 base_link。
2. 所有路径点必须在 map 坐标系下保存。
3. 所有局部碰撞检测必须在 base_link 或 odom 局部坐标下完成。
4. TF 延迟超过阈值时，自动触发安全停车。
```

---

## 7. 话题接口规范

### 7.1 传感器输入

| Topic | Type | 来源 | 用途 |
|---|---|---|---|
| `/livox/lidar` | `livox_ros_driver2/msg/CustomMsg` | MID360 | Lightning-LM 建图/定位 |
| `/livox/lidar_pc2` | `sensor_msgs/msg/PointCloud2` | `livox_custom_to_pointcloud2_node` | 3D 避障 |
| `/livox/imu` | `sensor_msgs/msg/Imu` | MID360/外部 IMU | Lightning-LM / odom 融合 |
| `/bunker/odom_raw` | `nav_msgs/msg/Odometry` | BUNKER 驱动 | 底盘里程计 |
| `/bunker/status` | `bunker_msgs/...` | BUNKER 驱动 | 底盘状态/故障 |

### 7.2 定位与路径

| Topic | Type | 发布者 | 用途 |
|---|---|---|---|
| `/llm/pose` | `geometry_msgs/msg/PoseStamped` | `llm_localization_bridge` | Lightning-LM 定位结果 |
| `/llm/localization_status` | `trench_msgs/msg/LocalizationStatus` | `llm_localization_bridge` | 定位健康状态 |
| `/route/global_path` | `nav_msgs/msg/Path` | `trench_route_manager` | 当前巡检路径 |
| `/route/current_goal` | `geometry_msgs/msg/PoseStamped` | `trench_route_manager` | 当前目标点 |
| `/route/state` | `trench_msgs/msg/RouteState` | `trench_route_manager` | 任务状态 |

### 7.3 3D 避障

| Topic | Type | 发布者 | 用途 |
|---|---|---|---|
| `/obstacle/cloud_collision` | `sensor_msgs/msg/PointCloud2` | `trench_pointcloud_preprocessor` | 过滤后的碰撞点云 |
| `/obstacle/voxel_markers` | `visualization_msgs/msg/MarkerArray` | `trench_voxel_obstacle_map` | RViz 调试 |
| `/corridor/bounds` | `trench_msgs/msg/CorridorBounds` | `trench_corridor_estimator` | 当前动态可行驶走廊 |
| `/local_planner/candidate_paths` | `visualization_msgs/msg/MarkerArray` | `trench_local_planner` | 候选轨迹可视化 |
| `/local_planner/cmd_vel_raw` | `geometry_msgs/msg/Twist` | `trench_local_planner` | 规划速度 |
| `/safety/state` | `trench_msgs/msg/SafetyState` | `trench_3d_safety_filter` | 安全状态 |
| `/cmd_vel_safe` | `geometry_msgs/msg/Twist` | `trench_3d_safety_filter` | 最终下发底盘速度 |

---

## 8. 自定义消息建议

### 8.1 `trench_msgs/msg/LocalizationStatus.msg`

```text
std_msgs/Header header
bool ok
float32 quality_score
float32 position_jump_m
float32 yaw_jump_rad
float32 cloud_age_sec
string state
string reason
```

### 8.2 `trench_msgs/msg/CorridorBounds.msg`

```text
std_msgs/Header header
float32[] s
float32[] left_bound
float32[] right_bound
float32[] left_clearance
float32[] right_clearance
bool[] valid
string state
```

说明：

```text
s：沿巡检中心线的前向距离采样
left_bound/right_bound：该 s 处允许的横向边界
left_clearance/right_clearance：左右剩余安全距离
valid：该处是否存在可通行空间
```

### 8.3 `trench_msgs/msg/SafetyState.msg`

```text
std_msgs/Header header
bool safe
bool cmd_overridden
float32 front_min_distance
float32 left_min_distance
float32 right_min_distance
float32 predicted_collision_time
string level        # OK / SLOW / STOP / ESTOP / SENSOR_STALE / LOC_LOST
string reason
```

### 8.4 `trench_msgs/msg/RouteState.msg`

```text
std_msgs/Header header
string mode         # IDLE / RUNNING / PAUSED / WAIT_OBSTACLE / FINISHED / ERROR
string current_waypoint_id
int32 current_index
float32 distance_to_goal
float32 heading_error
string action
```

---

## 9. 参数文件规范

建议所有核心参数放在：

```text
trench_bringup/config/
├── robot_geometry.yaml
├── sensor_extrinsics.yaml
├── obstacle_filter.yaml
├── voxel_map.yaml
├── corridor_estimator.yaml
├── local_planner.yaml
├── safety_filter.yaml
├── route_default.yaml
└── system_limits.yaml
```

### 9.1 `robot_geometry.yaml`

```yaml
robot_geometry:
  base_frame: base_link

  # 必须以实测为准，不要盲信网页参数
  footprint_2d:
    # x forward, y left, unit m
    points:
      - [ 0.35,  0.285]
      - [ 0.35, -0.285]
      - [-0.35, -0.285]
      - [-0.35,  0.285]

  collision_boxes_3d:
    - name: chassis
      center: [0.0, 0.0, 0.16]
      size:   [0.72, 0.58, 0.32]
      safety_margin: [0.08, 0.08, 0.05]

    - name: upper_payload
      center: [0.0, 0.0, 0.43]
      size:   [0.55, 0.45, 0.22]
      safety_margin: [0.08, 0.08, 0.05]

    - name: lidar_guard
      center: [0.15, 0.0, 0.68]
      size:   [0.25, 0.25, 0.25]
      safety_margin: [0.08, 0.08, 0.08]

  min_ground_clearance_m: 0.065
  track_width_m: 0.57
```

### 9.2 `system_limits.yaml`

```yaml
system_limits:
  mapping_speed_mps: 0.10
  normal_speed_mps: 0.20
  avoid_speed_mps: 0.08
  max_speed_mps: 0.35
  max_reverse_speed_mps: 0.08
  max_yaw_rate_radps: 0.6
  max_accel_mps2: 0.25
  max_yaw_accel_radps2: 0.6
  emergency_stop_distance_m: 0.35
  slow_down_distance_m: 1.20
  sensor_timeout_sec: 0.30
  tf_timeout_sec: 0.20
  localization_timeout_sec: 0.50
```

---

## 10. 阶段 M0：Jetson 与 BUNKER MINI 底盘联调

### 10.1 目标

先保证底盘能稳定、可控、可急停，再接 SLAM 和避障。

### 10.2 开发任务

1. 安装系统和依赖：

```bash
sudo apt update
sudo apt install -y can-utils net-tools iproute2 git cmake build-essential python3-colcon-common-extensions
```

2. 配置 Jetson AGX Orin 原生 SocketCAN：

```bash
sudo ip link set can0 down || true
sudo ip link set can0 up type can bitrate 500000
ip -details link show can0
candump can0
```

> BUNKER MINI 2.0 手册与当前 SDK 均按 500K CAN 通信设计。USB-CAN 的 `gs_usb`/`bringup_can2usb_500k.bash` 仅作为故障排查对照，不作为本项目主链路。

3. 编译当前工作空间。`bunker_ros2`、`ugv_sdk`、`livox_ros_driver2`、`lightning-lm` 已在 `src/third_party` 内，不需要现场重新 clone：

```bash
cd /home/hit/Cheng/Trench_Bunker_ws
rosdep install --from-paths src --ignore-src -r -y
colcon build --symlink-install --cmake-args -DROS_EDITION=ROS2 -DDISTRO_ROS=humble
source install/setup.bash
```

4. 启动底盘驱动，确认：

```bash
ros2 topic list
ros2 topic echo /bunker/status
ros2 topic echo /odom
```

5. 低速运动测试：

```bash
ros2 topic pub /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.05}, angular: {z: 0.0}}" -r 10
```

### 10.3 验收标准

```text
1. can0 能稳定收到 BUNKER MINI CAN 帧。
2. ROS2 能发布底盘状态。
3. /cmd_vel 能控制底盘低速前进、停止、原地转向。
4. /odom 或等价里程计可用。
5. 断开 /cmd_vel 或安全节点触发时，底盘能在可接受距离内停车。
```

---

## 11. 阶段 M1：URDF、TF 与传感器外参

### 11.1 目标

建立完整机器人模型，保证 MID360 点云能准确转换到 `base_link`。

### 11.2 Codex 任务

创建包：

```bash
ros2 pkg create trench_description --build-type ament_cmake
```

文件：

```text
trench_description/
├── urdf/
│   ├── bunker_mini_trench.urdf.xacro
│   └── sensors.xacro
├── launch/
│   └── display.launch.py
└── rviz/
    └── robot_debug.rviz
```

### 11.3 关键实现

1. `base_link` 作为机器人主体坐标。
2. `livox_frame` 的位置必须来自实测外参。
3. `imu_link` 必须与 Lightning-LM 配置一致。
4. 3D collision boxes 与 `robot_geometry.yaml` 保持一致。

### 11.4 验收标准

```text
1. RViz 中机器人模型、点云、TF 坐标方向一致。
2. 点云中前方障碍物在 base_link 下 x 为正。
3. 左侧障碍物在 base_link 下 y 为正。
4. 雷达外参改变时，只需修改参数，不需改代码。
```

---

## 12. 阶段 M2：Lightning-LM 建图与定位适配

### 12.1 建图模式

Launch：

```text
trench_bringup/launch/mapping.launch.py
```

流程：

```text
MID360 driver
  ↓
Lightning-LM run_slam_online
  ↓
保存全局点云地图、轨迹、配置、外参
```

要求：

```text
1. 启动 mapping.launch.py 时默认 use_base_driver=false，用遥控器低速开车采图。
2. 建图默认 livox_xfer_format=1，/livox/lidar 必须是 livox_ros_driver2/msg/CustomMsg。
3. 建图速度建议 0.05~0.10 m/s，转弯处更低速。
4. 建图路线尽量闭合，最后回到接近起点的位置。
5. 建图时现场尽量清空人和临时工具。
6. 建图完成后调用 /lightning/save_map 保存地图。
7. 建图阶段不录路径点；路径点示教必须在定位稳定后单独执行。
```

### 12.2 定位模式

Launch：

```text
trench_bringup/launch/localization.launch.py
```

流程：

```text
加载已有地图
  ↓
Lightning-LM run_loc_online
  ↓
llm_localization_bridge
  ↓
发布 /llm/pose 与 map→odom
```

定位默认 `livox_xfer_format:=1`、`use_base_driver:=false`。如果只验证定位和示教，可暂时不启动 BUNKER 底盘 ROS 驱动；导航闭环时再启用底盘驱动。

### 12.3 `llm_localization_bridge` 实现要求

创建包：

```bash
ros2 pkg create llm_localization_bridge --build-type ament_cmake --dependencies rclcpp tf2_ros geometry_msgs nav_msgs trench_msgs
```

功能：

```text
1. 订阅 Lightning-LM 的位姿输出或 TF。
2. 输出统一的 /llm/pose。
3. 发布 map→odom 或 map→base_link 适配 TF。
4. 计算定位健康状态：
   - 位姿是否超时
   - 位姿是否突然跳变
   - yaw 是否突然跳变
   - 点云时间戳是否过旧
5. 发布 /llm/localization_status。
```

### 12.4 验收标准

```text
1. 重复走同一段地沟，定位轨迹与建图轨迹基本重合。
2. 机器人静止时定位不明显抖动。
3. 长直段无明显跳变。
4. 定位失效时 /llm/localization_status.ok=false。
5. 定位失效时安全节点会停车。
```

---

## 13. 阶段 M3：巡检路径点与拓扑任务管理

### 13.1 路径文件格式

创建：

```text
trench_bringup/routes/trench_route_default.yaml
```

示例：

```yaml
route:
  frame_id: map
  name: cable_trench_A
  mode: inspection
  behavior: out_and_back
  home_node: P0_start
  goal_node: P2_corner
  blocked_edge_timeout_sec: 10.0
  patrol_sequence: [P0_start, P1_joint_box, P2_corner]
  nodes:
    - id: P0_start
      pose: [0.0, 0.0, 0.0, 0.0]
      tolerance_xy: 0.20
      tolerance_yaw: 0.30
      action: none
      wait_sec: 0.0

    - id: P1_joint_box
      pose: [4.2, 0.1, 0.0, 0.0]
      tolerance_xy: 0.15
      tolerance_yaw: 0.30
      action: inspect_photo_thermal
      wait_sec: 5.0

    - id: P2_corner
      pose: [8.5, 0.0, 0.0, 1.57]
      tolerance_xy: 0.20
      tolerance_yaw: 0.40
      action: slow_turn
      speed_mps: 0.08
      wait_sec: 0.0
  edges:
    - from: P0_start
      to: P1_joint_box
      distance: 4.2
      speed_limit: 0.20
      bidirectional: true
      enabled: true
      risk_cost: 0.0
    - from: P1_joint_box
      to: P2_corner
      distance: 4.3
      speed_limit: 0.08
      bidirectional: true
      enabled: true
      risk_cost: 0.5
```

### 13.2 示教录入流程

```text
1. 完成建图并保存地图。
2. 启动 teach_route.launch.py 进入定位和示教模式。
3. 调用 /trench_route_teach/begin 开始录制 route_file。
4. 遥控小车到每个路径点，调用 /trench_route_teach/add_waypoint 录入当前 /llm/pose。
5. 每次 add_waypoint 默认自动连接上一个点，形成双向顺序边。
6. 有闭环或分支时，调用 /trench_route_teach/connect_edge 显式连接两个已录入点。
7. 调用 /trench_route_teach/finish 保存 route YAML；调用 cancel 放弃本次录制。
```

### 13.3 `trench_route_manager` 功能

```text
1. 读取 route graph YAML。
2. mode=inspection 时，按 patrol_sequence 做指定路径巡检。
3. 指定路径巡检到末点后原地掉头，并按原路径反向返回本次启动位置。
4. mode=goal 时，从当前位置吸附到路线图，用 A* 到 goal_node。
5. 自动寻径到终点后原地掉头，并 A* 返回本次启动位置。
6. 发布 /route/global_path。
7. 发布 /route/current_goal。
8. 到达 waypoint 后执行 wait/action。
9. 支持暂停/继续/返航。
10. 输出 /route/state。
```

### 13.4 服务接口

```text
/trench_route_teach/begin
/trench_route_teach/add_waypoint
/trench_route_teach/connect_edge
/trench_route_teach/finish
/trench_route_teach/cancel
/trench_route/start
/trench_route/pause
/trench_route/resume
/trench_route/stop
/trench_route/set_route
/trench_route/set_goal
/trench_route/return_home
```

### 13.5 导航失败与返航状态机

```text
RUNNING：
  正常沿 global_path 巡检或前往 A* 目标。

TURN_AT_END：
  到达终点后原地掉头，不发布前进速度。

AVOIDING：
  局部 planner 发现可绕行轨迹，低速绕行。

REPLAN：
  局部无可行轨迹，route_manager 将当前边临时 blocked，并在路线图上重新 A*。

RETURN_HOME：
  目标不可达或任务完成返程时，规划当前位置到本次启动位置的路线。

RETURN_TURN：
  回到本次启动位置后对齐最终朝向。

WAIT_BLOCKED：
  目标不可达且本次启动位置也不可达，或返航途中再次遇到不可绕障碍时，发布等待状态，上层速度链路保持 0。

LOC_LOST / SENSOR_STALE / ESTOP：
  定位、点云、底盘或急停异常，安全过滤器直接停车，任务进入等待人工处理状态。
```

### 13.6 验收标准

```text
1. RViz 可显示巡检路线。
2. 机器人可通过 teach_route 服务录入 3 个以上路径点并生成 YAML。
3. 到达巡检点后可停车等待。
4. 中途暂停后底盘立即停止。
5. 发生安全停车后 route_manager 进入 WAIT_OBSTACLE 或 PAUSED。
6. set_goal 可在路线图上规划最近合理路径。
7. 指定路径巡检到末点后原地掉头，并按原路径返回本次启动位置。
8. 自动寻径到 goal_node 后原地掉头，并 A* 返回本次启动位置。
9. 目标不可达时进入 RETURN_HOME。
10. 返航不可达时进入 WAIT_BLOCKED 并原地等待。
```

---

## 14. 阶段 M4：3D 点云预处理

### 14.1 目标

将 MID360 原始点云转换为适合避障的碰撞点云。

### 14.2 输入输出

输入：

```text
/livox/lidar_pc2
/tf
robot_geometry.yaml
obstacle_filter.yaml
```

输出：

```text
/obstacle/cloud_collision
/obstacle/cloud_debug_removed_self
/obstacle/cloud_debug_ground
/obstacle/filter_stats
```

### 14.3 `obstacle_filter.yaml`

```yaml
obstacle_filter:
  input_topic: /livox/lidar_pc2
  output_topic: /obstacle/cloud_collision
  target_frame: base_link

  crop_box:
    x_min: -0.6
    x_max: 4.0
    y_min: -1.5
    y_max: 1.5
    z_min: -0.2
    z_max: 1.2

  voxel_downsample_leaf_m: 0.03

  self_filter:
    enabled: true
    use_collision_boxes: true
    extra_margin_m: 0.05

  ground_filter:
    enabled: true
    method: simple_z_then_plane
    min_obstacle_height_m: 0.035
    max_ground_slope_deg: 8.0

  collision_height_range:
    z_min: 0.03
    z_max: 0.90

  publish_debug_clouds: true
```

### 14.4 预处理步骤

```text
1. 接收 PointCloud2。
2. 检查时间戳，过期则不输出。
3. tf2 转换到 base_link。
4. CropBox 裁剪局部区域。
5. VoxelGrid 下采样。
6. 根据机器人 3D collision boxes 去除自车点。
7. 地面滤波。
8. 高度过滤，保留可能碰撞机器人包络的点。
9. 输出 /obstacle/cloud_collision。
```

### 14.5 重点：墙上挂线缆不能简单滤掉

以下点云必须保留：

```text
1. 位于机器人上盖/雷达高度范围内的侧向线缆。
2. 低垂线缆。
3. 支架、接头盒、凸出件。
4. 临时障碍物。
```

不能只保留地面附近障碍物。

### 14.6 验收标准

```text
1. RViz 中 /obstacle/cloud_collision 不包含明显自车点。
2. 地面噪声大部分被滤除。
3. 侧墙凸出线缆仍然保留。
4. 低垂线缆仍然保留。
5. 人、工具箱、障碍物能稳定出现。
6. 输出频率 ≥ 10Hz。
```

---

## 15. 阶段 M5：局部 3D 体素障碍物地图

### 15.1 目标

维护机器人周围短时局部 3D 体素地图，用于动态障碍物、墙面线缆、低垂障碍物的碰撞检测。

### 15.2 `voxel_map.yaml`

```yaml
voxel_map:
  frame_id: base_link
  resolution_m: 0.05

  bounds:
    x_min: -0.6
    x_max: 4.0
    y_min: -1.5
    y_max: 1.5
    z_min: 0.0
    z_max: 1.2

  occupancy:
    hit_increment: 1.0
    max_occupancy: 5.0
    decay_per_sec: 2.0
    occupied_threshold: 1.0
    stale_time_sec: 1.0

  dynamic_decay:
    enabled: true
    clear_after_sec: 1.5

  publish_markers: true
  marker_stride: 2
```

### 15.3 数据结构

建议 C++ 实现：

```cpp
struct VoxelCell {
  float occ;
  rclcpp::Time last_update;
};

class LocalVoxelGrid {
public:
  bool worldToGrid(const Eigen::Vector3f& p, Eigen::Vector3i& idx) const;
  bool isOccupied(int ix, int iy, int iz) const;
  void insertPointCloud(const sensor_msgs::msg::PointCloud2& cloud);
  void decay(const rclcpp::Time& now);
  bool checkBoxCollision(const Box3D& box_in_base) const;
  bool checkTrajectoryCollision(const Trajectory& traj, const RobotCollisionModel& model) const;
};
```

### 15.4 实现细节

```text
1. 地图以 base_link 为中心，每帧重新构建或滚动更新均可。
2. 第一版建议“每帧重新构建 + 时间衰减”，避免滚动地图复杂性。
3. occupied voxel 用 MarkerArray 发布，便于调试。
4. 必须保留每个 voxel 的 last_update，用于动态障碍物消失后的清除。
```

### 15.5 验收标准

```text
1. 前方人/工具箱进入体素地图。
2. 人走开后，体素在 0.5~1.5 秒内消失。
3. 侧向凸出线缆进入对应高度层。
4. 低垂线缆进入对应高度层。
5. 体素地图处理频率 ≥ 10Hz。
6. Jetson CPU 单核占用可控，不影响 Lightning-LM。
```

---

## 16. 阶段 M6：机器人 3D 包络碰撞检测

### 16.1 目标

不是判断“地面上有没有障碍”，而是判断“机器人整个 3D 外形扫过去会不会撞到障碍物”。

### 16.2 碰撞模型

使用 `robot_geometry.yaml` 中的多个 box 表示机器人：

```text
chassis：底盘履带主体
upper_payload：上部载荷/防护罩
lidar_guard：雷达/天线/支架
```

### 16.3 碰撞检测算法

给定机器人轨迹点：

```text
pose = [x, y, yaw]
```

对每个 collision box：

```text
1. 将 box 从 base_link 坐标变换到轨迹 pose 下。
2. 计算 box 的 AABB 或 OBB。
3. 查询 box 覆盖的 voxel 范围。
4. 如果存在 occupied voxel，判定碰撞。
```

### 16.4 伪代码

```cpp
bool checkRobotCollisionAtPose(const Pose2D& pose) {
  for (const auto& box : robot_model.boxes) {
    Box3D world_box = transformBoxByPose(box, pose);
    if (voxel_grid.checkBoxCollision(world_box)) {
      return true;
    }
  }
  return false;
}

bool checkTrajectoryCollision(const std::vector<Pose2D>& traj) {
  for (const auto& pose : traj) {
    if (checkRobotCollisionAtPose(pose)) {
      return true;
    }
  }
  return false;
}
```

### 16.5 验收标准

```text
1. 地面工具箱能触发 chassis collision。
2. 侧墙凸出线缆能触发 upper_payload 或 lidar_guard collision。
3. 高于机器人且不会碰撞的点不触发停车。
4. 低垂线缆能触发上部 collision。
```

---

## 17. 阶段 M7：自适应通行走廊估计

### 17.1 目标

解决“地沟宽度变化”和“两边挂线缆”的问题。不要使用固定 `±0.2m/±0.3m` 作为硬约束。

### 17.2 思路

以巡检路径中心线为参考，把机器人前方局部空间转为 Frenet 坐标：

```text
s：沿路径前进方向
l：相对路径中心线的横向偏移
```

对每个前向距离 `s_i`，扫描不同横向偏移 `l_j`，判断机器人放在那里是否会 3D 碰撞。

### 17.3 参数

```yaml
corridor_estimator:
  horizon_m: 3.0
  ds_m: 0.10
  lateral_search_m: 1.2
  dl_m: 0.05
  min_passage_width_m: 0.70
  preferred_center_weight: 1.0
  allow_expand_beyond_default_band: true
  default_soft_band_m: 0.30
```

### 17.4 算法

```text
for s in [0, horizon] step ds:
    center_pose = project_route_centerline(s)
    free_l = []
    for l in [-lateral_search, +lateral_search] step dl:
        candidate_pose = offset_pose(center_pose, lateral_offset=l)
        collision = checkRobotCollisionAtPose(candidate_pose)
        if not collision:
            free_l.append(l)
    从 free_l 中提取连续可通行区间
    选择包含中心线或最接近当前横向位置的区间
    输出 left_bound/right_bound
```

### 17.5 输出

发布 `/corridor/bounds`：

```text
s=0.0m: right=-0.25, left=0.35
s=0.5m: right=-0.40, left=0.55
s=1.0m: right=-0.10, left=0.20
...
```

### 17.6 决策含义

```text
如果某处宽，则允许绕行偏移更大。
如果某处窄，则自动收窄。
如果左右边界都不足以通过机器人，则局部 planner 不允许通过，安全停车。
```

### 17.7 验收标准

```text
1. 宽地沟处 corridor 变宽。
2. 窄地沟处 corridor 变窄。
3. 侧墙线缆凸出时对应侧 bound 收缩。
4. 低垂线缆横跨时 corridor valid=false。
5. RViz 可显示左右边界线。
```

---

## 18. 阶段 M8：局部轨迹采样规划器

### 18.1 目标

基于当前位姿、巡检路径、3D 体素地图和自适应通行走廊，输出安全 `/local_planner/cmd_vel_raw`。

### 18.2 为什么第一版推荐自研 planner

相比直接用 Nav2：

```text
1. 地沟是强结构化场景，沿巡检路线走即可。
2. 需要明确处理 3D 包络碰撞，普通 2D costmap 不够。
3. 自研采样 planner 可控、容易调试、容易做安全验收。
4. 后续仍可接 Nav2 MPPI，但第一版不依赖它。
```

### 18.3 输入输出

输入：

```text
/route/global_path
/route/current_goal
/llm/pose
/corridor/bounds
/obstacle/voxel_grid internal API
/bunker/odom_raw
```

输出：

```text
/local_planner/cmd_vel_raw
/local_planner/candidate_paths
/local_planner/selected_path
```

### 18.4 候选动作

初始动作集合：

```yaml
local_planner:
  control_frequency_hz: 20.0
  planning_frequency_hz: 10.0
  horizon_sec: 2.0
  dt_sec: 0.1

  candidate_v_mps: [0.0, 0.04, 0.08, 0.12, 0.16, 0.20]
  candidate_w_radps: [-0.6, -0.4, -0.2, 0.0, 0.2, 0.4, 0.6]

  reverse_enabled: false
  reverse_v_mps: [-0.04]

  costs:
    collision: 100000.0
    progress: -5.0
    path_lateral_error: 8.0
    yaw_error: 2.0
    obstacle_clearance: 3.0
    smooth_cmd: 1.5
    prefer_centerline: 0.5
    reverse_penalty: 5.0
    stop_penalty: 0.3
```

### 18.5 轨迹仿真

履带底盘按差速模型预测：

```text
x_{t+1} = x_t + v * cos(yaw) * dt
y_{t+1} = y_t + v * sin(yaw) * dt
yaw_{t+1} = yaw_t + w * dt
```

### 18.6 打分函数

每条轨迹代价：

```text
cost =
  collision_cost
+ path_lateral_error_cost
+ yaw_error_cost
+ obstacle_clearance_cost
+ smooth_cmd_cost
+ centerline_soft_cost
+ reverse_penalty
- progress_reward
```

如果轨迹发生 3D 碰撞：

```text
cost = INF
```

### 18.7 关键规则

```text
1. 轨迹必须在 /corridor/bounds 内。
2. 轨迹必须通过 3D collision check。
3. 若无可行轨迹，输出 v=0,w=0，并报告 NO_VALID_TRAJECTORY。
4. 若存在可行绕行轨迹，选择低速、平滑、离障碍远、能继续靠近目标的轨迹。
5. 绕过障碍后，逐渐回到巡检中心线，不要突然横摆。
```

### 18.8 伪代码

```cpp
Twist LocalPlanner::plan() {
  auto route = route_buffer.latest();
  auto pose = localization_buffer.latest();
  auto corridor = corridor_buffer.latest();
  auto voxel = voxel_map.latest();

  double best_cost = INF;
  Twist best_cmd = stopCmd();

  for (double v : candidate_v) {
    for (double w : candidate_w) {
      Trajectory traj = simulateDiffDrive(pose, v, w, horizon, dt);

      if (!insideCorridor(traj, corridor)) {
        continue;
      }
      if (voxel.checkTrajectoryCollision(traj, robot_model)) {
        continue;
      }

      double cost = scoreTrajectory(traj, route, voxel, previous_cmd);
      if (cost < best_cost) {
        best_cost = cost;
        best_cmd = Twist(v, w);
      }
    }
  }

  return limitAcceleration(best_cmd, previous_cmd);
}
```

### 18.9 验收标准

```text
1. 无障碍时沿巡检路径走。
2. 前方小障碍且左侧空间足够时，能左绕。
3. 前方小障碍且右侧空间足够时，能右绕。
4. 左右都不够时，停车而不是乱转。
5. 绕行时速度自动降低。
6. 绕过后能平滑回到中心线。
7. RViz 可显示候选轨迹和最终轨迹。
```

---

## 19. 阶段 M9：独立 3D 安全过滤器

### 19.1 目标

安全过滤器必须独立于局部规划器，作为 `/cmd_vel_raw → /cmd_vel_safe` 的最后一道防线。

### 19.2 输入输出

输入：

```text
/local_planner/cmd_vel_raw
/obstacle/cloud_collision or voxel internal API
/llm/localization_status
/bunker/status
/tf
```

输出：

```text
/cmd_vel_safe
/safety/state
```

### 19.3 安全等级

```text
OK：速度放行
SLOW：限速
STOP：停车
ESTOP：急停，需人工复位
SENSOR_STALE：点云/TF 超时，停车
LOC_LOST：定位失效，停车
CHASSIS_FAULT：底盘故障，停车
```

### 19.4 安全规则

```yaml
safety_filter:
  frequency_hz: 30.0

  timeout:
    cloud_sec: 0.30
    tf_sec: 0.20
    localization_sec: 0.50
    chassis_status_sec: 0.50

  distance_zones:
    slow_down_m: 1.20
    force_slow_m: 0.80
    stop_m: 0.35

  speed_limits:
    normal_max_mps: 0.25
    slow_max_mps: 0.10
    force_slow_max_mps: 0.04
    max_w_radps: 0.50

  prediction:
    horizon_sec: 1.2
    dt_sec: 0.05
    check_3d_collision: true
```

### 19.5 逻辑

```cpp
Twist SafetyFilter::filter(const Twist& raw) {
  if (sensorStale() || tfStale() || localizationLost() || chassisFault()) {
    return stop("system unsafe");
  }

  Trajectory predicted = simulate(raw, current_pose, horizon);
  if (voxel.checkTrajectoryCollision(predicted, robot_model)) {
    if (immediateCollisionRisk()) {
      return stop("predicted 3D collision");
    }
    return limitSpeed(raw, slow_speed);
  }

  if (frontMinDistance() < stop_distance) {
    return stop("front obstacle too close");
  }

  if (frontMinDistance() < slow_distance) {
    return limitSpeed(raw, slow_speed);
  }

  return clampBySystemLimits(raw);
}
```

### 19.6 验收标准

```text
1. 关闭 MID360 或断开点云，机器人停车。
2. TF 超时，机器人停车。
3. Lightning-LM 定位失效，机器人停车。
4. 前方 0.35m 有障碍，机器人停车。
5. 侧向线缆进入 3D 包络预测轨迹，机器人限速或停车。
6. 即使 local_planner 输出危险速度，/cmd_vel_safe 也不会放行。
```

---

## 20. 阶段 M10：BUNKER 底盘适配与速度限制

### 20.1 原则

底盘驱动只接受 `/cmd_vel_safe`，不允许任何上层节点直接控制 `/cmd_vel`。

建议：

```text
/local_planner/cmd_vel_raw
  ↓
/trench_3d_safety_filter
  ↓
/cmd_vel_safe
  ↓
bunker_adapter
  ↓
bunker_ros2 / ugv_sdk
  ↓
CAN
```

### 20.2 `bunker_adapter` 功能

```text
1. 订阅 /cmd_vel_safe。
2. 限幅二次检查。
3. 超时自动发 0 速度。
4. 适配 bunker_ros2 期望的 topic。
5. 发布 /bunker/odom_raw 与 /bunker/status。
6. 支持软件急停 service。
```

### 20.3 验收标准

```text
1. 上层节点崩溃时，底盘在 timeout 内停车。
2. /cmd_vel_safe 超过速度限制时自动裁剪。
3. 急停 service 调用后底盘停车，并进入 ESTOP。
4. ESTOP 需要人工复位后才能继续。
```

---

## 21. 阶段 M11：Launch 文件

### 21.1 建图 launch

```text
trench_bringup/launch/mapping.launch.py
```

启动：

```text
livox_ros_driver2
trench_description
Lightning-LM mapping
rviz optional
```

默认参数：

```text
livox_xfer_format:=1
use_base_driver:=false
use_livox_driver:=true
```

`use_base_driver=false` 时不启动 `bunker_base_node` 和 `bunker_adapter`，适合遥控器建图。

### 21.2 定位 launch

```text
trench_bringup/launch/localization.launch.py
```

启动：

```text
livox_ros_driver2
trench_description
Lightning-LM localization
llm_localization_bridge
rviz optional
```

默认参数：

```text
livox_xfer_format:=1
use_base_driver:=false
use_livox_driver:=true
```

### 21.3 自动巡检与 3D 避障 launch

```text
trench_bringup/launch/autonomy_3d_avoid.launch.py
```

默认参数：

```text
livox_xfer_format:=1
use_base_driver:=true
use_livox_driver:=true
```

启动顺序：

```text
1. robot_state_publisher
2. livox_ros_driver2
3. bunker_adapter
4. Lightning-LM localization
5. llm_localization_bridge
6. trench_route_manager
7. livox_custom_to_pointcloud2_node
8. trench_pointcloud_preprocessor
9. trench_voxel_obstacle_map
10. trench_corridor_estimator
11. trench_local_planner
12. trench_3d_safety_filter
13. rviz/debug tools
```

### 21.4 回放调试 launch

```text
trench_bringup/launch/replay_debug.launch.py
```

用于 rosbag 回放，不启动真实底盘，只启动 perception/planner/safety。

---

## 22. 数据记录与离线回放

### 22.1 必须记录的话题

```bash
ros2 bag record \
  /livox/lidar \
  /livox/lidar_pc2 \
  /livox/imu \
  /tf \
  /tf_static \
  /llm/pose \
  /llm/localization_status \
  /bunker/odom_raw \
  /bunker/status \
  /obstacle/cloud_collision \
  /corridor/bounds \
  /local_planner/cmd_vel_raw \
  /cmd_vel_safe \
  /safety/state \
  /route/state
```

### 22.2 离线测试工具

`trench_tests` 中实现：

```text
1. test_pointcloud_filter_replay.py
2. test_voxel_collision_synthetic.cpp
3. test_corridor_width_synthetic.cpp
4. test_local_planner_static_obstacle.cpp
5. test_safety_filter_timeout.cpp
6. test_route_following_replay.py
```

---

## 23. 现场测试工况与验收标准

### 23.1 工况 A：无障碍巡检

```text
目标：沿巡检路径稳定行驶。
速度：0.10~0.20 m/s。
验收：路径跟踪稳定，不明显撞墙，不反复蛇形。
```

### 23.2 工况 B：前方地面工具箱

```text
目标：检测 3D 障碍物并停车/绕行。
验收：
- 空间不足时停车。
- 空间足够时低速绕行。
- 最近距离不小于安全阈值。
```

### 23.3 工况 C：侧墙凸出线缆

```text
目标：不能只看地面，要识别侧向 3D 碰撞风险。
验收：
- 线缆进入机器人上部包络时，corridor 对应侧收窄。
- 轨迹不会贴着线缆通过。
```

### 23.4 工况 D：低垂线缆/横杆

```text
目标：检测上方碰撞风险。
验收：
- 如果会碰到雷达/上盖，机器人停车。
- 如果高度足够通过，不应误停。
```

### 23.5 工况 E：人从前方经过

```text
目标：动态障碍物消失后恢复。
验收：
- 人靠近时减速/停车。
- 人离开后 0.5~1.5 秒内障碍物清除。
- 机器人继续巡检。
```

### 23.6 工况 F：定位失效

```text
目标：定位异常时不能继续自主运动。
验收：
- /llm/localization_status.ok=false 后底盘停车。
- 系统进入 LOC_LOST。
- 人工复位后才能继续。
```

---

## 24. Jetson Orin NX 8GB 性能约束

### 24.1 设计原则

```text
1. 第一版不跑大模型，不跑端到端 RL。
2. 所有避障核心节点优先 C++ 实现。
3. 点云进入避障链路前必须下采样和裁剪。
4. 局部地图范围控制在 4m × 3m × 1.2m 左右。
5. 可视化 debug marker 可开关，现场运行时默认关闭或低频。
6. rosbag 记录时注意 NVMe 写入带宽。
```

### 24.2 推荐频率

| 模块 | 推荐频率 |
|---|---:|
| MID360 点云输入 | 原始频率 |
| 点云预处理 | 10~15 Hz |
| 体素地图 | 10~15 Hz |
| 走廊估计 | 5~10 Hz |
| 局部规划 | 10 Hz |
| 安全过滤 | 30 Hz |
| 底盘控制 | 30~50 Hz |
| Route manager | 5~10 Hz |

### 24.3 推荐运行设置

```bash
# 查看功耗模式
sudo nvpmodel -q

# 如散热和电源允许，Orin NX Super Mode 可使用官方支持的高性能模式
sudo nvpmodel -m 0
sudo jetson_clocks
```

> 注意：MAXN SUPER / 40W 模式必须确认散热、电源和载板支持，否则会降频或不稳定。

---

## 25. Codex 开发顺序

严格按以下顺序开发，不要跳阶段。

### P0：工程骨架

```text
1. 创建所有 ROS2 包。
2. 添加统一 CMake/ament 依赖。
3. 添加 config、launch、README。
4. 添加 basic CI：colcon build + unit tests。
```

验收：

```bash
cd /home/hit/Cheng/Trench_Bunker_ws
colcon build --symlink-install
colcon test
```

### P1：底盘与 TF

```text
1. 集成 bunker_ros2。
2. 实现 bunker_adapter。
3. 实现 trench_description。
4. 验证 /cmd_vel_safe 控制。
```

### P2：Lightning-LM 适配

```text
1. 写 llm_localization_bridge。
2. 发布 /llm/pose 和 localization_status。
3. 建图/定位 launch。
```

### P3：路径点巡检

```text
1. 写 route YAML 解析。
2. 发布 Path 和 current_goal。
3. 实现 start/pause/resume/stop 服务。
```

### P4：3D 点云预处理

```text
1. 实现 crop/self filter/ground filter/height filter。
2. 发布 collision cloud 和 debug cloud。
3. 用 rosbag 回放验证。
```

### P5：体素地图与 3D 碰撞

```text
1. 实现 LocalVoxelGrid。
2. 实现 RobotCollisionModel。
3. 实现 checkBoxCollision/checkTrajectoryCollision。
4. 添加 synthetic unit tests。
```

### P6：自适应走廊

```text
1. 实现 Frenet 投影。
2. 实现横向可通行区间扫描。
3. 发布 CorridorBounds。
4. RViz 显示左右边界。
```

### P7：局部轨迹规划

```text
1. 实现候选 v/w 采样。
2. 实现差速轨迹预测。
3. 接入 corridor + 3D collision。
4. 输出 /local_planner/cmd_vel_raw。
```

### P8：3D 安全过滤

```text
1. 实现 timeout 检查。
2. 实现前方/侧向距离检查。
3. 实现预测轨迹 3D 碰撞检查。
4. 输出 /cmd_vel_safe。
```

### P9：现场低速联调

```text
1. 无障碍路径跟踪。
2. 静态障碍避停。
3. 动态障碍避停。
4. 小范围绕行。
5. 失败等待/报警。
```

---

## 26. 关键代码模块接口建议

### 26.1 `LocalVoxelGrid`

```cpp
class LocalVoxelGrid {
public:
  void configure(const VoxelMapConfig& cfg);
  void reset();
  void updateFromCloud(const sensor_msgs::msg::PointCloud2& cloud);
  void decay(const rclcpp::Time& now);

  bool isOccupiedIndex(int ix, int iy, int iz) const;
  bool isOccupiedPoint(const Eigen::Vector3f& p) const;
  bool checkBoxCollision(const Box3D& box) const;
  bool checkRobotCollision(const Pose2D& pose, const RobotCollisionModel& model) const;
  bool checkTrajectoryCollision(const Trajectory2D& traj, const RobotCollisionModel& model) const;

  visualization_msgs::msg::MarkerArray makeMarkers() const;
};
```

### 26.2 `RobotCollisionModel`

```cpp
struct Box3D {
  std::string name;
  Eigen::Vector3f center;
  Eigen::Vector3f size;
  Eigen::Vector3f margin;
};

class RobotCollisionModel {
public:
  bool loadFromYaml(const std::string& path);
  std::vector<Box3D> boxesAtPose(const Pose2D& pose) const;
};
```

### 26.3 `CorridorEstimator`

```cpp
class CorridorEstimator {
public:
  CorridorBounds estimate(
    const nav_msgs::msg::Path& route,
    const geometry_msgs::msg::PoseStamped& robot_pose,
    const LocalVoxelGrid& voxel_grid,
    const RobotCollisionModel& robot_model);
};
```

### 26.4 `TrajectorySamplerPlanner`

```cpp
class TrajectorySamplerPlanner {
public:
  geometry_msgs::msg::Twist plan(
    const PlannerInput& input,
    PlannerDebug* debug);

private:
  Trajectory2D simulate(double v, double w, double horizon, double dt);
  double score(const Trajectory2D& traj, const PlannerInput& input);
};
```

### 26.5 `SafetyFilter`

```cpp
class SafetyFilter {
public:
  geometry_msgs::msg::Twist filter(
    const geometry_msgs::msg::Twist& raw_cmd,
    const SafetyInput& input,
    trench_msgs::msg::SafetyState* state);
};
```

---

## 27. 故障处理策略

| 故障 | 检测方式 | 动作 |
|---|---|---|
| 点云超时 | `/livox/lidar_pc2` 或 `/obstacle/cloud_collision` 时间戳过旧 | STOP |
| TF 超时 | tf2 lookup 失败或过旧 | STOP |
| 定位失效 | `localization_status.ok=false` | STOP |
| 底盘状态超时 | `/bunker/status` 过旧 | STOP |
| 无可行轨迹 | planner 返回 NO_VALID_PATH | WAIT_OBSTACLE |
| 障碍物太近 | 3D 安全距离小于阈值 | ESTOP/STOP |
| 控制节点崩溃 | adapter watchdog | STOP |
| CAN 断开 | bunker status 丢失 | STOP |

---

## 28. 是否接入 Nav2

第一版不强制接 Nav2。原因是本项目需要明确的 3D 包络碰撞和自适应地沟通行走廊，直接用 Nav2 2D costmap 容易漏掉墙上线缆和低垂障碍。

但后续可以按以下方式接入：

```text
route_manager 生成 global path
  ↓
Nav2 MPPI controller
  ↓
trench_3d_safety_filter
  ↓
BUNKER MINI
```

即使接入 Nav2，也必须保留：

```text
trench_pointcloud_preprocessor
trench_voxel_obstacle_map
trench_3d_safety_filter
```

Nav2 不能替代 3D 安全过滤器。

---

## 29. 是否使用强化学习

第一版不使用强化学习做主控制。

后续可作为辅助模块：

```text
输入：局部 voxel/corridor/障碍物状态
输出：左绕 / 右绕 / 等待 / 后退 / 继续
```

但不允许直接输出电机 PWM 或直接绕过安全层。

---

## 30. 最终验收指标

### 30.1 定位指标

```text
1. 重复巡检路径定位无明显跳变。
2. 长直地沟中定位不持续发散。
3. 定位失效可被检测并停车。
```

### 30.2 避障指标

```text
1. 前方 0.35m 内障碍物必停。
2. 前方 1.2m 内障碍物开始限速。
3. 侧墙凸出线缆进入机器人 3D 包络时，轨迹不通过。
4. 低垂线缆进入上部包络时，机器人停车或绕行。
5. 动态障碍物消失后，局部体素 0.5~1.5s 内清除。
6. 无可行绕行空间时不强行绕行。
```

### 30.3 导航指标

```text
1. 无障碍情况下能完成完整巡检路线。
2. 到达指定巡检点后能停车并执行任务。
3. 遇到障碍时能进入 WAIT_OBSTACLE。
4. 障碍消失后能继续。
5. 可人工暂停、恢复、急停。
```

---

## 31. 给 Codex 的开发约束

```text
1. 所有参数必须 YAML 化，不要写死在代码里。
2. 所有节点必须支持 namespace。
3. 所有节点必须有 timeout 和状态发布。
4. 所有安全相关节点必须默认 fail-safe：异常即停车。
5. 所有算法先写可回放测试，再上真车。
6. 所有可视化 marker 必须可开关。
7. 不允许任何节点直接向底盘发布未过滤速度。
8. /cmd_vel_safe 是唯一允许进入底盘驱动的速度话题。
9. 第一版所有速度限制必须保守。
10. 真车测试必须从 0.05m/s 开始。
```

---

## 32. 推荐第一版启动命令

```bash
# 1. Jetson AGX Orin native SocketCAN
sudo ip link set can0 down || true
sudo ip link set can0 up type can bitrate 500000

# 2. workspace
cd /home/hit/Cheng/Trench_Bunker_ws
source install/setup.bash

# 3. 建图，默认不启动底盘 ROS 驱动，使用遥控器低速走图
ros2 launch trench_bringup mapping.launch.py \
  use_livox_driver:=true \
  livox_xfer_format:=1 \
  use_base_driver:=false

# 4. 定位 + 3D 避障 + 自动巡检
ros2 launch trench_bringup autonomy_3d_avoid.launch.py \
  use_livox_driver:=true \
  livox_xfer_format:=1 \
  can_interface:=can0 \
  route_file:=src/trench_bringup/routes/trench_route_default.yaml \
  use_rviz:=true
```

---

## 33. 最终推荐实施路线总结

```text
M0：先打通 BUNKER MINI CAN 与 ROS2 控制。
M1：建立 URDF、TF、外参和机器人 3D 包络。
M2：用 Lightning-LM 完成建图与重复定位。
M3：建立巡检路径点/拓扑任务系统。
M4：实现 MID360 3D 点云预处理。
M5：实现局部 3D 体素地图和机器人包络碰撞检测。
M6：实现自适应通行走廊，不使用固定 ±0.3m 作为硬限制。
M7：实现局部轨迹采样规划器，可绕则绕，不可绕则停。
M8：实现独立 3D 安全过滤器，保证最后一层防撞。
M9：低速实地测试，逐步扩大速度与场景复杂度。
```

最终系统目标不是“任何情况下都能绕过去”，而是：

```text
能稳定定位；
能沿巡检路线执行任务；
能识别三维障碍物；
能根据实时空间判断是否可绕行；
能绕则低速绕行；
绕不了必须安全停车；
任何定位、传感器、底盘异常都必须 fail-safe。
```
