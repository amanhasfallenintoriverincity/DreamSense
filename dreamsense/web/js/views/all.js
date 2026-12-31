// 모든 꿈: 말·상징·테마로 찾고, 감정이나 날짜로 거른다.
import { api } from '../api.js';
import { FAMILIES } from '../palette.js';
import { $, $$, el, dreamRow, formatDate, label, localDate } from '../ui.js';

let feeling = '';
let day = '';
let request = 0;
let timer;

async function load() {
  const mine = ++request;
  const q = $('#all-search').value.trim();
  const { items } = await api.list({ q, feeling, day });
  if (mine !== request) return;
  const filtered = Boolean(q || feeling || day);
  $('#all-count').textContent = `${day ? `${formatDate(day)} · ` : ''}${filtered ? '찾은 꿈' : '전체'} ${items.length}편`;
  $('#all-clear').hidden = !filtered;
  $('#all-empty').hidden = items.length > 0;
  const out = [];
  let month = '';
  for (const item of items) {
    const date = localDate(item.date);
    const next = `${date.getFullYear()}년 ${date.getMonth() + 1}월`;
    if (next !== month) {
      month = next;
      out.push(el('h2', { class: 'month' }, month));
    }
    out.push(dreamRow(item));
  }
  $('#all-list').replaceChildren(...out);
}

function mark() {
  $$('#all-filters button').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.family === feeling)));
}

export function init() {
  const buttons = FAMILIES.map((f) => el('button', { type: 'button', class: 'filter', 'data-family': f, 'aria-pressed': 'false' }, label(f)));
  buttons.forEach((button) => button.addEventListener('click', () => {
    feeling = feeling === button.dataset.family ? '' : button.dataset.family;
    mark();
    load();
  }));
  $('#all-filters').replaceChildren(...buttons);
  $('#all-search').addEventListener('input', () => {
    clearTimeout(timer);
    timer = setTimeout(load, 200);
  });
  $('#all-clear').addEventListener('click', () => { location.hash = '#/all'; reset(); load(); });
}

function reset() {
  feeling = '';
  day = '';
  $('#all-search').value = '';
  mark();
}

// param: 없음 | 찾을 말 | 'day:2026-12-01'. 상세에서 돌아올 때(param 없음)는 검색 상태를 지킨다.
export async function enter(param) {
  if (param) {
    reset();
    if (param.startsWith('day:')) day = param.slice(4);
    else $('#all-search').value = param;
  }
  await load();
}
