---
trigger: always_on
description: Enforces Minecraft 26.3 SNBT particle syntax, pack format 121.0, and Animator v2 invariants for all casts.
---

# Minecraft 26.3 Particle & Animator Invariants

- Target **Minecraft Java Edition 26.3** (`min_format: [121, 0]`, `max_format: [121, 0]`, `data/<ns>/function/`).
- Always construct particles through `particles.*` modules (`dust`, `dust_transition`, `block`, `item`, `entity_effect`, `flash`, `tinted_leaves`, `trail`, `vibration`, `sculk`, `spell`, `simple`) so 26.3 SNBT validation runs automatically.
- Never pass `scale` outside `[0.01, 4.0]` to `dust` or `dust_color_transition`.
- Never pass 3-channel RGB to `tinted_leaves` (26.3 requires 4 floats `[r,g,b,a]` or packed ARGB int; `particles.tinted_leaves.spec()` handles this).
- Never emit raw `block{block_state:"id[prop=val]"}`; use `particles.block.spec()` which converts it to `{Name:"...",Properties:{...}}`.
- Prefer `Timeline` (`timeline.py`) over manual `pack.chain()` for any multi-frame animation.
- Always run `python3 build.py --out <dir> --check --inspect --json` (or full build without `--check`) after editing casts and confirm `"ok": true`.
