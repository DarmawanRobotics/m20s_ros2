<div align="center">

# m20s_ros2

**ROS 2 Jazzy packages for the DEEP Robotics Lynx M20 S wheel-legged quadruped: a driver over the
robot's TCP/TLS JSON protocol for speed commands, odometry, IMU, joints, battery, charging and
the stand, sit, gait and emergency-stop commands, a URDF with the documented sensor frames, and
one bringup launch.**

[![CI](https://github.com/DarmawanRobotics/m20s_ros2/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/DarmawanRobotics/m20s_ros2/actions/workflows/ci.yml)
[![ROS 2](https://img.shields.io/badge/ROS%202-Jazzy-22314E?logo=ros&logoColor=white)](https://docs.ros.org/en/jazzy/)
[![Ubuntu](https://img.shields.io/badge/Ubuntu-24.04-E95420?logo=ubuntu&logoColor=white)](https://releases.ubuntu.com/24.04/)
![C++](https://img.shields.io/badge/C%2B%2B-17-00599C?logo=cplusplus&logoColor=white)
![Robot](https://img.shields.io/badge/robot-DEEP%20Robotics%20Lynx%20M20%20S-1F9E93)
[![Dharma](https://img.shields.io/badge/runs-Dharma-4FD1C5)](https://github.com/DarmawanRobotics/Dharma)
[![License](https://img.shields.io/badge/license-Apache%202.0-blue)](LICENSE)

[Features](#features) · [System](#system) · [Install](#install) · [Usage](#usage) ·
[Interfaces](#interfaces) · [Dharma](#dharma) · [Safety](#safety) ·
[Verify on the robot](#verify-on-the-robot) · [Develop](#develop)

</div>

---

The packages follow the Dharma robot driver contract v1: an application stack such as
[Dharma](https://github.com/DarmawanRobotics/Dharma) drives the M20 S exactly as it drives any other
robot, through `cmd_vel`, `odom`, `imu`, `battery`, `diagnostics`, `charge_state` and one
`std_srvs/Trigger` service per robot command. The vendor's navigation, remote and app are not
used: the robot's motion host runs locomotion (and the vendor's auto-charge), the robot's user
computer runs this driver and Dharma.

Written from DEEP Robotics' Software Development Guide V1.0.5-0 and Hardware Parameters V1.0.4-0
of the Lynx M20 S, without a robot at hand: everything only the robot can confirm is in
[Verify on the robot](#verify-on-the-robot).

## Features

**Driver** (`m20s_driver`)
- Talks the robot's "Inspection Communication Protocol" to the motion host: 16-byte frames
  (`EB 91 EB 90`, length, message ID, JSON), JSON `PatrolDevice` messages, over TLS (port
  30003, OpenSSL; the robot's self-signed certificate checked or not) or plain TCP once DEEP
  Robotics support turned the encryption off.
- Heartbeat at 2 Hz; the robot's status reports (basic 2 Hz, motion 10 Hz, device 2 Hz,
  abnormal 2 Hz) become `odom`, `joint_states`, `battery`, `charge_state` and `diagnostics`.
  `/IMU` is republished as `imu` in `imu_link`.
- `cmd_vel` → the protocol's velocity command (`0x00110002`, real units, Navigation Mode),
  clamped to `max_vx`, `max_vy`, `max_wz` (the guide gives no range for the M20 S: 1.0 m/s,
  0.5 m/s, 1.0 rad/s by default); zero after `cmd_timeout`.
  Optionally the robot's `/NAV_CMD` topic at 10 Hz instead (`drdds/msg/NavCmd`, a build option).
- `stand_up` does every vendor step (Navigation usage mode, stand, flat navigation gait
  `0x3002`); `sit_down`, `emergency_stop` (joint damping, the M20 S's settable soft stop),
  `control_right`, `dock` and `undock`
  (the vendor's auto-charge), `flat_gait` and `stairs_gait`.
- Starts without the robot, reconnects by itself, sends zero and closes on shutdown.
- The protocol (framing, JSON, state, TLS transport, client, velocity and odometry logic) is a
  ROS-free C++ library (`deep_protocol`) with gtests: frames, the guide's JSON, and a fake robot
  over TCP and TLS.

**Description** (`m20s_description`)
- xacro URDF: DEEP Robotics' body, 16 joints (HipX, HipY, Knee, Wheel per leg) and meshes from
  [deep_robotics_model](https://github.com/DeepRoboticsLab/deep_robotics_model) (BSD 3-Clause),
  with the IMU, both LiDARs and the cameras at the positions of the Hardware Parameters.

**Bringup** (`m20s_bringup`)
- One launch: the driver and `robot_state_publisher`. The LiDAR and IMU are the robot's own
  topics (`/LIDAR/POINTS`, `/IMU`); no sensor driver is started here.

## System

| Part | Address |
|---|---|
| Motion host (AOS), robotserver: the protocol server | `10.21.33.103` (ETH1 `10.21.32.103`); TLS (TCP) `30003`, DTLS (UDP) `30004` |
| Navigation host (NOS): the vendor navigation, turned off | `10.21.33.106` (ETH1 `10.21.31.106`) |
| General host (GOS) | `10.21.33.104` |
| User computer: these packages and Dharma | inside the robot on `10.21.33.0/24`: the guide names no user board (the GOS, `10.21.33.104`, or the NOS with its vendor navigation off); Ubuntu 24.04, ROS 2 Jazzy |
| Front and rear LiDAR | `10.21.33.201`, `10.21.33.202`; one cloud `/LIDAR/POINTS` from the robot |
| Remote (controller) | `10.21.33.11` |
| DCU | `10.21.32.121` |
| Wi-Fi | `10.21.41.1/24` |

The driver needs the motion host's protocol port only. `/IMU` and `/LIDAR/POINTS` are the
robot's ROS 2 topics; the guide says `/LIDAR/POINTS` is sent only on the robot's own hosts
(external access through DEEP Robotics support).

## Packages

| Package | Holds |
|---|---|
| [`m20s_driver`](m20s_driver) | `m20s_driver_node`, the `deep_protocol` library and its tests, `config/m20s_driver.yaml` |
| [`m20s_description`](m20s_description) | xacro URDF (DEEP Robotics' body and meshes, the sensor frames), RViz view |
| [`m20s_bringup`](m20s_bringup) | `bringup.launch.py`: driver + `robot_state_publisher` |
| [`drdds`](drdds) | optional: the robot's `drdds/msg/NavCmd` (and its parts) as the guide prints them, for `velocity_via: topic` |

`include/deep_protocol`, `src/deep_protocol`, `src/driver_node.cpp` and `test/` of the driver
are shared with [s10_ros2](https://github.com/DarmawanRobotics/s10_ros2) (Lynx S10): the
same files in both repositories, the model picked by the `model` parameter. Change both.

## Install

On the robot's user computer: Ubuntu 24.04 with ROS 2 Jazzy. Work as the normal user: the guide
warns that `su` makes the robot's topics invisible.

```bash
sudo apt install libssl-dev nlohmann-json3-dev ros-jazzy-xacro ros-jazzy-robot-state-publisher
mkdir -p ~/vendor_ws/src && cd ~/vendor_ws/src
git clone https://github.com/DarmawanRobotics/m20s_ros2.git
cd .. && source /opt/ros/jazzy/setup.bash
rosdep install --from-paths src --ignore-src -y
colcon build --packages-up-to m20s_bringup
```

`drdds` builds only for `velocity_via: topic`:

```bash
DEEP_WITH_DRDDS=1 colcon build --packages-up-to m20s_bringup --cmake-args -DWITH_DRDDS=ON
```

Where the robot already has DEEP Robotics' own `drdds` installed, use that one and leave this
package out (`--packages-skip drdds`): two `drdds` in one environment shadow each other. The
same holds with s10_ros2 and m20s_ros2 in one workspace: colcon refuses two packages of one
name, so put a `COLCON_IGNORE` file into one repository's `drdds`.

## Usage

```bash
source ~/vendor_ws/install/setup.bash
ros2 launch m20s_bringup bringup.launch.py                       # namespace m20s, TLS
ros2 launch m20s_bringup bringup.launch.py transport:=tcp        # encryption turned off
ros2 launch m20s_driver m20s_driver.launch.py namespace:=m20s     # the driver only
ros2 launch m20s_description display.launch.py                   # the URDF in RViz, no robot
```

Try it in an open area, a hand on the remote's emergency stop:

```bash
ros2 service call /m20s/stand_up std_srvs/srv/Trigger
ros2 topic pub -r 10 /m20s/cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.2}}"   # Ctrl-C: stops
ros2 service call /m20s/sit_down std_srvs/srv/Trigger
```

| `bringup.launch.py` argument | Default | |
|---|---|---|
| `namespace` | `m20s` | the driver's topics and services, and `robot_state_publisher` |
| `robot_ip` | `10.21.33.103` | motion host |
| `transport` | `tls` | `tls` or `tcp` |
| `params_file` | `m20s_driver/config/m20s_driver.yaml` | driver parameters |
| `use_driver`, `use_description` | `true` | start the driver, `robot_state_publisher` |
| `xacro_args` | | e.g. `imu_rpy:="1.57 1.57 0"` |

## Interfaces

**Dharma robot driver contract v1.** Relative to the namespace (default `m20s`):

| Name | Type | Notes |
|---|---|---|
| `cmd_vel` (sub) | `geometry_msgs/Twist` | body frame; clamped to `max_vx`, `max_vy`, `max_wz`; zero after `cmd_timeout`, then nothing; ignored while control is not held |
| `odom` | `nav_msgs/Odometry` | 50 Hz; `odom` → `base_link`; twist from the motion report, pose integrated (heading from the IMU); covariances set; no TF unless `publish_tf` |
| `imu` | `sensor_msgs/Imu` | `/IMU` (200 Hz) republished in `imu_link` |
| `battery` | `sensor_msgs/BatteryState` | 1 Hz; voltage, percentage, temperature; CHARGING while charging; `present` false without the link |
| `joint_states` | `sensor_msgs/JointState` | 10 Hz, the 16 joint angles, names as in the URDF |
| `diagnostics` | `diagnostic_msgs/DiagnosticArray` | 1 Hz, status `m20s/driver`: `connected`, `control`, `mode`, `faults`, `model`, `firmware` (and `transport`, `velocity_via`, `charge`, `messages_received`) |
| `charge_state` | `std_msgs/String` | latched; `idle`, `docking`, `charging`, `undocking`, `error` |
| `stand_up` (srv) | `std_srvs/Trigger` | Navigation usage mode, stand (RL control follows by itself), flat navigation gait |
| `sit_down` (srv) | | zero, then sit |
| `emergency_stop` (srv) | | zero, then joint damping (MotionParam `2`, the guide's "Joint Damping / Soft Emergency Stop"; `-2` is read-only on the M20 S); always accepted; without the link `success: false`: use the hardware stop |
| `control_right` (srv) | | the protocol has no control arbitration: sets the Navigation usage mode, message `no arbitration ...` |
| `dock`, `undock` (srv) | | the vendor's auto-charge: start (`Charge` 1), stop (`Charge` 0) |
| `flat_gait`, `stairs_gait` (srv) | | gaits `0x3002`, `0x3003`; refused while the robot moves (the guide: switch only when stopped, and before the stairs) |

**Control.** The velocity command works only in the robot's Navigation usage mode, so the driver
holds control while it has the link and the robot reports Navigation Mode. `stand_up` and
`control_right` set it. Without control `cmd_vel` is dropped, `diagnostics` is WARN, and the gait
services refuse. A vendor remote or app that switches the mode takes control away.

**Behaviour.**
- Starts without the robot: logs once (`waiting for the robot`), `diagnostics` ERROR with
  `connected: false`, retries every `reconnect_period`.
- Link lost (no status report for `link_timeout`, 1 s): the command is dropped, `diagnostics`
  ERROR, reconnects by itself; no stale command is sent after the reconnect.
- The driver never moves the robot on its own; only `cmd_vel` and the services move it.
- SIGINT / SIGTERM: one zero velocity, then the connection closes.
- One control connection: run one driver per robot, and no other protocol client that commands.

<details>
<summary><b>m20s_driver_node: parameters</b> (<a href="m20s_driver/config/m20s_driver.yaml">m20s_driver.yaml</a>)</summary>

| Parameter | Default | Meaning |
|---|---|---|
| `model` | `m20s` | `m20s` or `s10`: state codes, limits, joint names |
| `robot_ip`, `port` | `10.21.33.103`, `30003` | motion host, protocol port |
| `transport` | `tls` | `tls` or `tcp` |
| `tls_verify`, `tls_ca_file` | `false`, empty | check the robot's certificate (self-signed: give it, or its CA, as a PEM file); false logs a warning at start |
| `heartbeat_rate` | `2.0` | Hz, at least 1 |
| `link_timeout`, `reconnect_period`, `connect_timeout` | `1.0`, `1.0`, `2.0` | s |
| `request_timeout`, `stand_timeout` | `3.0`, `15.0` | s: the robot's answer to a command; standing |
| `velocity_via`, `nav_cmd_topic` | `protocol`, `/NAV_CMD` | `topic` needs `-DWITH_DRDDS=ON` |
| `control_frequency` | `20.0` | Hz, velocity commands (`topic`: 10 Hz) |
| `cmd_timeout`, `zero_hold` | `0.5`, `1.0` | s without `cmd_vel` before zero; s of zeros before the driver stops sending |
| `max_vx`, `max_vy`, `max_wz` | `1.0`, `0.5`, `1.0` | the clamp (conservative: the guide gives no range) |
| `odom_frame`, `base_frame`, `publish_tf`, `odom_rate` | `odom`, `base_link`, `false`, `50.0` | |
| `odom_yaw_source` | `imu` | `imu`: heading from the IMU orientation; `integrate`: from the yaw rate |
| `imu_source`, `imu_input_topic`, `imu_frame` | `topic`, `/IMU`, `imu_link` | `protocol`: 10 Hz IMU from the motion report, where `/IMU` is not visible; `none` |
| `joint_names` | 16 names | MotorStatus order: LF, RF, LB, RB × HipX, HipY, Knee, Wheel |

</details>

<details>
<summary><b>What the driver sends</b></summary>

| Request | Type | Command | Items |
|---|---|---|---|
| heartbeat | `0x00100064` | `0x00000005` | |
| usage mode | `0x00100002` | `0x00500002` | `Mode`: 1 Navigation |
| motion state | `0x00100001` | `0x00200002` | `MotionParam`: 1 stand, 4 sit, 2 joint damping (soft emergency stop) |
| gait | `0x00100001` | `0x00300002` | `GaitParam`: `0x3002` flat, `0x3003` stairs (navigation) |
| velocity | `0x00100001` | `0x00110002` | `X`, `Y` (m/s), `Yaw` (rad/s); `Z`, `Roll`, `Pitch` 0; no answer |
| autonomous charging | `0x00100004` | `0x00100002` | `Charge`: 1 start, 0 stop (2, the forced reset, is never sent) |

Every request but the velocity command gets the robot's call status response; its `ErrorCode`
becomes the service's `success` and `message`.

</details>

**The robot's own topics.** `/LIDAR/POINTS` (`sensor_msgs/PointCloud2`, 10 Hz; one topic for
the front and rear LiDAR, so presumably merged) stays as the robot publishes it: Dharma's robot
folder points at it. `/IMU` (`sensor_msgs/Imu`, 200 Hz) is republished as `imu`. `/MOTION_INFO`,
`/CHARGE_STATUS` and `/fault_aggregator` are not read (their `drdds` layouts are not needed: the
protocol reports the same).

**Vendor navigation off.** The vendor's navigation (Pro version) runs on the navigation host
(`10.21.33.106`). DEEP Robotics support advises stopping its services `global_planner`,
`localization`, `planner` and `traversability_estimation` there to free CPU and memory; the
vendor navigation is then gone, auto-charge keeps working (it does not need them). How to stop
them and keep them off at boot is in appendix 2, "Robot Service Status Inquiry and Management",
of DEEP Robotics' M20 development guide (DingTalk); the M20 S Software Development Guide
V1.0.5-0 does not include it.

## Dharma

The robot's config folder is [`dharma_robots/m20s`](https://github.com/DarmawanRobotics/dharma_robots/tree/main/m20s):
namespace `m20s`, the footprint from the guide and conservative limits (the braking values still
to measure),
the LiDAR `/LIDAR/POINTS` (`pointcloud2`), the IMU `/m20s/imu`, and the driver's `odom` as
odometry (`method: external`, `mode: topic`: Dharma's localization turns it into
`odom → base_link`, so the driver keeps `publish_tf: false`).

```bash
# this workspace first, then Dharma's
VENDOR_SETUP=$HOME/vendor_ws/install/setup.bash
source $VENDOR_SETUP && source ~/dharma/install/setup.bash
ros2 launch dharma_bringup robot.launch.py config:=$HOME/dharma_robots/m20s robot_driver:=m20s_bringup
```

`robot_driver:=m20s_bringup` starts this bringup with `namespace:=m20s`; leave it out when the
bringup runs as its own service. At boot, `~/dharma/scripts/setup.sh install service` with
`DHARMA_ROBOT_CONFIG=$HOME/dharma_robots/m20s` and `VENDOR_SETUP` as above (the
[dharma_robots README](https://github.com/DarmawanRobotics/dharma_robots#start-at-boot)).
Check the running driver with `scripts/check_driver.py --namespace m20s` in Dharma.

## Safety

- The robot's hardware emergency stop and the vendor remote stay in reach: the driver's
  `emergency_stop` is a soft stop sent over the network.
- Before the first run with Dharma, verify the command timeout on the robot: stand it up, send
  `cmd_vel` for a second, stop sending, and watch it stop within `cmd_timeout` (0.5 s). Repeat
  with the link pulled (Ethernet unplugged): the robot's own 2 s heartbeat timeout must stop it.
- Switch gaits only when the robot stands still, and to `stairs_gait` before the stairs, never
  on them (the guide's rule; the driver refuses while it moves).
- `Charge` 2 (forced charging reset) cuts the charging current; the driver never sends it.

## Verify on the robot

Written from the guides only. On the first robot, check and note:

- [ ] Which computer runs the packages (the GOS `10.21.33.104` or the NOS `10.21.33.106`);
      `/IMU` and `/LIDAR/POINTS` are visible there (`ros2 topic hz`), with the default DDS
      domain. If `/IMU` is not, set `imu_source: protocol`.
- [ ] TLS handshake on `10.21.33.103:30003` with OpenSSL defaults (TLS version, cipher); the
      certificate (`openssl s_client -connect 10.21.33.103:30003 -showcerts`) and, to check it,
      `tls_verify: true` with that certificate as `tls_ca_file`.
- [ ] Status reports arrive on the TLS connection that sends the heartbeat (the guide: "to the
      IP and port that sends the heartbeat"), and a message split into sub-packets (device
      report) joins.
- [ ] The codes: the call status response arrives for usage mode, motion state, gait and
      charging (Type and Command as sent), `ErrorCode` 0.
- [ ] `stand_up`: the motion state reached after the stand (1 or 17), then the gait `0x3002`.
- [ ] Velocity command units and signs: +X forward, +Y left, +Yaw counter-clockwise, in m/s and
      rad/s, accepted at 20 Hz; the robot stops on zero.
- [ ] Motion report `LinearX`, `LinearY`, `AngularZ`: body frame, units, signs (`odom` follows a
      measured 2 m straight run and a 90° turn).
- [ ] `/IMU` orientation holds a yaw (`odom_yaw_source: imu`), counter-clockwise positive;
      else `integrate`.
- [ ] IMU mounting: the manual gives no rotation (`imu_rpy` 0 0 0) and DEEP Robotics' URDF has
      no IMU frame. Compare `/IMU` gravity and yaw rate with the robot standing level.
- [ ] `/LIDAR/POINTS` header `frame_id` (`ros2 topic echo /LIDAR/POINTS --field header.frame_id
      --once`): add it to the URDF if it is not one of its frames, and write it in the Dharma
      robot folder (`sensors.lidar.main.frame`).
- [ ] LiDAR mounting: the manual gives positions only; the frames are parallel to `base_link`.
      Check against the cloud, and that `/LIDAR/POINTS` holds both LiDARs.
- [ ] Joint angles in radians, in the order of the manual; the wheel entry is an angle.
- [ ] `BatteryLevel` in % (0..100); `charge` per battery.
- [ ] `Charge` 5 (`onPiling`) is "on the dock, no current" (mapped to `error`), 6
      (`line_charging`) charging by cable; `undock` (Charge 0) makes the robot leave the dock
      (`undocking`).
- [ ] The velocity limits of the M20 S (not in the guide): raise `max_vx`, `max_vy`, `max_wz`
      only to what the robot accepts.
- [ ] Abnormal report: the 2 Hz report lists every active fault (a fault is kept while listed with
      `Type` 1).
- [ ] Joint damping (`2`) as the soft emergency stop: what the robot does, and
      standing again with `stand_up`.
- [ ] The robot accepts commands from the driver while the vendor remote is on, and whether the
      remote takes over (no arbitration is documented).
- [ ] `velocity_via: topic` only: the `drdds` message layout (`NavCmd`, `MetaType`, `Timestamp`,
      `NavCmdValue`) matches the robot's (`ros2 interface show drdds/msg/NavCmd` there).
- [ ] With the vendor navigation services stopped, `dock` still docks.

## Develop

CI ([ci.yml](.github/workflows/ci.yml)) runs on every push and pull request, in the
`ros:jazzy` container: build (also with `-DWITH_DRDDS=ON`), `colcon test` (the `deep_protocol`
gtests and the ament linters), the URDF through `check_urdf`, the launch files parsed, and the
driver started without a robot.

```bash
colcon build && colcon test && colcon test-result --verbose
ament_uncrustify --reformat m20s_driver   # C++ format
```

Commits follow [Conventional Commits](https://www.conventionalcommits.org):
`feat(m20s_driver): ...`, `fix(m20s_description): ...`.

## License

[Apache License 2.0](LICENSE). The meshes and the body of the URDF come from DEEP Robotics'
[deep_robotics_model](https://github.com/DeepRoboticsLab/deep_robotics_model), BSD 3-Clause
License, Copyright (c) 2024, DeepRoboticsLab ([m20s_description/meshes/LICENSE](m20s_description/meshes/LICENSE)).
