# Guía de desarrollo

- [Cómo funciona](#cómo-funciona)
- [El día a día](#el-día-a-día)
- [Crear un nodo](#crear-un-nodo)
- [Parámetros](#parámetros)
- [Cambiar el robot o la sala](#cambiar-el-robot-o-la-sala)
- [Pasar al robot real](#pasar-al-robot-real)
- [Problemas frecuentes](#problemas-frecuentes)

## Cómo funciona

En ROS 2 cada programa es un **nodo**, y los nodos se comunican publicando y leyendo **topics**.

```mermaid
flowchart LR
    G[Gazebo] -- /scan --> A[avoid]
    A -- /cmd_vel --> G
    T[teclado] -- /cmd_vel --> G
    G -- /scan, /tf --> S[slam_toolbox]
    S -- /map, /tf --> R[RViz]
```

| Topic | Tipo | Contenido |
|---|---|---|
| `/cmd_vel` | `geometry_msgs/Twist` | velocidad pedida: `linear.x` (m/s) y `angular.z` (rad/s, positivo = izquierda) |
| `/scan` | `sensor_msgs/LaserScan` | 360 distancias por vuelta, 10 veces por segundo |
| `/odom` | `nav_msgs/Odometry` | posición calculada por el giro de las ruedas |
| `/map` | `nav_msgs/OccupancyGrid` | mapa de slam_toolbox |
| `/tf` | `tf2_msgs/TFMessage` | posición de cada parte respecto a las demás |

Las posiciones forman una cadena, `map → odom → base_link → lidar_link`:

- `odom → base_link`: lo que dicen las ruedas. Suave, pero acumula error.
- `map → odom`: la corrección que calcula SLAM comparando el lidar con el mapa.
- `base_link → lidar_link`: dónde está montado el lidar. Sale del URDF.

`base_link` está en el centro del eje de las ruedas, con x hacia delante.

## El día a día

```bash
cd ~/ros2_ws
colcon build --symlink-install         # compilar
python3 -m pytest src/diffbot/test     # tests
```

Con `--symlink-install`, al cambiar un archivo que ya existe basta con reiniciar el nodo o el launch.
Hay que compilar al **añadir** archivos o tocar `setup.py`.

Para ver qué está pasando:

```bash
ros2 topic list                        # topics activos
ros2 topic echo /odom                  # ver mensajes
ros2 topic hz /scan                    # frecuencia
ros2 topic info /cmd_vel               # cuántos publican y leen
ros2 run rqt_graph rqt_graph           # dibujo de nodos y topics
ros2 run tf2_ros tf2_echo map base_link
```

Parar el robot a mano:

```bash
ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist "{}"
```

## Crear un nodo

Ejemplo: un nodo que avisa de la distancia al obstáculo más cercano.

1. Crea `src/diffbot/diffbot/nearest.py`:

   ```python
   import rclpy
   from rclpy.executors import ExternalShutdownException
   from rclpy.node import Node
   from rclpy.qos import qos_profile_sensor_data
   from sensor_msgs.msg import LaserScan


   class Nearest(Node):
       def __init__(self):
           super().__init__('nearest')
           self.create_subscription(LaserScan, 'scan', self.on_scan, qos_profile_sensor_data)

       def on_scan(self, scan):
           valid = [r for r in scan.ranges if scan.range_min <= r <= scan.range_max]
           if valid:
               self.get_logger().info(f'{min(valid):.2f} m', throttle_duration_sec=1.0)


   def main():
       try:
           with rclpy.init():
               rclpy.spin(Nearest())
       except (KeyboardInterrupt, ExternalShutdownException):
           pass
   ```

2. Regístralo en `src/diffbot/setup.py`:

   ```python
   entry_points={'console_scripts': [
       'avoid = diffbot.avoid:main',
       'nearest = diffbot.nearest:main',
   ]},
   ```

3. Compila y, con la simulación abierta, ejecútalo:

   ```bash
   colcon build --symlink-install
   ros2 run diffbot nearest
   ```

Si el nodo toma decisiones, sepáralas en una función sin ROS, como `decide` en `avoid.py`: así se
prueba sin arrancar el simulador.

## Parámetros

De `avoid`:

| Parámetro | Por defecto | Qué hace |
|---|---|---|
| `stop_distance` | 0.5 | distancia (m) a la que deja de avanzar y gira |
| `speed` | 0.2 | velocidad de avance (m/s) |
| `turn_speed` | 0.8 | velocidad de giro (rad/s) |

```bash
ros2 run diffbot avoid --ros-args -p stop_distance:=0.8    # al arrancar
ros2 param set /avoid speed 0.4                            # en marcha
```

Usa siempre decimales (`1.0`, no `1`): si no, ROS lo rechaza por el tipo.

De los launch:

| Launch | Argumento | Por defecto | Qué hace |
|---|---|---|---|
| `sim.launch.py` | `headless` | `false` | `true` arranca Gazebo sin ventana |
| `slam.launch.py` | `rviz` | `true` | `false` no abre RViz |
| `slam.launch.py` | `use_sim_time` | `true` | `false` en el robot real |

Los de SLAM están en `config/slam.yaml`. Los que más se notan son `resolution` (metros por celda)
y `minimum_travel_distance` (cuánto avanza entre un barrido y el siguiente).

## Cambiar el robot o la sala

**Robot:** las medidas están al principio de `urdf/diffbot.urdf.xacro`. Mide bien `wheel_radius` y
`wheel_separation`, porque la odometría depende de ellas:

- Si en recto recorre una distancia distinta de la que dice `/odom`, ajusta `wheel_radius`.
- Si gira un ángulo distinto del que dice `/odom`, ajusta `wheel_separation`.

**Lidar:** el alcance está en el URDF y también en `config/slam.yaml`. Cambia los dos.

**Sala:** cada pared o caja es un `<model>` en `worlds/room.sdf`. Copia uno y cambia el nombre,
`<pose>` y los dos `<size>`.

## Pasar al robot real

`avoid` y SLAM no saben si hablan con Gazebo o con un robot. Falta escribir un launch que
sustituya a `sim.launch.py` y arranque:

| Pieza | Debe |
|---|---|
| Driver del lidar | publicar `/scan` con `frame_id: lidar_link` y el ángulo 0 hacia delante |
| Driver de motores | leer `/cmd_vel`; publicar `/odom`, la TF `odom → base_link` y `/joint_states` |
| `robot_state_publisher` | publicar el URDF, sin `use_sim_time` |

El driver de motores **debe parar si deja de recibir `/cmd_vel`** (por ejemplo, tras 0.5 s).
`avoid` no envía una parada al cerrarse, ni tampoco si se corta el lidar.

SLAM se lanza con `use_sim_time:=false`.

## Problemas frecuentes

| Síntoma | Solución |
|---|---|
| `Package 'diffbot' not found` | Abre una terminal nueva o ejecuta `source ~/ros2_ws/install/setup.bash` |
| `package 'slam_toolbox' not found` | Ejecuta `~/ros2_ws/install.sh` |
| Un archivo nuevo no aparece | Compila: `colcon build --symlink-install` |
| Gazebo o RViz en negro, o se cierran (WSL) | Pon `LIBGL_ALWAYS_SOFTWARE=1` delante del comando |
| El robot va a tirones | Dos nodos publican en `/cmd_vel`. Compruébalo con `ros2 topic info /cmd_vel` |
| El robot no para al cerrar un nodo | Es normal en Gazebo: publica una parada a mano |
| `sim.sh` dice que no arranca | Mira `/tmp/diffbot_sim.log` |
| RViz muestra un error de `indexed_8bit_image` | Se puede ignorar si el mapa se dibuja |
