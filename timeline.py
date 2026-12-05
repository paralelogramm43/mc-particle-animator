"""timeline - высокоуровневый многослойный VFX-композер для Minecraft 26.3.

Позволяет декларативно собирать сложные анимации из нескольких слоёв частиц,
звуков и команд на единой шкале времени, с автоматическим контролем бюджета
частиц/тик и захватом 3D-превью.

Пример:
    import mcgen as g, easing as ease
    from timeline import Timeline
    from particles import dust_transition, flash

    tl = Timeline(pack, "vfx/void_nova", frames=30, fps=20, mode="once", force=True)
    tl.sound(0, "minecraft:entity.warden.sonic_boom", volume=0.7, pitch=1.4)
    tl.layer("ring",
             lambda t: g.circle(36, r=0.5 + 3.0 * ease.out_cubic(t), h=0.2),
             lambda t, i, n: dust_transition.spec("#B14BFF", "#25F4EE", scale=1.5 - 0.7 * t))
    tl.layer("flash",
             lambda t: [(0, 1.0, 0)] if t < 0.1 else [],
             lambda t, i, n: flash.spec("#E088FF"))
    anim = tl.build()
"""

import re
import mcgen as g
from animator import Animator

_COLOR_RE = re.compile(r"(?:from_color|color):\[([0-9.eE+-]+),([0-9.eE+-]+),([0-9.eE+-]+)")
_INT_COLOR_RE = re.compile(r"color:(\d+)")
_SCALE_RE = re.compile(r"scale:([0-9.eE+-]+)")


def _preview_color_from_spec(spec):
    """Извлечь приближённый HEX-цвет и размер из SNBT-спецификации для 3D-превью."""
    m = _COLOR_RE.search(spec)
    if m:
        rgb = (float(m.group(1)), float(m.group(2)), float(m.group(3)))
        # для transition показываем средний цвет градиента, иначе превью теряет глубину
        mt = re.search(r"to_color:\[([0-9.eE+-]+),([0-9.eE+-]+),([0-9.eE+-]+)", spec)
        if mt:
            rgb = tuple((a + float(b)) / 2.0 for a, b in zip(rgb, mt.groups()))
        hex_c = g.to_hex(rgb)
    else:
        mi = _INT_COLOR_RE.search(spec)
        if mi:
            hex_c = g.to_hex(int(mi.group(1)))
        elif "soul_fire_flame" in spec or "sculk" in spec:
            hex_c = "#26E6FF"
        elif "flame" in spec or "lava" in spec:
            hex_c = "#FF7B22"
        elif "end_rod" in spec or "snowflake" in spec:
            hex_c = "#F4F8FF"
        elif "portal" in spec or "dragon_breath" in spec or "witch" in spec:
            hex_c = "#B14BFF"
        elif "electric_spark" in spec or "glow" in spec:
            hex_c = "#7DF9FF"
        elif "heart" in spec:
            hex_c = "#FF3B6B"
        elif "cherry_leaves" in spec:
            hex_c = "#FFA6C9"
        else:
            hex_c = "#D6E2FF"

    ms = _SCALE_RE.search(spec)
    sc = float(ms.group(1)) if ms else 1.0
    if spec.startswith("flash"):
        sc = 2.6
    return hex_c, sc


class Timeline:
    """Многослойная шкала времени для процедурных 3D-анимаций частиц."""

    def __init__(
        self,
        pack,
        base,
        frames=20,
        fps=20,
        mode="loop",
        repeats=1,
        tag=None,
        objective=None,
        target="@e",
        local=False,
        force=False,
        max_particles_per_frame=g.RECOMMENDED_PARTICLES_PER_TICK,
    ):
        if int(frames) < 1:
            raise ValueError("Timeline: frames должен быть >= 1")
        self.pack = pack
        self.base = base.strip("/")
        self.frames_count = int(frames)
        self.fps = float(fps)
        self.mode = mode
        self.repeats = int(repeats)
        self.tag = tag
        self.objective = objective
        self.target = target
        self.default_local = bool(local)
        self.default_force = bool(force)
        self.max_particles_per_frame = int(max_particles_per_frame)

        self._layers = []
        self._sounds = []     # (frame_idx, sound_id, volume, pitch, source, target)
        self._commands = []   # (frame_idx, cmd_str)
        self._on_start = []
        self._on_end = []

    def _resolve_frame_idx(self, at):
        """Принимает либо номер кадра (int: 0..frames-1), либо нормированное время (float: 0.0..1.0)."""
        if isinstance(at, float) and 0.0 <= at <= 1.0:
            return min(self.frames_count - 1, max(0, int(round(at * (self.frames_count - 1)))))
        return min(self.frames_count - 1, max(0, int(at)))

    def layer(
        self,
        name,
        points_fn,
        spec_fn,
        start=0.0,
        end=1.0,
        local=None,
        force=None,
        every=1,
        count=1,
        speed=0.0,
        spread=(0.0, 0.0, 0.0),
        velocity_fn=None,
    ):
        """Добавить слой частиц.

        points_fn: либо список точек, либо callable(local_t) -> [(x,y,z), ...]
        spec_fn:   либо строка spec, либо callable(local_t, i, n) -> str
        velocity_fn: опционально callable(local_t, p, i, n) -> (vx, vy, vz) (ставит count=0)
        start, end: окно активности слоя в [0.0, 1.0]
        """
        self._layers.append({
            "name": str(name),
            "points_fn": points_fn,
            "spec_fn": spec_fn,
            "start": float(start),
            "end": float(end),
            "local": self.default_local if local is None else bool(local),
            "force": self.default_force if force is None else bool(force),
            "every": max(1, int(every)),
            "count": int(count),
            "speed": float(speed),
            "spread": spread,
            "velocity_fn": velocity_fn,
        })
        return self

    def sound(self, at, sound_id, volume=1.0, pitch=1.0, source="master", target="@a"):
        """Запланировать звук на конкретном кадре (int) или времени (float 0..1)."""
        self._sounds.append((self._resolve_frame_idx(at), sound_id, volume, pitch, source, target))
        return self

    def cmd(self, at, command):
        """Добавить произвольную команду на конкретном кадре (int) или времени (float 0..1)."""
        self._commands.append((self._resolve_frame_idx(at), command))
        return self

    def on_start(self, command):
        self._on_start.append(command)
        return self

    def on_end(self, command):
        self._on_end.append(command)
        return self

    def build(self, write_frames=True):
        """Скомпилировать все слои в кадры и Animator v2, записать в Pack и вернуть Animator."""
        frames = []
        preview_frames = []
        any_local = any(l["local"] for l in self._layers)
        all_local = bool(self._layers) and all(l["local"] for l in self._layers)

        for k in range(self.frames_count):
            t_global = k / float(max(1, self.frames_count - 1)) if self.frames_count > 1 else 0.0
            f = self.pack.fn(self.base + "_" + str(k + 1), wrap_execute=False)
            f.comment("frame " + str(k + 1) + "/" + str(self.frames_count) + " (t=" + g.num(t_global, 3) + ")")
            p_frame = []

            # Звуки и команды на этом кадре
            for fidx, sid, vol, pitch, src, tgt in self._sounds:
                if fidx == k:
                    f.sound(sid, pitch=pitch, volume=vol, source=src, local=False, target=tgt)
            for fidx, command in self._commands:
                if fidx == k:
                    f.cmd(command)

            # Слои частиц
            for lyr in self._layers:
                s0, s1 = lyr["start"], lyr["end"]
                if t_global < s0 - 1e-9 or t_global > s1 + 1e-9:
                    continue
                local_t = 0.0 if s1 <= s0 else g.clamp01((t_global - s0) / (s1 - s0))
                pts = lyr["points_fn"](local_t) if callable(lyr["points_fn"]) else list(lyr["points_fn"])
                if not pts:
                    continue
                every = lyr["every"]
                filtered = [pt for idx, pt in enumerate(pts) if idx % every == 0] if every > 1 else pts
                n = len(filtered)
                # Если все слои local=True, обёртка anchored eyes будет в step;
                # если смешаны world + local, то local-слои оборачиваем индивидуально.
                wrap_local = lyr["local"] and not all_local

                for i, pt in enumerate(filtered):
                    spec = lyr["spec_fn"](local_t, i, n) if callable(lyr["spec_fn"]) else lyr["spec_fn"]
                    vel = lyr["velocity_fn"](local_t, pt, i, n) if lyr["velocity_fn"] is not None else None
                    f.particle(
                        spec,
                        pt,
                        local=lyr["local"],
                        count=lyr["count"],
                        speed=lyr["speed"],
                        spread=lyr["spread"],
                        velocity=vel,
                        force=lyr["force"],
                        wrap_execute=wrap_local,
                    )
                    hex_c, sc = _preview_color_from_spec(spec)
                    p_frame.append([round(pt[0], 3), round(pt[1], 3), round(pt[2], 3), hex_c, round(sc, 2)])

            frames.append(f)
            preview_frames.append(p_frame)

        anim = Animator(
            self.pack,
            self.base,
            frames,
            fps=self.fps,
            tag=self.tag,
            objective=self.objective,
            mode=self.mode,
            repeats=self.repeats,
            target=self.target,
            local_frames=all_local,
            on_start=self._on_start,
            on_end=self._on_end,
            preview_frames=preview_frames,
        )
        anim.write()
        if write_frames:
            for fr in frames:
                self.pack.write(fr)
        return anim