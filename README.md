# MC Particle Animator — Minecraft 26.3

Procedural particle VFX compiler for **Minecraft Java Edition 26.3** (data pack format `121.0`).
You describe a spell, aura, beam, portal, or boss attack in Python; the compiler emits a validated
`.mcfunction` data pack plus a self-contained 3D HTML preview.

This is a cleaned, standalone distribution of the MC Particle Studio generator. It contains no
generated previews, screenshots, caches, or unrelated example casts.

## Requirements

- Python **3.10+**
- No third-party packages — the standard library is enough
- Minecraft Java Edition **26.3** (format `[121, 0]`) for the generated pack

## Quick start

```bash
# Build the bundled demo and open the 3D preview
python build.py --casts-dir examples --out ./out_datapack --init-pack --inspect --preview preview.html
```

Create your own cast:

```bash
cp casts/_template.py casts/my_spell.py
# edit casts/my_spell.py: set NS and write def build(pack)
python build.py --out ./out_datapack --init-pack --clean --inspect --only my_spell --preview preview.html
```

On Windows PowerShell, use `Copy-Item` instead of `cp`; the compiler itself is cross-platform.

Validate without writing files:

```bash
python build.py --out ./out_datapack --check --inspect --json
```

Check the JSON for `"ok": true`, `"problems": []`, and `max_particles_per_tick <= 500`.

## What gets generated

For a base path such as `vfx/my_spell` and namespace `abilities`, the pack contains:

- `vfx/my_spell_1.mcfunction` … `vfx/my_spell_N.mcfunction` — one function per frame
- `vfx/my_spell/play` — play attached to the executing entity (follows it)
- `vfx/my_spell/play_at` — frozen world snapshot: eye position + yaw/pitch are captured in an invisible marker
- `vfx/my_spell/pause`, `resume`, `stop`, `stopall`, `tick`, `step` — playback control
- `vfx/my_spell/_d/*.mcfunction` — O(log N) binary frame dispatch for animations over 12 frames

Typical in-game commands:

```mcfunction
/execute as @p at @s run function abilities:vfx/my_spell/play
/execute as @p at @s run function abilities:vfx/my_spell/play_at
/execute as @p run function abilities:vfx/my_spell/stop
/function abilities:vfx/my_spell/stopall
```

Use `play_at` when the effect must stay where it was cast instead of tracking the caster's view.

## Repository layout

```text
build.py                 CLI: load casts, validate, write pack, render preview
mcgen.py                 pack writer, SNBT particle validation, 3D geometry helpers
timeline.py              multi-layer timeline, sounds, frame generation
animator.py              play/play_at/tick/step/stop control functions
easing.py                 easing curves
preview.py               self-contained HTML5 3D preview
particles/               typed helpers for 26.3 particle specs
casts/_template.py       starting point for a new cast
examples/demo_void_nova.py  runnable demo
tests/test_all.py        validation suite
references/              API cheat sheet and 26.3 particle rules
SKILL.md                 agent-facing skill workflow
.agents/                 workspace-agent rules and the same skill/references
```

## Skill usage

`SKILL.md` at the repository root is the canonical agent skill. The `.agents/skills/mc-particle-animator/`
copy is provided so workspace-aware agents discover it automatically. Both point at the same API
references.

Start with the skill workflow when asking an agent to create or debug a cast:

1. Plan namespace, playback mode, coordinate space, visibility, and budget.
2. Edit `casts/<name>.py` — never hand-write long `.mcfunction` files.
3. Build with `--inspect --json` and confirm `ok: true`, no problems, peak ≤ 500.
4. Report the cast path, in-game commands, and preview path.

## Minecraft 26.3 notes

- Pack format is `min_format: [121, 0]`, `max_format: [121, 0]`.
- `dust` and `dust_color_transition` require `scale` in `[0.01, 4.0]`.
- `flash` and `entity_effect` use four color channels `[r, g, b, a]`.
- Use `particles.*` helpers instead of hand-writing SNBT.
- Keep the peak at or below 500 particles per tick per cast.

## Tests

```bash
python tests/test_all.py
```

Expected output: `ALL TESTS PASSED (Minecraft 26.3 / pack_format 121.0)`.

## Status

The compiler validates generated commands and particle specs, but a live Minecraft client is not
included. Verify sound IDs and final visuals in the target 26.3 installation. Add a license before
publishing publicly if you intend to distribute the code.