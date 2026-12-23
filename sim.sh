#!/usr/bin/env bash
# Simulador + control por teclado en una sola terminal. Ctrl+C cierra los dos.
# Los argumentos pasan al simulador: ./sim.sh headless:=true
set -m  # el simulador va en su propio grupo: Ctrl+C llega al teclado y aqui se cierra el resto
cd "$(dirname "$(readlink -f "$0")")"
. install/setup.bash || { echo "Falta compilar: ejecuta ./install.sh"; exit 1; }

LOG=/tmp/diffbot_sim.log
ros2 launch diffbot sim.launch.py "$@" >"$LOG" 2>&1 </dev/null &
SIM=$!
trap 'echo "Cerrando el simulador..."; kill -INT -- -$SIM 2>/dev/null; wait $SIM 2>/dev/null' EXIT

echo "Arrancando el simulador..."
if ! timeout 60 ros2 topic echo --once /odom nav_msgs/msg/Odometry >/dev/null 2>&1; then
  echo "El simulador no arranca. Final de $LOG:"
  tail -20 "$LOG"
  exit 1
fi
ros2 run teleop_twist_keyboard teleop_twist_keyboard
