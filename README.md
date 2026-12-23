# Robot diferencial con lidar (ROS 2)

Workspace de ROS 2 **Lyrical** (Ubuntu 26.04) con un paquete, `diffbot`: modelo del robot,
simulación en Gazebo con lidar y un nodo de ejemplo que esquiva obstáculos.

## Instalar (una vez, en Ubuntu 26.04 o WSL)

Clona dentro de Linux, no en Google Drive: WSL no ve `G:` y Docker monta la carpeta vacía.

```bash
git clone https://github.com/propstgonz/ROS2---Differential-wheeled-robot-lidar.git ~/ros2_ws
bash ~/ros2_ws/install.sh        # ROS 2, dependencias y primera compilación
```

Abre una terminal nueva al terminar. Para recompilar: `cd ~/ros2_ws && colcon build --symlink-install`

## Usar

Simulador y teclado en una sola terminal: `~/ros2_ws/sim.sh` (Ctrl+C cierra los dos). Por separado:

```bash
ros2 launch diffbot sim.launch.py                    # Gazebo (headless:=true sin ventana)
ros2 run diffbot avoid                               # esquivar obstáculos
ros2 run teleop_twist_keyboard teleop_twist_keyboard # o conducir con el teclado (no a la vez)
rviz2 --ros-args -p use_sim_time:=true               # Fixed Frame: odom; añadir LaserScan en /scan
ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist "{}"  # parar: Gazebo mantiene la última orden
python3 -m pytest src/diffbot/test
```

Ajustar sin tocar código: `ros2 run diffbot avoid --ros-args -p stop_distance:=0.8 -p speed:=0.1`

| Topic | Tipo | Quién publica |
|---|---|---|
| `/cmd_vel` | `geometry_msgs/Twist` | `avoid` o teleop |
| `/scan` | `sensor_msgs/LaserScan` | lidar |
| `/odom`, `/tf` | `nav_msgs/Odometry`, TF `odom → base_link` | ruedas |

## Hacer un mapa (SLAM)

Con `sim.launch.py` en marcha, en otras terminales:

```bash
ros2 launch diffbot slam.launch.py                    # slam_toolbox + RViz
ros2 run diffbot avoid                                # o teleop: recorre la sala
ros2 run nav2_map_server map_saver_cli -f ~/mapa      # guarda mapa.pgm y mapa.yaml
```

Los parámetros están en `config/slam.yaml`. En el robot real: `use_sim_time:=false`.

## Dónde tocar

- `urdf/diffbot.urdf.xacro`: las medidas son inventadas, pon las de tu robot.
- `diffbot/avoid.py`: nodo de ejemplo. Para añadir otro, créalo al lado, regístralo en
  `console_scripts` de `setup.py` y vuelve a compilar.
- `launch/sim.launch.py`: qué se arranca y qué topics cruzan entre Gazebo y ROS.

En el robot real, los drivers del lidar y de los motores sustituyen a Gazebo usando los mismos
topics. El de motores debe parar si deja de recibir `/cmd_vel`.
