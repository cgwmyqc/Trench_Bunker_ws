# Trench BUNKER MINI Navigation Workspace

This workspace integrates AgileX BUNKER MINI base control, Lightning-LM mapping/localization, and a trench-focused 3D local obstacle avoidance stack.

## Default Platform

- Robot: AgileX BUNKER MINI 2.0
- Compute: Jetson AGX Orin
- CAN: native SocketCAN `can0`
- CAN bitrate: `500000`
- Lightning-LM lidar/IMU topics: `/livox/lidar` (`CustomMsg`), `/livox/imu`
- Avoidance cloud topic: `/livox/lidar_pc2` (`PointCloud2`, converted from `/livox/lidar`)

Platform profiles live in `src/trench_bringup/config/platforms/`:

- `agx_orin.yaml`
- `orin_nano.yaml`
- `rk3588.yaml`

## Native CAN Bringup

```bash
sudo ip link set can0 down || true
sudo ip link set can0 up type can bitrate 500000
ip -details link show can0
candump can0
```

The runtime command path is:

```text
/local_planner/cmd_vel_raw
  -> /cmd_vel_safe
  -> bunker_adapter
  -> /cmd_vel
  -> bunker_ros2
  -> can0
```

No autonomy node should publish directly to `/cmd_vel`.

## Build

```bash
rosdep install --from-paths src --ignore-src -r -y
colcon build --symlink-install --cmake-args -DROS_EDITION=ROS2 -DDISTRO_ROS=humble
source install/setup.bash
```

If `ugv_sdk` is not exported correctly for `bunker_base`, build or install it as the vendor CMake package first, then rebuild the workspace.

## Launch

Mapping:

```bash
ros2 launch trench_bringup mapping.launch.py use_livox_driver:=true livox_xfer_format:=1 use_base_driver:=false
```

Localization:

```bash
ros2 launch trench_bringup localization.launch.py use_livox_driver:=true livox_xfer_format:=1 use_base_driver:=false
```

Route teaching:

```bash
ros2 launch trench_bringup teach_route.launch.py use_livox_driver:=true livox_xfer_format:=1 use_base_driver:=false
```

Autonomy with 3D avoidance:

```bash
ros2 launch trench_bringup autonomy_3d_avoid.launch.py \
  platform:=agx_orin \
  use_livox_driver:=true \
  livox_xfer_format:=1 \
  can_interface:=can0 \
  route_file:=src/trench_bringup/routes/trench_route_default.yaml
```

See `BUNKER_MINI_MID360_建图导航使用说明.md` for the full Chinese workflow: mapping by remote control, route teaching, inspection out-and-back navigation, and A* goal out-and-back navigation.
