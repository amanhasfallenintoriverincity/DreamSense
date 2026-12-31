// 우주를 도는 카메라. 화면 좌표(2D 겹침 그림)와 WebGL 행렬이 같은 값을 내야 한다.
export const FOV = (50 / 360) * Math.PI * 2;
export const PITCH_LIMIT = 1.35;

export function cameraFrame({ yaw, pitch, distance, target }) {
  const back = [Math.cos(pitch) * Math.sin(yaw), Math.sin(pitch), Math.cos(pitch) * Math.cos(yaw)];
  const right = [Math.cos(yaw), 0, -Math.sin(yaw)];
  const forward = [-back[0], -back[1], -back[2]];
  const up = [
    right[1] * forward[2] - right[2] * forward[1],
    right[2] * forward[0] - right[0] * forward[2],
    right[0] * forward[1] - right[1] * forward[0],
  ];
  const eye = [target[0] + back[0] * distance, target[1] + back[1] * distance, target[2] + back[2] * distance];
  return { eye, right, up, forward };
}

const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];

// 점 → { x, y, z(앞쪽 거리), k(1만큼이 몇 px) }. 카메라 뒤는 null.
export function projector(frame, width, height) {
  const focal = height / 2 / Math.tan(FOV / 2);
  return (p) => {
    const v = [p[0] - frame.eye[0], p[1] - frame.eye[1], p[2] - frame.eye[2]];
    const z = dot(v, frame.forward);
    if (z < 0.2) return null;
    const k = focal / z;
    return { x: width / 2 + dot(v, frame.right) * k, y: height / 2 - dot(v, frame.up) * k, z, k };
  };
}

// WebGL 용 4x4 행렬(열 우선).
export function viewProjection({ eye, right, up, forward }, width, height) {
  const near = 0.1;
  const far = 2000;
  const fy = 1 / Math.tan(FOV / 2);
  const fx = fy / (width / height);
  const a = (far + near) / (near - far);
  const b = (2 * far * near) / (near - far);
  const tx = -dot(right, eye);
  const ty = -dot(up, eye);
  const tz = dot(forward, eye); // 보는 방향이 -z
  return new Float32Array([
    right[0] * fx, up[0] * fy, -forward[0] * a, forward[0],
    right[1] * fx, up[1] * fy, -forward[1] * a, forward[1],
    right[2] * fx, up[2] * fy, -forward[2] * a, forward[2],
    tx * fx, ty * fy, tz * a + b, -tz,
  ]);
}

// 모든 덩어리({at, radius})가 처음 화면에 들어오는 거리. pad 는 위아래 메뉴가 가리는 px.
export function fitDistance(bodies, target, yaw, pitch, width, height, pad = 0) {
  const { right, up, forward } = cameraFrame({ yaw, pitch, distance: 1, target });
  const tanY = Math.tan(FOV / 2) * Math.max(0.5, (height - pad) / height);
  const tanX = Math.tan(FOV / 2) * (width / height);
  let distance = 6;
  for (const { at, radius } of bodies) {
    const v = [at[0] - target[0], at[1] - target[1], at[2] - target[2]];
    const depth = dot(v, forward); // +면 더 멀다
    distance = Math.max(distance,
      (Math.abs(dot(v, right)) + radius) / tanX - depth,
      (Math.abs(dot(v, up)) + radius) / tanY - depth);
  }
  return distance;
}

// 바깥에서 안쪽으로 정면으로 바라보는 각도.
export function facing([x, y, z]) {
  const out = Math.hypot(x, y, z);
  if (out < 1e-3) return { yaw: 0, pitch: 0 };
  return { yaw: Math.atan2(x, z), pitch: Math.max(-PITCH_LIMIT, Math.min(PITCH_LIMIT, Math.asin(y / out))) };
}
