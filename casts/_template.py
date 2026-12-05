"""Скелет каста для Minecraft 26.3. Скопируй в casts/<имя>.py, задай NS и build(pack).

Файлы, начинающиеся с "_", не собираются build.py.
"""

import easing as ease
import mcgen as g
from animator import Animator
from particles import (
    block,
    dust,
    dust_transition,
    entity_effect,
    flash,
    item,
    sculk,
    simple,
    spell,
    tinted_leaves,
    trail,
    vibration,
)
from timeline import Timeline

NS = "abilities"


def build(pack):
    # Способ 1 (рекомендуемый): многослойный Timeline + Animator v2 + 3D-превью
    tl = Timeline(
        pack,
        "ability/example/pulse_ring",
        frames=24,
        fps=20,
        mode="once",      # "loop" | "once" | "repeat" | "pingpong"
        force=True,       # видно до 512 блоков
    )
    tl.sound(0, "minecraft:entity.illusioner.cast_spell", volume=0.9, pitch=1.2)
    tl.layer(
        "shockwave",
        lambda t: g.circle(36, r=0.4 + 2.8 * ease.out_cubic(t), h=0.25),
        lambda t, i, n: dust_transition.spec(
            "#B14BFF", "#25F4EE", scale=max(0.1, 1.5 - 0.9 * t)
        ),
    )
    tl.layer(
        "core_flash",
        lambda t: [(0.0, 1.0, 0.0)],
        lambda t, i, n: flash.spec("#E6A8FF"),
        start=0.0,
        end=0.1,
    )
    tl.build()

    # Способ 2 (классический): ручные кадры + Animator
    # frames = dust.animate(pack, "ability/example/aura", g.circle(24, r=1.2),
    #                       "#B14BFF", "#25F4EE", frames=8, force=True)
    # anim = Animator(pack, "ability/example/aura", frames, fps=8, mode="loop")
    # anim.write()
    # for fr in frames:
    #     pack.write(fr)
