// 꿈 한 편을 한 장의 풍경으로 그린다. 외부 이미지·생성 AI 없이, 분석 결과만으로 결정적으로 생성.
//   하늘색·오로라 = 감정 비율, 달 = 꿈꾼 날의 실제 달 위상, 별 개수 = 기억 명료도,
//   땅 위의 사물 = 꿈에서 뽑은 상징.
import { FAMILIES, color, rgba, mix, seeded, moonPhase } from './palette.js';

const MOTIFS = [
  ['water', ['바다', '물', '강', '호수', '파도', '수영', '해일', '홍수', '섬', '해변', '고래', '상어', '물고기', '배']],
  ['mountain', ['산', '절벽', '언덕']],
  ['forest', ['숲', '나무', '공원', '정원', '꽃', '들판']],
  ['city', ['학교', '교실', '도시', '건물', '아파트', '회사', '병원', '학원', '도서관', '마을', '가게']],
  ['house', ['집', '방', '창문']],
  ['stairs', ['계단', '옥상']],
  ['door', ['문', '열쇠', '엘리베이터']],
  ['road', ['길', '거리', '골목', '다리', '도로']],
  ['vehicle', ['기차', '지하철', '버스', '자동차', '차', '자전거']],
  ['people', ['친구', '가족', '엄마', '아빠', '동생', '할머니', '할아버지', '선생님', '사람', '누나', '형', '언니', '오빠']],
  ['cat', ['고양이', '호랑이']],
  ['dog', ['강아지', '개']],
  ['bird', ['새', '하늘', '날다', '비행기', '천사']],
  ['snake', ['뱀', '용']],
  ['rain', ['비', '눈물', '태풍', '폭풍']],
  ['fire', ['불', '화재', '불꽃']],
  ['mirror', ['거울']],
  ['ghost', ['귀신', '유령', '괴물', '좀비', '그림자', '악마']],
  ['paper', ['시험', '시험지', '책', '편지', '노트']],
];

function motifsOf(analysis) {
  const words = new Set((analysis.symbols || []).map((s) => s.word));
  const themes = new Set((analysis.themes || []).map((t) => t.id));
  const found = MOTIFS.filter(([, keys]) => keys.some((k) => words.has(k))).map(([name]) => name);
  if (themes.has('flying') && !found.includes('bird')) found.push('bird');
  if (themes.has('falling') && !found.includes('stairs')) found.push('mountain');
  if (themes.has('school') && !found.includes('city')) found.push('city');
  return found;
}

export function paintDream(canvas, dream, { width, height, dpr = window.devicePixelRatio || 1 } = {}) {
  const w = width || canvas.clientWidth || 640;
  const h = height || canvas.clientHeight || 400;
  canvas.width = Math.round(w * dpr);
  canvas.height = Math.round(h * dpr);
  const g = canvas.getContext('2d');
  g.setTransform(dpr, 0, 0, dpr, 0, 0);

  const analysis = dream.analysis || {};
  const shares = analysis.families || {};
  const ranked = FAMILIES.filter((f) => shares[f] > 0.04).sort((a, b) => shares[b] - shares[a]);
  const main = color(ranked[0] || 'none');
  const second = color(ranked[1] || ranked[0] || 'none');
  const night = color('night');
  const ink = color('ink');
  const rand = seeded(`${dream.id || ''}|${dream.date || ''}`);
  const unit = Math.min(w, h) / 100;
  const horizon = h * 0.72;

  const sky = g.createLinearGradient(0, 0, 0, horizon);
  sky.addColorStop(0, mix(night, main, 0.1));
  sky.addColorStop(0.62, mix(night, main, 0.34));
  sky.addColorStop(1, mix(night, second, 0.6));
  g.fillStyle = sky;
  g.fillRect(0, 0, w, h);

  // 오로라: 감정마다 한 줄, 비율이 클수록 두껍고 진하다.
  ranked.slice(0, 4).forEach((family, i) => {
    const share = shares[family];
    const base = horizon * (0.22 + i * 0.14 + rand() * 0.06);
    const amp = unit * (5 + rand() * 9);
    const phase = rand() * Math.PI * 2;
    const freq = 1 + rand() * 1.6;
    const thick = unit * (8 + share * 34);
    const band = g.createLinearGradient(0, base - thick, 0, base + thick);
    band.addColorStop(0, rgba(color(family), 0));
    band.addColorStop(0.5, rgba(color(family), 0.14 + share * 0.3));
    band.addColorStop(1, rgba(color(family), 0));
    g.fillStyle = band;
    g.beginPath();
    for (let x = 0; x <= w; x += 6) {
      const y = base + Math.sin((x / w) * Math.PI * 2 * freq + phase) * amp;
      if (x === 0) g.moveTo(x, y - thick);
      else g.lineTo(x, y - thick);
    }
    for (let x = w; x >= 0; x -= 6) {
      g.lineTo(x, base + Math.sin((x / w) * Math.PI * 2 * freq + phase) * amp + thick);
    }
    g.fill();
  });

  const starCount = Math.round(40 + (dream.clarity || 5) * 14);
  for (let i = 0; i < starCount; i += 1) {
    const x = rand() * w;
    const y = rand() * horizon * 0.9;
    const r = 0.3 + rand() ** 3 * 1.8;
    g.fillStyle = rgba(ink, 0.25 + rand() * 0.65);
    g.beginPath();
    g.arc(x, y, r, 0, Math.PI * 2);
    g.fill();
  }
  if (dream.lucid) {
    for (let i = 0; i < 5; i += 1) sparkle(g, rand() * w, rand() * horizon * 0.6, unit * (2 + rand() * 2), ink);
  }

  drawMoon(g, w * (0.68 + rand() * 0.18), h * (0.17 + rand() * 0.09), unit * 8, moonPhase(dream.date || '2000-01-06'), ink, main);

  const motifs = motifsOf(analysis);
  const ground = mix(night, main, 0.13);
  const far = mix(night, second, 0.34);

  ridge(g, w, h, horizon - unit * 6, unit * (motifs.includes('mountain') ? 24 : 7), far, rand, dream.nightmare);
  if (motifs.includes('city')) skyline(g, w, horizon, unit, mix(night, main, 0.2), color('joy'), rand);
  ridge(g, w, h, horizon + unit * 3, unit * 4, ground, rand, dream.nightmare);

  if (motifs.includes('water')) water(g, w, h, horizon + unit * 4, unit, main, ink, rand);
  if (motifs.includes('road')) road(g, w, h, horizon + unit * 4, unit, ink);
  if (motifs.includes('forest')) forest(g, w, horizon + unit * 5, unit, mix(night, main, 0.06), rand);
  if (motifs.includes('house')) house(g, w * (0.27 + rand() * 0.05), horizon + unit * 6, unit, mix(night, main, 0.34), color('joy'), ink);
  if (motifs.includes('stairs')) stairs(g, w * 0.66, horizon + unit * 10, unit, mix(night, main, 0.26), ink);
  if (motifs.includes('door')) door(g, w * (0.5 + (rand() - 0.5) * 0.12), horizon + unit * 9, unit, color('joy'), mix(night, main, 0.1));
  if (motifs.includes('vehicle')) vehicle(g, w * (0.56 + rand() * 0.18), horizon + unit * 12, unit, mix(ground, ink, 0.14), color('joy'));
  if (motifs.includes('mirror')) mirror(g, w * 0.78, horizon - unit * 2, unit, ink, second);

  const floor = Math.min(h - unit * 5, horizon + unit * 17);
  if (motifs.includes('people')) {
    person(g, w * 0.44, floor, unit * 1.15, night, ink);
    person(g, w * 0.44 + unit * 8, floor, unit * 0.95, night, ink);
  } else {
    person(g, w * 0.46, floor, unit * 1.15, night, ink);
  }
  if (motifs.includes('cat')) animal(g, w * 0.62, floor, unit, night, ink, 'cat');
  if (motifs.includes('dog')) animal(g, w * 0.3, floor, unit, night, ink, 'dog');
  if (motifs.includes('snake')) snake(g, w * 0.66, floor, unit, color('calm'));
  if (motifs.includes('bird')) {
    for (let i = 0; i < 7; i += 1) bird(g, w * (0.16 + rand() * 0.45), h * (0.16 + rand() * 0.25), unit * (1.2 + rand() * 1.6), ink);
  }
  if (motifs.includes('paper')) {
    for (let i = 0; i < 9; i += 1) paper(g, rand() * w, h * (0.25 + rand() * 0.5), unit, rand() * Math.PI, ink);
  }
  if (motifs.includes('fire')) fire(g, w * 0.78, floor, unit, color('anger'), color('joy'), rand);
  if (motifs.includes('ghost')) ghost(g, w * (0.76 + rand() * 0.1), horizon - unit * 4, unit, ink);
  if (motifs.includes('rain')) rain(g, w, h, unit, ink, rand);

  const shade = g.createRadialGradient(w / 2, h * 0.45, Math.min(w, h) * 0.3, w / 2, h / 2, Math.max(w, h) * 0.75);
  shade.addColorStop(0, rgba(night, 0));
  shade.addColorStop(1, rgba(dream.nightmare ? mix(night, color('anger'), 0.28) : night, dream.nightmare ? 0.85 : 0.55));
  g.fillStyle = shade;
  g.fillRect(0, 0, w, h);

  return { motifs, families: ranked };
}

function sparkle(g, x, y, r, ink) {
  g.strokeStyle = rgba(ink, 0.8);
  g.lineWidth = 1;
  g.beginPath();
  g.moveTo(x - r, y);
  g.lineTo(x + r, y);
  g.moveTo(x, y - r);
  g.lineTo(x, y + r);
  g.stroke();
}

function drawMoon(g, x, y, r, phase, ink, glow) {
  const lit = (1 - Math.cos(phase * Math.PI * 2)) / 2;
  const halo = g.createRadialGradient(x, y, r * 0.6, x, y, r * 4);
  halo.addColorStop(0, rgba(glow, 0.16 + lit * 0.24));
  halo.addColorStop(1, rgba(glow, 0));
  g.fillStyle = halo;
  g.fillRect(x - r * 4, y - r * 4, r * 8, r * 8);
  g.fillStyle = rgba(ink, 0.12);
  g.beginPath();
  g.arc(x, y, r, 0, Math.PI * 2);
  g.fill();
  // 밝은 반원 + 명암 경계 타원
  const waxing = phase < 0.5;
  const k = Math.cos(phase * Math.PI * 2);
  g.fillStyle = rgba(ink, 0.95);
  g.beginPath();
  g.arc(x, y, r, -Math.PI / 2, Math.PI / 2, !waxing);
  g.ellipse(x, y, Math.max(0.01, Math.abs(k) * r), r, 0, Math.PI / 2, -Math.PI / 2, waxing ? k > 0 : k < 0);
  g.fill();
}

function ridge(g, w, h, base, amp, fill, rand, jagged) {
  g.fillStyle = fill;
  g.beginPath();
  g.moveTo(0, h);
  const step = w / (jagged ? 22 : 9);
  let prev = base - rand() * amp;
  g.lineTo(0, prev);
  for (let x = step; x <= w + step; x += step) {
    const y = base - rand() * amp;
    if (jagged) g.lineTo(x, y);
    else g.quadraticCurveTo(x - step / 2, prev, x, (prev + y) / 2);
    prev = y;
  }
  g.lineTo(w, h);
  g.fill();
}

function skyline(g, w, base, unit, fill, light, rand) {
  let x = w * 0.06;
  while (x < w * 0.62) {
    const bw = unit * (6 + rand() * 7);
    const bh = unit * (9 + rand() * 19);
    g.fillStyle = fill;
    g.fillRect(x, base - bh, bw, bh + unit * 6);
    for (let wy = base - bh + unit * 2; wy < base - unit; wy += unit * 3.4) {
      for (let wx = x + unit * 1.4; wx < x + bw - unit * 1.6; wx += unit * 2.8) {
        if (rand() < 0.28) {
          g.fillStyle = rgba(light, 0.75);
          g.fillRect(wx, wy, unit, unit * 1.3);
        }
      }
    }
    x += bw + unit * (0.6 + rand() * 1.6);
  }
}

function water(g, w, h, top, unit, tint, ink, rand) {
  const sea = g.createLinearGradient(0, top, 0, h);
  sea.addColorStop(0, mix(color('night'), tint, 0.42));
  sea.addColorStop(1, mix(color('night'), tint, 0.08));
  g.fillStyle = sea;
  g.fillRect(0, top, w, h - top);
  g.lineWidth = Math.max(1, unit * 0.25);
  for (let row = 0; row < 13; row += 1) {
    const y = top + (row / 13) ** 1.5 * (h - top) + unit;
    for (let i = 0; i < 9; i += 1) {
      const x = rand() * w;
      const len = unit * (2 + rand() * 7);
      g.strokeStyle = rgba(ink, 0.08 + rand() * 0.22);
      g.beginPath();
      g.moveTo(x, y);
      g.quadraticCurveTo(x + len / 2, y - unit * 0.6, x + len, y);
      g.stroke();
    }
  }
}

function road(g, w, h, top, unit, ink) {
  g.fillStyle = rgba(ink, 0.09);
  g.beginPath();
  g.moveTo(w * 0.5 - unit, top);
  g.lineTo(w * 0.5 + unit, top);
  g.lineTo(w * 0.5 + unit * 30, h);
  g.lineTo(w * 0.5 - unit * 30, h);
  g.fill();
  g.strokeStyle = rgba(ink, 0.35);
  g.setLineDash([unit * 2, unit * 3]);
  g.beginPath();
  g.moveTo(w * 0.5, top);
  g.lineTo(w * 0.5, h);
  g.stroke();
  g.setLineDash([]);
}

function forest(g, w, base, unit, fill, rand) {
  for (let i = 0; i < 16; i += 1) {
    const side = i % 2 === 0 ? rand() * 0.3 : 0.72 + rand() * 0.3;
    const x = w * side;
    const th = unit * (9 + rand() * 17);
    g.fillStyle = fill;
    for (let t = 0; t < 3; t += 1) {
      const y = base - th * (t * 0.27);
      const half = th * (0.3 - t * 0.06);
      g.beginPath();
      g.moveTo(x - half, y);
      g.lineTo(x, y - th * 0.48);
      g.lineTo(x + half, y);
      g.fill();
    }
  }
}

function house(g, x, base, unit, fill, light, ink) {
  g.strokeStyle = rgba(ink, 0.5);
  g.lineWidth = Math.max(1, unit * 0.3);
  g.fillStyle = fill;
  g.fillRect(x - unit * 7, base - unit * 9, unit * 14, unit * 10);
  g.beginPath();
  g.moveTo(x - unit * 9, base - unit * 9);
  g.lineTo(x, base - unit * 16);
  g.lineTo(x + unit * 9, base - unit * 9);
  g.fill();
  g.stroke();
  g.fillStyle = rgba(light, 0.9);
  g.fillRect(x - unit * 4, base - unit * 6, unit * 3, unit * 3);
  g.fillRect(x + unit * 1.5, base - unit * 6, unit * 3, unit * 3);
}

function stairs(g, x, base, unit, fill, ink) {
  const steps = 10;
  const run = unit * 2.5;
  const rise = unit * 2.3;
  g.fillStyle = fill;
  g.beginPath();
  g.moveTo(x, base);
  for (let i = 0; i < steps; i += 1) {
    g.lineTo(x + i * run, base - (i + 1) * rise);
    g.lineTo(x + (i + 1) * run, base - (i + 1) * rise);
  }
  g.lineTo(x + steps * run, base);
  g.fill();
  g.lineWidth = Math.max(1, unit * 0.35);
  for (let i = 0; i < steps; i += 1) {
    g.strokeStyle = rgba(ink, 0.75 - i * 0.055);
    g.beginPath();
    g.moveTo(x + i * run, base - (i + 1) * rise);
    g.lineTo(x + (i + 1) * run, base - (i + 1) * rise);
    g.stroke();
  }
}

function door(g, x, base, unit, light, frame) {
  const glow = g.createRadialGradient(x, base - unit * 8, unit, x, base - unit * 8, unit * 22);
  glow.addColorStop(0, rgba(light, 0.45));
  glow.addColorStop(1, rgba(light, 0));
  g.fillStyle = glow;
  g.fillRect(x - unit * 22, base - unit * 30, unit * 44, unit * 44);
  g.fillStyle = frame;
  g.fillRect(x - unit * 4.6, base - unit * 16.6, unit * 9.2, unit * 16.6);
  g.fillStyle = rgba(light, 0.92);
  g.fillRect(x - unit * 3.6, base - unit * 15.6, unit * 7.2, unit * 15.6);
}

function vehicle(g, x, base, unit, body, light) {
  g.fillStyle = body;
  g.beginPath();
  g.roundRect(x - unit * 9, base - unit * 7, unit * 18, unit * 6, unit * 1.4);
  g.fill();
  g.fillStyle = rgba(light, 0.85);
  for (let i = 0; i < 4; i += 1) g.fillRect(x - unit * 7.4 + i * unit * 4, base - unit * 5.8, unit * 2.6, unit * 2.2);
  g.fillStyle = body;
  [-5.5, 5.5].forEach((dx) => {
    g.beginPath();
    g.arc(x + unit * dx, base - unit, unit * 1.5, 0, Math.PI * 2);
    g.fill();
  });
}

function mirror(g, x, y, unit, ink, tint) {
  g.fillStyle = rgba(tint, 0.45);
  g.strokeStyle = rgba(ink, 0.8);
  g.lineWidth = unit * 0.6;
  g.beginPath();
  g.ellipse(x, y, unit * 4.6, unit * 7.4, 0, 0, Math.PI * 2);
  g.fill();
  g.stroke();
  g.beginPath();
  g.moveTo(x, y + unit * 7.4);
  g.lineTo(x, y + unit * 17);
  g.moveTo(x - unit * 4, y + unit * 17);
  g.lineTo(x + unit * 4, y + unit * 17);
  g.stroke();
}

function person(g, x, base, unit, body, ink) {
  g.fillStyle = body;
  g.strokeStyle = rgba(ink, 0.55);
  g.lineWidth = Math.max(1, unit * 0.22);
  g.beginPath();
  g.moveTo(x - unit * 2.6, base);
  g.quadraticCurveTo(x - unit * 2.4, base - unit * 8, x, base - unit * 8.4);
  g.quadraticCurveTo(x + unit * 2.4, base - unit * 8, x + unit * 2.6, base);
  g.closePath();
  g.fill();
  g.stroke();
  g.beginPath();
  g.arc(x, base - unit * 10.6, unit * 2, 0, Math.PI * 2);
  g.fill();
  g.stroke();
}

function animal(g, x, base, unit, body, ink, kind) {
  g.fillStyle = body;
  g.strokeStyle = rgba(ink, 0.55);
  g.lineWidth = Math.max(1, unit * 0.22);
  g.beginPath();
  g.ellipse(x, base - unit * 2.2, unit * 3, unit * 2.2, 0, 0, Math.PI * 2);
  g.fill();
  g.stroke();
  g.beginPath();
  g.arc(x + unit * 2.8, base - unit * 4.8, unit * 1.7, 0, Math.PI * 2);
  g.fill();
  g.stroke();
  g.beginPath();
  if (kind === 'cat') {
    g.moveTo(x + unit * 1.5, base - unit * 5.8);
    g.lineTo(x + unit * 1.8, base - unit * 7.6);
    g.lineTo(x + unit * 2.8, base - unit * 6.4);
    g.lineTo(x + unit * 3.9, base - unit * 7.6);
    g.lineTo(x + unit * 4.2, base - unit * 5.6);
    g.moveTo(x - unit * 2.8, base - unit * 2);
    g.quadraticCurveTo(x - unit * 6, base - unit * 3, x - unit * 5, base - unit * 7);
  } else {
    g.ellipse(x + unit * 1.4, base - unit * 5, unit * 0.7, unit * 1.7, 0.4, 0, Math.PI * 2);
    g.moveTo(x - unit * 2.8, base - unit * 3);
    g.lineTo(x - unit * 4.8, base - unit * 5);
  }
  g.stroke();
}

function snake(g, x, base, unit, tint) {
  g.strokeStyle = tint;
  g.lineWidth = unit * 1.1;
  g.lineCap = 'round';
  g.beginPath();
  g.moveTo(x, base - unit);
  for (let i = 1; i <= 5; i += 1) {
    g.quadraticCurveTo(x + unit * (i * 3 - 1.5), base - unit * (i % 2 ? 3.6 : -1.2), x + unit * i * 3, base - unit);
  }
  g.stroke();
  g.lineCap = 'butt';
}

function bird(g, x, y, r, ink) {
  g.strokeStyle = rgba(ink, 0.75);
  g.lineWidth = Math.max(1, r * 0.18);
  g.beginPath();
  g.moveTo(x - r, y);
  g.quadraticCurveTo(x - r / 2, y - r * 0.8, x, y);
  g.quadraticCurveTo(x + r / 2, y - r * 0.8, x + r, y);
  g.stroke();
}

function paper(g, x, y, unit, angle, ink) {
  g.save();
  g.translate(x, y);
  g.rotate(angle);
  g.fillStyle = rgba(ink, 0.6);
  g.fillRect(-unit * 2, -unit * 2.7, unit * 4, unit * 5.4);
  g.restore();
}

function fire(g, x, base, unit, outer, inner, rand) {
  [[outer, 1], [inner, 0.55]].forEach(([tint, scale]) => {
    g.fillStyle = rgba(tint, 0.9);
    for (let i = 0; i < 4; i += 1) {
      const cx = x + (i - 1.5) * unit * 2.4 * scale;
      const tall = unit * (6 + rand() * 7) * scale;
      g.beginPath();
      g.moveTo(cx - unit * 2 * scale, base);
      g.quadraticCurveTo(cx - unit * 2.4 * scale, base - tall * 0.5, cx + unit * 0.6, base - tall);
      g.quadraticCurveTo(cx + unit * 2.6 * scale, base - tall * 0.4, cx + unit * 2 * scale, base);
      g.fill();
    }
  });
}

function ghost(g, x, y, unit, ink) {
  g.fillStyle = rgba(ink, 0.2);
  g.beginPath();
  g.arc(x, y - unit * 7, unit * 4.6, Math.PI, 0);
  g.lineTo(x + unit * 4.6, y + unit * 3);
  for (let i = 0; i < 4; i += 1) {
    const step = unit * 2.3;
    g.quadraticCurveTo(x + unit * 4.6 - step * i - step / 2, y + unit * (i % 2 ? 4.8 : 1.2), x + unit * 4.6 - step * (i + 1), y + unit * 3);
  }
  g.fill();
  g.fillStyle = rgba(color('night'), 0.9);
  [-1.6, 1.6].forEach((dx) => {
    g.beginPath();
    g.arc(x + unit * dx, y - unit * 7, unit * 0.7, 0, Math.PI * 2);
    g.fill();
  });
}

function rain(g, w, h, unit, ink, rand) {
  g.strokeStyle = rgba(ink, 0.2);
  g.lineWidth = 1;
  g.beginPath();
  for (let i = 0; i < 130; i += 1) {
    const x = rand() * w;
    const y = rand() * h;
    g.moveTo(x, y);
    g.lineTo(x - unit * 0.8, y + unit * 3.4);
  }
  g.stroke();
}
