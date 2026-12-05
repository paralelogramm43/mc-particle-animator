# Minecraft Java Edition 26.3 Particle Reference (SNBT)

Data Pack format: `min_format: [121, 0]`, `max_format: [121, 0]`, directory `data/<ns>/function/`.

## Parameterized Particles (`particles.*`)

| Module | Particle IDs | 26.3 SNBT Example | Critical 26.3 Constraints |
|---|---|---|---|
| `particles.dust` | `dust` | `dust{color:[1.0,0.0,0.0],scale:1.0}` | `scale` is **required** and must be `0.01..4.0` |
| `particles.dust_transition` | `dust_color_transition` | `dust_color_transition{from_color:[1.0,0.1,0.5],to_color:[0.4,0.0,1.0],scale:1.5}` | `scale` is **required** and must be `0.01..4.0` |
| `particles.block` | `block`, `falling_dust`, `block_crumble`, `dust_pillar`, `block_marker` | `block{block_state:{Name:"minecraft:oak_log",Properties:{axis:"x"}}}` | Plain string `"minecraft:stone"` only without `[props]`; `block.spec("minecraft:oak_log[axis=x]")` auto-converts to `{Name,Properties}` |
| `particles.item` | `item` | `item{item:{id:"minecraft:diamond",count:1}}` | `item` accepts string ID or `{id,count,components}` |
| `particles.entity_effect` | `entity_effect` | `entity_effect{color:[1.0,0.0,0.0,0.6]}` | 4-float RGBA `[r,g,b,a]` (supports true alpha translucency) |
| `particles.flash` | `flash` | `flash{color:[1.0,0.8,0.2,1.0]}` | `color` is **required** since 1.21.9+ (4-float RGBA) |
| `particles.tinted_leaves` | `tinted_leaves` | `tinted_leaves{color:[0.2,0.8,0.1,1.0]}` | **4 floats `[r,g,b,a]`** (or ARGB int) — 3 floats fail in MC! |
| `particles.trail` | `trail` | `trail{target:[0.0,64.0,0.0],color:16711680,duration:20}` | `duration >= 1`, `target` is 3 floats, `color` is RGB int |
| `particles.vibration` | `vibration` | `vibration{destination:{type:"block",pos:[0,64,0]},arrival_in_ticks:15}` | `arrival_in_ticks >= 1`; also supports `entity_uuid=[a,b,c,d]` |
| `particles.sculk` | `sculk_charge`, `shriek` | `sculk_charge{roll:0.5}` / `shriek{delay:5}` | `roll` in radians, `delay >= 0` |
| `particles.spell` | `effect`, `instant_effect`, `dragon_breath` | `effect{color:[0.6,0.2,1.0],power:0.8}` / `dragon_breath{power:1.5}` | Added in 1.21.9+: `power > 0`, `color` RGB |
| `particles.simple` | 90+ vanilla particles (`flame`, `soul_fire_flame`, `end_rod`, `electric_spark`, `cherry_leaves`, `sonic_boom`, `gust`, `pause_mob_growth`, `reset_mob_growth`, ...) | `minecraft:end_rod` | Supports directional velocity via `velocity=(vx,vy,vz)` (`count=0`) |
