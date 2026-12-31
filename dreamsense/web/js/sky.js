// 꿈 별자리: 꿈 = 별, 반복해 등장하는 상징 = 별자리의 이름표. 같은 상징을 가진 꿈끼리 선으로 이어진다.
import { color, rgba, seeded } from './palette.js';

const TAU = Math.PI * 2;

// 힘-기반 배치. 입력이 같으면 결과가 같다(난수를 id로 시드).
export function layout(data) {
  const nodes = [];
  const index = new Map();
  const add = (node) => {
    const rand = seeded(node.key);
    const angle = rand() * TAU;
    const radius = 60 + rand() * 260;
    index.set(node.key, nodes.length);
    nodes.push({ ...node, x: Math.cos(angle) * radius, y: Math.sin(angle) * radius, vx: 0, vy: 0, phase: rand() * TAU });
  };
  data.dreams.forEach((d) => add({ key: d.id, type: 'dream', ref: d }));
  data.symbols.forEach((s) => add({ key: `s:${s.word}`, type: 'symbol', ref: s }));
  const links = data.links
    .map(([dream, word]) => [index.get(dream), index.get(`s:${word}`)])
    .filter(([a, b]) => a !== undefined && b !== undefined);

  for (let step = 0; step < 320; step += 1) {
    const cool = 1 - step / 340;
    for (let i = 0; i < nodes.length; i += 1) {
      const a = nodes[i];
      for (let j = i + 1; j < nodes.length; j += 1) {
        const b = nodes[j];
        let dx = a.x - b.x;
        let dy = a.y - b.y;
        const d2 = dx * dx + dy * dy || 1;
        const force = (a.type === 'symbol' && b.type === 'symbol' ? 5200 : 2300) / d2;
        dx *= force / Math.sqrt(d2) * 1;
        dy *= force / Math.sqrt(d2) * 1;
        a.vx += dx; a.vy += dy; b.vx -= dx; b.vy -= dy;
      }
      a.vx -= a.x * 0.0022;
      a.vy -= a.y * 0.0034;
    }
    for (const [i, j] of links) {
      const a = nodes[i];
      const b = nodes[j];
      const dx = b.x - a.x;
      const dy = b.y - a.y;
      const d = Math.hypot(dx, dy) || 1;
      const pull = (d - 70) * 0.012;
      a.vx += (dx / d) * pull; a.vy += (dy / d) * pull;
      b.vx -= (dx / d) * pull; b.vy -= (dy / d) * pull;
    }
    for (const n of nodes) {
      const speed = Math.hypot(n.vx, n.vy);
      const limit = 14 * cool + 0.5;
      if (speed > limit) { n.vx *= limit / speed; n.vy *= limit / speed; }
      n.x += n.vx; n.y += n.vy;
      n.vx *= 0.62; n.vy *= 0.62;
    }
  }
  return { nodes, links };
}

export function createSky(canvas, data, { onSelect = () => {}, onHover = () => {} } = {}) {
  const g = canvas.getContext('2d');
  const { nodes, links } = layout(data);
  const near = nodes.map(() => new Set());
  links.forEach(([a, b]) => { near[a].add(b); near[b].add(a); });
  const still = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const dust = seeded('dust');
  const backdrop = Array.from({ length: 170 }, () => ({ x: dust(), y: dust(), r: dust() ** 3 * 1.3 + 0.2, a: dust() * 0.45 + 0.1, p: dust() * TAU }));

  let view = { x: 0, y: 0, scale: 1 };
  let size = { w: 0, h: 0, dpr: 1 };
  let hover = -1;
  let filter = null;
  let drag = null;
  let frame = 0;
  let alive = true;
  const pointers = new Map();

  function fit() {
    const rect = canvas.getBoundingClientRect();
    size = { w: rect.width, h: rect.height, dpr: Math.min(2, window.devicePixelRatio || 1) };
    canvas.width = Math.round(size.w * size.dpr);
    canvas.height = Math.round(size.h * size.dpr);
    if (!nodes.length || !size.w) return;
    const span = (values) => Math.max(...values) - Math.min(...values);
    // 화면이 세로인데 별자리가 가로로 퍼져 있으면(반대도) 눕혀서 화면을 채운다.
    if ((span(nodes.map((n) => n.x)) > span(nodes.map((n) => n.y))) !== (size.w > size.h)) {
      nodes.forEach((n) => { [n.x, n.y] = [n.y, n.x]; });
    }
    const xs = nodes.map((n) => n.x);
    const ys = nodes.map((n) => n.y);
    const bw = Math.max(...xs) - Math.min(...xs) + 110;
    const bh = Math.max(...ys) - Math.min(...ys) + 110;
    const scale = Math.max(0.35, Math.min(1.5, size.w / bw, size.h / bh));
    view = { scale, x: size.w / 2 - ((Math.max(...xs) + Math.min(...xs)) / 2) * scale, y: size.h / 2 - ((Math.max(...ys) + Math.min(...ys)) / 2) * scale };
    draw(performance.now());
  }

  const pos = (n, t) => {
    const drift = still ? 0 : 2.2;
    return [
      n.x * view.scale + view.x + Math.sin(t / 2600 + n.phase) * drift,
      n.y * view.scale + view.y + Math.cos(t / 3100 + n.phase) * drift,
    ];
  };

  const lit = (i) => {
    const n = nodes[i];
    if (filter && n.type === 'dream' && n.ref.primary !== filter) return false;
    if (hover < 0) return true;
    return i === hover || near[hover].has(i) || (nodes[hover].type === 'dream' && [...near[hover]].some((s) => near[s].has(i)));
  };

  function draw(t) {
    const ink = color('ink');
    g.setTransform(size.dpr, 0, 0, size.dpr, 0, 0);
    g.clearRect(0, 0, size.w, size.h);
    for (const s of backdrop) {
      g.fillStyle = rgba(ink, s.a * (still ? 1 : 0.75 + 0.25 * Math.sin(t / 900 + s.p)));
      g.beginPath();
      g.arc(s.x * size.w, s.y * size.h, s.r, 0, TAU);
      g.fill();
    }
    for (const [a, b] of links) {
      const on = hover >= 0 && lit(a) && lit(b);
      const [x1, y1] = pos(nodes[a], t);
      const [x2, y2] = pos(nodes[b], t);
      const tint = color(nodes[a].ref.primary || 'none');
      g.strokeStyle = rgba(tint, on ? 0.75 : hover >= 0 || (filter && nodes[a].ref.primary !== filter) ? 0.05 : 0.22);
      g.lineWidth = on ? 1.4 : 0.8;
      g.beginPath();
      g.moveTo(x1, y1);
      g.lineTo(x2, y2);
      g.stroke();
    }
    const placed = [];
    nodes.forEach((n, i) => {
      if (n.type !== 'dream') return;
      const [x, y] = pos(n, t);
      const alpha = lit(i) ? 1 : 0.14;
      const tint = color(n.ref.primary || 'none');
      const r = (3.2 + (n.ref.intensity || 0.3) * 4.2) * Math.sqrt(view.scale) * (i === hover ? 1.5 : 1);
      const halo = g.createRadialGradient(x, y, 0, x, y, r * 4.4);
      halo.addColorStop(0, rgba(tint, 0.55 * alpha));
      halo.addColorStop(1, rgba(tint, 0));
      g.fillStyle = halo;
      g.fillRect(x - r * 4.4, y - r * 4.4, r * 8.8, r * 8.8);
      g.fillStyle = rgba(tint, alpha);
      g.beginPath();
      g.arc(x, y, r, 0, TAU);
      g.fill();
      g.fillStyle = rgba(ink, 0.92 * alpha);
      g.beginPath();
      g.arc(x, y, r * 0.42, 0, TAU);
      g.fill();
    });
    const family = getComputedStyle(canvas).fontFamily || 'sans-serif';
    const symbols = nodes.map((n, i) => [n, i]).filter(([n]) => n.type === 'symbol').sort((a, b) => b[0].ref.count - a[0].ref.count);
    for (const [n, i] of symbols) {
      const [x, y] = pos(n, t);
      const alpha = lit(i) ? 1 : 0.16;
      const px = Math.min(19, 11 + Math.sqrt(n.ref.count) * 2.1) * Math.max(0.85, Math.min(1.15, view.scale));
      g.font = `${i === hover ? 700 : 500} ${px}px ${family}`;
      const width = g.measureText(n.ref.word).width;
      const box = [x - width / 2 - 3, y - px / 2 - 2, width + 6, px + 4];
      const clash = placed.some((p) => box[0] < p[0] + p[2] && box[0] + box[2] > p[0] && box[1] < p[1] + p[3] && box[1] + box[3] > p[1]);
      g.fillStyle = rgba(ink, 0.55 * alpha);
      g.beginPath();
      g.arc(x, y, 1.4, 0, TAU);
      g.fill();
      if (clash && i !== hover) continue;
      placed.push(box);
      g.textAlign = 'center';
      g.textBaseline = 'middle';
      g.shadowColor = rgba(color('night'), 0.95);
      g.shadowBlur = 6;
      g.fillStyle = rgba(ink, 0.9 * alpha);
      g.fillText(n.ref.word, x, y - (i === hover ? 1 : 0));
      g.shadowBlur = 0;
    }
  }

  function loop(t) {
    if (!alive) return;
    if (!document.hidden && canvas.offsetParent !== null) draw(t);
    frame = requestAnimationFrame(loop);
  }

  function hit(event) {
    const rect = canvas.getBoundingClientRect();
    const px = event.clientX - rect.left;
    const py = event.clientY - rect.top;
    let best = -1;
    let bestD = event.pointerType === 'touch' ? 26 : 18;
    const t = performance.now();
    nodes.forEach((n, i) => {
      const [x, y] = pos(n, t);
      const d = Math.hypot(px - x, py - y);
      if (d < bestD) { best = i; bestD = d; }
    });
    return best;
  }

  function setHover(i) {
    if (i === hover) return;
    hover = i;
    canvas.style.cursor = i >= 0 && nodes[i].type === 'dream' ? 'pointer' : drag ? 'grabbing' : 'grab';
    onHover(i >= 0 ? { type: nodes[i].type, ...nodes[i].ref, degree: near[i].size } : null);
    if (still) draw(performance.now());
  }

  function zoomAt(factor, cx, cy) {
    const scale = Math.max(0.3, Math.min(3, view.scale * factor));
    view = { scale, x: cx - ((cx - view.x) / view.scale) * scale, y: cy - ((cy - view.y) / view.scale) * scale };
    if (still) draw(performance.now());
  }

  const onCancel = (e) => {
    pointers.delete(e.pointerId);
    if (pointers.size === 0) drag = null;
  };
  const onDown = (e) => {
    canvas.setPointerCapture(e.pointerId);
    pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
    drag = { x: e.clientX, y: e.clientY, moved: 0 };
  };
  const onMove = (e) => {
    const prev = pointers.get(e.pointerId);
    if (pointers.size === 2 && prev) {
      const other = [...pointers.entries()].find(([id]) => id !== e.pointerId)[1];
      const before = Math.hypot(prev.x - other.x, prev.y - other.y) || 1;
      const after = Math.hypot(e.clientX - other.x, e.clientY - other.y);
      const rect = canvas.getBoundingClientRect();
      zoomAt(after / before, (e.clientX + other.x) / 2 - rect.left, (e.clientY + other.y) / 2 - rect.top);
      pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
      drag.moved = 99;
      return;
    }
    if (drag && prev) {
      view.x += e.clientX - drag.x;
      view.y += e.clientY - drag.y;
      drag.moved += Math.abs(e.clientX - drag.x) + Math.abs(e.clientY - drag.y);
      drag.x = e.clientX;
      drag.y = e.clientY;
      pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
      if (still) draw(performance.now());
      return;
    }
    setHover(hit(e));
  };
  const onUp = (e) => {
    const clicked = drag && drag.moved < 6;
    pointers.delete(e.pointerId);
    if (pointers.size === 0) drag = null;
    if (!clicked) return;
    const i = hit(e);
    // 손가락은 마우스처럼 올려 볼 수 없으니, 첫 탭은 어떤 꿈인지 보여 주고 다음 탭에 연다.
    if (i >= 0 && nodes[i].type === 'dream' && (e.pointerType !== 'touch' || i === hover)) onSelect(nodes[i].ref.id);
    else setHover(i);
  };
  const onWheel = (e) => {
    e.preventDefault();
    const rect = canvas.getBoundingClientRect();
    zoomAt(Math.exp(-e.deltaY * 0.0015), e.clientX - rect.left, e.clientY - rect.top);
  };
  // 손가락을 떼면 pointerleave 가 오므로, 터치 미리보기는 지우지 않는다.
  const onLeave = (e) => { if (!drag && e.pointerType !== 'touch') setHover(-1); };

  canvas.addEventListener('pointerdown', onDown);
  canvas.addEventListener('pointermove', onMove);
  canvas.addEventListener('pointerup', onUp);
  canvas.addEventListener('pointercancel', onCancel);
  canvas.addEventListener('pointerleave', onLeave);
  canvas.addEventListener('wheel', onWheel, { passive: false });
  const resize = new ResizeObserver(fit);
  resize.observe(canvas);
  fit();
  frame = requestAnimationFrame(loop);

  return {
    setFilter(next) { filter = next; if (still) draw(performance.now()); },
    zoom(factor) { zoomAt(factor, size.w / 2, size.h / 2); },
    reset: fit,
    destroy() {
      alive = false;
      cancelAnimationFrame(frame);
      resize.disconnect();
      canvas.removeEventListener('pointerdown', onDown);
      canvas.removeEventListener('pointermove', onMove);
      canvas.removeEventListener('pointerup', onUp);
      canvas.removeEventListener('pointercancel', onCancel);
      canvas.removeEventListener('pointerleave', onLeave);
      canvas.removeEventListener('wheel', onWheel);
    },
  };
}
