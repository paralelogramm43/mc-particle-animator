"""dust - цветная пыль (Minecraft 26.3 SNBT).

26.3: /particle minecraft:dust{color:[r,g,b],scale:s} ...
Важно в 26.3: scale обязателен и должен быть в диапазоне [0.01, 4.0].
До 1.20.5 (build.py --legacy): /particle minecraft:dust r g b s ...
"""

import mcgen as g

NAME = "dust"


def spec(c, scale=1.0):
    """Спецификация партикла dust в текущем синтаксисе."""
    r, gg, b = g.color(c)
    s = float(scale)
    if not (0.01 <= s <= 4.0):
        raise ValueError("dust: scale в 26.3 должен быть в [0.01, 4.0], получено " + str(scale))
    if g.SYNTAX == "legacy":
        return "dust " + " ".join(g.num(v) for v in (r, gg, b, s))
    return ("dust{color:[" + g.snbt_float(r) + "," + g.snbt_float(gg) + "," + g.snbt_float(b) +
            "],scale:" + g.snbt_float(s) + "}")


def solid(f, points, c, scale=1.0, local=False, every=1, force=False):
    s = spec(c, scale)
    for i, p in enumerate(points):
        if every > 1 and i % every:
            continue
        f.particle(s, p, local=local, force=force)
    return f


def gradient(f, points, c1, c2, scale=1.0, local=False, every=1, ease=None, force=False):
    """Плавный градиент c1 -> c2 вдоль формы."""
    n = len(points)
    for i, p in enumerate(points):
        if every > 1 and i % every:
            continue
        t = i / float(n - 1) if n > 1 else 0.0
        if ease:
            t = ease(t)
        f.particle(spec(g.mix(c1, c2, t), scale), p, local=local, force=force)
    return f


def pingpong(c1, c2, t):
    """Цвет ходит c1 -> c2 -> c1 (бесшовный цикл)."""
    t = t % 1.0
    return g.mix(c1, c2, 1.0 - abs(2.0 * t - 1.0))


def animate(pack, base, points, c1, c2, frames=8, scale=1.0, local=False, every=1, loops=1.0, force=False):
    """Кадры: градиент прокручивается по форме."""
    fs = []
    n = len(points)
    for k in range(frames):
        f = pack.fn(base + "_" + str(k + 1), wrap_execute=False)
        for i, p in enumerate(points):
            if every > 1 and i % every:
                continue
            t = (i / float(max(1, n)) + loops * k / float(max(1, frames))) % 1.0
            f.particle(spec(pingpong(c1, c2, t), scale), p, local=local, force=force)
        fs.append(f)
    return fs
