"""item-партикл: осколки предмета (Minecraft 26.3).

  item{item:"minecraft:apple"}
  item{item:{id:"minecraft:diamond_sword",count:1,components:{"minecraft:enchantment_glint_override":true}}}
"""

import mcgen as g

NAME = "item"


def stack(item):
    """SNBT item: строка id или dict {id, count, components(dict или строка SNBT)}."""
    if isinstance(item, str):
        s = item.strip()
        if not s:
            raise ValueError("item: пустой id")
        return '"' + s + '"'
    if isinstance(item, dict):
        iid = item.get("id") or item.get("Id") or item.get("name")
        if not iid:
            raise ValueError("item: нужен id")
        count = int(item.get("count", 1))
        if count < 1:
            raise ValueError("item: count должен быть >= 1")
        s = '{id:"' + str(iid) + '",count:' + str(count)
        comp = item.get("components")
        if comp:
            if isinstance(comp, dict):
                s += ",components:" + g.snbt_value(comp)
            elif isinstance(comp, str):
                s += ",components:" + comp
            else:
                raise ValueError("item: components должен быть dict или строкой SNBT")
        return s + "}"
    raise ValueError("item: строка или dict")


def spec(item):
    return "item{item:" + stack(item) + "}"


def field(f, points, item, local=False, every=1, force=False):
    s = spec(item)
    for i, p in enumerate(points):
        if every > 1 and i % every:
            continue
        f.particle(s, p, local=local, force=force)
    return f


def animate(pack, base, points, items, frames=None, local=False, every=1, force=False):
    frames = len(items) if frames is None else frames
    fs = []
    for k in range(frames):
        f = pack.fn(base + "_" + str(k + 1), wrap_execute=False)
        field(f, points, items[k % len(items)], local=local, every=every, force=force)
        fs.append(f)
    return fs
