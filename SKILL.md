---
name: mc-particle-animator
description: Create, edit, validate, and preview Minecraft Java Edition 26.3 particle animations and VFX casts in Python using Timeline, Animator v2, easing, 3D geometry, and build.py. Use whenever building a spell, aura, boss attack, portal, beam, or particle datapack for Minecraft 26.3.
---

# MC Particle Animator Skill (Minecraft 26.3)

Work from the repository root. Follow this workflow whenever the user asks to create, modify,
debug, or optimize a Minecraft 26.3 particle effect or animation.

## Step 1: Plan the Effect Structure

Decide these 5 parameters before writing code:

1. **Namespace & path**: `NS = "<namespace>"` and base path like `"vfx/<effect_name>"`.
2. **Playback mode**:
   - `"once"` — spells, bursts, slashes, impacts (auto-stops and auto-kills the `play_at` marker).
   - `"loop"` — auras, halos, portals, ambient rings.
   - `"repeat"` (`repeats=N`) — pulsed buffs or multi-wave casts.
   - `"pingpong"` — breathing orbs, oscillating runes.
3. **Coordinate space**:
   - `local=False` (`~`) — world-aligned rings, spheres, domes, vortexes, ground runes.
   - `local=True` (`^`) — view-aligned beams, cones, shields, sword slashes in front of the caster's eyes.
4. **Visibility**: set `force=True` for combat, boss, or cinematic VFX (visible up to 512 blocks).
5. **Budget**: keep peak particles per tick `<= 500` (check with `--inspect --json`).

## Step 2: Author the Cast in `casts/<name>.py`

Start from `casts/_template.py` or `examples/demo_void_nova.py`. Use `Timeline` for any
multi-layer or time-evolving effect:

```python
import math
import easing as ease
import mcgen as g
from particles import dust, dust_transition, flash, simple, spell
from timeline import Timeline

NS = "abilities"

def build(pack):
    tl = Timeline(pack, "vfx/my_spell", frames=28, fps=20, mode="once", force=True)
    tl.sound(0, "minecraft:entity.illusioner.cast_spell", volume=0.9, pitch=1.2)
    tl.layer(
        "ring",
        lambda t: g.circle(40, r=0.4 + 3.2 * ease.out_cubic(t), h=0.2),
        lambda t, i, n: dust_transition.spec("#B14BFF", "#25F4EE", max(0.15, 1.8 * (1.0 - 0.7 * t))),
    )
    tl.build()
```

For the full geometry, easing, and particle APIs, read:

- `references/particles-26.3.md` — exact 26.3 SNBT particle rules and modules.
- `references/api-cheatsheet.md` — 3D shapes, transforms, easing, `Timeline`, and Animator v2 options.

## Step 3: Build, Validate, and Inspect

Run the compiler with `--inspect --json` to get machine-readable verification:

```bash
python build.py --out <datapack_path> --init-pack --only <name> --inspect --json --preview preview.html
```

Verify:

- `"ok": true` and `"problems": []`
- `max_particles_per_tick <= 500`; otherwise reduce point counts or stagger layers with `start`/`end`
- `"pack_format": [121, 0]` for Minecraft 26.3

## Step 4: Report to the User

Give the user:

1. Cast file path (`casts/<name>.py`) and output datapack path.
2. Exact in-game commands:
   - Entity-attached: `/execute as @p at @s run function <ns>:<base>/play`
   - Frozen world snapshot: `/execute as @p at @s run function <ns>:<base>/play_at`
   - Stop: `/execute as @p run function <ns>:<base>/stop` (or `stopall`)
3. Frame count, FPS, duration, peak particles/tick, and preview path.

`play_at` captures the caster's eye position and yaw/pitch in an invisible marker; the animation no
longer follows the caster's view. Use `play` when the effect should track the entity.

## Rules

- Never hand-write long `.mcfunction` files; author Python casts.
- Never edit generated files under `data/`; they are overwritten by the compiler.
- Use `particles.*` helpers instead of raw SNBT.
- Use deterministic `g.jitter(..., seed=...)` rather than `random`.
- Keep peak `<= 500` particles per tick per cast.
- Run `python tests/test_all.py` when changing compiler internals.