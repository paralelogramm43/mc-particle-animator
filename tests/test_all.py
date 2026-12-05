"""Автотесты для MC Particle Studio 26.3 (валидация SNBT 26.3, Animator v2, Timeline, CLI, Preview)."""

import json
import os
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import animator
import easing as ease
import mcgen as g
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


def test_263_particle_specs():
    # 1. dust & dust_color_transition scale range 0.01..4.0
    assert g.check_spec(dust.spec("#B14BFF", 1.2)) == []
    assert g.check_spec(dust_transition.spec("#B14BFF", "#25F4EE", 0.5)) == []
    assert g.check_spec("dust{color:[1.0,0.0,0.0],scale:5.0}") != []  # > 4.0 invalid
    assert g.check_spec("dust{color:[1.0,0.0,0.0]}") != []            # missing scale invalid

    # 2. tinted_leaves MUST output 4 floats [r,g,b,a] in 26.3
    tl_spec = tinted_leaves.spec("#22CC44")
    assert tl_spec.count(",") == 3, "tinted_leaves must have 4 floats: " + tl_spec
    assert g.check_spec(tl_spec) == []
    assert g.check_spec("tinted_leaves{color:[0.2,0.8,0.1]}") != []   # 3 floats must FAIL!

    # 3. block auto-parses id[props] into {Name,Properties}
    bs = block.spec("minecraft:oak_log[axis=x,waterlogged=false]")
    assert bs == 'block{block_state:{Name:"minecraft:oak_log",Properties:{axis:"x",waterlogged:"false"}}}'
    assert g.check_spec(bs) == []
    assert g.check_spec('block{block_state:"minecraft:stone"}') == []
    assert g.check_spec('block{block_state:"minecraft:oak_log[axis=x]"}') != []  # invalid raw [props] string

    # 4. item with dict components
    it_spec = item.spec({"id": "minecraft:diamond_sword", "count": 1, "components": {"minecraft:enchantment_glint_override": True}})
    assert g.check_spec(it_spec) == []

    # 5. flash & entity_effect
    assert g.check_spec(flash.spec("#FFAA00")) == []
    assert g.check_spec(entity_effect.spec((1.0, 0.2, 0.5, 0.4))) == []
    assert g.check_spec("flash") != []  # flash requires color since 1.21.9+

    # 6. trail duration >= 1
    assert g.check_spec(trail.spec("#FF0000", [1, 64, 2], duration=15)) == []
    assert g.check_spec("trail{target:[0.0,0.0,0.0],color:16711680,duration:0}") != []

    # 7. vibration block & entity
    assert g.check_spec(vibration.spec([10, 64, -5], arrival_ticks=12)) == []
    assert g.check_spec(vibration.spec(None, arrival_ticks=10, entity_uuid=[1, 2, 3, 4], y_offset=1.2)) == []

    # 8. sculk
    assert g.check_spec(sculk.charge_spec(0.75)) == []
    assert g.check_spec(sculk.shriek_spec(5)) == []

    # 9. spell (1.21.9+ / 26.3)
    assert g.check_spec(spell.effect_spec("#9333EA", power=0.8)) == []
    assert g.check_spec(spell.effect_spec("#00FFAA", power=1.5, instant=True)) == []
    assert g.check_spec(spell.dragon_breath_spec(1.4)) == []
    assert g.check_spec("dragon_breath") == []  # optional body

    # 10. simple + 26.1+ particles
    assert simple.spec("pause_mob_growth", strict=True) == "minecraft:pause_mob_growth"
    assert simple.spec("reset_mob_growth", strict=True) == "minecraft:reset_mob_growth"


def test_geometry_and_easing():
    pts_a = g.star(5, r_outer=1.5, r_inner=0.6)
    pts_b = g.vortex(40, r0=0.2, r1=1.5, height=2.5, arms=2)
    morphed = g.morph(pts_a, pts_b, 0.5)
    assert len(morphed) == max(len(pts_a), len(pts_b))
    assert len(g.lightning((0, 0, 0), (0, 5, 0), segments=6, seed=42)) > 6
    assert len(g.cube_edges(2.0, points_per_edge=4)) == 48
    assert len(g.bezier((0, 0, 0), (1, 2, 0), (2, 0, 0), n=10)) == 10
    for name, fn in ease.ALL.items():
        v = fn(0.5)
        assert isinstance(v, float), name


def test_animator_v2_and_timeline():
    with tempfile.TemporaryDirectory() as tmp:
        pack = g.Pack("test_ns", tmp)
        pack.write_pack_mcmeta()

        # Check pack.mcmeta is 26.3 (121.0)
        meta = json.loads((pathlib.Path(tmp) / "pack.mcmeta").read_text(encoding="utf-8"))
        assert meta["pack"]["min_format"] == [121, 0]
        assert meta["pack"]["max_format"] == [121, 0]

        # Build a 20-frame Timeline (triggers O(log N) binary dispatch!)
        tl = Timeline(pack, "vfx/nova", frames=20, fps=20, mode="once", force=True)
        tl.sound(0, "minecraft:entity.warden.sonic_boom", volume=0.8, pitch=1.2)
        tl.layer("ring", lambda t: g.circle(16, r=0.5 + 2.0 * t), lambda t, i, n: dust.spec("#25F4EE", 1.0))
        anim = tl.build()

        info = anim.info()
        assert info["binary_search"] is True
        assert info["auto_stop_tick"] is True
        assert info["mode"] == "once"

        # Verify self-stopping tick loop (no unconditional schedule!)
        tick_text = pathlib.Path(pack.path_of("vfx/nova/tick")).read_text(encoding="utf-8")
        assert "execute if entity @e[tag=" in tick_text
        assert "schedule function test_ns:vfx/nova/tick 1t replace" in tick_text

        # Verify play_at marker and auto-kill in stop
        play_at_text = pathlib.Path(pack.path_of("vfx/nova/play_at")).read_text(encoding="utf-8")
        stop_text = pathlib.Path(pack.path_of("vfx/nova/stop")).read_text(encoding="utf-8")
        assert "summon minecraft:marker" in play_at_text
        assert "run kill @s" in stop_text

        # Verify binary dispatch folder created
        d_dir = pathlib.Path(tmp) / "data" / "test_ns" / "function" / "vfx" / "nova" / "_d"
        assert d_dir.is_dir() and len(list(d_dir.glob("*.mcfunction"))) >= 2

        # Verify two concurrent animations get distinct objectives
        f1 = [pack.fn("vfx/a_1", wrap_execute=False)]
        f2 = [pack.fn("vfx/b_1", wrap_execute=False)]
        a1 = animator.Animator(pack, "vfx/a", f1, fps=10, mode="loop")
        a2 = animator.Animator(pack, "vfx/b", f2, fps=10, mode="pingpong")
        assert a1.objective != a2.objective


def test_cli_build_examples_and_preview():
    with tempfile.TemporaryDirectory() as tmp:
        out_dp = os.path.join(tmp, "dp")
        prev_html = os.path.join(tmp, "preview.html")
        cmd = [
            sys.executable,
            str(ROOT / "build.py"),
            "--casts-dir", str(ROOT / "examples"),
            "--out", out_dp,
            "--init-pack",
            "--inspect",
            "--json",
            "--preview", prev_html,
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, check=True)
        data = json.loads(res.stdout)
        assert data["ok"] is True, data
        assert data["pack_format"] == [121, 0]
        assert data["problems"] == []
        assert data["total_functions"] > 30
        assert os.path.isfile(prev_html)
        assert os.path.isfile(os.path.join(out_dp, "pack.mcmeta"))


if __name__ == "__main__":
    test_263_particle_specs()
    test_geometry_and_easing()
    test_animator_v2_and_timeline()
    test_cli_build_examples_and_preview()
    print("ALL TESTS PASSED (Minecraft 26.3 / pack_format 121.0)")
