"""tinted_leaves: падающие листья заданного цвета (Minecraft 1.21.5 - 26.3).

ВАЖНО в Minecraft 26.3:
  tinted_leaves требует color как список из 4 чисел [r,g,b,a] (или упакованный int ARGB)!
  Пример: tinted_leaves{color:[0.2,0.8,0.1,1.0]}
"""

import mcgen as g

NAME = "tinted_leaves"


def spec(c, alpha=1.0):
    r, gg, b, a = g.rgba(c, alpha=alpha)
    return ("tinted_leaves{color:[" + g.snbt_float(r) + "," + g.snbt_float(gg) + "," +
            g.snbt_float(b) + "," + g.snbt_float(a) + "]}")


def field(f, points, c, alpha=1.0, local=False, every=1, force=False):
    s = spec(c, alpha=alpha)
    for i, p in enumerate(points):
        if every > 1 and i % every:
            continue
        f.particle(s, p, local=local, force=force)
    return f


def animate(pack, base, points, colors, frames=None, local=False, every=1, force=False):
    frames = len(colors) if frames is None else frames
    fs = []
    for k in range(frames):
        f = pack.fn(base + "_" + str(k + 1), wrap_execute=False)
        field(f, points, colors[k % len(colors)], local=local, every=every, force=force)
        fs.append(f)
    return fs
