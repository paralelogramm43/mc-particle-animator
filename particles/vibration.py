"""vibration: волна скалк-сенсора к блоку или сущности (Minecraft 26.3).

  vibration{destination:{type:"block",pos:[x,y,z]},arrival_in_ticks:<ticks>=1+}
  vibration{destination:{type:"entity",source:[I;a,b,c,d],y_offset:1.0},arrival_in_ticks:<ticks>=1+}
"""

import mcgen as g

NAME = "vibration"


def destination_block(pos):
    if len(pos) != 3:
        raise ValueError("vibration: pos из 3 координат")
    return '{type:"block",pos:[' + ",".join(str(int(round(x))) for x in pos) + "]}"


def destination_entity(uuid_ints, y_offset=0.0):
    if len(uuid_ints) != 4:
        raise ValueError("vibration: uuid_ints должен содержать 4 int32")
    arr = "[I;" + ",".join(str(int(v)) for v in uuid_ints) + "]"
    return '{type:"entity",source:' + arr + ",y_offset:" + g.snbt_float(y_offset) + "}"


# Совместимость со старым именем
destination = destination_block


def spec(pos, arrival_ticks=20, entity_uuid=None, y_offset=0.0):
    ticks = int(arrival_ticks)
    if ticks < 1:
        raise ValueError("vibration: arrival_ticks должен быть >= 1")
    dest = destination_entity(entity_uuid, y_offset=y_offset) if entity_uuid is not None else destination_block(pos)
    return "vibration{destination:" + dest + ",arrival_in_ticks:" + str(ticks) + "}"


def field(f, points, pos, arrival_ticks=20, local=False, every=1, force=False):
    s = spec(pos, arrival_ticks)
    for i, p in enumerate(points):
        if every > 1 and i % every:
            continue
        f.particle(s, p, local=local, force=force)
    return f
