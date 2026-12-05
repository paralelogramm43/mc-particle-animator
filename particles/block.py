"""block-партиклы: блок и его состояние в валидном SNBT Minecraft 26.3.

Типы: block, falling_dust, block_crumble, dust_pillar, block_marker.

ВАЖНО в Minecraft 1.20.5 - 26.3:
  Без свойств: block{block_state:"minecraft:stone"}
  Со свойствами: block{block_state:{Name:"minecraft:oak_log",Properties:{axis:"x"}}}
  (Строка "minecraft:oak_log[axis=x]" НЕ работает в SNBT — этот модуль
   автоматически разбирает её в корректный объект {Name:...,Properties:{...}}!)
"""

NAME = "block"
TYPES = ("block", "falling_dust", "block_crumble", "dust_pillar", "block_marker")


def _parse_block_string(s):
    s = s.strip()
    if not s:
        raise ValueError("block: пустая строка блока")
    if "[" not in s:
        return s, {}
    if not s.endswith("]"):
        raise ValueError("block: некорректный синтаксис свойств: " + s)
    idx = s.index("[")
    name = s[:idx].strip()
    raw_props = s[idx + 1:-1].strip()
    props = {}
    if raw_props:
        for pair in raw_props.split(","):
            if "=" not in pair:
                raise ValueError("block: ожидается key=val в " + s)
            k, v = pair.split("=", 1)
            props[k.strip()] = v.strip()
    return name, props


def state(block):
    """SNBT block_state: строка id, 'id[k=v,...]' или dict {'Name':..,'Properties':{..}}."""
    if isinstance(block, str):
        name, props = _parse_block_string(block)
        if not props:
            return '"' + name + '"'
        s = '{Name:"' + name + '",Properties:{'
        s += ",".join(k + ':"' + str(v) + '"' for k, v in props.items())
        return s + "}}"
    if isinstance(block, dict):
        name = block.get("Name") or block.get("id") or block.get("name")
        if not name:
            raise ValueError("block: нужен Name/id")
        props = block.get("Properties") or block.get("properties") or {}
        if not props:
            return '{Name:"' + str(name) + '"}'
        s = '{Name:"' + str(name) + '",Properties:{'
        s += ",".join(str(k) + ':"' + str(v) + '"' for k, v in props.items())
        return s + "}}"
    raise ValueError("block: строка или dict")


def spec(block, particle="block"):
    if particle not in TYPES:
        raise ValueError("block: неизвестный тип " + particle)
    return particle + "{block_state:" + state(block) + "}"


def field(f, points, block, particle="block", local=False, every=1, force=False):
    s = spec(block, particle)
    for i, p in enumerate(points):
        if every > 1 and i % every:
            continue
        f.particle(s, p, local=local, force=force)
    return f


def animate(pack, base, points, blocks, particle="block", frames=None, local=False, every=1, force=False):
    """Кадры: blocks[k] по кругу (смена блока/состояния)."""
    frames = len(blocks) if frames is None else frames
    fs = []
    for k in range(frames):
        f = pack.fn(base + "_" + str(k + 1), wrap_execute=False)
        field(f, points, blocks[k % len(blocks)], particle=particle, local=local, every=every, force=force)
        fs.append(f)
    return fs
