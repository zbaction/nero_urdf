# nero_urdf

AgileX **NERO 7 自由度机械臂** + **AgileX 夹爪** + **3D 打印腕部相机支架** + **Intel RealSense D435i（eye-in-hand）** 的完整机器人描述仓库，同时提供 **ROS 2 URDF** 与 **MuJoCo MJCF** 两套可直接加载的模型及全部网格资源。

![preview](docs/preview.png)

## 目录结构

```text
nero_urdf/
├── urdf/
│   ├── nero_with_gripper.urdf          # 机械臂 + 夹爪（不含相机）
│   └── nero_with_gripper_d435i.urdf    # 机械臂 + 夹爪 + 相机支架 + D435i（完整版）
├── meshes/
│   ├── visual/                         # NERO 外观网格（OBJ + MTL，共 17 个 link 部件）
│   ├── collision/                      # NERO 碰撞网格（STL）
│   ├── textures/nero_palette.png       # 外观调色板贴图
│   └── camera_bracket.stl              # 腕部相机支架（3D 打印件，米制）
├── realsense_d435i/                    # 官方 MuJoCo Menagerie RealSense D435i 模型
│   ├── d435i.xml
│   └── assets/d435i_0.obj … d435i_8.obj
├── nero.xml                            # MuJoCo 模型：机械臂 + 夹爪 + 支架 + D435i
├── scene.xml                           # MuJoCo 场景（棋盘格地面 + 光照，include nero.xml）
├── launch/display.launch.py            # ROS 2 RViz2 可视化启动文件
├── rviz/display.rviz                   # RViz2 配置
├── docs/preview.png                    # 渲染预览图
├── package.xml / CMakeLists.txt        # ROS 2 (ament_cmake) 包描述
├── LICENSE
└── README.md
```

## 模型组成

| 部件 | 说明 | 位置 |
| --- | --- | --- |
| NERO 机械臂 | 7 自由度串联臂：`base_link`、`link1`–`link7`、`flange_link` | `meshes/`、`urdf/`、`nero.xml` |
| AgileX 夹爪 | `gripper_base`、`gripper_link`（虚拟平移关节 `gripper`）、`gripper_link1/2` 对称平动指 | 同上 |
| 相机支架 | 固定在 `gripper_base` 坐标系下的 3D 打印支架（STL） | `meshes/camera_bracket.stl` |
| RealSense D435i | 官方 Menagerie 外观网格，白色外壳 + 黑色面板 + 绿色 IR 发射器 | `realsense_d435i/` |

### 关节与限位

| 关节 | 类型 | 范围 | MuJoCo 执行器 |
| --- | --- | --- | --- |
| `joint1` | revolute | −2.70 … 2.70 rad | `servo1`（位置伺服） |
| `joint2` | revolute | −1.74 … 1.74 rad | `servo2` |
| `joint3` | revolute | −2.75 … 2.75 rad | `servo3` |
| `joint4` | revolute | −1.01 … 2.14 rad | `servo4` |
| `joint5` | revolute | −2.75 … 2.75 rad | `servo5` |
| `joint6` | revolute | −0.73 … 0.95 rad | `servo6` |
| `joint7` | revolute | −1.57 … 1.57 rad | `servo7` |
| `gripper` | prismatic（虚拟，对应开口宽度） | 0 … 0.10 m | `gripper_width` |
| `gripper_joint1` / `gripper_joint2` | prismatic | 0 … 0.05 m / −0.05 … 0 m | 由 `gripper_width`（gear=2）经等式约束对称驱动 |

`nero.xml` 中夹爪基座坐标系下定义了末端参考点 site `tcp`（`0 0 0.138`）以及相机传感器 `d435i_color`（位于 `d435i_model` 坐标系 `0.0325 0 -0.0036`，`fovy=43.1°`）。

### 相机安装位姿（手眼外参）

相机通过支架刚性固定在夹爪基座 `gripper_base` 上，两个模型使用完全一致的变换：

- 支架：建模于 `gripper_base` 坐标系，无额外偏移；
- D435i（相对 `gripper_base`）：

| 项 | 数值 |
| --- | --- |
| 平移 `xyz` | `0.0766513, −0.00005, 0.0437591` m |
| 旋转 `rpy` | `−0.3490659, 0, 1.5707963` rad（即 roll = −20°，yaw = +90°） |
| 四元数 `w x y z` | `0.6963643, −0.1227877, −0.1227877, 0.6963643`（MuJoCo 原始写法，含 `d435i_model` 内偏移 `−0.03005 0 −0.00015`） |

URDF 中的 `d435i_joint` 已将 `d435i` body 的位姿与内部偏移合并为单个 fixed joint。

## 使用方式

### 1. MuJoCo（推荐快速查看）

要求 MuJoCo ≥ 3.x（`realsense_d435i` 资产要求 ≥ 2.2.2）。

```bash
pip install mujoco
python -m mujoco.viewer --mjcf=scene.xml
```

- `scene.xml` 自带棋盘格地面与光照，直接渲染即得到上方预览图效果；
- `nero.xml` 内置 `home` 关键帧，可在 viewer 中按 `Load keyframe` 加载；
- 仅加载机器人本体（不带场景）时可使用 `nero.xml`；
- 相机图像可通过 `mujoco.Renderer` 从 `d435i_color` 相机渲染。

### 2. ROS 2（URDF）

仓库根目录本身即是一个 `ament_cmake` 包（`package.xml`），URDF 中的网格路径均为 `package://nero_urdf/...`：

```bash
mkdir -p ~/ros2_ws/src
cp -r nero_urdf ~/ros2_ws/src/
cd ~/ros2_ws
colcon build --packages-select nero_urdf
source install/setup.bash
ros2 launch nero_urdf display.launch.py
```

- `display.launch.py` 启动 `robot_state_publisher` + `joint_state_publisher_gui` + `rviz2`；
- 只要机械臂（不含相机）时可把 launch 里的 URDF 换成 `urdf/nero_with_gripper.urdf`，或用 `use_gui:=false`、`use_rviz:=false` 关闭对应节点。

> 若在非 ROS 工具（如 MoveIt Setup Assistant、PyBullet、yourdfpy）中直接加载 URDF，请自行把 `package://nero_urdf/` 解析到本仓库根目录。

## 资产来源与许可

- **NERO 机械臂与夹爪**：来自 AgileX 官方 NERO 描述（SolidWorks URDF 导出），外观网格转换为 OBJ + 调色板贴图，碰撞网格为 STL；MuJoCo 中的惯量、限位与执行器参数据此转换整理。
- **RealSense D435i**：来自 [MuJoCo Menagerie](https://github.com/google-deepmind/mujoco_menagerie) 的 `realsense_d435i` 模型（Apache-2.0，见 `realsense_d435i/LICENSE`），保留其原始目录与说明。
- **相机支架**：`meshes/camera_bracket.stl`，按 `gripper_base` 坐标系建模。
- 本仓库整体采用 Apache-2.0 许可（见 `LICENSE`），第三方组件保留各自原始许可。
