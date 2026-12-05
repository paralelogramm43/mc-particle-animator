"""sculk: заряд (sculk_charge) и крик (shriek) скалк-блока (Minecraft 26.3)."""

import mcgen as g

NAME = "sculk"


def charge_spec(roll=0.0):
    """sculk_charge{roll:<радианы>}."""
    return "sculk_charge{roll:" + g.snbt_float(roll) + "}"


def shriek_spec(delay=0):
    """shriek{delay:<тики>=0+}."""
    d = int(delay)
    if d < 0:
        raise ValueError("shriek: delay должен быть >= 0")
    return "shriek{delay:" + str(d) + "}"


def charge_field(f, points, roll=0.0, local=False, every=1, force=False):
    s = charge_spec(roll)
    for i, p in enumerate(points):
        if every > 1 and i % every:
            continue
        f.particle(s, p, local=local, force=force)
    return f


def shriek_field(f, points, delay=0, local=False, every=1, force=False):
    s = shriek_spec(delay)
    for i, p in enumerate(points):
        if every > 1 and i % every:
            continue
        f.particle(s, p, local=local, force=force)
    return f
