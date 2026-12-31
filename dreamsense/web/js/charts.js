// 감정 흐름(문장별)과 감정의 물결(날짜별) 그래프.
import { FAMILIES, FAMILY_LABEL, color, rgba } from './palette.js';
import { localDate } from './ui.js';

// 위: 편안한 감정, 아래: 힘든 감정, 가운데: 혼란·뚜렷하지 않음
const LIFT = { joy: 1, calm: 0.6, confusion: 0.05, sadness: -0.75, anger: -0.85, fear: -1 };

function setup(canvas) {
  const width = canvas.clientWidth || canvas.parentElement.clientWidth || 600;
  const height = Number(canvas.dataset.height || canvas.getAttribute('height')) || 180;
  canvas.dataset.height = height;
  const dpr = Math.min(2, window.devicePixelRatio || 1);
  canvas.width = Math.round(width * dpr);
  canvas.height = Math.round(height * dpr);
  canvas.style.height = `${height}px`;
  const g = canvas.getContext('2d');
  g.setTransform(dpr, 0, 0, dpr, 0, 0);
  g.clearRect(0, 0, width, height);
  const font = getComputedStyle(document.body).fontFamily;
  return { g, width, height, font };
}

export function drawArc(canvas, sentences) {
  const { g, width, height, font } = setup(canvas);
  const ink = color('ink');
  const pad = { x: 22, top: 14, bottom: 26 };
  const mid = pad.top + (height - pad.top - pad.bottom) / 2;
  const reach = (height - pad.top - pad.bottom) / 2 - 6;
  const points = sentences.map((s, i) => ({
    x: sentences.length === 1 ? width / 2 : pad.x + (i / (sentences.length - 1)) * (width - pad.x * 2),
    y: mid - (s.primary ? LIFT[s.primary] * (0.35 + 0.65 * s.intensity) : 0) * reach,
    family: s.primary,
    intensity: s.intensity,
  }));
  g.strokeStyle = rgba(ink, 0.18);
  g.setLineDash([3, 5]);
  g.beginPath();
  g.moveTo(0, mid);
  g.lineTo(width, mid);
  g.stroke();
  g.setLineDash([]);
  g.strokeStyle = rgba(ink, 0.55);
  g.lineWidth = 1.5;
  g.beginPath();
  points.forEach((p, i) => {
    if (!i) g.moveTo(p.x, p.y);
    else {
      const prev = points[i - 1];
      const half = (p.x - prev.x) / 2;
      g.bezierCurveTo(prev.x + half, prev.y, p.x - half, p.y, p.x, p.y);
    }
  });
  g.stroke();
  const step = Math.max(1, Math.ceil(points.length / Math.max(1, Math.floor(width / 46))));
  points.forEach((p, i) => {
    const tint = color(p.family || 'none');
    g.fillStyle = rgba(tint, 0.25);
    g.beginPath();
    g.arc(p.x, p.y, 9, 0, Math.PI * 2);
    g.fill();
    g.fillStyle = tint;
    g.beginPath();
    g.arc(p.x, p.y, 4.5, 0, Math.PI * 2);
    g.fill();
    if (i % step) return;
    g.fillStyle = rgba(ink, 0.75);
    g.font = `12px ${font}`;
    g.textAlign = 'center';
    g.fillText(p.family ? FAMILY_LABEL[p.family] : '·', p.x, height - 8);
  });
}

// 날짜별 감정 비율을 쌓은 면. 꿈이 없는 날은 건너뛴다.
export function drawTrend(canvas, series) {
  const { g, width, height, font } = setup(canvas);
  const ink = color('ink');
  const felt = series.filter((s) => s.primary);
  g.font = `12px ${font}`;
  if (!felt.length) {
    g.fillStyle = rgba(ink, 0.6);
    g.textAlign = 'center';
    g.fillText('감정이 담긴 꿈이 쌓이면 물결이 보여요', width / 2, height / 2);
    return;
  }
  const span = (localDate(felt.at(-1).date) - localDate(felt[0].date)) / 86400000;
  const size = span > 75 ? 14 : span > 24 ? 5 : 1;
  const bins = new Map();
  for (const s of felt) {
    const key = Math.floor((localDate(s.date) - localDate(felt[0].date)) / 86400000 / size);
    const bin = bins.get(key) || { key, n: 0, date: s.date, sum: Object.fromEntries(FAMILIES.map((f) => [f, 0])) };
    FAMILIES.forEach((f) => { bin.sum[f] += s.families[f]; });
    bin.n += 1;
    bins.set(key, bin);
  }
  const list = [...bins.values()].sort((a, b) => a.key - b.key);
  if (list.length === 1) list.push({ ...list[0], key: list[0].key + 1 });
  const bottom = height - 22;
  const x = (bin) => 4 + ((bin.key - list[0].key) / (list.at(-1).key - list[0].key)) * (width - 8);
  const stack = list.map(() => 0);
  for (const family of FAMILIES) {
    const lower = stack.slice();
    list.forEach((bin, i) => { stack[i] += bin.sum[family] / bin.n; });
    const y = (v) => bottom - v * (bottom - 8);
    g.beginPath();
    list.forEach((bin, i) => {
      if (!i) g.moveTo(x(bin), y(stack[i]));
      else {
        const half = (x(bin) - x(list[i - 1])) / 2;
        g.bezierCurveTo(x(list[i - 1]) + half, y(stack[i - 1]), x(bin) - half, y(stack[i]), x(bin), y(stack[i]));
      }
    });
    for (let i = list.length - 1; i >= 0; i -= 1) {
      if (i === list.length - 1) g.lineTo(x(list[i]), y(lower[i]));
      else {
        const half = (x(list[i + 1]) - x(list[i])) / 2;
        g.bezierCurveTo(x(list[i + 1]) - half, y(lower[i + 1]), x(list[i]) + half, y(lower[i]), x(list[i]), y(lower[i]));
      }
    }
    g.fillStyle = rgba(color(family), 0.72);
    g.fill();
  }
  g.fillStyle = rgba(ink, 0.7);
  const short = (iso) => `${localDate(iso).getMonth() + 1}/${localDate(iso).getDate()}`;
  g.textAlign = 'left';
  g.fillText(short(felt[0].date), 4, height - 6);
  g.textAlign = 'right';
  g.fillText(short(felt.at(-1).date), width - 4, height - 6);
}
