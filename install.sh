#!/usr/bin/env bash
# Instala ROS 2 Lyrical (Ubuntu 26.04 / WSL), las dependencias, y compila. Se puede repetir.
set -eo pipefail
cd "$(dirname "$(readlink -f "$0")")"
. /etc/os-release
[ "$VERSION_ID" = 26.04 ] || { echo "Hace falta Ubuntu 26.04, esto es $PRETTY_NAME"; exit 1; }

APT="sudo DEBIAN_FRONTEND=noninteractive apt-get install -y"
sudo apt-get update
$APT curl
if ! dpkg -s ros2-apt-source >/dev/null 2>&1; then
  V=$(curl -fs https://api.github.com/repos/ros-infrastructure/ros-apt-source/releases/latest | grep -Po '"tag_name": "\K[^"]+')
  curl -fL -o /tmp/ros2-apt-source.deb "https://github.com/ros-infrastructure/ros-apt-source/releases/download/$V/ros2-apt-source_$V.${VERSION_CODENAME}_all.deb"
  $APT /tmp/ros2-apt-source.deb
  sudo apt-get update
fi
$APT ros-lyrical-desktop ros-dev-tools

. /opt/ros/lyrical/setup.bash
[ -e /etc/ros/rosdep/sources.list.d/20-default.list ] || sudo rosdep init
rosdep update
rosdep install --from-paths src --ignore-src -y
colcon build --symlink-install

LINE="source \"$PWD/install/setup.bash\""
grep -qxF "$LINE" ~/.bashrc || echo "$LINE" >> ~/.bashrc
echo "Listo. Abre una terminal nueva y ejecuta: ros2 launch diffbot sim.launch.py"
