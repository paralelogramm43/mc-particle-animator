---
name: mc-particle-animator
description: Create, edit, validate, and preview Minecraft Java Edition 26.3 particle animations and VFX casts in Python using Timeline, Animator v2, easing, 3D geometry, and build.py. Use when adding a spell, aura, boss attack, portal, or beam to an existing 26.3 datapack, or when creating a new particle datapack.
---

# MC Particle Animator Skill (Minecraft 26.3)

Follow this exact workflow whenever the user asks to create, modify, debug, or optimize a Minecraft 26.3 particle effect or animation.

Pick the mode first:
- **Add to an existing datapack (normal case)**: write into the user's existing 26.3 pack additively. Do not rebuild or clean the whole pack.
- **Create a new datapack (rare)**: only when there is no target pack or the user asks for a standalone pack.

## Step 1: Plan the Effect Structure

Decide these 6 parameters before writing code:
1. **Target**: existing datapack path or a new pack. For an existing pack, inspect `pack.mcmeta` and `data/`; reuse its namespace and choose an unused base path.
2. **Namespace & path**: `NS = "<namespace>"` and base path like `"vfx/<effect_name>"`.
3. **Playback mode**:
   - `"once"` — spells, bursts, slashes, impacts (auto-stops and auto-kills `play_at` marker).
   - `"loop"` — auras, halos, portals, ambient rings.
   - `"repeat"` (`repeats=N`) — pulsed buffs or multi-wave casts.
   - `"pingpong"` — breathing orbs, oscillating runes.
4. **Coordinate space**:
   - `local=False` (`~`) — world-aligned rings, spheres, domes, vortexes, ground runes.
   - `local=True` (`^`) — view-aligned beams, cones, shields, sword slashes in front of the caster's eyes.
5. **Visibility**: Set `force=True` for combat/boss/cinematic VFX (visible up to 512 blocks instead of 32).
6. **Budget**: Keep peak particles per tick `<= 500` (check via `--inspect --json`).

## Step 2: Author the Cast in `casts/<name>.py`

Start from `casts/_template.py` or `examples/demo_void_nova.py`. Always use `Timeline` for multi-layer or time-evolving effects:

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
        lambda t, i, n: dust_transition.spec("#B14BFF", "#25F4EE", scale=max(0.15, 1.8 * (1.0 - 0.7 * t))),
    )
    tl.build()
```

For full geometry, easing, and particle APIs, read:
- `references/particles-26.3.md` — exact 26.3 SNBT particle rules and modules.
- `references/api-cheatsheet.md` — all 3D shapes, transforms, easing curves, `Timeline`, and `Animator` v2 options.

## Step 3: Build, Validate, and Inspect

### Adding to an existing pack

```bash
python3 build.py --out <existing_datapack_path> --only <name> --inspect --json
```

Never pass `--clean` for a shared pack: it deletes every mcgen-generated file in that pack, including other effects. `--init-pack` is unnecessary because `pack.mcmeta` already exists.

### Creating a new pack

```bash
python3 build.py --out <new_pack_path> --init-pack --clean --only <name> --inspect --json --preview preview.html
```

Verify from the JSON output:
- `"ok": true` and `"problems": []`
- `max_particles_per_tick <= 500` (if higher, reduce point counts or stagger layers with `start`/`end`)
- Confirm `"pack_format": [121, 0]` for Minecraft 26.3.

## Step 4: Report to the User

Give the user:
1. Cast file path (`casts/<name>.py`) and output datapack path.
2. Exact in-game commands from the JSON manifest:
   - Entity-attached: `/execute as @p at @s run function <ns>:<base>/play`
   - Frozen at the caster's eyes and yaw/pitch: `/execute as @p at @s run function <ns>:<base>/play_at`
   - Stop: `/execute as @p run function <ns>:<base>/stop` (or `stopall`)

`play_at` captures the eye position and rotation in an invisible marker, so the effect stops following the caster's view. Use `play` when it should track the entity.
3. For an existing pack, the exact hook to add to their item/ability/advancement function, e.g. `/execute as @p at @s run function fx:vfx/<effect>/play_at`. Say clearly that the generator adds effect files but does not edit their existing trigger logic.
4. Frame count, FPS, duration, peak particles/tick, and 3D preview path if generated.

## Rules

- Never hand-write long `.mcfunction` files; author Python casts.
- Never edit generated files under `data/`; they are overwritten by the compiler.
- Never use `--clean` when adding to an existing shared pack; it wipes other generated effects.
- Do not overwrite the user's `pack.mcmeta`, `load`/`tick` tags, or unrelated functions.
- Use `particles.*` helpers instead of raw SNBT and deterministic `g.jitter(..., seed=...)`.
- Keep peak `<= 500` particles per tick per cast.
- Run `python3 tests/test_all.py` when changing compiler internals.
