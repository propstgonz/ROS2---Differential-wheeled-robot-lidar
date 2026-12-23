# Robot diferencial con lidar (ROS 2)

Simulación de un robot de dos ruedas motrices con lidar: conducirlo con el teclado, que esquive
obstáculos solo y que haga un mapa de la sala (SLAM).

ROS 2 **Lyrical** · Ubuntu **26.04** (nativo o WSL) · Gazebo · slam_toolbox

Estado: funciona en simulación. Las medidas del robot son de ejemplo y todavía no hay drivers para
hardware real.

## Instalar

```bash
git clone https://github.com/propstgonz/ROS2---Differential-wheeled-robot-lidar.git ~/ros2_ws
~/ros2_ws/install.sh
```

Instala ROS 2, las dependencias y compila. Pide la contraseña de `sudo` y se puede repetir sin
problema. Al terminar, **abre una terminal nueva**.

Clona dentro de Linux, no en una carpeta de Google Drive: WSL no ve esa unidad y Docker la monta vacía.

## Usar

### Conducir

```bash
~/ros2_ws/sim.sh
```

Abre Gazebo y convierte la terminal en el mando. Ctrl+C cierra las dos cosas.

| Tecla | Acción |
|---|---|
| `i` / `,` | avanzar / retroceder |
| `j` / `l` | girar a la izquierda / derecha |
| `k` | parar |
| `z` / `q` | bajar / subir la velocidad |

El robot mantiene la última orden: si no pulsas `k`, sigue.

### Esquivar obstáculos

Cada comando en su terminal:

```bash
ros2 launch diffbot sim.launch.py
ros2 run diffbot avoid
```

### Hacer un mapa

Con la simulación abierta y el robot moviéndose (teclado o `avoid`, no los dos a la vez):

```bash
ros2 launch diffbot slam.launch.py
```

Se abre RViz con el mapa creciendo. Para guardarlo, sin cerrar lo anterior:

```bash
ros2 run nav2_map_server map_saver_cli -f ~/mapa    # crea mapa.pgm y mapa.yaml
```

## Qué hay en el repo

```
install.sh                  instala y compila
sim.sh                      simulador + teclado
docs/desarrollo.md          cómo funciona y cómo ampliarlo
src/diffbot/
├── diffbot/avoid.py        nodo que esquiva obstáculos
├── launch/sim.launch.py    Gazebo, robot y puente con ROS
├── launch/slam.launch.py   slam_toolbox y RViz
├── urdf/                   modelo del robot
├── worlds/room.sdf         sala de 6 × 6 m con dos cajas
├── config/                 parámetros de SLAM y vista de RViz
└── test/                   test de la lógica de avoid
```

Para entender el código o añadir cosas, sigue en [docs/desarrollo.md](docs/desarrollo.md).
