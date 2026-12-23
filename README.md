# Robot diferencial con lidar (ROS 2)

Workspace de ROS 2 **Lyrical** (Ubuntu 26.04) con un paquete, `diffbot`: modelo del robot,
simulación en Gazebo con lidar y un nodo de ejemplo que esquiva obstáculos.

## Instalar ROS 2 (una vez, en Ubuntu 26.04 o WSL)

```bash
sudo apt update && sudo apt install -y curl
. /etc/os-release
V=$(curl -s https://api.github.com/repos/ros-infrastructure/ros-apt-source/releases/latest | grep -Po '"tag_name": "\K[^"]+')
curl -fL -o /tmp/ros2-apt-source.deb "https://github.com/ros-infrastructure/ros-apt-source/releases/download/$V/ros2-apt-source_$V.${VERSION_CODENAME}_all.deb"
sudo apt install -y /tmp/ros2-apt-source.deb
sudo apt update && sudo apt install -y ros-lyrical-desktop ros-dev-tools
sudo rosdep init; rosdep update
echo "source /opt/ros/lyrical/setup.bash" >> ~/.bashrc
```

## Compilar

Clona dentro de Linux, no en Google Drive: WSL no ve `G:` y Docker monta la carpeta vacía.

```bash
git clone git@github.com:propstgonz/ROS2---Differential-wheeled-robot-lidar.git ~/ros2_ws
cd ~/ros2_ws
source /opt/ros/lyrical/setup.bash
rosdep install --from-paths src --ignore-src -y
colcon build --symlink-install
source install/setup.bash        # en cada terminal nueva
```

## Usar

```bash
ros2 launch diffbot sim.launch.py                    # Gazebo (headless:=true sin ventana)
ros2 run diffbot avoid                               # esquivar obstáculos
ros2 run teleop_twist_keyboard teleop_twist_keyboard # o conducir con el teclado (no a la vez)
rviz2                                                # Fixed Frame: odom; añadir LaserScan en /scan
python3 -m pytest src/diffbot/test
```

Ajustar sin tocar código: `ros2 run diffbot avoid --ros-args -p stop_distance:=0.8 -p speed:=0.1`

| Topic | Tipo | Quién publica |
|---|---|---|
| `/cmd_vel` | `geometry_msgs/Twist` | `avoid` o teleop |
| `/scan` | `sensor_msgs/LaserScan` | lidar |
| `/odom`, `/tf` | `nav_msgs/Odometry`, TF `odom → base_link` | ruedas |

## Dónde tocar

- `urdf/diffbot.urdf.xacro`: las medidas son inventadas, pon las de tu robot.
- `diffbot/avoid.py`: nodo de ejemplo. Para añadir otro, créalo al lado, regístralo en
  `console_scripts` de `setup.py` y vuelve a compilar.
- `launch/sim.launch.py`: qué se arranca y qué topics cruzan entre Gazebo y ROS.

En el robot real, los drivers del lidar y de los motores sustituyen a Gazebo usando los mismos
topics. El de motores debe parar si deja de recibir `/cmd_vel`.
