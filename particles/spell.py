"""spell: частицы 1.21.9+ / 26.3 с параметрами power и color.

Поддерживает:
- effect{color:[r,g,b],power:1.0}
- instant_effect{color:[r,g,b],power:1.0}
- dragon_breath{power:1.0}
"""

import mcgen as g

NAME = "spell"


def effect_spec(c="#FFFFFF", power=1.0, instant=False):
    """effect / instant_effect с опциональным цветом RGB и мощностью power."""
    r, gg, b = g.color(c)
    p = float(power)
    if p <= 0:
        raise ValueError("spell: power должен быть > 0")
    pid = "instant_effect" if instant else "effect"
    return (pid + "{color:[" + g.snbt_float(r) + "," + g.snbt_float(gg) + "," +
            g.snbt_float(b) + "],power:" + g.snbt_float(p) + "}")


def dragon_breath_spec(power=1.0):
    """dragon_breath{power:<float>} (множитель начальной скорости)."""
    p = float(power)
    if p <= 0:
        raise ValueError("dragon_breath: power должен быть > 0")
    return "dragon_breath{power:" + g.snbt_float(p) + "}"


def effect_field(f, points, c="#FFFFFF", power=1.0, instant=False, local=False, every=1, force=False):
    s = effect_spec(c, power=power, instant=instant)
    for i, p in enumerate(points):
        if every > 1 and i % every:
            continue
        f.particle(s, p, local=local, force=force)
    return f


def dragon_breath_field(f, points, power=1.0, local=False, every=1, force=False):
    s = dragon_breath_spec(power=power)
    for i, p in enumerate(points):
        if every > 1 and i % every:
            continue
        f.particle(s, p, local=local, force=force)
    return f
