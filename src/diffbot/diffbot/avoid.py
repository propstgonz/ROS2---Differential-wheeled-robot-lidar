"""Avanza y gira hacia el lado mas despejado: /scan -> /cmd_vel."""
import math

import rclpy
from geometry_msgs.msg import Twist
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import LaserScan

FRONT = math.radians(30)
SIDE = math.radians(90)


def decide(ranges, angle_min, angle_increment, range_min, stop_distance, speed, turn_speed):
    """Devuelve (lineal m/s, angular rad/s). Angulo 0 = delante, positivo = izquierda."""
    front, left, right = [], [], []
    for i, r in enumerate(ranges):
        if math.isnan(r) or r < range_min:  # muchos lidars reales dan 0 si no hay lectura
            continue
        a = angle_min + i * angle_increment
        a = math.atan2(math.sin(a), math.cos(a))  # admite scans 0..2pi y -pi..pi
        if abs(a) <= FRONT:
            front.append(r)
        if 0 < a <= SIDE:
            left.append(r)
        elif -SIDE <= a < 0:
            right.append(r)
    if not front:
        return 0.0, 0.0  # sin datos delante: a ciegas no se avanza
    if min(front) > stop_distance:
        return speed, 0.0
    # ponytail: reactivo y sin memoria, puede oscilar en una esquina; Nav2 si hace falta
    go_left = min(left, default=0.0) >= min(right, default=0.0)
    return 0.0, turn_speed if go_left else -turn_speed


class Avoid(Node):
    def __init__(self):
        super().__init__('avoid')
        for name, value in (('stop_distance', 0.5), ('speed', 0.2), ('turn_speed', 0.8)):
            self.declare_parameter(name, value)
        self.pub = self.create_publisher(Twist, 'cmd_vel', 10)
        self.create_subscription(LaserScan, 'scan', self.on_scan, qos_profile_sensor_data)

    def on_scan(self, scan):
        # Si /scan se corta no se publica nada: el driver de motores real debe
        # parar solo cuando deje de recibir cmd_vel.
        p = {n: self.get_parameter(n).value for n in ('stop_distance', 'speed', 'turn_speed')}
        cmd = Twist()
        cmd.linear.x, cmd.angular.z = decide(
            scan.ranges, scan.angle_min, scan.angle_increment, scan.range_min, **p)
        self.pub.publish(cmd)


def main():
    try:
        with rclpy.init():
            rclpy.spin(Avoid())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
