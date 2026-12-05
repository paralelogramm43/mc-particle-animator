"""entity_effect: пузырьки эффектов зелья, цвет RGBA [r,g,b,a] (единственный с реальной прозрачностью).

  entity_effect{color:[1.0,0.0,0.0,0.5]}
"""

import mcgen as g

NAME = "entity_effect"


def spec(c, alpha=None):
    r, gg, b, a = g.rgba(c, alpha=alpha)
    return ("entity_effect{color:[" + g.snbt_float(r) + "," + g.snbt_float(gg) + "," +
            g.snbt_float(b) + "," + g.snbt_float(a) + "]}")


def field(f, points, c, alpha=None, local=False, every=1, force=False):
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
