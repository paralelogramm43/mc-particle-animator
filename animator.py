"""Аниматор частиц v2 для Minecraft 26.3 (scoreboard-таймер + O(log N) диспетчер).

Ключевые улучшения v2:
- Самоостанавливающийся tick-цикл: 0 команд/тик, когда ни у кого нет тега анимации!
- Уникальный scoreboard objective на каждую анимацию: можно запускать несколько анимаций
  на одном игроке/мобе одновременно без конфликтов.
- Режимы воспроизведения:
    * mode="loop"     - бесконечный цикл
    * mode="once"     - разовый каст с авто-стопом и авто-удалением marker-якоря
    * mode="repeat"   - ровно repeats циклов и авто-стоп
    * mode="pingpong" - плавный проход 1..N..2 по кругу
- Поддержка любых сущностей (target="@e" по умолчанию, или "@a" только игроки) +
  готовая функция play_at (спавнит невидимый minecraft:marker в точке каста и удаляет его на stop).
- Автоматическое бинарное дерево диспетчеризации O(log N) при > 12 кадрах.
- Управление: play, play_at, pause, resume, stop, stopall.
- Ноль лишних `execute at @s run` внутри кадров (контекст уже выставлен в tick/step).

Совместимость: старые вызовы Animator(pack, base, frames, fps=8, tag="...") и
animator.animate(...) работают без изменений.
"""

import hashlib
import mcgen as g

DEFAULT_OBJECTIVE = None  # None -> уникальный objective на анимацию
ANCHOR_TAG = "mcgen_anchor"
BINARY_SEARCH_THRESHOLD = 12


def _clean_slug(text, max_len=16):
    clean = "".join(ch if (ch.isalnum() or ch in "_.") else "_" for ch in text.lower())
    clean = clean.strip("_.") or "anim"
    return clean[:max_len]


def _tag_name(base, tag):
    if tag:
        return tag
    tail = base.rstrip("/").rsplit("/", 1)[-1]
    return "anim_" + _clean_slug(tail, max_len=24)


def _auto_objective(ns, base, objective):
    if objective:
        return objective
    tail = base.rstrip("/").rsplit("/", 1)[-1]
    slug = _clean_slug(tail, max_len=14)
    digest = hashlib.sha1((ns + ":" + base).encode("utf-8")).hexdigest()[:6]
    return "mcga_" + slug + "_" + digest


class Animator:
    """Кадры (Fn) -> play/play_at/pause/resume/tick/step/stop/stopall (MC 26.3)."""

    VALID_MODES = ("loop", "once", "repeat", "pingpong")

    def __init__(
        self,
        pack,
        base,
        frames,
        fps=20,
        tag=None,
        objective=DEFAULT_OBJECTIVE,
        mode="loop",
        repeats=1,
        target="@e",
        local_frames=False,
        auto_stop_tick=True,
        binary_search=True,
        on_start=None,
        on_end=None,
        preview_frames=None,
    ):
        if not frames:
            raise ValueError("Animator: нужен хотя бы один кадр")
        if not (0 < fps <= 20):
            raise ValueError("Animator: fps должен быть в (0, 20]")
        if mode not in self.VALID_MODES:
            raise ValueError("Animator: mode должен быть одним из " + ", ".join(self.VALID_MODES))
        if mode == "repeat" and int(repeats) < 1:
            raise ValueError("Animator: repeats должен быть >= 1")

        self.pack = pack
        self.base = base.strip("/")
        self.frames = list(frames)
        self.fps = float(fps)
        self.tag = _tag_name(self.base, tag)
        self.paused_tag = self.tag + "_paused"
        self.objective = _auto_objective(pack.ns, self.base, objective)
        self.rep_objective = self.objective + "_r"
        self.mode = mode
        self.repeats = int(repeats)
        self.target = target
        self.local_frames = bool(local_frames)
        self.auto_stop_tick = bool(auto_stop_tick)
        self.binary_search = bool(binary_search)
        self.on_start = list(on_start or [])
        self.on_end = list(on_end or [])
        self.preview_frames = preview_frames
        self.tpf = max(1, int(round(20.0 / self.fps)))

    def _playback_sequence(self):
        """Список кадров в порядке проигрывания (для pingpong добавляет обратный ход)."""
        if self.mode == "pingpong" and len(self.frames) > 2:
            return self.frames + list(reversed(self.frames[1:-1]))
        return list(self.frames)

    def _triggers(self):
        """[(тик, кадр)]: кадр k включается на тике k*tpf + 1."""
        seq = self._playback_sequence()
        return [((k * self.tpf) + 1, fr) for k, fr in enumerate(seq)]

    def _total(self):
        return len(self._playback_sequence()) * self.tpf

    def _frame_call_cmd(self, fr):
        call = "function " + self.pack.ref(fr.path)
        if self.local_frames:
            return "execute at @s anchored eyes rotated as @s run " + call
        return call

    def _build_dispatch(self, step_fn, triggers):
        """Линейная диспетчеризация при <= 12 кадрах, иначе O(log N) бинарное дерево."""
        obj = self.objective
        if not self.binary_search or len(triggers) <= BINARY_SEARCH_THRESHOLD:
            for tick_no, fr in triggers:
                step_fn.cmd("execute if score @s " + obj + " matches " + str(tick_no) +
                            " run " + self._frame_call_cmd(fr))
            return []

        extra_fns = []
        counter = [0]

        def build_node(items, target_fn=None):
            if target_fn is None:
                counter[0] += 1
                fn = self.pack.fn(self.base + "/_d/n" + str(counter[0]), wrap_execute=False)
                extra_fns.append(fn)
            else:
                fn = target_fn

            if len(items) <= 4:
                for tick_no, fr in items:
                    fn.cmd("execute if score @s " + obj + " matches " + str(tick_no) +
                           " run " + self._frame_call_cmd(fr))
                return fn

            mid = len(items) // 2
            left = items[:mid]
            right = items[mid:]
            l_lo, l_hi = left[0][0], left[-1][0]
            r_lo, r_hi = right[0][0], right[-1][0]

            left_fn = build_node(left)
            right_fn = build_node(right)

            fn.cmd("execute if score @s " + obj + " matches " + str(l_lo) + ".." + str(l_hi) +
                   " run function " + self.pack.ref(left_fn.path))
            fn.cmd("execute if score @s " + obj + " matches " + str(r_lo) + ".." + str(r_hi) +
                   " run function " + self.pack.ref(right_fn.path))
            return fn

        build_node(triggers, target_fn=step_fn)
        return extra_fns

    def write(self):
        """Записать play/play_at/pause/resume/tick/step/stop/stopall (+ _d/*). Возвращает play."""
        p = self.pack
        obj = self.objective
        ref = p.ref
        base = self.base
        sel = self.target + "[tag=" + self.tag + ",tag=!" + self.paused_tag + "]"
        sel_any = self.target + "[tag=" + self.tag + "]"
        triggers = self._triggers()
        total = self._total()

        # 1. play (вызывается от игрока/сущности: execute as ... at @s run function ...)
        play = p.fn(base + "/play", wrap_execute=False)
        play.comment("аниматор v2: запуск (mode=" + self.mode + ", fps=" + g.num(20.0 / self.tpf, 2) + ")")
        play.cmd("scoreboard objectives add " + obj + " dummy")
        if self.mode == "repeat":
            play.cmd("scoreboard objectives add " + self.rep_objective + " dummy")
            play.cmd("scoreboard players set @s " + self.rep_objective + " 0")
        play.cmd("scoreboard players set @s " + obj + " 0")
        play.cmd("tag @s remove " + self.paused_tag)
        play.cmd("tag @s add " + self.tag)
        for cmd in self.on_start:
            play.cmd(cmd)
        play.schedule(base + "/tick", 1)

        # 2. play_at — снимок позиции/поворота: каст больше не следит за взглядом
        play_at = p.fn(base + "/play_at", wrap_execute=False)
        play_at.comment("аниматор v2: снимок каста — marker в глазах, поворот фиксируется")
        anchor_id = "mcga_new_" + self.tag
        play_at.cmd("tag @a[tag=" + self.tag + "] remove " + self.tag)
        play_at.cmd("kill @e[type=minecraft:marker,tag=" + self.tag + "]")
        play_at.cmd("execute at @s anchored eyes run summon minecraft:marker ^ ^ ^ {Tags:[\"" + ANCHOR_TAG + "\",\"" + anchor_id + "\"]}")
        play_at.cmd("execute as @e[type=minecraft:marker,tag=" + anchor_id + "] run data modify entity @s Rotation set from entity @p Rotation")
        play_at.cmd("execute as @e[type=minecraft:marker,tag=" + anchor_id + "] at @s run function " + ref(base + "/play"))
        play_at.cmd("tag @e[type=minecraft:marker,tag=" + anchor_id + "] remove " + anchor_id)

        # 3. pause / resume
        pause = p.fn(base + "/pause", wrap_execute=False)
        pause.comment("аниматор v2: пауза")
        pause.cmd("tag @s add " + self.paused_tag)

        resume = p.fn(base + "/resume", wrap_execute=False)
        resume.comment("аниматор v2: продолжить после паузы")
        resume.cmd("tag @s remove " + self.paused_tag)
        resume.cmd("execute if entity @s[tag=" + self.tag + "] run schedule function " + ref(base + "/tick") + " 1t replace")

        # 4. tick (самоостанавливающийся цикл: 0 cmd/tick в простое!)
        tick = p.fn(base + "/tick", wrap_execute=False)
        tick.comment("аниматор v2: тик-цикл (самоостанавливается при отсутствии активных сущностей)")
        tick.cmd("execute as " + sel + " at @s run function " + ref(base + "/step"))
        if self.auto_stop_tick:
            tick.cmd("execute if entity " + sel + " run schedule function " + ref(base + "/tick") + " 1t replace")
        else:
            tick.cmd("schedule function " + ref(base + "/tick") + " 1t replace")

        # 5. step (+ бинарный диспетчер при >12 кадрах)
        step = p.fn(base + "/step", wrap_execute=False)
        step.comment("аниматор v2: шаг таймера и вызов кадра")
        step.cmd("scoreboard players add @s " + obj + " 1")
        dispatch_fns = self._build_dispatch(step, triggers)

        if self.mode == "once":
            step.cmd("execute if score @s " + obj + " matches " + str(total) +
                     ".. run function " + ref(base + "/stop"))
        elif self.mode == "repeat":
            step.cmd("execute if score @s " + obj + " matches " + str(total) +
                     ".. run scoreboard players add @s " + self.rep_objective + " 1")
            step.cmd("execute if score @s " + obj + " matches " + str(total) +
                     ".. run scoreboard players set @s " + obj + " 0")
            step.cmd("execute if score @s " + self.rep_objective + " matches " + str(self.repeats) +
                     ".. run function " + ref(base + "/stop"))
        else:
            step.cmd("execute if score @s " + obj + " matches " + str(total) +
                     ".. run scoreboard players set @s " + obj + " 0")

        # 6. stop (чистит теги, скорборд, вызывает on_end и убивает marker-якорь)
        stop = p.fn(base + "/stop", wrap_execute=False)
        stop.comment("аниматор v2: остановка")
        for cmd in self.on_end:
            stop.cmd(cmd)
        stop.cmd("tag @s remove " + self.tag)
        stop.cmd("tag @s remove " + self.paused_tag)
        stop.cmd("scoreboard players reset @s " + obj)
        if self.mode == "repeat":
            stop.cmd("scoreboard players reset @s " + self.rep_objective)
        stop.cmd("execute if entity @s[type=minecraft:marker,tag=" + ANCHOR_TAG + "] run kill @s")

        # 7. stopall
        stopall = p.fn(base + "/stopall", wrap_execute=False)
        stopall.comment("аниматор v2: остановить у всех сущностей")
        stopall.cmd("execute as " + sel_any + " at @s run function " + ref(base + "/stop"))

        for df in dispatch_fns:
            p.write(df)
        for f in (play_at, pause, resume, tick, step, stop, stopall):
            p.write(f)
        p.write(play)

        # Регистрируем метаданные анимации в Pack для --inspect и --preview
        info = self.info()
        if self.preview_frames is not None:
            info["preview_frames"] = self.preview_frames
        p.animations.append(info)
        return play

    def info(self):
        seq_len = len(self._playback_sequence())
        return {
            "name": self.base,
            "ns": self.pack.ns,
            "play": self.pack.ref(self.base + "/play"),
            "play_at": self.pack.ref(self.base + "/play_at"),
            "pause": self.pack.ref(self.base + "/pause"),
            "resume": self.pack.ref(self.base + "/resume"),
            "stop": self.pack.ref(self.base + "/stop"),
            "stopall": self.pack.ref(self.base + "/stopall"),
            "tag": self.tag,
            "objective": self.objective,
            "mode": self.mode,
            "repeats": self.repeats if self.mode == "repeat" else None,
            "target": self.target,
            "fps": round(20.0 / self.tpf, 2),
            "requested_fps": self.fps,
            "ticks_per_frame": self.tpf,
            "frames": len(self.frames),
            "sequence_frames": seq_len,
            "local_frames": self.local_frames,
            "cycle_ticks": seq_len * self.tpf,
            "duration_sec": round((seq_len * self.tpf) / 20.0, 2),
            "binary_search": self.binary_search and seq_len > BINARY_SEARCH_THRESHOLD,
            "auto_stop_tick": self.auto_stop_tick,
        }


def make_frames(pack, base, points, specs, local=False, every=1, force=False):
    """Кадры из списка SNBT-спецификаций (по одному партиклу на точку)."""
    frames = []
    for k, spec in enumerate(specs):
        f = pack.fn(base + "_" + str(k + 1), wrap_execute=False)
        pts = [p for i, p in enumerate(points) if i % every == 0] if every > 1 else points
        for p in pts:
            f.particle(spec, p, local=local, force=force)
        frames.append(f)
    return frames


def animate(
    pack,
    base,
    points,
    specs,
    fps=8,
    tag=None,
    objective=DEFAULT_OBJECTIVE,
    local=False,
    every=1,
    mode="loop",
    repeats=1,
    target="@e",
    force=False,
):
    """Кадры + Animator v2 + запись одним вызовом. Возвращает Animator."""
    frames = make_frames(pack, base, points, specs, local=local, every=every, force=force)
    anim = Animator(
        pack,
        base,
        frames,
        fps=fps,
        tag=tag,
        objective=objective,
        mode=mode,
        repeats=repeats,
        target=target,
        local_frames=local,
    )
    anim.write()
    for fr in frames:
        pack.write(fr)
    return anim