// 밤하늘의 구성: 별자리 모양(실제 별 좌표), 3D 배치, 별의 밝기. 화면과 무관한 계산만 둔다.
import { FAMILIES, seeded } from './palette.js';

const TAU = Math.PI * 2;

// 실제 별자리의 주요 별 [적경(시), 적위(도)]. 밝은 별부터 적는다. lines 는 그 별들을 잇는 선.
export const SHAPES = [
  { name: '작은개자리', stars: [[7.655, 5.22], [7.453, 8.29]], lines: [[0, 1]] },
  { name: '삼각형자리', stars: [[2.159, 34.99], [1.885, 29.58], [2.289, 33.85]], lines: [[0, 1], [1, 2], [2, 0]] },
  { name: '양자리', stars: [[2.12, 23.46], [1.911, 20.81], [2.833, 27.26], [1.892, 19.29]], lines: [[2, 0], [0, 1], [1, 3]] },
  { name: '남십자자리', stars: [[12.443, -63.1], [12.795, -59.69], [12.519, -57.11], [12.252, -58.75]], lines: [[2, 0], [1, 3]] },
  { name: '카시오페이아', stars: [[0.675, 56.54], [0.153, 59.15], [0.945, 60.72], [1.43, 60.24], [1.907, 63.67]], lines: [[1, 0], [0, 2], [2, 3], [3, 4]] },
  { name: '까마귀자리', stars: [[12.263, -17.54], [12.573, -23.4], [12.498, -16.52], [12.169, -22.62], [12.14, -24.73]], lines: [[4, 3], [3, 0], [0, 2], [2, 1], [1, 3]] },
  { name: '돌고래자리', stars: [[20.626, 14.6], [20.661, 15.91], [20.554, 11.3], [20.778, 16.12], [20.724, 15.07]], lines: [[2, 0], [0, 1], [1, 3], [3, 4], [4, 0]] },
  { name: '거문고자리', stars: [[18.616, 38.78], [18.982, 32.69], [18.835, 33.36], [18.908, 36.9], [18.746, 37.61], [18.739, 39.67]], lines: [[0, 5], [0, 4], [5, 4], [4, 3], [3, 1], [1, 2], [2, 4]] },
  { name: '북두칠성', stars: [[12.9, 55.96], [11.062, 61.75], [13.792, 49.31], [13.399, 54.93], [11.031, 56.38], [11.897, 53.69], [12.257, 57.03]], lines: [[2, 3], [3, 0], [0, 6], [6, 5], [5, 4], [4, 1], [1, 6]] },
  { name: '목동자리', stars: [[14.261, 19.18], [14.75, 27.07], [13.911, 18.4], [14.535, 38.31], [15.258, 33.31], [15.032, 40.39], [14.531, 30.37]], lines: [[0, 1], [1, 4], [4, 5], [5, 3], [3, 6], [6, 0], [0, 2]] },
  { name: '오리온자리', stars: [[5.242, -8.2], [5.919, 7.41], [5.419, 6.35], [5.604, -1.2], [5.679, -1.94], [5.796, -9.67], [5.533, -0.3], [5.586, 9.93]], lines: [[7, 1], [7, 2], [1, 4], [2, 6], [6, 3], [3, 4], [4, 5], [6, 0]] },
  { name: '백조자리', stars: [[20.69, 45.28], [20.37, 40.26], [20.77, 33.97], [19.75, 45.13], [19.512, 27.96], [21.216, 30.23], [19.495, 51.73], [19.938, 35.08]], lines: [[0, 1], [1, 7], [7, 4], [2, 1], [1, 3], [3, 6], [2, 5]] },
  { name: '궁수자리', stars: [[18.403, -34.38], [18.921, -26.3], [19.044, -29.88], [18.35, -29.83], [18.466, -25.42], [18.097, -30.42], [18.761, -26.99], [19.116, -27.67]], lines: [[5, 3], [3, 0], [0, 5], [3, 4], [4, 6], [6, 3], [6, 1], [1, 7], [7, 2], [2, 6], [2, 0]] },
  { name: '사자자리', stars: [[10.139, 11.97], [11.818, 14.57], [10.333, 19.84], [11.235, 20.52], [9.764, 23.77], [11.237, 15.43], [10.278, 23.42], [10.122, 16.76], [9.879, 26.01]], lines: [[4, 8], [8, 6], [6, 2], [2, 7], [7, 0], [0, 5], [5, 1], [1, 3], [3, 2], [3, 5]] },
  { name: '쌍둥이자리', stars: [[7.755, 28.03], [7.577, 31.89], [6.629, 16.4], [6.383, 22.51], [6.732, 25.13], [6.755, 12.9], [7.335, 21.98], [7.741, 24.4], [7.068, 20.57], [7.185, 30.25]], lines: [[1, 9], [9, 4], [4, 3], [0, 7], [7, 6], [6, 8], [8, 2], [1, 0], [4, 5]] },
  { name: '전갈자리', stars: [[16.49, -26.43], [17.56, -37.1], [17.622, -43], [16.836, -34.29], [16.006, -22.62], [17.708, -39.03], [16.091, -19.81], [17.793, -40.13], [16.598, -28.22], [15.981, -26.11], [16.353, -25.59], [16.865, -38.05], [16.91, -42.36], [17.203, -43.24]], lines: [[6, 4], [4, 9], [4, 10], [10, 0], [0, 8], [8, 3], [3, 11], [11, 12], [12, 13], [13, 2], [2, 7], [7, 5], [5, 1]] },
];

const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const unit = (a) => {
  const n = Math.hypot(...a) || 1;
  return [a[0] / n, a[1] / n, a[2] / n];
};

// 하늘에서 올려다본 모습 그대로(동쪽이 왼쪽) 평면에 펴고, 가장 먼 별이 1이 되게 맞춘다.
export function flatten(stars) {
  const vectors = stars.map(([hours, degrees]) => {
    const ra = (hours / 24) * TAU;
    const dec = (degrees / 360) * TAU;
    return [Math.cos(dec) * Math.cos(ra), Math.cos(dec) * Math.sin(ra), Math.sin(dec)];
  });
  const middle = unit(vectors.reduce((s, v) => [s[0] + v[0], s[1] + v[1], s[2] + v[2]], [0, 0, 0]));
  const east = unit(cross([0, 0, 1], middle));
  const north = cross(middle, east);
  const points = vectors.map((v) => [-dot(v, east) / dot(v, middle), dot(v, north) / dot(v, middle)]);
  const cx = points.reduce((s, p) => s + p[0], 0) / points.length;
  const cy = points.reduce((s, p) => s + p[1], 0) / points.length;
  const far = Math.max(...points.map((p) => Math.hypot(p[0] - cx, p[1] - cy))) || 1;
  return points.map((p) => [(p[0] - cx) / far, (p[1] - cy) / far]);
}

// 별이 count 개인 무리에 어울리는 모양. 큰 무리는 여러 모양을 돌려 쓴다.
export function shapeFor(count, turn = 0) {
  if (count < 2) return null;
  const top = Math.min(count, 14);
  const low = count <= 5 ? count : count <= 8 ? count - 1 : 7;
  let fits = SHAPES.filter((s) => s.stars.length >= low && s.stars.length <= top);
  if (!fits.length) {
    const size = Math.max(...SHAPES.map((s) => s.stars.length).filter((n) => n <= count));
    fits = SHAPES.filter((s) => s.stars.length === size);
  }
  return fits[turn % fits.length];
}

const familyIndex = (primary) => (primary ? FAMILIES.indexOf(primary) : FAMILIES.length);

function star(dream, group, figure, local, size, bright, rand) {
  return {
    id: dream.id, ref: dream, group, figure,
    center: [0, 0, 0], lx: local[0], ly: local[1], depth: local[2],
    size, bright, phase: rand(), family: familyIndex(dream.primary),
  };
}

// 선명도(1~10)와 감정 세기가 별의 등급이 된다.
const magnitude = (dream) => (Math.min(10, Math.max(1, dream.clarity || 5)) - 1) / 9;

function cluster(group, index, members, stars) {
  const rand = seeded(`sky:${group.name}`);
  const shape = shapeFor(members.length, index);
  const count = shape ? shape.stars.length : members.length;
  const figureRadius = 1.3 + 0.16 * count;
  const radius = figureRadius + 0.3 * Math.sqrt(Math.max(0, members.length - count));
  const turn = (rand() - 0.5) * 0.9;
  const points = flatten(shape.stars).map(([x, y]) => [
    (x * Math.cos(turn) - y * Math.sin(turn)) * figureRadius,
    (x * Math.sin(turn) + y * Math.cos(turn)) * figureRadius,
  ]);
  const own = [];
  const figure = [];
  members.forEach((dream, order) => {
    const own_rand = seeded(dream.id);
    let local;
    if (order < count) {
      local = [...points[order], (own_rand() - 0.5) * figureRadius * 0.6];
    } else {
      // 모양을 이루지 못한 별은 주변에 흩어진 희미한 별이 된다. 모양의 별과는 겹치지 않게.
      for (let attempt = 0; attempt < 10; attempt += 1) {
        const angle = own_rand() * TAU;
        const reach = Math.sqrt(own_rand()) * radius * 1.12;
        local = [Math.cos(angle) * reach, Math.sin(angle) * reach, (own_rand() - 0.5) * radius * 1.3];
        if (points.every((p) => Math.hypot(p[0] - local[0], p[1] - local[1]) > figureRadius * 0.24)) break;
      }
    }
    const main = order < count;
    const size = main
      ? 0.62 + 0.62 * magnitude(dream) + 0.22 * (dream.intensity || 0)
      : 0.24 + 0.3 * magnitude(dream);
    own.push(stars.length);
    if (main) figure.push(stars.length);
    stars.push(star(dream, index, main, local, size, main ? 1 : 0.72, own_rand));
  });
  const tally = new Array(FAMILIES.length + 1).fill(0);
  own.forEach((i) => { tally[stars[i].family] += 1; });
  return {
    name: group.name, kind: group.kind, shape: shape.name, count: members.length,
    family: tally.indexOf(Math.max(...tally)), radius, figureRadius, center: [0, 0, 0],
    members: own, figure, lines: shape.lines.map(([a, b]) => [figure[a], figure[b]]),
  };
}

// aspect = 화면 너비 / 높이. 가로 화면에서는 옆으로, 세로 화면에서는 위아래로 넓게 흩는다.
export function buildScene(data, aspect = 1.6) {
  const wide = Math.min(1.5, Math.max(0.7, Math.sqrt(aspect)));
  const tall = 0.95 / wide;
  const byId = new Map(data.dreams.map((d) => [d.id, d]));
  const stars = [];
  const groups = data.groups
    .map((group) => [group, group.members.map((id) => byId.get(id)).filter(Boolean)])
    .filter(([, members]) => members.length >= 2)
    .map(([group, members], index) => cluster(group, index, members, stars));

  const grouped = new Set(stars.map((s) => s.id));
  const lone = data.dreams.filter((d) => !grouped.has(d.id)).map((dream) => {
    const rand = seeded(dream.id);
    stars.push(star(dream, -1, false, [0, 0, 0], 0.55 + 0.6 * magnitude(dream), 1, rand));
    return stars.length - 1;
  });

  // 별자리와 외톨이별을 나선 순서로 공 모양 공간에 흩고, 앞쪽(카메라 쪽)부터 채운다.
  const bodies = [
    ...groups.map((g) => ({ radius: g.radius * 1.15, group: g, rand: seeded(`at:${g.name}`) })),
    ...lone.map((i) => ({ radius: 0.9, index: i, rand: seeded(`at:${stars[i].id}`) })),
  ];
  const spread = Math.max(bodies.length, 9);
  const space = Math.max(6.5, 0.9 * Math.sqrt(bodies.reduce((s, b) => s + b.radius ** 2, 0)));
  bodies.forEach((body, i) => {
    const polar = Math.acos(1 - (2 * (i + 0.5)) / spread);
    const around = i * Math.PI * (3 - Math.sqrt(5)) + 0.7;
    const far = space * (0.72 + 0.56 * body.rand());
    body.at = [Math.sin(polar) * Math.cos(around) * far * wide, Math.sin(polar) * Math.sin(around) * far * tall, Math.cos(polar) * far];
  });
  const rounds = bodies.length > 600 ? 6 : 40;
  for (let round = 0; round < rounds; round += 1) {
    for (let i = 0; i < bodies.length; i += 1) {
      for (let j = i + 1; j < bodies.length; j += 1) {
        const a = bodies[i];
        const b = bodies[j];
        const gap = (a.radius + b.radius) * 1.18;
        const dx = b.at[0] - a.at[0];
        const dy = b.at[1] - a.at[1];
        const dz = (b.at[2] - a.at[2]) * 0.3; // 앞뒤로만 떨어진 것은 첫 화면에서 겹쳐 보인다
        const d2 = dx * dx + dy * dy + dz * dz;
        if (d2 >= gap * gap) continue;
        const d = Math.sqrt(d2) || 0.01;
        const push = ((gap - d) / d) * 0.5;
        a.at = [a.at[0] - dx * push, a.at[1] - dy * push, a.at[2] - dz * push];
        b.at = [b.at[0] + dx * push, b.at[1] + dy * push, b.at[2] + dz * push];
      }
    }
  }
  bodies.forEach((body) => {
    if (body.group) {
      body.group.center = body.at;
      body.group.members.forEach((i) => { stars[i].center = body.at; });
    } else stars[body.index].center = body.at;
  });

  const middle = [0, 0, 0];
  bodies.forEach((b) => { middle.forEach((_, axis) => { middle[axis] += b.at[axis] / bodies.length; }); });
  const radius = Math.max(5.5, ...bodies.map((b) => Math.hypot(b.at[0] - middle[0], b.at[1] - middle[1], b.at[2] - middle[2]) + b.radius));
  return { stars, groups, bodies: bodies.map((b) => ({ at: b.at, radius: b.radius })), center: middle, radius };
}

// 별의 실제 위치. 별자리 모양은 항상 보는 쪽을 향하고, 깊이(depth)는 우주에 고정돼 돌리면 입체로 드러난다.
export function starPosition(s, right, up) {
  const [x, y, z] = s.center;
  const out = Math.hypot(x, y, z);
  const radial = out > 1e-3 ? [x / out, y / out, z / out] : [0, 0, 1];
  return [
    x + right[0] * s.lx + up[0] * s.ly + radial[0] * s.depth,
    y + right[1] * s.lx + up[1] * s.ly + radial[1] * s.depth,
    z + right[2] * s.lx + up[2] * s.ly + radial[2] * s.depth,
  ];
}
