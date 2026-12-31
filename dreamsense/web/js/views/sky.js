// 밤하늘 화면: 별자리 지도 + 감정 필터 + 목록(키보드·화면낭독기용).
import { api } from '../api.js';
import { FAMILIES } from '../palette.js';
import { createSky } from '../sky.js';
import { $, $$, el, dreamRow, formatDate, label } from '../ui.js';

let sky = null;
const HINT = '별을 누르면 그 꿈으로 이동해요.';

function info(node) {
  if (!node) return HINT;
  if (node.type === 'symbol') return `‘${node.word}’ — 꿈 ${node.count}편에 등장`;
  const again = window.matchMedia('(pointer: coarse)').matches ? ' · 한 번 더 누르면 열려요' : '';
  return `${formatDate(node.date)} · ${node.title} · ${label(node.primary)}${again}`;
}

export function init() {
  $('#sky-list-box').addEventListener('toggle', () => {
    if ($('#sky-list-box').open) $('#sky-list-box').scrollIntoView({ behavior: 'smooth', block: 'start' });
  });
  $('#zoom-in').addEventListener('click', () => sky?.zoom(1.25));
  $('#zoom-out').addEventListener('click', () => sky?.zoom(0.8));
  $('#zoom-reset').addEventListener('click', () => sky?.reset());
}

export async function enter() {
  const data = await api.constellation();
  const empty = data.dreams.length === 0;
  $('#sky-empty').hidden = !empty;
  $('#sky-list-box').hidden = empty;
  $('#sky-info').textContent = empty ? '' : data.total > data.dreams.length ? `최근 ${data.dreams.length}편을 보여요. ${HINT}` : HINT;
  await document.fonts.load('500 14px "Gowun Batang"', data.symbols.map((s) => s.word).join(''));
  leave();
  sky = createSky($('#sky-canvas'), data, {
    onSelect: (id) => { location.hash = `#/dream/${id}`; },
    onHover: (node) => { $('#sky-info').textContent = info(node); },
  });
  const present = FAMILIES.filter((f) => data.dreams.some((d) => d.primary === f));
  const buttons = present.map((f) => el('button', { type: 'button', class: 'filter', 'data-family': f, 'aria-pressed': 'false' }, label(f)));
  buttons.forEach((button) => button.addEventListener('click', () => {
    const on = button.getAttribute('aria-pressed') !== 'true';
    $$('#sky-filters button').forEach((b) => b.setAttribute('aria-pressed', 'false'));
    button.setAttribute('aria-pressed', String(on));
    sky.setFilter(on ? button.dataset.family : null);
  }));
  $('#sky-filters').replaceChildren(...buttons);
  $('#sky-list').replaceChildren(...data.dreams.map((d) => dreamRow(d)));
}

export function leave() {
  sky?.destroy();
  sky = null;
}
