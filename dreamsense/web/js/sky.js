// 밤하늘 조작: 우주를 돌려 보고, 별자리로 날아가고, 별을 눌러 꿈을 연다.
// 우주와 별은 WebGL(sky-gl.js)이, 별자리 선과 이름은 위에 겹친 2D 캔버스가 그린다.
import { FAMILIES, color, mix, rgba } from './palette.js';
import { cameraFrame, facing, fitDistance, PITCH_LIMIT, projector } from './sky-camera.js';
import { createRenderer } from './sky-gl.js';
import { buildScene, starPosition } from './sky-scene.js';

const renderers = new WeakMap(); // 하늘 상자는 한 번만 굽고 다시 쓴다
const clamp = (v, low, high) => Math.min(high, Math.max(low, v));
const ease = (t) => (t < 0.5 ? 4 * t * t * t : 1 - ((-2 * t + 2) ** 3) / 2);
const SERIF = '"Gowun Batang", serif';

function rendererFor(canvas) {
  if (!renderers.has(canvas)) {
    let made = null;
    try {
      made = createRenderer(canvas);
    } catch (error) {
      console.warn('WebGL 하늘을 만들지 못해 평면으로 그려요', error);
    }
    renderers.set(canvas, made);
  }
  return renderers.get(canvas);
}

function segmentDistance(x, y, a, b) {
  const dx = b.x - a.x;
  const dy = b.y - a.y;
  const t = clamp(((x - a.x) * dx + (y - a.y) * dy) / (dx * dx + dy * dy || 1), 0, 1);
  return Math.hypot(x - a.x - dx * t, y - a.y - dy * t);
}

export function createSky(canvas, glCanvas, data, { onSelect = () => {}, onHover = () => {}, onFocus = () => {}, inset = 150 } = {}) {
  const g = canvas.getContext('2d');
  const box = canvas.getBoundingClientRect();
  const scene = buildScene(data, box.width && box.height ? box.width / box.height : 1.6);
  const renderer = rendererFor(glCanvas);
  renderer?.setScene(scene);
  canvas.dataset.renderer = renderer ? 'webgl2' : '2d';
  canvas.dataset.focus = '';
  const still = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const range = 2.2 * scene.radius + 4;

  let size = { w: 0, h: 0, dpr: 1 };
  let camera = null;
  let flight = null;
  let focus = -1;
  let hover = { star: -1, group: -1 };
  let filter = -1;
  let drag = null;
  let touched = -Infinity;
  let sway = 0;
  let screen = [];
  let labels = [];
  let meteor = null;
  let nextMeteor = performance.now() + 3500;
  let frame = 0;
  let last = 0;
  let drawn = '';
  let alive = true;
  const pointers = new Map();

  const summary = (index) => {
    const group = scene.groups[index];
    return { index, name: group.name, count: group.count, shape: group.shape };
  };

  function home(yaw = 0) {
    const view = { yaw, pitch: 0.14, target: [...scene.center] };
    view.distance = fitDistance(scene.bodies, scene.center, yaw, view.pitch, size.w, size.h, inset) * 0.93;
    return view;
  }

  function focusView(index) {
    const group = scene.groups[index];
    const view = { ...facing(group.center), target: [...group.center] };
    // 흩어진 희미한 별이 아니라 모양에 맞춰 가까이 간다.
    view.distance = fitDistance([{ at: group.center, radius: group.figureRadius * 1.3 }], group.center, view.yaw, view.pitch, size.w, size.h, inset);
    return view;
  }

  // 별자리를 보는 동안 살짝 흔들어 깊이를 드러낸다.
  const swayed = () => ({
    yaw: camera.yaw + 0.22 * Math.sin(sway * 0.00046),
    pitch: clamp(camera.pitch + 0.08 * Math.sin(sway * 0.00031), -PITCH_LIMIT, PITCH_LIMIT),
  });
  function settle() {
    if (camera) Object.assign(camera, swayed());
    sway = 0;
  }
  const viewed = () => ({ ...camera, ...swayed() });

  function flyTo(to, ms = 1300) {
    if (still || !camera) {
      camera = to;
      flight = null;
      return;
    }
    const turn = Math.atan2(Math.sin(to.yaw - camera.yaw), Math.cos(to.yaw - camera.yaw));
    flight = { from: { ...camera, target: [...camera.target] }, to, turn, start: performance.now(), ms };
  }

  function step(now, dt) {
    if (flight) {
      const t = clamp((now - flight.start) / flight.ms, 0, 1);
      const k = ease(t);
      const { from, to, turn } = flight;
      camera = {
        yaw: from.yaw + turn * k,
        pitch: from.pitch + (to.pitch - from.pitch) * k,
        distance: from.distance * (to.distance / from.distance) ** k,
        target: from.target.map((v, i) => v + (to.target[i] - v) * k),
      };
      if (t === 1) flight = null;
    } else if (!still && !pointers.size && hover.star < 0 && now - touched > 2500) {
      if (focus >= 0) sway += dt;
      else if (hover.group < 0) camera.yaw += dt * 0.00003;
    }
  }

  const fog = (p, view) => clamp(1 - (p.z - view.distance) / range, 0.34, 1);
  // 별빛의 눈에 보이는 반지름. 선은 이만큼 떨어져서 시작한다.
  const gapOf = (i, p) => clamp(scene.stars[i].size * p.k * 0.24 + 3, 5, 14);
  const lit = (i) => filter < 0 || scene.stars[i].family === filter;

  function paintFlat(view) {
    g.fillStyle = color('night');
    g.fillRect(0, 0, size.w, size.h);
    scene.stars.forEach((s, i) => {
      const p = screen[i];
      if (!p) return;
      g.fillStyle = rgba(color(FAMILIES[s.family] || 'none'), fog(p, view) * (lit(i) ? 1 : 0.12));
      g.beginPath();
      g.arc(p.x, p.y, Math.max(1.5, s.size * p.k * 0.14), 0, Math.PI * 2);
      g.fill();
    });
  }

  function paintLines(view) {
    const ink = color('ink');
    g.lineCap = 'round';
    scene.groups.forEach((group, index) => {
      const active = index === focus || index === hover.group;
      const dim = focus >= 0 && index !== focus ? 0.22 : 1;
      const tint = color(FAMILIES[group.family] || 'none');
      for (const [a, b] of group.lines) {
        const p = screen[a];
        const q = screen[b];
        if (!p || !q) continue;
        const length = Math.hypot(q.x - p.x, q.y - p.y);
        const from = gapOf(a, p);
        const to = gapOf(b, q);
        if (length <= from + to + 2) continue;
        const ux = (q.x - p.x) / length;
        const uy = (q.y - p.y) / length;
        const alpha = ((fog(p, view) + fog(q, view)) / 2) * dim * (lit(a) && lit(b) ? 1 : 0.18);
        g.beginPath();
        g.moveTo(p.x + ux * from, p.y + uy * from);
        g.lineTo(q.x - ux * to, q.y - uy * to);
        if (active) {
          g.strokeStyle = rgba(tint, 0.24 * alpha);
          g.lineWidth = 7;
          g.stroke();
        }
        g.strokeStyle = rgba(active ? ink : mix(ink, tint, 0.45), (active ? 0.85 : 0.46) * alpha);
        g.lineWidth = active ? 1.3 : 1;
        g.stroke();
      }
    });
  }

  function write(text, x, y, font, alpha, spacing = '0px') {
    g.font = font;
    if ('letterSpacing' in g) g.letterSpacing = spacing;
    g.fillStyle = rgba(color('ink'), alpha);
    g.fillText(text, x, y);
    g.fillText(text, x, y);
  }

  const measure = (text, font, spacing = '0px') => {
    g.font = font;
    if ('letterSpacing' in g) g.letterSpacing = spacing;
    return g.measureText(text).width;
  };

  const clashes = (box, boxes) => boxes.some(([x, y, w, h]) => box[0] < x + w && box[0] + box[2] > x && box[1] < y + h && box[1] + box[3] > y);

  // 가까이 본 별자리는 모양의 별마다 그 꿈의 이름을 단다. 오른쪽, 왼쪽, 위, 아래 중 빈 곳에.
  function paintTitles(group, taken) {
    g.textAlign = 'left';
    const font = `400 12px ${SERIF}`;
    for (const i of group.figure) {
      const p = screen[i];
      if (!p || !lit(i)) continue;
      const dream = scene.stars[i].ref;
      const [, month, day] = dream.date.split('-').map(Number);
      const text = `${month}/${day} ${dream.title.length > 11 ? `${dream.title.slice(0, 10)}…` : dream.title}`;
      const width = measure(text, font);
      const gap = gapOf(i, p) + 5;
      const spot = [[p.x + gap, p.y + 4], [p.x - gap - width, p.y + 4], [p.x - width / 2, p.y - gap - 3], [p.x - width / 2, p.y + gap + 11]]
        .find(([x, y]) => x > 4 && x + width < size.w - 4 && y > 74 && y < size.h - 64 && !clashes([x - 2, y - 13, width + 4, 17], taken));
      if (!spot) continue;
      taken.push([spot[0] - 2, spot[1] - 13, width + 4, 17]);
      write(text, spot[0], spot[1], font, 0.84);
    }
    g.textAlign = 'center';
  }

  function paintLabels(view) {
    const found = scene.groups.map((group, index) => {
      const points = group.figure.map((i) => screen[i]).filter(Boolean);
      if (points.length < 2) return null;
      const xs = points.map((p) => p.x);
      const ys = points.map((p) => p.y);
      const box = [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)];
      const span = Math.max(box[2] - box[0], box[3] - box[1]);
      const near = points.reduce((s, p) => s + fog(p, view), 0) / points.length;
      const special = index === focus || index === hover.group;
      return { group, index, box, span, near, special, rank: (special ? 1e6 : 0) + span * near * near + group.count };
    }).filter(Boolean).sort((a, b) => b.rank - a.rank);

    const taken = [];
    const lines = [];
    // 들여다보는 별자리의 별과 선 위에는 뒤쪽 이름표를 올리지 않는다.
    if (focus >= 0) {
      for (const [a, b] of scene.groups[focus].lines) {
        const p = screen[a];
        const q = screen[b];
        if (!p || !q) continue;
        const steps = Math.ceil(Math.hypot(q.x - p.x, q.y - p.y) / 16) || 1;
        for (let i = 0; i <= steps; i += 1) lines.push([p.x + ((q.x - p.x) * i) / steps - 8, p.y + ((q.y - p.y) * i) / steps - 8, 16, 16]);
      }
    }
    labels = [];
    g.textAlign = 'center';
    g.textBaseline = 'alphabetic';
    g.shadowColor = rgba(color('night'), 1);
    g.shadowBlur = 8;
    const stars = scene.groups.flatMap((group) => group.figure).map((i) => screen[i]).filter(Boolean)
      .map((p) => [p.x - 7, p.y - 7, 14, 14]);
    for (const item of found) {
      const { group, index, box, special } = item;
      if (!special && (item.span < 34 || labels.length >= 36 || item.near < 0.45)) continue;
      const px = special ? 20 : clamp(11 + item.span / 45, 12, 17);
      const font = `${special ? 700 : 400} ${px}px ${SERIF}`;
      const width = measure(group.name, font, '0.12em') + 12;
      const middle = (box[0] + box[2]) / 2;
      const level = (box[1] + box[3]) / 2 + px / 2;
      // 아래·위·오른쪽·왼쪽 가운데 다른 이름표와 별을 피하는 곳에 쓴다.
      const spots = [[middle, box[3] + px + 14], [middle, box[1] - (special ? 34 : 20)],
        [box[2] + width / 2 + 12, level], [box[0] - width / 2 - 12, level]]
        .filter(([, y], i) => i === 0 || (y >= 70 + px && y <= size.h - 62))
        .map(([x, y]) => [clamp(x, width / 2 + 4, size.w - width / 2 - 4), clamp(y, 70 + px, size.h - 62)])
        .map(([x, y]) => ({ x, y, rect: [x - width / 2, y - px - 2, width, px + 10] }));
      const free = ({ rect }) => !clashes(rect, taken) && !clashes(rect, lines);
      const spot = spots.find((s) => free(s) && !clashes(s.rect, stars)) || spots.find(free) || (index === focus && spots[0]);
      if (!spot) continue;
      const { x, y, rect } = spot;
      const dim = focus >= 0 && index !== focus ? 0.3 : 1;
      const shown = filter < 0 || group.members.some(lit) ? 1 : 0.22;
      write(group.name, x, y, font, (special ? 1 : 0.82 * item.near) * dim * shown, '0.12em');
      if (special) write(`꿈 ${group.count}편 · ${group.shape} 모양`, x, y + 19, `400 12px ${SERIF}`, 0.72);
      taken.push(special ? [rect[0] - 20, rect[1], rect[2] + 40, rect[3] + 22] : rect);
      labels.push({ index, rect });
      // 들여다보는 별자리가 맨 먼저 오므로, 꿈 제목이 뒤쪽 이름표보다 자리를 먼저 잡는다.
      if (index === focus && !flight) paintTitles(group, taken);
    }
    g.shadowBlur = 0;
    if ('letterSpacing' in g) g.letterSpacing = '0px';
  }

  function paintMarks(now) {
    const p = screen[hover.star];
    if (p) {
      g.strokeStyle = rgba(color('ink'), 0.85);
      g.lineWidth = 1;
      g.beginPath();
      g.arc(p.x, p.y, gapOf(hover.star, p) + 5, 0, Math.PI * 2);
      g.stroke();
    }
    if (still) return;
    if (!meteor && now > nextMeteor) {
      meteor = {
        x: size.w * (0.15 + Math.random() * 0.7), y: size.h * (0.08 + Math.random() * 0.35),
        dx: (Math.random() < 0.5 ? -1 : 1) * (240 + Math.random() * 200), dy: 110 + Math.random() * 130, start: now,
      };
      nextMeteor = now + 7000 + Math.random() * 9000;
    }
    if (!meteor) return;
    const t = (now - meteor.start) / 850;
    if (t >= 1) {
      meteor = null;
      return;
    }
    const x = meteor.x + meteor.dx * t;
    const y = meteor.y + meteor.dy * t;
    const tail = g.createLinearGradient(x, y, x - meteor.dx * 0.24, y - meteor.dy * 0.24);
    tail.addColorStop(0, rgba(color('ink'), 0.9 * Math.sin(Math.PI * t)));
    tail.addColorStop(1, rgba(color('ink'), 0));
    g.strokeStyle = tail;
    g.lineWidth = 1.6;
    g.beginPath();
    g.moveTo(x, y);
    g.lineTo(x - meteor.dx * 0.24, y - meteor.dy * 0.24);
    g.stroke();
  }

  function draw(now) {
    const view = viewed();
    const look = cameraFrame(view);
    const project = projector(look, size.w, size.h);
    renderer?.render({ camera: view, width: size.w, height: size.h, dpr: size.dpr, time: now, filter, focus, range, still });
    screen = scene.stars.map((s) => project(starPosition(s, look.right, look.up)));
    g.setTransform(size.dpr, 0, 0, size.dpr, 0, 0);
    g.clearRect(0, 0, size.w, size.h);
    if (!renderer) paintFlat(view);
    paintLines(view);
    paintLabels(view);
    paintMarks(now);
  }

  function loop(now) {
    if (!alive) return;
    frame = requestAnimationFrame(loop);
    const dt = Math.min(64, now - (last || now));
    last = now;
    if (!camera || document.hidden || canvas.offsetParent === null) return;
    step(now, dt);
    // 움직임을 줄인 환경에서는 달라진 게 있을 때만 다시 그린다.
    const key = still ? JSON.stringify([camera, hover, filter, focus, size]) : '';
    if (still && key === drawn) return;
    drawn = key;
    draw(now);
  }

  function fit() {
    const rect = canvas.getBoundingClientRect();
    if (!rect.width || !rect.height) return;
    size = { w: rect.width, h: rect.height, dpr: Math.min(2, window.devicePixelRatio || 1) };
    for (const item of [canvas, glCanvas]) {
      item.width = Math.round(size.w * size.dpr);
      item.height = Math.round(size.h * size.dpr);
    }
    flight = null;
    sway = 0;
    camera = focus >= 0 ? focusView(focus) : home(camera?.yaw);
    drawn = '';
    draw(performance.now());
  }

  function starAt(x, y, touch) {
    let best = -1;
    let bestScore = Infinity;
    screen.forEach((p, i) => {
      if (!p || !lit(i)) return;
      const distance = Math.hypot(p.x - x, p.y - y);
      if (distance > Math.max(gapOf(i, p) + 3, touch ? 21 : 11)) return;
      const score = distance - (scene.stars[i].figure ? 4 : 0) + (p.z - camera.distance) * 0.25;
      if (score < bestScore) {
        best = i;
        bestScore = score;
      }
    });
    return best;
  }

  // 이름표 → 선 → 모양 안쪽 순서로 어느 별자리를 눌렀는지 찾는다.
  function groupAt(x, y) {
    const tag = labels.find(({ rect: [left, top, w, h] }) => x >= left && x <= left + w && y >= top && y <= top + h);
    if (tag) return tag.index;
    let best = -1;
    let bestScore = 10;
    let inside = -1;
    let smallest = Infinity;
    scene.groups.forEach((group, index) => {
      for (const [a, b] of group.lines) {
        if (screen[a] && screen[b]) {
          const distance = segmentDistance(x, y, screen[a], screen[b]);
          if (distance < bestScore) {
            best = index;
            bestScore = distance;
          }
        }
      }
      const points = group.figure.map((i) => screen[i]).filter(Boolean);
      const xs = points.map((p) => p.x);
      const ys = points.map((p) => p.y);
      const area = (Math.max(...xs) - Math.min(...xs)) * (Math.max(...ys) - Math.min(...ys));
      if (x > Math.min(...xs) && x < Math.max(...xs) && y > Math.min(...ys) && y < Math.max(...ys) && area < smallest) {
        inside = index;
        smallest = area;
      }
    });
    return best >= 0 ? best : inside;
  }

  function setHover(star, group) {
    if (star === hover.star && group === hover.group) return;
    hover = { star, group };
    canvas.style.cursor = star >= 0 || group >= 0 ? 'pointer' : 'grab';
    onHover(star >= 0 ? { type: 'dream', ref: scene.stars[star].ref } : group >= 0 ? { type: 'group', ...summary(group) } : null);
  }

  function focusOn(index) {
    if (!scene.groups[index] || !camera) return;
    settle();
    focus = index;
    touched = performance.now();
    canvas.dataset.focus = scene.groups[index].name;
    flyTo(focusView(index));
    onFocus(summary(index));
  }

  function release(view) {
    focus = -1;
    canvas.dataset.focus = '';
    flyTo(view);
    onFocus(null);
  }

  function unfocus() {
    if (focus < 0) return;
    settle();
    release(home(camera.yaw));
  }

  function reset() {
    if (!camera) return;
    settle();
    release(home());
  }

  function zoom(factor) {
    if (!camera) return;
    flight = null;
    camera.distance = clamp(camera.distance / factor, 3, home().distance * 2.2);
    touched = performance.now();
  }

  function turn(yaw, pitch) {
    flight = null;
    camera.yaw += yaw;
    camera.pitch = clamp(camera.pitch + pitch, -PITCH_LIMIT, PITCH_LIMIT);
    touched = performance.now();
  }

  const local = (event) => {
    const rect = canvas.getBoundingClientRect();
    return [event.clientX - rect.left, event.clientY - rect.top];
  };

  const onDown = (e) => {
    canvas.setPointerCapture(e.pointerId);
    pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
    drag = { x: e.clientX, y: e.clientY, moved: pointers.size > 1 ? 99 : 0 };
    touched = performance.now();
  };

  const onMove = (e) => {
    const before = pointers.get(e.pointerId);
    if (before && pointers.size === 2) {
      const other = [...pointers].find(([id]) => id !== e.pointerId)[1];
      const was = Math.hypot(before.x - other.x, before.y - other.y) || 1;
      const is = Math.hypot(e.clientX - other.x, e.clientY - other.y) || 1;
      pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
      drag.moved = 99;
      zoom(is / was);
      return;
    }
    if (before && drag) {
      const dx = e.clientX - drag.x;
      const dy = e.clientY - drag.y;
      drag.x = e.clientX;
      drag.y = e.clientY;
      drag.moved += Math.abs(dx) + Math.abs(dy);
      pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
      if (drag.moved < 8) return;
      canvas.style.cursor = 'grabbing';
      turn(-dx * 0.0055, dy * 0.0045);
      return;
    }
    if (e.pointerType === 'touch') return;
    const [x, y] = local(e);
    const star = starAt(x, y, false);
    setHover(star, star >= 0 ? -1 : groupAt(x, y));
  };

  const onUp = (e) => {
    const clicked = drag && drag.moved < 8 && pointers.size === 1;
    pointers.delete(e.pointerId);
    if (!pointers.size) drag = null;
    if (!clicked) return;
    touched = performance.now();
    const touch = e.pointerType === 'touch';
    const [x, y] = local(e);
    const star = starAt(x, y, touch);
    if (star >= 0) {
      // 손가락은 올려 볼 수 없으니 첫 탭은 어떤 꿈인지 보여 주고, 다음 탭에 연다.
      if (touch && star !== hover.star) setHover(star, -1);
      else onSelect(scene.stars[star].id);
      return;
    }
    const group = groupAt(x, y);
    setHover(-1, -1);
    if (group >= 0 && group !== focus) focusOn(group);
    else if (group < 0) unfocus();
  };

  const onCancel = (e) => {
    pointers.delete(e.pointerId);
    if (!pointers.size) drag = null;
  };
  // 손가락을 떼면 pointerleave 가 오므로, 터치 미리보기는 지우지 않는다.
  const onLeave = (e) => { if (!pointers.size && e.pointerType !== 'touch') setHover(-1, -1); };
  const onWheel = (e) => {
    e.preventDefault();
    zoom(Math.exp(-e.deltaY * 0.0012));
  };
  const onKey = (e) => {
    const turns = { ArrowLeft: [0.16, 0], ArrowRight: [-0.16, 0], ArrowUp: [0, -0.12], ArrowDown: [0, 0.12] };
    if (turns[e.key]) turn(...turns[e.key]);
    else if (e.key === '+' || e.key === '=') zoom(1.2);
    else if (e.key === '-') zoom(1 / 1.2);
    else if (e.key === 'Home' || e.key === '0') reset();
    else if (e.key === 'Escape') unfocus();
    else if (e.key === 'Enter' && hover.star >= 0) onSelect(scene.stars[hover.star].id);
    else return;
    e.preventDefault();
  };

  const events = { pointerdown: onDown, pointermove: onMove, pointerup: onUp, pointercancel: onCancel, pointerleave: onLeave, keydown: onKey };
  Object.entries(events).forEach(([name, handler]) => canvas.addEventListener(name, handler));
  canvas.addEventListener('wheel', onWheel, { passive: false });
  const resize = new ResizeObserver(fit);
  resize.observe(canvas);
  fit();
  frame = requestAnimationFrame(loop);

  return {
    groups: scene.groups.map((_, index) => summary(index)),
    setFilter(family) { filter = family ? FAMILIES.indexOf(family) : -1; },
    focus: focusOn,
    zoom,
    reset,
    destroy() {
      alive = false;
      cancelAnimationFrame(frame);
      resize.disconnect();
      Object.entries(events).forEach(([name, handler]) => canvas.removeEventListener(name, handler));
      canvas.removeEventListener('wheel', onWheel);
    },
  };
}
