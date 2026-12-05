"""Демо-каст для Minecraft 26.3: Void Nova (разовый ульт) + Astral Halo (аура).

Чтобы собрать этот пример:
    python build.py --casts-dir examples --out ./out_datapack --init-pack --inspect --preview preview.html

В игре:
    /execute as @p at @s run function demo_vfx:vfx/void_nova/play
    /execute positioned ~ ~ ~ run function demo_vfx:vfx/void_nova/play_at
    /execute as @p at @s run function demo_vfx:vfx/astral_halo/play
    /execute as @p run function demo_vfx:vfx/astral_halo/stop
"""

import math
import easing as ease
import mcgen as g
from particles import dust, dust_transition, flash, simple, spell
from timeline import Timeline

NS = "demo_vfx"


def build(pack):
    # 1) Void Nova: 30 кадров @ 20 FPS (1.5 сек), режим once (авто-стоп + авто-удаление marker)
    nova = Timeline(
        pack,
        "vfx/void_nova",
        frames=30,
        fps=20,
        mode="once",
        force=True,
    )
    nova.sound(0, "minecraft:block.beacon.activate", volume=0.9, pitch=1.6)
    nova.sound(10, "minecraft:entity.warden.sonic_boom", volume=0.8, pitch=1.35)

    # Фаза 1 (0.0..0.38): сжимающаяся двойная спираль зарядки
    nova.layer(
        "charge_helix",
        lambda t: g.rotate_y(
            g.double_helix(32, r=1.8 * (1.0 - 0.7 * ease.in_quad(t)), turns=2.0, height=2.2, h0=0.1),
            deg=240.0 * t,
        ),
        lambda t, i, n: dust.spec(g.mix("#6B21A8", "#25F4EE", t), scale=0.8 + 0.6 * t),
        start=0.0,
        end=0.38,
    )

    # Фаза 2 (0.33..0.44): вспышка ядра (flash 1.21.9+/26.3)
    nova.layer(
        "core_flash",
        lambda t: [(0.0, 1.1, 0.0)],
        lambda t, i, n: flash.spec("#E9B8FF"),
        start=0.33,
        end=0.44,
    )

    # Фаза 3 (0.35..1.0): расходящаяся ударная волна + пентаграмма
    nova.layer(
        "shockwave_ring",
        lambda t: g.circle(48, r=0.5 + 4.0 * ease.out_expo(t), h=0.2 + 0.3 * math.sin(math.pi * t)),
        lambda t, i, n: dust_transition.spec(
            "#B14BFF", "#25F4EE", scale=max(0.15, 2.0 * (1.0 - 0.75 * t))
        ),
        start=0.35,
        end=1.0,
    )

    # Фаза 4 (0.38..0.85): разлетающиеся искры с вектором скорости (count=0)
    nova.layer(
        "sparks",
        lambda t: g.sphere(18, r=0.4 + 0.8 * t),
        lambda t, i, n: simple.spec("end_rod"),
        velocity_fn=lambda t, p, i, n: (p[0] * 0.45, p[1] * 0.45 + 0.15, p[2] * 0.45),
        speed=0.55,
        start=0.38,
        end=0.72,
    )

    # Фаза 5 (0.55..1.0): магический туман 26.3 (effect с color и power)
    nova.layer(
        "void_mist",
        lambda t: g.ring(24, r_inner=1.2, r_outer=3.2 * ease.out_quad(t), h=0.4, rings=2),
        lambda t, i, n: spell.effect_spec("#9333EA", power=0.6),
        start=0.55,
        end=1.0,
    )

    nova.build()

    # 2) Astral Halo: плавный бесконечный цикл над головой (24 кадра @ 10 FPS)
    halo = Timeline(
        pack,
        "vfx/astral_halo",
        frames=24,
        fps=10,
        mode="loop",
        force=True,
    )
    halo.layer(
        "orbit_star",
        lambda t: g.rotate_y(g.star(5, r_outer=1.15, r_inner=0.55, h=2.25, points_per_edge=4), deg=360.0 * t),
        lambda t, i, n: dust.spec(
            g.palette(["#25F4EE", "#B14BFF", "#FF4FD8", "#25F4EE"], (i / float(max(1, n)) + t) % 1.0),
            scale=0.75,
        ),
    )
    halo.layer(
        "halo_ring",
        lambda t: g.circle(24, r=1.25, h=2.25 + 0.08 * math.sin(2 * math.pi * t)),
        lambda t, i, n: dust_transition.spec("#25F4EE", "#B14BFF", scale=0.65),
    )
    halo.build()
