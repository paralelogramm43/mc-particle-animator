"""preview - автономный интерактивный 3D HTML5-просмотрщик партикл-анимаций.

Не требует внешних библиотек: генерирует один самодостаточный .html файл с
3D-камерой (вращение мышью, зум колесом), сеткой блоков, хитбоксом игрока (0.6x1.8),
ползунком кадров, управлением FPS и счетчиком частиц в тик.
"""

import json
import os

_HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<title>MC 26.3 Particle Studio — 3D Preview</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { background: #0b0e14; color: #e6edf3; font-family: system-ui, -apple-system, sans-serif; overflow: hidden; }
  #canvas { display: block; width: 100vw; height: 100vh; cursor: grab; }
  #canvas:active { cursor: grabbing; }
  .hud {
    position: fixed; top: 16px; left: 16px; width: 320px;
    background: rgba(15, 20, 30, 0.88); border: 1px solid #263043;
    border-radius: 12px; padding: 14px 16px; backdrop-filter: blur(8px);
    box-shadow: 0 12px 32px rgba(0,0,0,0.45);
  }
  .hud h1 { font-size: 15px; font-weight: 700; color: #7df9ff; margin-bottom: 10px; letter-spacing: 0.3px; }
  .row { display: flex; align-items: center; gap: 8px; margin-bottom: 10px; }
  select, button, input[type=range] {
    background: #161d2b; color: #e6edf3; border: 1px solid #2e3b52;
    border-radius: 6px; padding: 6px 8px; font-size: 13px;
  }
  select { width: 100%; }
  button { cursor: pointer; font-weight: 600; transition: 0.15s; }
  button:hover { background: #222d42; border-color: #7df9ff; }
  .stats { font-size: 12px; color: #9fb0c8; line-height: 1.6; border-top: 1px solid #202a3c; padding-top: 8px; }
  .stats code { color: #c792ea; background: #161d2b; padding: 1px 5px; border-radius: 4px; }
  .hint { position: fixed; bottom: 14px; left: 16px; font-size: 12px; color: #6e7f99; }
</style>
</head>
<body>
<canvas id="canvas"></canvas>
<div class="hud">
  <h1>MC 26.3 Particle Studio — 3D Preview</h1>
  <div class="row"><select id="animSelect"></select></div>
  <div class="row">
    <button id="playBtn">Пауза</button>
    <button id="stepBtn">+1 кадр</button>
    <button id="resetCam">Сброс камеры</button>
    <button id="camBtn">От игрока</button>
  </div>
  <div class="row">
    <span style="font-size:12px;min-width:48px;">Кадр:</span>
    <input id="scrubber" type="range" min="0" max="0" value="0" style="flex:1;">
    <span id="frameLabel" style="font-size:12px;min-width:48px;text-align:right;">1/1</span>
  </div>
  <div class="row">
    <span style="font-size:12px;min-width:48px;">FPS:</span>
    <input id="fpsSlider" type="range" min="1" max="20" value="20" style="flex:1;">
    <span id="fpsLabel" style="font-size:12px;min-width:48px;text-align:right;">20</span>
  </div>
  <div class="stats" id="stats"></div>
</div>
<div class="hint">ЛКМ — вращение · Колесо — зум · Пробел — пауза</div>

<script>
const ANIMS = __ANIMS_JSON__;
const canvas = document.getElementById('canvas');
const ctx = canvas.getContext('2d');
const bloom = document.createElement('canvas');
const bctx = bloom.getContext('2d');
const animSelect = document.getElementById('animSelect');
const scrubber = document.getElementById('scrubber');
const frameLabel = document.getElementById('frameLabel');
const fpsSlider = document.getElementById('fpsSlider');
const fpsLabel = document.getElementById('fpsLabel');
const playBtn = document.getElementById('playBtn');
const statsEl = document.getElementById('stats');
const params = new URLSearchParams(location.search);
let firstPerson = params.get('cam') === 'fp';
const camBtn = document.getElementById('camBtn');
camBtn.addEventListener('click', () => {
  firstPerson = !firstPerson;
  camBtn.textContent = firstPerson ? 'Сбоку' : 'От игрока';
  camBtn.style.borderColor = firstPerson ? '#7df9ff' : '';
});
camBtn.textContent = firstPerson ? 'Сбоку' : 'От игрока';
if (params.get('hud') === '0') {
  document.querySelector('.hud').style.display = 'none';
  document.querySelector('.hint').style.display = 'none';
}

let curIdx = 0, frame = 0, playing = true, lastTime = 0, acc = 0;
let yaw = -1.38, pitch = 0.10, dist = 20.0;
let focusX = 0.0, focusY = 1.6, focusZ = 0.0;
let autoYaw = -1.38, autoPitch = 0.10, autoDist = 20.0;
let dragging = false, lx = 0, ly = 0;

function resize() {
  canvas.width = window.innerWidth * devicePixelRatio;
  canvas.height = window.innerHeight * devicePixelRatio;
  bloom.width = Math.max(1, Math.floor(canvas.width / 3));
  bloom.height = Math.max(1, Math.floor(canvas.height / 3));
}
window.addEventListener('resize', resize);
resize();

ANIMS.forEach((a, i) => {
  const opt = document.createElement('option');
  opt.value = i;
  opt.textContent = a.ns + ':' + a.name + ' (' + a.mode + ', ' + a.frames + 'f)';
  animSelect.appendChild(opt);
});

function frameAnim(a) {
  // Авто-кадрирование: смотрим в центр облака частиц, а не в ноги игрока.
  let minX = 1e9, minY = 1e9, minZ = 1e9, maxX = -1e9, maxY = -1e9, maxZ = -1e9;
  const eye = a.local_frames ? 1.62 : 0.0;
  for (const fr of a.preview_frames) {
    for (const p of fr) {
      minX = Math.min(minX, p[0]); maxX = Math.max(maxX, p[0]);
      minY = Math.min(minY, p[1] + eye); maxY = Math.max(maxY, p[1] + eye);
      minZ = Math.min(minZ, p[2]); maxZ = Math.max(maxZ, p[2]);
    }
  }
  if (minX > maxX) { focusX = 0; focusY = 1.0; focusZ = 0; autoDist = 7.5; }
  else {
    focusX = (minX + maxX) * 0.5;
    focusY = (minY + maxY) * 0.5;
    focusZ = (minZ + maxZ) * 0.5;
    const extent = Math.max(maxX - minX, maxY - minY, maxZ - minZ, 2.0);
    autoDist = Math.max(7.5, extent * 0.82);
  }
  autoYaw = -1.38; autoPitch = 0.10;
  yaw = autoYaw; pitch = autoPitch; dist = autoDist;
}

function loadAnim(idx) {
  curIdx = idx;
  frame = 0;
  acc = 0;
  const a = ANIMS[curIdx];
  frameAnim(a);
  scrubber.max = Math.max(0, a.preview_frames.length - 1);
  scrubber.value = 0;
  fpsSlider.value = Math.round(a.fps || 20);
  fpsLabel.textContent = fpsSlider.value;
  if (params.has('frame')) {
    const wanted = parseInt(params.get('frame'), 10);
    frame = isNaN(wanted) ? 0 : Math.max(0, Math.min(a.preview_frames.length - 1, wanted));
    playing = false;
    playBtn.textContent = 'Играть';
  }
  updateStats();
}

function updateStats() {
  const a = ANIMS[curIdx];
  const pts = a.preview_frames[frame] || [];
  const maxP = Math.max(...a.preview_frames.map(f => f.length), 0);
  frameLabel.textContent = (frame + 1) + '/' + a.preview_frames.length;
  scrubber.value = frame;
  statsEl.innerHTML =
    'Play: <code>/function ' + a.play + '</code><br>' +
    'World: <code>/function ' + a.play_at + '</code><br>' +
    'Режим: <b>' + a.mode + '</b> · Длительность: <b>' + a.duration_sec + 's</b><br>' +
    'Частиц в кадре: <b>' + pts.length + '</b> (пик: <b>' + maxP + '</b>)';
}

animSelect.addEventListener('change', () => loadAnim(Number(animSelect.value)));
scrubber.addEventListener('input', () => { frame = Number(scrubber.value); updateStats(); });
fpsSlider.addEventListener('input', () => { fpsLabel.textContent = fpsSlider.value; });
playBtn.addEventListener('click', () => { playing = !playing; playBtn.textContent = playing ? 'Пауза' : 'Играть'; });
document.getElementById('stepBtn').addEventListener('click', () => {
  playing = false; playBtn.textContent = 'Играть';
  frame = (frame + 1) % ANIMS[curIdx].preview_frames.length;
  updateStats();
});
document.getElementById('resetCam').addEventListener('click', () => { yaw = autoYaw; pitch = autoPitch; dist = autoDist; });
window.addEventListener('keydown', e => { if (e.code === 'Space') { e.preventDefault(); playBtn.click(); } });

canvas.addEventListener('mousedown', e => { dragging = true; lx = e.clientX; ly = e.clientY; });
window.addEventListener('mouseup', () => dragging = false);
window.addEventListener('mousemove', e => {
  if (!dragging) return;
  yaw += (e.clientX - lx) * 0.008;
  pitch = Math.max(-1.4, Math.min(1.4, pitch + (e.clientY - ly) * 0.008));
  lx = e.clientX; ly = e.clientY;
});
canvas.addEventListener('wheel', e => {
  dist = Math.max(2.0, Math.min(90.0, dist + e.deltaY * 0.01));
});

function project(x, y, z) {
  if (firstPerson) {
    if (z <= 0.15) return null;
    const fov = Math.min(canvas.width, canvas.height) * 0.85;
    return {
      sx: canvas.width / 2 + (x * fov) / z,
      sy: canvas.height / 2 - (y * fov) / z,
      z: z,
      scale: fov / z
    };
  }
  const px = x - focusX, py = y - focusY, pz = z - focusZ;
  const cy = Math.cos(yaw), sy = Math.sin(yaw);
  const cp = Math.cos(pitch), sp = Math.sin(pitch);
  const x1 = px * cy - pz * sy;
  const z1 = px * sy + pz * cy;
  const y2 = py * cp - z1 * sp;
  const z2 = py * sp + z1 * cp + dist;
  if (z2 <= 0.2) return null;
  const fov = Math.min(canvas.width, canvas.height) * 0.85;
  return {
    sx: canvas.width / 2 + (x1 * fov) / z2,
    sy: canvas.height / 2 - (y2 * fov) / z2,
    z: z2,
    scale: fov / z2
  };
}

function drawLine3D(a, b, color, width = 1) {
  const pa = project(a[0], a[1], a[2]);
  const pb = project(b[0], b[1], b[2]);
  if (!pa || !pb) return;
  ctx.strokeStyle = color;
  ctx.lineWidth = width * devicePixelRatio;
  ctx.beginPath();
  ctx.moveTo(pa.sx, pa.sy);
  ctx.lineTo(pb.sx, pb.sy);
  ctx.stroke();
}

function render(ts) {
  const dt = lastTime ? (ts - lastTime) / 1000 : 0;
  lastTime = ts;
  const a = ANIMS[curIdx];
  if (playing && a.preview_frames.length > 1) {
    acc += dt * Number(fpsSlider.value);
    if (acc >= 1) {
      frame = (frame + Math.floor(acc)) % a.preview_frames.length;
      acc -= Math.floor(acc);
      updateStats();
    }
  }

  const bg = ctx.createRadialGradient(canvas.width * 0.5, canvas.height * 0.55, 0,
    canvas.width * 0.5, canvas.height * 0.55, Math.max(canvas.width, canvas.height) * 0.75);
  bg.addColorStop(0, '#0a1726');
  bg.addColorStop(0.55, '#060c15');
  bg.addColorStop(1, '#030609');
  ctx.fillStyle = bg;
  ctx.fillRect(0, 0, canvas.width, canvas.height);

  // Сетка блоков (шаг 4) — масштаб для 20-блочного конуса
  if (!firstPerson) for (let i = -12; i <= 12; i += 4) {
    drawLine3D([i, 0, -12], [i, 0, 12], i === 0 ? '#2b3b55' : '#131c2a', 1);
    drawLine3D([-12, 0, i], [12, 0, i], i === 0 ? '#2b3b55' : '#131c2a', 1);
  }
  // Оси X/Y/Z
  drawLine3D([0, 0, 0], [1.5, 0, 0], '#ff5555', 1.5);
  drawLine3D([0, 0, 0], [0, 1.5, 0], '#50fa7b', 1.5);
  drawLine3D([0, 0, 0], [0, 0, 1.5], '#62a0ea', 1.5);

  // Хитбокс игрока (0.6 x 1.8 x 0.6)
  const w = 0.3, h = 1.8;
  const corners = [
    [-w,0,-w],[w,0,-w],[w,0,w],[-w,0,w],
    [-w,h,-w],[w,h,-w],[w,h,w],[-w,h,w]
  ];
  if (!firstPerson) [[0,1],[1,2],[2,3],[3,0],[4,5],[5,6],[6,7],[7,4],[0,4],[1,5],[2,6],[3,7]]
    .forEach(([i,j]) => drawLine3D(corners[i], corners[j], 'rgba(125,249,255,0.28)', 1));

  // Частицы (сортировка по глубине). Local-кадры в игре висят на глазах (+1.62)
  const eyeY = a.local_frames ? 1.62 : 0.0;
  const pts = (a.preview_frames[frame] || []).map(p => {
    const pr = project(p[0], p[1] + eyeY, p[2]);
    return pr ? { pr, color: p[3], size: p[4] } : null;
  }).filter(Boolean).sort((u, v) => v.pr.z - u.pr.z);

  ctx.globalCompositeOperation = 'lighter';
  for (const item of pts) {
    const r = Math.min(52, Math.max(2.0, item.size * 0.09 * item.pr.scale));
    const near = firstPerson ? Math.min(1.0, item.pr.z / 6.0) : 1.0;
    // компактное ядро; мягкое свечение добавляет bloom-проход ниже
    ctx.globalAlpha = 0.055;
    ctx.fillStyle = item.color;
    ctx.beginPath();
    ctx.arc(item.pr.sx, item.pr.sy, r * 1.9, 0, Math.PI * 2);
    ctx.fill();
    ctx.globalAlpha = 0.55 + 0.45 * near;
    ctx.beginPath();
    ctx.arc(item.pr.sx, item.pr.sy, r, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.globalCompositeOperation = 'source-over';
  ctx.globalAlpha = 1.0;

  // Мягкий bloom: downsample -> blur -> additive composite.
  bctx.clearRect(0, 0, bloom.width, bloom.height);
  bctx.drawImage(canvas, 0, 0, bloom.width, bloom.height);
  ctx.save();
  ctx.globalCompositeOperation = 'lighter';
  ctx.filter = 'blur(7px)';
  ctx.globalAlpha = 0.62;
  ctx.drawImage(bloom, 0, 0, canvas.width, canvas.height);
  ctx.restore();

  // Виньетка
  const vg = ctx.createRadialGradient(canvas.width * 0.5, canvas.height * 0.5,
    Math.min(canvas.width, canvas.height) * 0.35,
    canvas.width * 0.5, canvas.height * 0.5, Math.max(canvas.width, canvas.height) * 0.72);
  vg.addColorStop(0, 'rgba(0,0,0,0)');
  vg.addColorStop(1, 'rgba(0,0,0,0.55)');
  ctx.fillStyle = vg;
  ctx.fillRect(0, 0, canvas.width, canvas.height);

  requestAnimationFrame(render);
}

if (ANIMS.length) { loadAnim(0); requestAnimationFrame(render); }
</script>
</body>
</html>
"""


def write_preview(animations, output_path):
    """Записать автономный 3D HTML5-превью файл для всех анимаций с preview_frames."""
    valid = [a for a in animations if a.get("preview_frames")]
    if not valid:
        return None
    out = os.path.abspath(output_path)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    html = _HTML_TEMPLATE.replace("__ANIMS_JSON__", json.dumps(valid, ensure_ascii=False))
    with open(out, "w", encoding="utf-8", newline="\n") as h:
        h.write(html)
    return out