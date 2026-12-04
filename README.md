# Sagara Pandhalungan — Autonomous Surface Vehicle (ASV) (`skripsi`)

A ROS (`catkin`) package for an **Autonomous Surface Vehicle (ASV)** catamaran platform (**Sagara Pandhalungan**). This repository integrates Gazebo hydrodynamic simulation, X-configuration 4-thruster omni-directional control, a PyQt5 Ground Control Station (GCS) GUI, PID-based navigation, MAVROS/MAVLink telemetry bridging, EKF sensor fusion, LiDAR object tracking, and YOLO-based computer vision.

---

## Table of Contents

- [Features](#features)
- [Repository Structure](#repository-structure)
- [Prerequisites & Dependencies](#prerequisites--dependencies)
- [Installation & Build](#installation--build)
- [Usage & Launch Files](#usage--launch-files)
  - [1. Gazebo Simulation](#1-gazebo-simulation)
  - [2. PyQt5 Robot Control Station GUI](#2-pyqt5-robot-control-station-gui)
  - [3. MAVROS & QGroundControl (QGC) Bridge](#3-mavros--qgroundcontrol-qgc-bridge)
  - [4. LiDAR & Object Tracking](#4-lidar--object-tracking)
  - [5. Joystick Teleoperation](#5-joystick-teleoperation)
  - [6. YOLO Object Detection & Tracking](#6-yolo-object-detection--tracking)
- [Configuration Files](#configuration-files)
- [Robot Model (URDF / Gazebo)](#robot-model-urdf--gazebo)
- [Maintainer & License](#maintainer--license)

---

## Features

- **Catamaran ASV Model**: Dual-hull catamaran (`1.50 m` length, `0.58 m` hull separation) with an X-configuration 4-thruster layout for omni-directional motion, modeled in URDF/Xacro and Gazebo (`uuv_gazebo_worlds` ocean waves + custom buoyancy node).
- **Robot Control Station GUI**: PyQt5 desktop interface (*Sagara Pandhalungan - Robot Control Station*) with Home, Control, Monitor, and Visualization tabs for real-time telemetry, PID tuning, and command publishing.
- **PID Control & Navigation**: Custom PID controller (`PIDAlgorithm.py`) publishing `geometry_msgs/Twist` commands (`/monitor/pid_cmd`), attribute monitoring (`/monitor/attribute`), and command arrays (`/monitor/command_array`).
- **MAVROS & QGroundControl Integration**: UDP MAVLink bridge (`mavros_node.launch` and `inject_gps_imu.py`) configured for QGC/MAVProxy alongside a custom `robot_controller.py`.
- **Sensor Fusion (EKF)**: `robot_localization` EKF configurations (`ekf_config.yaml`, `ekf2_config.yaml`, `main_config.yaml`) fusing 2D IMU orientation/angular velocity and GPS odometry (`/odometry/gps`).
- **LiDAR & Kalman Filter Tracking**: RPLIDAR A1 integration with `laser_filters`, laser-to-pointcloud conversion, and `multi_object_tracking_lidar` (`kf_tracker`).
- **Computer Vision (YOLO)**: Object detection and ByteTrack-based line-crossing counting using YOLOv8 (`ultralytics`), YOLOv5, and YOLO11 scripts with pre-trained weights (`model/best*.pt`).

---

## Repository Structure

```text
skripsi/
├── CMakeLists.txt                  # Catkin build configuration
├── package.xml                     # ROS package manifest and dependencies
├── config/
│   ├── ekf_config.yaml             # EKF configuration
│   ├── ekf2_config.yaml            # Secondary EKF configuration
│   ├── main_config.yaml            # Main robot_localization (IMU + GPS) EKF config
│   ├── mavros_plugins.yaml         # MAVROS plugin whitelist/blacklist
│   └── shadow_filters_example.yaml # Laser scan shadow filter parameters
├── data/                           # Sample test videos (e.g., ballYolo.mp4, VID_*.mp4)
├── gazebo/
│   └── catamaran.gazebo            # Gazebo plugins & hydrodynamic/sensor definitions
├── include/
│   └── node_mavlink_bridge.py      # MAVLink bridge helper
├── launch/
│   ├── katamaran_joy.launch        # Joystick node (joy_node)
│   ├── main.launch                 # Main launch (currently runs YOLO8 node)
│   ├── mavros_node.launch          # MAVROS UDP node
│   ├── pidScurve.launch            # RPLIDAR, laser_filter, pointcloud, and kf_tracker
│   ├── qgc_main.launch             # Sensor bridge + MAVROS + robot_controller
│   └── simulation.launch           # Gazebo ocean_waves + catamaran spawn + buoyancy
├── model/                          # Trained YOLO weights (best.pt, bestn.pt, bests.pt, bestm.pt, bestl.pt)
├── output/                         # Recorded ROS bags (*.bag) and CSV logs (camera_angle.csv, yolo_object_stats.csv)
├── rviz/
│   └── display_robot.yaml          # RViz display configuration
├── scripts/
│   ├── GUI/                        # PyQt5 GUI modules (main_window, tab_home, tab_control, tab_monitor, tab_visualization)
│   ├── SubScripts/                 # Supporting subscripts
│   ├── TestCode/                   # Simulation & test nodes (buoyancy_node.py, inject_gps_imu.py, laser_to_pointcloud_node.py, robot_controller.py)
│   ├── yolov5/                     # YOLOv5 submodule/codebase
│   ├── GeometryUtils.py            # Geometry helper functions
│   ├── Logger.py                   # Data logging utilities
│   ├── PIDAlgorithm.py             # PID controller implementation
│   ├── csvreader.py                # CSV log reader
│   ├── joy.py                      # Joystick mapping/handler
│   ├── main.py                     # Main RobotController + PyQt5 GUI entry point
│   ├── rosGeneric.py               # Generic ROS listener/publisher wrappers
│   ├── rvizObject.py               # RViz marker/object publisher
│   ├── signals.py                  # PyQt5 centralized signals
│   ├── yolo8                       # YOLOv8 + ByteTrack counting script
│   ├── yolo11det                   # YOLO11 detection script
│   └── yolocal                     # YOLO calibration script
├── urdf/
│   ├── catamaran.urdf.xacro        # Parametric catamaran Xacro model
│   └── Robot.urdf                  # Generated/static URDF model
└── yolo39_env/                     # Python 3.9 virtual environment for Ultralytics YOLO
```

---

## Prerequisites & Dependencies

### ROS & System Packages
- **ROS** (e.g., ROS Noetic on Ubuntu 20.04)
- **Catkin** build tools
- Core ROS dependencies (from `package.xml`):
  - `roscpp`, `rospy`
  - `std_msgs`, `geometry_msgs`, `sensor_msgs`
  - `mavros`, `mavros_msgs`
  - `nmea_navsat_driver`
- Simulation & Navigation packages used in launch files:
  - `gazebo_ros`, `uuv_gazebo_worlds`, `xacro`
  - `robot_state_publisher`, `joint_state_publisher`
  - `rplidar_ros`, `laser_filters`, `multi_object_tracking_lidar`, `tf2_ros`
  - `joy` (for joystick teleoperation)

### Python Dependencies
- **Python 3** with `PyQt5` (for `scripts/main.py` GUI)
- **Python 3.9** virtual environment (`yolo39_env/`) with `ultralytics`, `opencv-python`, `numpy`, and `torch` for YOLO detection/tracking scripts.

---

## Installation & Build

1. Clone or place this package inside your Catkin workspace `src/` directory (e.g., `~/Skripsi_ws/src/skripsi`).
2. Install ROS dependencies using `rosdep`:
   ```bash
   cd ~/Skripsi_ws
   rosdep install --from-paths src --ignore-src -r -y
   ```
3. Build the workspace:
   ```bash
   catkin_make
   source devel/setup.bash
   ```
4. Ensure Python scripts are executable:
   ```bash
   chmod +x ~/Skripsi_ws/src/skripsi/scripts/*.py
   chmod +x ~/Skripsi_ws/src/skripsi/scripts/TestCode/*.py
   chmod +x ~/Skripsi_ws/src/skripsi/scripts/yolo8
   ```

---

## Usage & Launch Files

### 1. Gazebo Simulation
Launches the `uuv_gazebo_worlds/ocean_waves.launch` world, spawns the `catamaran.urdf.xacro` model, starts `robot_state_publisher` and `joint_state_publisher`, and runs `buoyancy_node.py` (with a 5-second startup delay):
```bash
roslaunch skripsi simulation.launch
```
Optional spawn coordinates:
```bash
roslaunch skripsi simulation.launch x:=0.0 y:=0.0 z:=0.0
```

### 2. PyQt5 Robot Control Station GUI
Run the main controller and PyQt5 GUI (`robot_gui_node`):
```bash
rosrun skripsi main.py
```

### 3. MAVROS & QGroundControl (QGC) Bridge
Launches `inject_gps_imu.py` (sensor bridge), `mavros_node.launch` (listening on `udp://127.0.0.1:14555@`), and `robot_controller.py`:
```bash
roslaunch skripsi qgc_main.launch
```
To launch MAVROS standalone:
```bash
roslaunch skripsi mavros_node.launch
```

### 4. LiDAR & Object Tracking
Launches RPLIDAR A1, `laser_filters` (`scan_to_scan_filter_chain`), `laser_to_pointcloud_node.py`, `multi_object_tracking_lidar` (`kf_tracker`), and a static TF (`laser` -> `map`):
```bash
roslaunch skripsi pidScurve.launch
```

### 5. Joystick Teleoperation
Launches `joy_node` on `/dev/input/js0` (deadzone `0.12`, autorepeat `20 Hz`):
```bash
roslaunch skripsi katamaran_joy.launch
```

### 6. YOLO Object Detection & Tracking
`main.launch` currently launches the `yolo8` node (`Cam_Yolo`):
```bash
roslaunch skripsi main.launch
```
Or run `yolo8` directly using the `yolo39_env` Python 3.9 interpreter:
```bash
~/Skripsi_ws/src/skripsi/scripts/yolo8
```

---

## Configuration Files

- **`config/main_config.yaml`**: 2D EKF configuration (`30 Hz`) fusing `imu/data` (orientation & angular velocity) and `/odometry/gps` (`x`, `y` position) with `map` -> `odom` -> `base_link` frames.
- **`config/ekf_config.yaml` & `config/ekf2_config.yaml`**: Additional EKF parameter presets.
- **`config/mavros_plugins.yaml`**: MAVROS plugin configuration loaded by `mavros_node.launch`.
- **`config/shadow_filters_example.yaml`**: Laser scan shadow filter chain parameters.

---

## Robot Model (URDF / Gazebo)

Defined in `urdf/catamaran.urdf.xacro` and `gazebo/catamaran.gazebo`:
- **Hull dimensions**: `1.50 m` (L) × `0.18 m` (W) × `0.28 m` (H), `6.0 kg` per hull, `0.58 m` center-to-center separation.
- **Cross-bars**: 2 horizontal connecting pipes (`0.4 kg` each).
- **Payload box**: Central container (`0.26 m` × `0.20 m` × `0.30 m`, `3.0 kg`).
- **Propulsion**: 4 vertical thrusters (`0.032 m` radius, `0.13 m` height, `0.35 kg` each) arranged in an X-configuration for omni-directional movement.

---

## Maintainer & License

- **Maintainer**: `juhdi` (`juhdi@todo.todo`)
- **License**: `TODO` (see `package.xml`)

