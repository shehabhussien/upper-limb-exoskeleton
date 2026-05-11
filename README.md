# Upper-Limb Exoskeleton — Full Engineering Project

> **7-DOF Robotic Exoskeleton for Upper-Limb Rehabilitation and Assistance**
> Built with ROS 2 (Humble) + MATLAB/Simulink integration

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [System Architecture](#2-system-architecture)
3. [Mechanical Design](#3-mechanical-design)
4. [Joint Specifications](#4-joint-specifications)
5. [ROS 2 Package Structure](#5-ros-2-package-structure)
6. [MATLAB / Simulink Integration](#6-matlab--simulink-integration)
7. [Control Strategy](#7-control-strategy)
8. [Sensors & Electronics](#8-sensors--electronics)
9. [Simulation (Gazebo)](#9-simulation-gazebo)
10. [Installation & Setup](#10-installation--setup)
11. [Running the System](#11-running-the-system)
12. [Software Dependencies](#12-software-dependencies)

---

## 1. Project Overview

This project is a complete engineering design of a **7-degree-of-freedom upper-limb exoskeleton** targeting:

- **Stroke rehabilitation** — passive/assistive motion therapy
- **Assistive augmentation** — amplify weak or paralysed muscle intent via EMG
- **Resistive training** — controlled resistance for strength recovery
- **Transparent mode** — full backdrivability, zero perceived impedance

The system combines a rigid aluminium exoskeleton frame, brushless DC servo motors, IMU + encoder feedback, surface EMG sensing, and a real-time ROS 2 control stack co-designed with MATLAB/Simulink.

---

## 2. System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        OPERATOR LAYER                           │
│         MATLAB / Simulink  ◄──────►  ROS 2 Network             │
│         (design · tune · visualise)    (live topics/services)   │
└───────────────────────────┬─────────────────────────────────────┘
                            │ ROS 2 topics / actions
┌───────────────────────────▼─────────────────────────────────────┐
│                      PLANNING LAYER                             │
│   exo_bringup  ──►  Motion Planner  ──►  Trajectory Server     │
└───────────────────────────┬─────────────────────────────────────┘
                            │ /joint_trajectory_controller/...
┌───────────────────────────▼─────────────────────────────────────┐
│                      CONTROL LAYER  (1 kHz)                     │
│   ros2_control  ──►  ExoController  ──►  Hardware Interface     │
│   • PID position control                                        │
│   • Gravity compensation                                        │
│   • Impedance / admittance control                              │
│   • EMG-driven assistive torques                                │
└───────────────────────────┬─────────────────────────────────────┘
                            │ CAN bus / EtherCAT / USB-Serial
┌───────────────────────────▼─────────────────────────────────────┐
│                     HARDWARE LAYER                              │
│   7× BLDC motors  +  7× encoders  +  7× current sensors        │
│   6-axis IMU  +  8-channel surface EMG  +  FSR force sensors    │
└─────────────────────────────────────────────────────────────────┘
```

---

## 3. Mechanical Design

### Link Chain (Right Arm)

```
Torso Plate
   │
   └─ base_link  (aluminium harness mount)
        │
        └─ shoulder_flex_link  ── J1 ──┐
             │                         │ Shoulder
             └─ shoulder_abd_link ─J2──┤ Gimbal
                  │                    │ (3-DOF)
                  └─ upper_arm_link ─J3┘
                       │  (330 mm)
                       └─ elbow_link ──── J4 ── Elbow Flex/Ext
                            │
                            └─ forearm_link ─ J5 ── Pro/Supination
                                 │  (270 mm)
                                 └─ wrist_link ─── J6 ── Wrist Flex/Ext
                                      │
                                      └─ hand_link ─ J7 ── Radial/Ulnar
                                           │  (180 mm)
                                           └─ tcp_link  (end-effector)
```

### Material & Construction

| Component       | Material                  | Notes                          |
|----------------|---------------------------|--------------------------------|
| Structural links | 6061-T6 Aluminium alloy  | CNC-machined, anodised         |
| Joint housings  | 17-4 PH Stainless Steel   | High-strength pivot blocks     |
| Orthotic cuffs  | Medical-grade HDPE        | Adjustable padding             |
| Fasteners       | M4/M5 Titanium            | Lightweight, corrosion-proof   |
| Total mass      | ~2.8 kg (without motors)  |                                |

---

## 4. Joint Specifications

| ID  | Joint Name                  | Axis | Range (°)     | Max Torque | Max Speed |
|-----|-----------------------------|------|---------------|------------|-----------|
| J1  | Shoulder Flexion/Extension  | Y    | −60 → +180    | 60 Nm      | 180 °/s   |
| J2  | Shoulder Abduction/Adduction| X    | −30 → +180    | 60 Nm      | 180 °/s   |
| J3  | Shoulder Int/Ext Rotation   | Z    | −90 → +90     | 40 Nm      | 180 °/s   |
| J4  | Elbow Flexion/Extension     | Y    |   0 → +145    | 50 Nm      | 180 °/s   |
| J5  | Forearm Pro/Supination      | Z    | −90 → +90     | 20 Nm      | 180 °/s   |
| J6  | Wrist Flexion/Extension     | Y    | −70 → +70     | 15 Nm      | 180 °/s   |
| J7  | Wrist Radial/Ulnar Dev.     | X    | −25 → +25     | 10 Nm      | 180 °/s   |

All joints use **Series Elastic Actuators (SEA)** — a compliant spring element between the motor and link, providing:
- Accurate torque sensing (force = k × spring deflection)
- Passive mechanical safety
- Improved backdrivability

---

## 5. ROS 2 Package Structure

```
exo/
├── README.md
└── src/
    ├── exo_msgs/               # Custom message definitions
    │   └── msg/
    │       ├── JointCommand.msg    # position / velocity / torque targets
    │       ├── EMGData.msg         # 8-channel EMG with envelopes
    │       └── ExoState.msg        # full system state broadcast
    │
    ├── exo_description/        # URDF / Xacro robot model
    │   ├── urdf/
    │   │   └── upper_limb_exo.urdf.xacro
    │   ├── config/
    │   │   └── joint_limits.yaml
    │   ├── rviz/
    │   │   └── exo_view.rviz
    │   └── launch/
    │       └── display.launch.py   # RViz2 + joint slider GUI
    │
    ├── exo_control/            # ros2_control controllers
    │   ├── include/exo_control/
    │   │   └── exo_controller.hpp
    │   ├── src/
    │   │   └── exo_controller.cpp
    │   ├── config/
    │   │   └── controllers.yaml    # PID gains, controller types
    │   └── launch/
    │       └── control.launch.py
    │
    ├── exo_kinematics/         # Python FK / IK / trajectory planning
    │   └── exo_kinematics/
    │       ├── forward_kinematics.py
    │       ├── inverse_kinematics.py
    │       └── trajectory_planner.py
    │
    ├── exo_safety/             # Safety monitoring node
    │   └── exo_safety/
    │       └── safety_monitor.py
    │
    ├── exo_gazebo/             # Gazebo simulation
    │   ├── worlds/
    │   │   └── rehab_room.world
    │   └── launch/
    │       └── gazebo_sim.launch.py
    │
    └── exo_bringup/            # Top-level launch files
        └── launch/
            ├── simulation.launch.py    # Gazebo + controllers
            └── full_system.launch.py   # Real hardware bringup
```

### ROS 2 Topics

| Topic                          | Type                        | Direction     |
|--------------------------------|-----------------------------|---------------|
| `/joint_states`                | `sensor_msgs/JointState`    | Hardware → SW |
| `/exo/state`                   | `exo_msgs/ExoState`         | Controller → All |
| `/exo/joint_command`           | `exo_msgs/JointCommand`     | Planner → Ctrl |
| `/exo/emg_data`                | `exo_msgs/EMGData`          | Sensor → Ctrl |
| `/robot_description`           | `std_msgs/String`           | Static        |
| `/tf` / `/tf_static`           | `tf2_msgs/TFMessage`        | RSP → All     |
| `/diagnostics`                 | `diagnostic_msgs/DiagnosticArray` | Safety → All |

---

## 6. MATLAB / Simulink Integration

MATLAB connects to the live ROS 2 network using the **ROS Toolbox** (`robotics.ros2`).

### What MATLAB handles

| Task                          | MATLAB Toolbox Used               |
|-------------------------------|-----------------------------------|
| Forward / Inverse Kinematics  | Robotics System Toolbox           |
| 3D Visualisation              | Robotics System Toolbox (show)    |
| Control design & tuning       | Control System Toolbox            |
| Simulink real-time simulation | Simulink + ROS Toolbox            |
| EMG signal processing         | Signal Processing Toolbox         |
| Trajectory optimisation       | Optimization Toolbox              |
| Live data logging & plotting  | ROS 2 subscriber + MATLAB plots   |

### Connection Architecture

```
MATLAB (Windows / Linux)
    │
    │  ros2('domain', 0)  ←─── same DDS domain as ROS 2 nodes
    │
    ├── Subscriber: /joint_states    → plot joint angles live
    ├── Subscriber: /exo/emg_data   → process EMG signals
    ├── Publisher:  /exo/joint_command → send motion commands
    └── Action Client: /follow_joint_trajectory → execute paths
```

### MATLAB Files (to be created in `matlab/`)

```
matlab/
├── setup_ros2.m              % init ROS 2 node, create pub/sub
├── fk_model.m                % 7-DOF forward kinematics (DH params)
├── ik_solver.m               % numerical IK using robotics toolbox
├── plot_workspace.m          % 3D reachability workspace
├── pid_tuner.m               % tune PID gains, export to controllers.yaml
├── emg_processor.m           % real-time EMG envelope + MVC normalise
├── gait_replay.m             % replay recorded therapy sessions
├── simulink/
│   ├── exo_plant.slx         % Simulink plant model (7-DOF dynamics)
│   ├── pid_controller.slx    % PID + gravity comp block diagram
│   └── emg_intent.slx        % EMG → assistive torque mapping
└── data/
    └── recorded_sessions/    % .mat files from therapy runs
```

### Quick Start (MATLAB side)

```matlab
% 1. Initialise ROS 2 connection
ros2node = ros2node("/matlab_client");

% 2. Subscribe to joint states
js_sub = ros2subscriber(ros2node, "/joint_states", ...
                        "sensor_msgs/JointState");

% 3. Read one message
js_msg = receive(js_sub, 5);  % 5-second timeout
disp(js_msg.position)

% 4. Publish a joint command
cmd_pub = ros2publisher(ros2node, "/exo/joint_command", ...
                        "exo_msgs/JointCommand");
cmd_msg = ros2message("exo_msgs/JointCommand");
cmd_msg.joint_names = ["J1_shoulder_flex_ext"; "J4_elbow_flex_ext"];
cmd_msg.position    = [0.5; 1.2];   % radians
send(cmd_pub, cmd_msg);
```

---

## 7. Control Strategy

### Mode 1 — Passive (Gravity Compensation)

Motor produces only the torque needed to cancel gravity on each link.  
Patient moves freely with near-zero perceived weight of the device.

```
τ_output = τ_gravity(q)
         = Σ  mᵢ · g · dᵢ · cos(qᵢ)
```

### Mode 2 — Assistive (EMG-Driven)

EMG envelope → intent signal → scaled assistive torque added to gravity comp.

```
τ_output = τ_gravity(q)  +  K_assist · EMG_envelope(t)
```

### Mode 3 — Impedance Control

Virtual spring-damper at the end-effector. Used for guided trajectory training.

```
τ_output = J^T · [ K(x_d - x)  +  D(ẋ_d - ẋ) ]
```

### Mode 4 — Resistive

Applies torque opposing motion — used for strengthening exercises.

```
τ_output = τ_gravity(q)  -  K_resist · sign(q̇) · |q̇|
```

### Safety Watchdogs

- Joint limit approach → exponential soft-stop torque
- EMG signal loss → immediate fall to passive mode
- Encoder failure → emergency stop
- Maximum torque saturation at hardware driver level

---

## 8. Sensors & Electronics

### Sensor Suite

| Sensor             | Model (example)          | Interface | Rate    |
|--------------------|--------------------------|-----------|---------|
| Joint encoders     | AMT232B (12-bit abs.)    | SPI       | 1 kHz   |
| Motor current      | INA240 (inline shunt)    | ADC       | 1 kHz   |
| IMU                | BNO085                   | I²C       | 400 Hz  |
| Surface EMG        | MyoWare 2.0 × 8          | ADC       | 2 kHz   |
| Force/torque (wrist)| ATI Mini45              | EtherCAT  | 1 kHz   |
| Emergency button   | Omron A22E               | GPIO      | IRQ     |

### Control Computer

| Component     | Specification                          |
|--------------|----------------------------------------|
| CPU          | Intel NUC i7 (or Raspberry Pi CM4 + PREEMPT-RT) |
| OS           | Ubuntu 22.04 + PREEMPT-RT kernel patch |
| ROS 2        | Humble Hawksbill                       |
| Bus          | EtherCAT master (IgH / SOEM)          |
| MATLAB link  | ROS Toolbox over LAN / localhost DDS  |

---

## 9. Simulation (Gazebo)

```
ros2 launch exo_gazebo gazebo_sim.launch.py
```

- Spawns the URDF into **Gazebo Harmonic**
- Loads `controllers.yaml` via `controller_manager`
- Connects joint trajectory controller
- Physics: ODE solver, 1 ms time step
- World: `rehab_room.world` — flat ground, reference table

---

## 10. Installation & Setup

### Prerequisites

```bash
# ROS 2 Humble (Ubuntu 22.04)
sudo apt install ros-humble-desktop ros-humble-ros2-control \
     ros-humble-ros2-controllers ros-humble-gazebo-ros2-control \
     ros-humble-joint-state-publisher-gui ros-humble-xacro \
     ros-humble-robot-state-publisher

# Python scientific stack
pip install numpy scipy matplotlib sympy plotly
```

### Build the workspace

```bash
cd ~/exo
colcon build --symlink-install
source install/setup.bash
```

### MATLAB Toolboxes Required

- Robotics System Toolbox
- ROS Toolbox
- Control System Toolbox
- Signal Processing Toolbox
- Simulink (optional, for block-diagram simulation)

---

## 11. Running the System

### Visualise URDF in RViz2

```bash
source install/setup.bash
ros2 launch exo_description display.launch.py
```

### Full simulation (Gazebo + controllers)

```bash
ros2 launch exo_bringup simulation.launch.py
```

### Connect MATLAB

```matlab
% In MATLAB — same machine or LAN with matching ROS_DOMAIN_ID
setenv('ROS_DOMAIN_ID', '0')
run('matlab/setup_ros2.m')
```

### Send a test trajectory

```bash
ros2 topic pub /exo/joint_command exo_msgs/msg/JointCommand \
  "{joint_names: ['J4_elbow_flex_ext'], position: [1.2], control_mode: [0]}"
```

---

## 12. Software Dependencies

| Library / Tool             | Version   | Purpose                          |
|----------------------------|-----------|----------------------------------|
| ROS 2 Humble               | ≥ 0.10    | Middleware, control framework    |
| ros2_control               | ≥ 3.0     | Hardware abstraction + PID       |
| Gazebo Harmonic            | ≥ 8.0     | Physics simulation               |
| MATLAB                     | ≥ R2022b  | Control design, visualisation    |
| ROS Toolbox (MATLAB)       | ≥ 2.3     | MATLAB ↔ ROS 2 bridge            |
| Robotics System Toolbox    | ≥ 3.4     | FK/IK, workspace plotting        |
| Python                     | ≥ 3.9     | Kinematics, safety nodes         |
| numpy / scipy / sympy      | latest    | Math, optimisation               |
| plotly / matplotlib        | latest    | Offline plotting                 |

---

## Authors & License

**ExoTeam** — Biomedical Robotics Engineering Project  
License: Apache 2.0
