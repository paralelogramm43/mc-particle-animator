"""dust_color_transition - пыль, перетекающая из цвета в цвет (Minecraft 26.3).

26.3: dust_color_transition{from_color:[r,g,b],to_color:[r,g,b],scale:s}
Важно в 26.3: scale обязателен и должен быть в [0.01, 4.0].
До 1.20.5 (--legacy): dust_color_transition r g b s r2 g2 b2
"""

import mcgen as g

NAME = "dust_color_transition"


def spec(c_from, c_to, scale=1.0):
    a = g.color(c_from)
    b = g.color(c_to)
    s = float(scale)
    if not (0.01 <= s <= 4.0):
        raise ValueError("dust_color_transition: scale в 26.3 должен быть в [0.01, 4.0], получено " + str(scale))
    if g.SYNTAX == "legacy":
        vals = (a[0], a[1], a[2], s, b[0], b[1], b[2])
        return "dust_color_transition " + " ".join(g.num(v) for v in vals)
    return ("dust_color_transition{from_color:[" + g.snbt_float(a[0]) + "," + g.snbt_float(a[1]) +
            "," + g.snbt_float(a[2]) + "],to_color:[" + g.snbt_float(b[0]) + "," +
            g.snbt_float(b[1]) + "," + g.snbt_float(b[2]) + "],scale:" + g.snbt_float(s) + "}")


def field(f, points, c_from, c_to, scale=1.0, local=False, every=1, force=False):
    s = spec(c_from, c_to, scale)
    for i, p in enumerate(points):
        if every > 1 and i % every:
            continue
        f.particle(s, p, local=local, force=force)
    return f


def flow(f, points, colors, scale=1.0, local=False, every=1, offset=0, force=False):
    if len(colors) < 2:
        raise ValueError("flow() нужно минимум 2 цвета")
    n = len(colors)
    for i, p in enumerate(points):
        if every > 1 and i % every:
            continue
        k = (i + offset) % n
        f.particle(spec(colors[k], colors[(k + 1) % n], scale), p, local=local, force=force)
    return f


def animate(pack, base, points, colors, frames=8, scale=1.0, local=False, every=1, force=False):
    """Кадры: пара цветов сдвигается по списку colors."""
    fs = []
    for k in range(frames):
        f = pack.fn(base + "_" + str(k + 1), wrap_execute=False)
        flow(f, points, colors, scale=scale, local=local, every=every, offset=k, force=force)
        fs.append(f)
    return fs
