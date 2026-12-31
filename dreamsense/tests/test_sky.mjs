// 밤하늘 계산 검사: node --test tests/test_sky.mjs
import assert from 'node:assert/strict';
import test from 'node:test';

import { buildScene, flatten, SHAPES, shapeFor, starPosition } from '../web/js/sky-scene.js';
import { cameraFrame, facing, fitDistance, projector, viewProjection } from '../web/js/sky-camera.js';

const dream = (id, extra = {}) => ({ id, date: '2027-01-01', title: id, primary: 'joy', intensity: 0.5, clarity: 5, group: null, ...extra });

function diary(sizes, lone = 0) {
  const dreams = [];
  const groups = sizes.map((size, g) => {
    const members = Array.from({ length: size }, (_, i) => `g${g}-${i}`);
    dreams.push(...members.map((id, i) => dream(id, { group: g, clarity: 10 - (i % 10) })));
    return { name: `${g}자리`, kind: 'symbol', members };
  });
  for (let i = 0; i < lone; i += 1) dreams.push(dream(`lone${i}`));
  return { dreams, groups, total: dreams.length };
}

test('every constellation shape is a real, connected figure', () => {
  for (const shape of SHAPES) {
    const points = flatten(shape.stars);
    assert.ok(Math.abs(Math.max(...points.map((p) => Math.hypot(...p))) - 1) < 1e-9, shape.name);
    // 남십자자리처럼 별 없이 엇갈리는 두 선도 한 모양이다.
    const crosses = ([a, b], [c, d]) => {
      const side = (p, q, r) => Math.sign((q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0]));
      return side(points[a], points[b], points[c]) * side(points[a], points[b], points[d]) < 0
        && side(points[c], points[d], points[a]) * side(points[c], points[d], points[b]) < 0;
    };
    const linked = new Set(shape.lines[0]);
    for (let pass = 0; pass < points.length; pass += 1) {
      for (const line of shape.lines) {
        const joined = line.some((i) => linked.has(i)) || shape.lines.some((other) => other.every((i) => linked.has(i)) && crosses(line, other));
        if (joined) line.forEach((i) => linked.add(i));
      }
    }
    assert.equal(linked.size, points.length, `${shape.name} 의 별이 모두 이어져야 한다`);
    for (let i = 0; i < points.length; i += 1) {
      for (let j = i + 1; j < points.length; j += 1) {
        assert.ok(Math.hypot(points[i][0] - points[j][0], points[i][1] - points[j][1]) > 0.04, `${shape.name} 별이 겹친다`);
      }
    }
  }
});

test('Cassiopeia keeps its W', () => {
  const w = flatten(SHAPES.find((s) => s.name === '카시오페이아').stars);
  const [schedar, caph, gamma, ruchbah, segin] = w;
  const order = [caph, schedar, gamma, ruchbah, segin];
  const xs = order.map((p) => p[0]);
  assert.ok(xs.every((x, i) => !i || x < xs[i - 1]) || xs.every((x, i) => !i || x > xs[i - 1]), '좌우로 차례대로');
  const turns = order.slice(1, -1).map((p, i) => p[1] - (order[i][1] + order[i + 2][1]) / 2);
  assert.ok(turns[0] * turns[1] < 0 && turns[1] * turns[2] < 0, '위아래로 번갈아 꺾인다');
});

test('shapes never need more stars than there are dreams', () => {
  assert.equal(shapeFor(1), null);
  for (let count = 2; count < 60; count += 1) {
    for (let turn = 0; turn < 8; turn += 1) assert.ok(shapeFor(count, turn).stars.length <= count);
  }
  const big = new Set(Array.from({ length: 20 }, (_, turn) => shapeFor(40, turn).name));
  assert.ok(big.size >= 5, '큰 무리도 모양이 여러 가지');
});

test('every dream becomes exactly one star and lines join stars of the same constellation', () => {
  const data = diary([3, 12, 40], 4);
  const scene = buildScene(data);
  assert.equal(scene.stars.length, data.dreams.length);
  assert.equal(new Set(scene.stars.map((s) => s.id)).size, data.dreams.length);
  scene.groups.forEach((group, index) => {
    assert.equal(group.figure.length, SHAPES.find((s) => s.name === group.shape).stars.length);
    for (const [a, b] of group.lines) {
      assert.equal(scene.stars[a].group, index);
      assert.equal(scene.stars[b].group, index);
    }
  });
});

test('the most vivid dream takes the brightest position and shines biggest', () => {
  const data = diary([30]);
  const scene = buildScene(data);
  const [first] = scene.groups[0].figure;
  assert.equal(scene.stars[first].id, 'g0-0');
  const faint = scene.stars.filter((s) => !s.figure);
  assert.ok(Math.min(...scene.stars.filter((s) => s.figure).map((s) => s.size)) > Math.max(...faint.map((s) => s.size)) * 0.9);
});

test('the sky is deterministic and constellations do not pile up', () => {
  const data = diary([5, 7, 9, 4, 3, 6, 8, 5], 3);
  const a = buildScene(data);
  const b = buildScene(data);
  assert.deepEqual(a.stars.map((s) => [s.center, s.lx, s.ly, s.depth]), b.stars.map((s) => [s.center, s.lx, s.ly, s.depth]));
  for (let i = 0; i < a.groups.length; i += 1) {
    for (let j = i + 1; j < a.groups.length; j += 1) {
      const d = Math.hypot(...a.groups[i].center.map((v, k) => v - a.groups[j].center[k]));
      assert.ok(d > (a.groups[i].radius + a.groups[j].radius) * 0.9, `${i},${j} 겹침`);
    }
  }
  const depths = a.groups.map((g) => g.center[2]);
  assert.ok(Math.max(...depths) - Math.min(...depths) > 4, '앞뒤로 퍼져 있어야 입체가 보인다');
});

test('camera math: the target is centred, nearer is bigger, and the GL matrix agrees with the overlay', () => {
  const camera = { yaw: 0.7, pitch: -0.3, distance: 20, target: [1, 2, 3] };
  const frame = cameraFrame(camera);
  const project = projector(frame, 800, 600);
  const middle = project(camera.target);
  assert.ok(Math.abs(middle.x - 400) < 1e-6 && Math.abs(middle.y - 300) < 1e-6);
  const near = project(camera.target.map((v, i) => v - frame.forward[i] * 8));
  assert.ok(near.k > middle.k);
  const m = viewProjection(frame, 800, 600);
  const point = [4, -1, 2];
  const clip = [0, 1, 2, 3].map((row) => m[row] * point[0] + m[4 + row] * point[1] + m[8 + row] * point[2] + m[12 + row]);
  const seen = project(point);
  assert.ok(Math.abs(((clip[0] / clip[3] + 1) / 2) * 800 - seen.x) < 0.01);
  assert.ok(Math.abs(((1 - clip[1] / clip[3]) / 2) * 600 - seen.y) < 0.01);
  assert.ok(Math.abs(clip[3] - seen.z) < 1e-4);
});

test('the opening view fits every constellation on a phone and on a laptop', () => {
  const scene = buildScene(diary([5, 7, 9, 4, 3, 6, 8, 5], 3));
  for (const [width, height] of [[390, 640], [1280, 660]]) {
    const distance = fitDistance(scene.bodies, scene.center, 0, 0.14, width, height, 90);
    const frame = cameraFrame({ yaw: 0, pitch: 0.14, distance, target: scene.center });
    const project = projector(frame, width, height);
    for (const s of scene.stars) {
      const p = project(starPosition(s, frame.right, frame.up));
      assert.ok(p && p.x > -40 && p.x < width + 40 && p.y > -40 && p.y < height + 40, `${width}: ${s.id} 가 화면 밖`);
    }
  }
});

test('flying to a constellation looks straight at it', () => {
  const scene = buildScene(diary([6, 6, 6, 6]));
  const group = scene.groups[2];
  const frame = cameraFrame({ ...facing(group.center), distance: 12, target: group.center });
  const out = Math.hypot(...group.center);
  const along = frame.forward.reduce((s, v, i) => s + v * (group.center[i] / out), 0);
  assert.ok(along < -0.98, '바깥에서 안쪽을 정면으로');
});

test('a thousand dreams are laid out quickly', () => {
  const data = diary(Array.from({ length: 60 }, (_, i) => 3 + (i % 30)), 20);
  const started = performance.now();
  const scene = buildScene(data);
  assert.ok(scene.stars.length >= 900);
  assert.ok(performance.now() - started < 400, `${performance.now() - started}ms`);
});
