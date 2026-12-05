"""easing - функции плавности, интерполяции и волн для процедурных VFX.

Все функции принимают t в [0.0, 1.0] (с автоматическим clamp) и возвращают float.
"""

import math


def clamp01(t):
    t = float(t)
    return 0.0 if t < 0.0 else (1.0 if t > 1.0 else t)


def linear(t):
    return clamp01(t)


def in_quad(t):
    t = clamp01(t)
    return t * t


def out_quad(t):
    t = clamp01(t)
    return 1.0 - (1.0 - t) * (1.0 - t)


def in_out_quad(t):
    t = clamp01(t)
    return 2.0 * t * t if t < 0.5 else 1.0 - ((-2.0 * t + 2.0) ** 2) / 2.0


def in_cubic(t):
    t = clamp01(t)
    return t * t * t


def out_cubic(t):
    t = clamp01(t)
    return 1.0 - ((1.0 - t) ** 3)


def in_out_cubic(t):
    t = clamp01(t)
    return 4.0 * t * t * t if t < 0.5 else 1.0 - ((-2.0 * t + 2.0) ** 3) / 2.0


def in_quart(t):
    t = clamp01(t)
    return t ** 4


def out_quart(t):
    t = clamp01(t)
    return 1.0 - ((1.0 - t) ** 4)


def in_sine(t):
    t = clamp01(t)
    return 1.0 - math.cos((t * math.pi) / 2.0)


def out_sine(t):
    t = clamp01(t)
    return math.sin((t * math.pi) / 2.0)


def in_out_sine(t):
    t = clamp01(t)
    return -(math.cos(math.pi * t) - 1.0) / 2.0


def in_expo(t):
    t = clamp01(t)
    return 0.0 if t <= 0.0 else (2.0 ** (10.0 * t - 10.0))


def out_expo(t):
    t = clamp01(t)
    return 1.0 if t >= 1.0 else (1.0 - (2.0 ** (-10.0 * t)))


def in_out_expo(t):
    t = clamp01(t)
    if t <= 0.0:
        return 0.0
    if t >= 1.0:
        return 1.0
    if t < 0.5:
        return (2.0 ** (20.0 * t - 10.0)) / 2.0
    return (2.0 - (2.0 ** (-20.0 * t + 10.0))) / 2.0


def in_back(t, overshoot=1.70158):
    t = clamp01(t)
    c3 = overshoot + 1.0
    return c3 * t * t * t - overshoot * t * t


def out_back(t, overshoot=1.70158):
    t = clamp01(t)
    c3 = overshoot + 1.0
    return 1.0 + c3 * ((t - 1.0) ** 3) + overshoot * ((t - 1.0) ** 2)


def out_elastic(t):
    t = clamp01(t)
    if t <= 0.0:
        return 0.0
    if t >= 1.0:
        return 1.0
    c4 = (2.0 * math.pi) / 3.0
    return (2.0 ** (-10.0 * t)) * math.sin((t * 10.0 - 0.75) * c4) + 1.0


def out_bounce(t):
    t = clamp01(t)
    n1 = 7.5625
    d1 = 2.75
    if t < 1.0 / d1:
        return n1 * t * t
    if t < 2.0 / d1:
        t -= 1.5 / d1
        return n1 * t * t + 0.75
    if t < 2.5 / d1:
        t -= 2.25 / d1
        return n1 * t * t + 0.9375
    t -= 2.625 / d1
    return n1 * t * t + 0.984375


def smoothstep(t):
    t = clamp01(t)
    return t * t * (3.0 - 2.0 * t)


def smootherstep(t):
    t = clamp01(t)
    return t * t * t * (t * (t * 6.0 - 15.0) + 10.0)


def pingpong(t):
    """Треугольная волна: 0 -> 1 -> 0 за t в [0, 1]."""
    t = float(t) % 1.0
    return 1.0 - abs(2.0 * t - 1.0)


def pulse(t, peak=0.5, width=0.25):
    """Гладкий колокол (0 -> 1 -> 0) с центром peak и шириной width."""
    d = abs(clamp01(t) - peak) / max(1e-6, float(width))
    if d >= 1.0:
        return 0.0
    return 0.5 * (1.0 + math.cos(math.pi * d))


def wave(t, cycles=1.0, phase=0.0):
    """Синусоидальная волна в диапазоне [0.0, 1.0]."""
    return 0.5 + 0.5 * math.sin(2.0 * math.pi * (float(t) * float(cycles) + float(phase)))


def remap(t, t0, t1, ease_fn=linear):
    """Нормализовать локальное время внутри окна [t0, t1] и применить ease_fn."""
    if t1 <= t0:
        return 1.0 if t >= t1 else 0.0
    local_t = (float(t) - float(t0)) / (float(t1) - float(t0))
    return ease_fn(clamp01(local_t))


ALL = {
    "linear": linear,
    "in_quad": in_quad,
    "out_quad": out_quad,
    "in_out_quad": in_out_quad,
    "in_cubic": in_cubic,
    "out_cubic": out_cubic,
    "in_out_cubic": in_out_cubic,
    "in_quart": in_quart,
    "out_quart": out_quart,
    "in_sine": in_sine,
    "out_sine": out_sine,
    "in_out_sine": in_out_sine,
    "in_expo": in_expo,
    "out_expo": out_expo,
    "in_out_expo": in_out_expo,
    "in_back": in_back,
    "out_back": out_back,
    "out_elastic": out_elastic,
    "out_bounce": out_bounce,
    "smoothstep": smoothstep,
    "smootherstep": smootherstep,
    "pingpong": pingpong,
    "pulse": pulse,
    "wave": wave,
}
