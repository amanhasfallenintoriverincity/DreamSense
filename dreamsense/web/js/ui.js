// 공용 도우미. 사용자가 적은 글은 항상 textContent 로만 넣는다(HTML 로 해석하지 않음).
import { FAMILY_LABEL } from './palette.js';

export const $ = (selector, root = document) => root.querySelector(selector);
export const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];

export function el(tag, attrs = {}, ...children) {
  const node = document.createElement(tag);
  for (const [key, value] of Object.entries(attrs)) {
    if (value === false || value === null || value === undefined) continue;
    if (key === 'class') node.className = value;
    else if (key === 'width') node.style.width = value; // CSP: style 속성 대신 CSSOM
    else node.setAttribute(key, value === true ? '' : value);
  }
  node.append(...children.flat().filter((c) => c !== null && c !== undefined && c !== false));
  return node;
}

export const label = (family) => FAMILY_LABEL[family] || '뚜렷하지 않음';
export const percent = (value) => `${Math.round(value * 100)}%`;

export function localDate(iso) {
  const [y, m, d] = iso.split('-').map(Number);
  return new Date(y, m - 1, d);
}

export function todayISO(now = new Date()) {
  const pad = (n) => String(n).padStart(2, '0');
  return `${now.getFullYear()}-${pad(now.getMonth() + 1)}-${pad(now.getDate())}`;
}

export function formatDate(iso, weekday = false) {
  const date = localDate(iso);
  return new Intl.DateTimeFormat('ko-KR', {
    ...(date.getFullYear() === new Date().getFullYear() ? {} : { year: 'numeric' }),
    month: 'long',
    day: 'numeric',
    ...(weekday ? { weekday: 'long' } : {}),
  }).format(date);
}

// WebKit 은 keep-all 이어도 문장부호 앞뒤에서 줄을 끊는다. 어절마다 묶어 띄어쓰기에서만 바뀌게 한다.
export const phrases = (text) => text.split(' ').flatMap((word, i) => [i ? ' ' : '', el('span', { class: 'word' }, word)]);

export const searchLink = (word) => `#/all/${encodeURIComponent(word)}`;

// '행복이' / '분노가'
export function subject(word) {
  const code = word.charCodeAt(word.length - 1) - 0xac00;
  return `${word}${code >= 0 && code % 28 ? '이' : '가'}`;
}

export function dreamRow(item, meta) {
  const family = item.primary || 'none';
  const parts = meta || [
    formatDate(item.date),
    label(item.primary),
    item.nightmare && '악몽',
    item.lucid && '자각몽',
    item.demo && '예시',
  ].filter(Boolean);
  return el('a', { class: 'dream-row', href: `#/dream/${encodeURIComponent(item.id)}`, 'data-family': family },
    el('span', { class: 'dream-row-dot', 'aria-hidden': 'true' }),
    el('span', { class: 'dream-row-main' },
      el('strong', { class: 'dream-row-title' }, item.title),
      el('span', { class: 'dream-row-meta' }, parts.join(' · '))));
}

let toastTimer;
export function toast(message) {
  const box = $('#toast');
  box.textContent = message;
  box.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { box.hidden = true; }, 3600);
}

export function barItem(name, value, max, countText) {
  return el('li', {},
    el('a', { class: 'name', href: searchLink(name) }, name),
    el('span', { class: 'bar-track' }, el('i', { class: 'bar-fill', width: `${Math.max(4, (value / max) * 100)}%` })),
    el('span', { class: 'count' }, countText));
}
