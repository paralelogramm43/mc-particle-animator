# API Cheatsheet — MC Particle Studio 26.3

## Geometry (`import mcgen as g`)
- **2D/Planar**: `circle(n, r, h, start, turn)`, `arc(n, r, h, start_deg, end_deg)`, `ring(n, r_inner, r_outer, h, rings)`, `disk(n, r, h)`, `polygon(sides, r, h, points_per_edge)`, `star(points_count, r_outer, r_inner, h, points_per_edge)`, `rose(n, k, r, h)`, `heart(n, scale_size, h)`
- **3D**: `sphere(n, r)`, `hemisphere(n, r, h0, top)`, `helix(n, r, turns, height, h0, start)`, `double_helix(...)`, `spiral(n, r0, r1, turns, h0, h1, start)`, `vortex(n, r0, r1, height, turns, arms, h0, phase)`, `cone(n, r, height, rings, h0, apex_top)`, `cylinder(n, r, height, rings, h0)`, `torus(n_major, n_minor, big_r, small_r)`, `cube_edges(size, points_per_edge, center)`
- **Curves/FX**: `line(p0, p1, n)`, `polyline(verts, points_per_edge, closed)`, `bezier(p0, p1, p2, p3=None, n=24)`, `sine(n, length, amp, waves, axis, phase)`, `lissajous(n, a, b, delta, s)`, `lightning(p0, p1, segments, jag, points_per_seg, seed)`
- **Transforms**: `rotate_x/y/z(pts, deg)`, `rotate_axis(pts, axis, deg)`, `scale(pts, k)`, `scale_xyz(pts, sx, sy, sz)`, `shift(pts, dx, dy, dz)`, `mirror(pts, axis)`, `jitter(pts, amount, seed)`, `resample(pts, n)`, `morph(pts_a, pts_b, t)`, `thin(pts, max_points)`
- **Colors**: `color(v)`, `rgba(v, alpha)`, `hsv(h, s, v)`, `mix(c1, c2, t)`, `mix_rgba(c1, c2, t)`, `palette(colors, t)`, `ramp(c1, c2, n)`, `rgb_int(v)`, `argb_int(v)`, `to_hex(v)`

## Easing (`import easing as ease`)
`linear`, `in_quad`, `out_quad`, `in_out_quad`, `in_cubic`, `out_cubic`, `in_out_cubic`, `in_quart`, `out_quart`, `in_sine`, `out_sine`, `in_out_sine`, `in_expo`, `out_expo`, `in_out_expo`, `in_back`, `out_back`, `out_elastic`, `out_bounce`, `smoothstep`, `smootherstep`, `pingpong`, `pulse`, `wave`, `remap`.

## Multi-Layer Timeline (`from timeline import Timeline`)
```python
tl = Timeline(pack, "vfx/name", frames=30, fps=20, mode="once", repeats=1, target="@e", local=False, force=True)
tl.layer(name, points_fn, spec_fn, start=0.0, end=1.0, local=None, force=None, every=1, count=1, speed=0.0, spread=(0,0,0), velocity_fn=None)
tl.sound(at, sound_id, volume=1.0, pitch=1.0, source="master", target="@a")
tl.cmd(at, command)
tl.on_start(command)
tl.on_end(command)
anim = tl.build()
```

## Animator v2 Functions Generated per Animation
- `<ns>:<base>/play` — start on `@s`
- `<ns>:<base>/play_at` — capture the caster's eye position and yaw/pitch in an invisible `minecraft:marker`, play from that frozen anchor, auto-kill the marker on stop
- `<ns>:<base>/pause` & `<ns>:<base>/resume`
- `<ns>:<base>/stop` (on `@s`) & `<ns>:<base>/stopall` (all entities)
- `<ns>:<base>/tick` (self-stopping: 0 cmd/tick when idle) & `<ns>:<base>/step` (auto `O(log N)` binary search when `> 12` frames)
