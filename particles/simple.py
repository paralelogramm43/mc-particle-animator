"""simple: каталог ванильных частиц без обязательных SNBT-параметров (включая 26.1-26.3).

Позволяет безопасно спавнить flame, soul_fire_flame, end_rod, enchant, electric_spark,
cherry_leaves, sonic_boom, gust, pause_mob_growth, reset_mob_growth и др., в том числе
с направленным вектором скорости (velocity=(vx,vy,vz) -> count=0).
"""

NAME = "simple"

KNOWN = frozenset({
    "angry_villager", "ash", "bubble", "bubble_column_up", "bubble_pop",
    "campfire_cosy_smoke", "campfire_signal_smoke", "cherry_leaves", "cloud",
    "composter", "copper_fire_flame", "crimson_spore", "crit", "current_down",
    "damage_indicator", "dolphin", "dragon_breath", "dripping_dripstone_lava",
    "dripping_dripstone_water", "dripping_honey", "dripping_lava",
    "dripping_obsidian_tear", "dripping_water", "dust_plume", "effect",
    "egg_crack", "elder_guardian", "electric_spark", "enchant", "enchanted_hit",
    "end_rod", "explosion", "explosion_emitter", "falling_dripstone_lava",
    "falling_dripstone_water", "falling_honey", "falling_lava", "falling_nectar",
    "falling_obsidian_tear", "falling_spore_blossom", "falling_water", "firefly",
    "firework", "fishing", "flame", "glow", "glow_squid_ink", "gust",
    "gust_emitter_large", "gust_emitter_small", "happy_villager", "heart",
    "infested", "instant_effect", "item_cobweb", "item_slime", "item_snowball",
    "landing_honey", "landing_lava", "landing_obsidian_tear", "large_smoke",
    "lava", "mycelium", "nautilus", "note", "ominous_spawning", "pale_oak_leaves",
    "pause_mob_growth", "poof", "portal", "raid_omen", "rain", "reset_mob_growth",
    "reverse_portal", "scrape", "sculk_charge_pop", "sculk_soul", "small_flame",
    "small_gust", "smoke", "sneeze", "snowflake", "sonic_boom", "soul",
    "soul_fire_flame", "spit", "splash", "spore_blossom_air", "squid_ink",
    "sweep_attack", "totem_of_undying", "trial_omen", "trial_spawner_detection",
    "trial_spawner_detection_ominous", "underwater", "vault_connection",
    "warped_spore", "wax_off", "wax_on", "white_ash", "white_smoke", "witch",
})


def spec(particle_id, strict=False):
    """Нормализовать ID простой частицы (принимает 'flame' или 'minecraft:flame')."""
    pid = str(particle_id).strip()
    base = pid.split(":")[-1]
    if strict and base not in KNOWN:
        raise ValueError("simple: неизвестная ванильная частица: " + pid)
    return pid if ":" in pid else ("minecraft:" + base)


def field(f, points, particle_id, local=False, every=1, count=1, speed=0.0,
          spread=(0.0, 0.0, 0.0), velocity=None, force=False):
    s = spec(particle_id)
    for i, p in enumerate(points):
        if every > 1 and i % every:
            continue
        f.particle(s, p, local=local, count=count, speed=speed,
                   spread=spread, velocity=velocity, force=force)
    return f


def radial_burst(f, points, particle_id, speed=0.25, center=(0.0, 0.0, 0.0),
                 local=False, every=1, force=False):
    """Разлёт частиц от центра (каждая частица получает вектор скорости наружу, count=0)."""
    import math
    s = spec(particle_id)
    cx, cy, cz = center
    for i, p in enumerate(points):
        if every > 1 and i % every:
            continue
        dx, dy, dz = p[0] - cx, p[1] - cy, p[2] - cz
        length = math.sqrt(dx * dx + dy * dy + dz * dz) or 1.0
        vel = (dx / length, dy / length, dz / length)
        f.particle(s, p, local=local, velocity=vel, speed=speed, force=force)
    return f
