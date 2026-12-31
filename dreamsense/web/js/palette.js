// 감정 계열 정의. 색은 CSS 변수(--e-joy …)에서 읽어 디자인 토큰과 항상 일치한다.
export const FAMILIES = ['joy', 'calm', 'fear', 'sadness', 'anger', 'confusion'];

export const FAMILY_LABEL = {
  joy: '행복', calm: '평온', fear: '불안', sadness: '슬픔', anger: '분노', confusion: '혼란',
};

const FALLBACK = {
  joy: '#f2c46d', calm: '#7fd1c1', fear: '#a98bf5', sadness: '#6ea8ff', anger: '#ff7a70', confusion: '#e58fd0',
  none: '#b9b6cc', night: '#0b0d1f', ink: '#f4f1ea',
};

export function color(key) {
  const name = key === 'night' ? '--night' : key === 'ink' ? '--ink' : `--e-${key || 'none'}`;
  const value = getComputedStyle(document.documentElement).getPropertyValue(name).trim();
  return /^#[0-9a-f]{6}$/i.test(value) ? value : FALLBACK[key] || FALLBACK.none;
}

export function rgba(hex, alpha) {
  const n = parseInt(hex.slice(1), 16);
  return `rgba(${(n >> 16) & 255}, ${(n >> 8) & 255}, ${n & 255}, ${alpha})`;
}

export function mix(a, b, t) {
  const x = parseInt(a.slice(1), 16);
  const y = parseInt(b.slice(1), 16);
  const ch = (shift) => Math.round(((x >> shift) & 255) * (1 - t) + ((y >> shift) & 255) * t);
  return `#${[16, 8, 0].map((s) => ch(s).toString(16).padStart(2, '0')).join('')}`;
}

// 문자열 → 결정적 난수. 같은 꿈은 항상 같은 그림·같은 별 위치가 된다.
export function seeded(text) {
  let h = 2166136261;
  for (let i = 0; i < text.length; i += 1) {
    h ^= text.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  let a = h >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// 0 = 삭(new moon), 0.5 = 보름. 2000-01-06 18:14 UTC 삭을 기준으로 한 평균 삭망월 근사.
export function moonPhase(isoDate) {
  const days = (Date.parse(`${isoDate}T12:00:00Z`) - Date.UTC(2000, 0, 6, 18, 14)) / 86400000;
  const phase = (days / 29.530588853) % 1;
  return phase < 0 ? phase + 1 : phase;
}
