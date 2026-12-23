import math

from diffbot.avoid import decide


def run(start=-180, **obstacles):
    """Scan de 360 grados, uno por grado; obstacles: d<grado>/m<grado> = distancia."""
    ranges = [math.inf] * 360
    for key, dist in obstacles.items():
        deg = int(key[1:]) * (-1 if key[0] == 'm' else 1)
        ranges[(deg - start) % 360] = dist
    return decide(ranges, math.radians(start), math.radians(1), 0.1, 0.5, 0.2, 0.8)


def test_decide():
    assert run() == (0.2, 0.0)
    assert run(d180=0.2) == (0.2, 0.0)  # obstaculo detras: se ignora
    assert run(d10=0.3) == (0.0, -0.8)  # delante-izquierda: gira a la derecha
    assert run(m10=0.3) == (0.0, 0.8)
    assert run(start=0, m10=0.3) == (0.0, 0.8)  # scan 0..2pi
    assert run(d0=0.0) == (0.2, 0.0)  # lectura invalida
    assert decide([math.nan] * 360, -math.pi, math.radians(1), 0.1, 0.5, 0.2, 0.8) == (0.0, 0.0)
