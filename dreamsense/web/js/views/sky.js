// 밤하늘 화면: 3D 별자리 우주 + 감정 필터 + 별자리별 목록(키보드·화면낭독기용).
import { api } from '../api.js';
import { FAMILIES } from '../palette.js';
import { createSky } from '../sky.js';
import { $, $$, el, dreamRow, formatDate, label } from '../ui.js';

let sky = null;
let focused = null;
let request = 0;
const touch = () => window.matchMedia('(pointer: coarse)').matches;
const HINT = '끌어서 둘러보고, 별자리나 별을 눌러 보세요.';

function info(node) {
  if (node?.type === 'dream') {
    const { date, title, primary } = node.ref;
    return `${formatDate(date)} · ${title} · ${label(primary)}${touch() ? ' · 한 번 더 누르면 열려요' : ''}`;
  }
  if (node?.type === 'group') return `${node.name} · 꿈 ${node.count}편 · 누르면 가까이 가요`;
  if (focused) return `${focused.name} · 꿈 ${focused.count}편 · ${focused.shape} 모양 · 빈 곳을 누르면 돌아가요`;
  return HINT;
}

const show = (node) => { $('#sky-info').textContent = info(node); };

export function init() {
  $('#sky-list-box').addEventListener('toggle', () => {
    if ($('#sky-list-box').open) $('#sky-list-box').scrollIntoView({ behavior: 'smooth', block: 'start' });
  });
  $('#zoom-in').addEventListener('click', () => sky?.zoom(1.3));
  $('#zoom-out').addEventListener('click', () => sky?.zoom(1 / 1.3));
  $('#zoom-reset').addEventListener('click', () => sky?.reset());
}

function renderList(data) {
  const byId = new Map(data.dreams.map((d) => [d.id, d]));
  const rows = [];
  data.groups.forEach((group, index) => {
    const button = el('button', { type: 'button', class: 'sky-group' },
      el('span', {}, `${group.name} · ${group.members.length}편`), el('small', {}, '하늘에서 보기'));
    button.addEventListener('click', () => {
      window.scrollTo({ top: 0, behavior: 'smooth' });
      sky?.focus(index);
    });
    rows.push(el('h2', { class: 'month' }, button), ...group.members.map((id) => dreamRow(byId.get(id))));
  });
  const lone = data.dreams.filter((d) => d.group === null);
  if (lone.length) rows.push(el('h2', { class: 'month' }, '홀로 빛나는 별'), ...lone.map((d) => dreamRow(d)));
  $('#sky-list').replaceChildren(...rows);
}

export async function enter() {
  const mine = ++request;
  const data = await api.constellation();
  await document.fonts.load('400 16px "Gowun Batang"', data.groups.map((g) => g.name).join('') + data.dreams.map((d) => d.title).join('').slice(0, 2000));
  if (mine !== request) return;
  const empty = data.dreams.length === 0;
  $('#sky-empty').hidden = !empty;
  $('#sky-list-box').hidden = empty;
  sky?.destroy();
  focused = null;
  sky = createSky($('#sky-canvas'), $('#sky-gl'), data, {
    onSelect: (id) => { location.hash = `#/dream/${id}`; },
    onHover: show,
    onFocus: (group) => {
      focused = group;
      show(null);
    },
  });
  const trimmed = data.total > data.dreams.length ? `최근 ${data.dreams.length}편을 보여요. ` : '';
  $('#sky-info').textContent = empty ? '' : trimmed + HINT;
  const present = FAMILIES.filter((f) => data.dreams.some((d) => d.primary === f));
  const buttons = present.map((f) => el('button', { type: 'button', class: 'filter', 'data-family': f, 'aria-pressed': 'false' }, label(f)));
  buttons.forEach((button) => button.addEventListener('click', () => {
    const on = button.getAttribute('aria-pressed') !== 'true';
    $$('#sky-filters button').forEach((b) => b.setAttribute('aria-pressed', 'false'));
    button.setAttribute('aria-pressed', String(on));
    sky.setFilter(on ? button.dataset.family : null);
  }));
  $('#sky-filters').replaceChildren(...buttons);
  renderList(data);
}

export function leave() {
  request += 1;
  sky?.destroy();
  sky = null;
}
