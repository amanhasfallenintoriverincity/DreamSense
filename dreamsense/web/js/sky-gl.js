// WebGL2 우주: 은하수·성운 하늘, 깊이가 다른 배경 별과 우주 먼지, 별자리 성운, 꿈의 별. 외부 라이브러리 없음.
import { FAMILIES, color, seeded } from './palette.js';
import { cameraFrame, FOV, viewProjection } from './sky-camera.js';

const rgb = (hex) => [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16) / 255);

const FULL = `#version 300 es
void main() {
  vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2);
  gl_Position = vec4(p * 2.0 - 1.0, 0.0, 1.0);
}`;

const NOISE = `
float hash(vec3 p) {
  p = fract(p * 0.3183099 + vec3(0.1, 0.2, 0.3));
  p *= 17.0;
  return fract(p.x * p.y * p.z * (p.x + p.y + p.z));
}
float noise(vec3 x) {
  vec3 i = floor(x), f = fract(x);
  f = f * f * (3.0 - 2.0 * f);
  return mix(mix(mix(hash(i), hash(i + vec3(1, 0, 0)), f.x), mix(hash(i + vec3(0, 1, 0)), hash(i + vec3(1, 1, 0)), f.x), f.y),
             mix(mix(hash(i + vec3(0, 0, 1)), hash(i + vec3(1, 0, 1)), f.x), mix(hash(i + vec3(0, 1, 1)), hash(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}
float fbm(vec3 p) {
  float a = 0.5, s = 0.0;
  for (int i = 0; i < 6; i++) { s += a * noise(p); p = p * 2.03 + vec3(1.7, 9.2, 3.1); a *= 0.5; }
  return s;
}`;

// 하늘 상자를 한 번만 구워 둔다(은하수, 암흑대, 성운, 아주 먼 별).
const SKY_BAKE = `#version 300 es
precision highp float;
uniform int uFace;
uniform float uSize;
out vec4 outColor;
${NOISE}
void main() {
  vec2 st = gl_FragCoord.xy / uSize * 2.0 - 1.0;
  vec3 d = uFace == 0 ? vec3(1.0, -st.y, -st.x) : uFace == 1 ? vec3(-1.0, -st.y, st.x) : uFace == 2 ? vec3(st.x, 1.0, st.y)
         : uFace == 3 ? vec3(st.x, -1.0, -st.y) : uFace == 4 ? vec3(st.x, -st.y, 1.0) : vec3(-st.x, -st.y, -1.0);
  d = normalize(d);
  vec3 col = vec3(0.022, 0.027, 0.070);
  vec3 pole = normalize(vec3(0.46, 0.84, 0.30));
  vec3 heart = normalize(vec3(-0.62, 0.45, -0.64));
  float lat = dot(d, pole) + (fbm(d * 2.4) - 0.5) * 0.26;
  float band = exp(-pow(lat / 0.19, 2.0));
  float bulge = pow(max(dot(d, heart), 0.0), 4.0);
  float clouds = fbm(d * 5.5 + 3.0);
  float grain = fbm(d * 23.0);
  float rift = smoothstep(0.44, 0.68, fbm(d * 8.0 + 11.0)) * exp(-pow(lat / 0.075, 2.0));
  vec3 milk = mix(vec3(0.17, 0.21, 0.38), vec3(0.62, 0.48, 0.40), bulge);
  float glow = band * (0.12 + 1.5 * clouds * clouds) * (0.4 + 1.1 * grain) * (0.62 + 1.2 * bulge);
  col += milk * glow * (1.0 - 0.88 * rift);
  float violet = smoothstep(0.50, 0.80, fbm(d * 1.9 + 21.0));
  float teal = smoothstep(0.54, 0.84, fbm(d * 2.3 + 47.0));
  float rose = smoothstep(0.58, 0.86, fbm(d * 2.9 + 83.0));
  float wisp = 0.45 + 1.1 * fbm(d * 9.0 + 5.0);
  col += (vec3(0.17, 0.06, 0.27) * violet * violet + vec3(0.02, 0.14, 0.20) * teal * teal + vec3(0.22, 0.05, 0.11) * rose * rose) * wisp;
  vec3 cell = floor(d * 430.0);
  float pick = hash(cell);
  col += vec3(0.78, 0.83, 1.0) * step(0.9972 - 0.010 * band, pick) * (0.18 + 0.55 * hash(cell + 7.0));
  outColor = vec4(col, 1.0);
}`;

const SKY_SHOW = `#version 300 es
precision highp float;
uniform samplerCube uCube;
uniform vec3 uForward, uRight, uUp;
uniform vec2 uTan, uResolution;
out vec4 outColor;
void main() {
  vec2 n = gl_FragCoord.xy / uResolution * 2.0 - 1.0;
  vec3 d = normalize(uForward + uRight * n.x * uTan.x + uUp * n.y * uTan.y);
  vec3 col = texture(uCube, d).rgb;
  col += (fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453) - 0.5) / 255.0;
  outColor = vec4(col, 1.0);
}`;

const STAR_VERTEX = `#version 300 es
layout(location = 0) in vec3 aCenter;
layout(location = 1) in vec3 aLocal;
layout(location = 2) in vec3 aColor;
layout(location = 3) in vec4 aInfo;   // size, brightness, phase, family
layout(location = 4) in float aGroup;
uniform mat4 uViewProj;
uniform vec3 uRight, uUp, uEye;
uniform float uTime, uPixel, uDpr, uFilter, uFocus, uDistance, uRange, uTwinkle, uMaxPoint;
uniform int uMode;                    // 0 꿈의 별, 1 무한히 먼 별, 2 우주 먼지
out vec4 vColor;
out float vSpike;
out float vSize;
void main() {
  vec3 pos = aCenter;
  if (uMode == 0) {
    vec3 radial = length(aCenter) > 0.001 ? normalize(aCenter) : vec3(0.0, 0.0, 1.0);
    pos += uRight * aLocal.x + uUp * aLocal.y + radial * aLocal.z;
  } else if (uMode == 1) pos += uEye;
  gl_Position = uViewProj * vec4(pos, 1.0);
  float w = max(gl_Position.w, 0.05);
  float size = uMode == 1 ? aInfo.x * uDpr : aInfo.x * uPixel / w;
  float alpha = aInfo.y;
  if (uMode == 0) {
    if (uFilter >= 0.0 && abs(aInfo.w - uFilter) > 0.5) alpha *= 0.10;
    if (uFocus >= 0.0 && abs(aGroup - uFocus) > 0.5) alpha *= 0.28;
    alpha *= clamp(1.0 - (w - uDistance) / uRange, 0.34, 1.12);
  } else if (uMode == 2) alpha *= clamp((w - 0.4) / 3.0, 0.0, 1.0);
  alpha *= 1.0 + uTwinkle * 0.2 * sin(uTime * (1.1 + fract(aInfo.z * 3.7) * 2.4) + aInfo.z * 6.283);
  if (uMode == 0) {
    float most = (26.0 + 24.0 * aInfo.x) * uDpr;   // 밝은 별일수록 조금 더 크게까지
    size = most * (1.0 - exp(-size / most));
  }
  float least = (uMode == 0 ? 6.5 : 1.3) * uDpr;
  if (size < least) { alpha *= size / least; size = least; }
  gl_PointSize = min(size, uMaxPoint);
  vSize = gl_PointSize / uDpr;
  vSpike = uMode == 0 ? smoothstep(22.0, 46.0, vSize) * step(0.9, aInfo.y) : (uMode == 1 && aInfo.x > 5.6 ? 0.7 : 0.0);
  vColor = vec4(aColor, alpha);
}`;

const STAR_FRAGMENT = `#version 300 es
precision mediump float;
in vec4 vColor;
in float vSpike;
in float vSize;
out vec4 outColor;
void main() {
  vec2 p = gl_PointCoord * 2.0 - 1.0;
  float r = length(p);
  if (r > 1.0) discard;
  float core = exp(-r * r * 46.0);
  float halo = exp(-r * r * 11.0) * 0.55 + exp(-r * 3.2) * 0.24 * (1.0 - r);
  float spike = vSpike * (exp(-abs(p.x) * 34.0) * exp(-abs(p.y) * 2.8) + exp(-abs(p.y) * 34.0) * exp(-abs(p.x) * 2.8)) * 0.65 * (1.0 - r);
  vec3 big = vColor.rgb * (halo + spike) + mix(vColor.rgb, vec3(1.0), 0.82) * core;
  vec3 tiny = vColor.rgb * exp(-r * r * 2.4);
  outColor = vec4(mix(big, tiny, 1.0 - smoothstep(5.0, 13.0, vSize)) * vColor.a, 1.0);
}`;

// 별자리마다 그 감정 빛깔의 성운을 둔다.
const CLOUD_VERTEX = `#version 300 es
layout(location = 0) in vec4 aPlace;   // center, radius
layout(location = 1) in vec4 aTint;    // color, alpha
layout(location = 2) in vec2 aMeta;    // seed, group
uniform mat4 uViewProj;
uniform vec3 uRight, uUp;
uniform float uFocus, uDistance, uRange;
out vec2 vCorner;
out vec2 vTexture;
out vec4 vTint;
void main() {
  vec2 corner = vec2(gl_VertexID == 1 || gl_VertexID == 4 || gl_VertexID == 5 ? 1.0 : -1.0,
                     gl_VertexID == 2 || gl_VertexID == 3 || gl_VertexID == 5 ? 1.0 : -1.0);
  vec3 pos = aPlace.xyz + (uRight * corner.x + uUp * corner.y) * aPlace.w;
  gl_Position = uViewProj * vec4(pos, 1.0);
  float alpha = aTint.a;
  if (uFocus >= 0.0 && abs(aMeta.y - uFocus) > 0.5) alpha *= 0.35;
  alpha *= clamp(1.0 - (gl_Position.w - uDistance) / uRange, 0.3, 1.0) * clamp((gl_Position.w - 1.0) / aPlace.w, 0.0, 1.0);
  float turn = aMeta.x * 6.283;
  vCorner = corner;
  vTexture = mat2(cos(turn), -sin(turn), sin(turn), cos(turn)) * corner * 0.36 + vec2(aMeta.x, aMeta.x * 1.7);
  vTint = vec4(aTint.rgb, alpha);
}`;

const CLOUD_FRAGMENT = `#version 300 es
precision mediump float;
uniform sampler2D uNoise;
in vec2 vCorner;
in vec2 vTexture;
in vec4 vTint;
out vec4 outColor;
void main() {
  float fall = smoothstep(1.0, 0.0, length(vCorner));
  float n = texture(uNoise, vTexture).r;
  float wisp = texture(uNoise, vTexture * 2.3 + 0.37).r;
  outColor = vec4(vTint.rgb * fall * fall * smoothstep(0.36, 0.82, n) * (0.4 + 1.2 * wisp) * vTint.a, 1.0);
}`;

function program(gl, vertex, fragment) {
  const build = (type, source) => {
    const shader = gl.createShader(type);
    gl.shaderSource(shader, source);
    gl.compileShader(shader);
    if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(shader));
    return shader;
  };
  const id = gl.createProgram();
  gl.attachShader(id, build(gl.VERTEX_SHADER, vertex));
  gl.attachShader(id, build(gl.FRAGMENT_SHADER, fragment));
  gl.linkProgram(id);
  if (!gl.getProgramParameter(id, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(id));
  const uniforms = {};
  return { id, at: (name) => (uniforms[name] ??= gl.getUniformLocation(id, name)) };
}

function bakeSky(gl, size) {
  const cube = gl.createTexture();
  gl.bindTexture(gl.TEXTURE_CUBE_MAP, cube);
  for (let face = 0; face < 6; face += 1) {
    gl.texImage2D(gl.TEXTURE_CUBE_MAP_POSITIVE_X + face, 0, gl.RGBA8, size, size, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
  }
  gl.texParameteri(gl.TEXTURE_CUBE_MAP, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_CUBE_MAP, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
  gl.texParameteri(gl.TEXTURE_CUBE_MAP, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
  const bake = program(gl, FULL, SKY_BAKE);
  const frame = gl.createFramebuffer();
  gl.bindFramebuffer(gl.FRAMEBUFFER, frame);
  gl.useProgram(bake.id);
  gl.viewport(0, 0, size, size);
  gl.uniform1f(bake.at('uSize'), size);
  for (let face = 0; face < 6; face += 1) {
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_CUBE_MAP_POSITIVE_X + face, cube, 0);
    gl.uniform1i(bake.at('uFace'), face);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  }
  gl.bindFramebuffer(gl.FRAMEBUFFER, null);
  gl.deleteFramebuffer(frame);
  gl.deleteProgram(bake.id);
  return cube;
}

// 이어 붙여도 경계가 없는 구름 무늬.
function noiseTexture(gl) {
  const size = 256;
  const rand = seeded('clouds');
  const lattice = Array.from({ length: 64 * 64 }, rand);
  const sample = (x, y, period) => {
    const ix = Math.floor(x);
    const iy = Math.floor(y);
    const fx = (x - ix) * (x - ix) * (3 - 2 * (x - ix));
    const fy = (y - iy) * (y - iy) * (3 - 2 * (y - iy));
    const v = (a, b) => lattice[((b % period) * 64 + (a % period)) % lattice.length];
    const top = v(ix, iy) * (1 - fx) + v(ix + 1, iy) * fx;
    const bottom = v(ix, iy + 1) * (1 - fx) + v(ix + 1, iy + 1) * fx;
    return top * (1 - fy) + bottom * fy;
  };
  const pixels = new Uint8Array(size * size);
  for (let y = 0; y < size; y += 1) {
    for (let x = 0; x < size; x += 1) {
      let value = 0;
      let weight = 0.5;
      for (let period = 4; period <= 64; period *= 2) {
        value += weight * sample((x / size) * period, (y / size) * period, period);
        weight *= 0.55;
      }
      pixels[y * size + x] = Math.min(255, value * 232);
    }
  }
  const texture = gl.createTexture();
  gl.bindTexture(gl.TEXTURE_2D, texture);
  gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.R8, size, size, 0, gl.RED, gl.UNSIGNED_BYTE, pixels);
  gl.generateMipmap(gl.TEXTURE_2D);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
  return texture;
}

// attributes: [location, 길이]... 를 한 버퍼에 이어 담는다.
function batch(gl, data, layout, instanced = false) {
  const vao = gl.createVertexArray();
  const buffer = gl.createBuffer();
  gl.bindVertexArray(vao);
  gl.bindBuffer(gl.ARRAY_BUFFER, buffer);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(data), gl.STATIC_DRAW);
  const stride = layout.reduce((s, n) => s + n, 0);
  let offset = 0;
  layout.forEach((length, location) => {
    gl.enableVertexAttribArray(location);
    gl.vertexAttribPointer(location, length, gl.FLOAT, false, stride * 4, offset * 4);
    if (instanced) gl.vertexAttribDivisor(location, 1);
    offset += length;
  });
  gl.bindVertexArray(null);
  return { vao, buffer, count: data.length / stride };
}

const drop = (gl, item) => {
  if (!item) return;
  gl.deleteVertexArray(item.vao);
  gl.deleteBuffer(item.buffer);
};

const STAR_LAYOUT = [3, 3, 3, 4, 1];
const SKY_TINTS = [[0.66, 0.76, 1], [0.86, 0.9, 1], [1, 0.97, 0.92], [1, 0.86, 0.66], [1, 0.72, 0.56]];

function farStars() {
  const rand = seeded('far stars');
  const pole = [0.46, 0.84, 0.3].map((v) => v / Math.hypot(0.46, 0.84, 0.3));
  const data = [];
  for (let i = 0; i < 4200; i += 1) {
    let dir = [rand() * 2 - 1, rand() * 2 - 1, rand() * 2 - 1];
    const length = Math.hypot(...dir) || 1;
    dir = dir.map((v) => v / length);
    if (i % 3 === 0) { // 은하수 쪽은 더 촘촘하게
      const off = dir.reduce((s, v, k) => s + v * pole[k], 0);
      dir = dir.map((v, k) => v - pole[k] * off * 0.86);
      const again = Math.hypot(...dir) || 1;
      dir = dir.map((v) => v / again);
    }
    const size = 1.3 + 5.6 * rand() ** 7;
    data.push(...dir.map((v) => v * 400), 0, 0, 0, ...SKY_TINTS[Math.floor(rand() * SKY_TINTS.length)],
      size, 0.22 + 0.68 * rand() ** 2, rand(), 0, -1);
  }
  return data;
}

function dustStars(center, radius) {
  const rand = seeded('dust');
  const data = [];
  for (let i = 0; i < 1500; i += 1) {
    const reach = radius * 2.4 * Math.cbrt(rand());
    const polar = Math.acos(rand() * 2 - 1);
    const around = rand() * Math.PI * 2;
    const at = [Math.sin(polar) * Math.cos(around), Math.cos(polar), Math.sin(polar) * Math.sin(around)];
    data.push(...at.map((v, k) => center[k] + v * reach), 0, 0, 0, ...SKY_TINTS[Math.floor(rand() * SKY_TINTS.length)],
      0.03 + 0.09 * rand() ** 3, 0.16 + 0.4 * rand(), rand(), 0, -1);
  }
  return data;
}

export function createRenderer(canvas) {
  const gl = canvas.getContext('webgl2', {
    alpha: false, antialias: false, depth: false, stencil: false, preserveDrawingBuffer: true, powerPreference: 'high-performance',
  });
  if (!gl) return null;

  let parts;
  let scene = null;

  const tints = () => [...FAMILIES, 'none'].map((f) => rgb(color(f)));

  function load() {
    const palette = tints();
    const data = [];
    for (const s of scene.stars) {
      data.push(...s.center, s.lx, s.ly, s.depth, ...palette[s.family], s.size * (s.figure || s.group < 0 ? 1.55 : 1.25), s.bright, s.phase, s.family, s.group);
    }
    const clouds = [];
    const rand = seeded('nebulae');
    scene.groups.forEach((g, i) => {
      const tint = palette[g.family];
      clouds.push(...g.center, g.radius * 2.0, ...tint, 0.2, rand(), i);
      clouds.push(g.center[0] + (rand() - 0.5) * g.radius, g.center[1] + (rand() - 0.5) * g.radius, g.center[2] - g.radius * 0.6,
        g.radius * 2.8, ...tint, 0.09, rand(), i);
    });
    drop(gl, parts.stars);
    drop(gl, parts.clouds);
    drop(gl, parts.dust);
    parts.stars = batch(gl, data, STAR_LAYOUT);
    parts.clouds = batch(gl, clouds, [4, 4, 2], true);
    parts.dust = batch(gl, dustStars(scene.center, scene.radius), STAR_LAYOUT);
  }

  function setup() {
    const small = Math.min(window.screen.width, window.screen.height) < 700;
    parts = {
      sky: program(gl, FULL, SKY_SHOW),
      star: program(gl, STAR_VERTEX, STAR_FRAGMENT),
      cloud: program(gl, CLOUD_VERTEX, CLOUD_FRAGMENT),
      cube: bakeSky(gl, small ? 768 : 1024),
      noise: noiseTexture(gl),
      far: batch(gl, farStars(), STAR_LAYOUT),
      empty: gl.createVertexArray(),
      maxPoint: gl.getParameter(gl.ALIASED_POINT_SIZE_RANGE)[1],
    };
    if (scene) load();
  }

  canvas.addEventListener('webglcontextlost', (event) => event.preventDefault());
  canvas.addEventListener('webglcontextrestored', setup);
  setup();

  return {
    setScene(next) {
      scene = next;
      if (!gl.isContextLost()) load();
    },
    render(view) {
      if (gl.isContextLost() || !scene) return;
      const { camera, width, height, dpr, time, filter, focus, range, still } = view;
      const frame = cameraFrame(camera);
      const w = gl.drawingBufferWidth;
      const h = gl.drawingBufferHeight;
      const tanY = Math.tan(FOV / 2);
      gl.viewport(0, 0, w, h);
      gl.disable(gl.BLEND);
      gl.useProgram(parts.sky.id);
      gl.uniform3fv(parts.sky.at('uForward'), frame.forward);
      gl.uniform3fv(parts.sky.at('uRight'), frame.right);
      gl.uniform3fv(parts.sky.at('uUp'), frame.up);
      gl.uniform2f(parts.sky.at('uTan'), tanY * (width / height), tanY);
      gl.uniform2f(parts.sky.at('uResolution'), w, h);
      gl.activeTexture(gl.TEXTURE0);
      gl.bindTexture(gl.TEXTURE_CUBE_MAP, parts.cube);
      gl.uniform1i(parts.sky.at('uCube'), 0);
      gl.bindVertexArray(parts.empty);
      gl.drawArrays(gl.TRIANGLES, 0, 3);

      gl.enable(gl.BLEND);
      gl.blendFunc(gl.ONE, gl.ONE);
      const matrix = viewProjection(frame, width, height);

      gl.useProgram(parts.cloud.id);
      gl.uniformMatrix4fv(parts.cloud.at('uViewProj'), false, matrix);
      gl.uniform3fv(parts.cloud.at('uRight'), frame.right);
      gl.uniform3fv(parts.cloud.at('uUp'), frame.up);
      gl.uniform1f(parts.cloud.at('uFocus'), focus);
      gl.uniform1f(parts.cloud.at('uDistance'), camera.distance);
      gl.uniform1f(parts.cloud.at('uRange'), range);
      gl.activeTexture(gl.TEXTURE1);
      gl.bindTexture(gl.TEXTURE_2D, parts.noise);
      gl.uniform1i(parts.cloud.at('uNoise'), 1);
      if (parts.clouds.count) {
        gl.bindVertexArray(parts.clouds.vao);
        gl.drawArraysInstanced(gl.TRIANGLES, 0, 6, parts.clouds.count);
      }

      const p = parts.star;
      gl.useProgram(p.id);
      gl.uniformMatrix4fv(p.at('uViewProj'), false, matrix);
      gl.uniform3fv(p.at('uRight'), frame.right);
      gl.uniform3fv(p.at('uUp'), frame.up);
      gl.uniform3fv(p.at('uEye'), frame.eye);
      gl.uniform1f(p.at('uTime'), time / 1000);
      gl.uniform1f(p.at('uPixel'), h / (2 * tanY));
      gl.uniform1f(p.at('uDpr'), dpr);
      gl.uniform1f(p.at('uFilter'), filter);
      gl.uniform1f(p.at('uFocus'), focus);
      gl.uniform1f(p.at('uDistance'), camera.distance);
      gl.uniform1f(p.at('uRange'), range);
      gl.uniform1f(p.at('uTwinkle'), still ? 0 : 1);
      gl.uniform1f(p.at('uMaxPoint'), parts.maxPoint);
      for (const [mode, item] of [[1, parts.far], [2, parts.dust], [0, parts.stars]]) {
        if (!item?.count) continue;
        gl.uniform1i(p.at('uMode'), mode);
        gl.bindVertexArray(item.vao);
        gl.drawArrays(gl.POINTS, 0, item.count);
      }
      gl.bindVertexArray(null);
    },
  };
}
