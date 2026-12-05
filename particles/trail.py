"""trail: частица летит к мировым координатам target и оставляет след (Minecraft 26.3).

  trail{target:[x,y,z],color:<RGB int>,duration:<ticks>=1+}
"""

import mcgen as g

NAME = "trail"


def spec(color, target, duration=20):
    if len(target) != 3:
        raise ValueError("trail: target должен быть из 3 координат")
    dur = int(duration)
    if dur < 1:
        raise ValueError("trail: duration в 26.3 должен быть >= 1, получено " + str(duration))
    coords = ",".join(g.snbt_float(x) for x in target)
    return ("trail{target:[" + coords + "],color:" + str(g.rgb_int(color)) +
            ",duration:" + str(dur) + "}")


def field(f, points, color, target, duration=20, local=False, every=1, force=False):
    s = spec(color, target, duration)
    for i, p in enumerate(points):
        if every > 1 and i % every:
            continue
        f.particle(s, p, local=local, force=force)
    return f


def animate(pack, base, points, colors, target, duration=20, frames=None, local=False, every=1, force=False):
    """Смена цвета следа по кадрам, цель одна."""
    frames = len(colors) if frames is None else frames
    fs = []
    for k in range(frames):
        f = pack.fn(base + "_" + str(k + 1), wrap_execute=False)
        field(f, points, colors[k % len(colors)], target, duration, local=local, every=every, force=force)
        fs.append(f)
    return fs
