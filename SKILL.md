---
name: mc-particle-animator
description: Create, edit, validate, and preview Minecraft Java Edition 26.3 particle animations and VFX casts in Python using Timeline, Animator v2, easing, 3D geometry, and build.py. Use when adding a spell, aura, boss attack, portal, or beam to an existing 26.3 datapack, or when creating a new particle datapack.
---

# MC Particle Animator Skill (Minecraft 26.3)

Work from the repository root. Follow this workflow whenever the user asks to create, modify,
debug, or optimize a Minecraft 26.3 particle effect or animation.

There are two modes. Pick one before writing code:

- **Add to an existing datapack (normal case)**: the user already has a 26.3 pack and wants a new
  FX effect inside it. Write into that pack additively; never rebuild or clean the whole pack.
- **Create a new datapack (rare)**: there is no target pack yet, or the user explicitly wants a
  standalone pack.

## Step 1: Plan the Effect Structure

Decide these 6 parameters before writing code:

1. **Target**: path to an existing datapack, or a new pack. For an existing pack, inspect its
   `pack.mcmeta` and `data/` first; use its namespace and an unused base path.
2. **Namespace & path**: `NS = "<namespace>"` and base path like `"vfx/<effect_name>"`.
3. **Playback mode**:
   - `"once"` — spells, bursts, slashes, impacts (auto-stops and auto-kills the `play_at` marker).
   - `"loop"` — auras, halos, portals, ambient rings.
   - `"repeat"` (`repeats=N`) — pulsed buffs or multi-wave casts.
   - `"pingpong"` — breathing orbs, oscillating runes.
4. **Coordinate space**:
   - `local=False` (`~`) — world-aligned rings, spheres, domes, vortexes, ground runes.
   - `local=True` (`^`) — view-aligned beams, cones, shields, sword slashes in front of the caster's eyes.
5. **Visibility**: set `force=True` for combat, boss, or cinematic VFX (visible up to 512 blocks).
6. **Budget**: keep peak particles per tick `<= 500` (check with `--inspect --json`).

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

### Adding to an existing pack

Build directly into the existing pack root, without `--init-pack` and without `--clean`:

```bash
python build.py --out <existing_datapack_path> --only <name> --inspect --json
```

`--clean` would delete every mcgen-generated file in that pack, including other effects. Never use
it for a shared pack. `--init-pack` is unnecessary when `pack.mcmeta` already exists. Add
`--preview preview.html` only if the user wants a preview file outside the pack.

### Creating a new pack

```bash
python build.py --out <new_pack_path> --init-pack --clean --only <name> --inspect --json --preview preview.html
```

Verify in both modes:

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
3. For an existing pack, the exact hook to add to their item/ability/advancement function, e.g.
   `/execute as @p at @s run function fx:vfx/<effect>/play_at`. State clearly that the generator
   adds the effect files but does not edit their existing trigger logic.
4. Frame count, FPS, duration, peak particles/tick, and preview path.

`play_at` captures the caster's eye position and yaw/pitch in an invisible marker; the animation no
longer follows the caster's view. Use `play` when the effect should track the entity.

## Rules

- Never hand-write long `.mcfunction` files; author Python casts.
- Never edit generated files under `data/`; they are overwritten by the compiler.
- When adding to an existing pack, never use `--clean`; it wipes other generated effects.
- Do not overwrite the user's `pack.mcmeta`, `load`/`tick` tags, or unrelated functions.
- Use `particles.*` helpers instead of raw SNBT.
- Use deterministic `g.jitter(..., seed=...)` rather than `random`.
- Keep peak `<= 500` particles per tick per cast.
- Run `python tests/test_all.py` when changing compiler internals.