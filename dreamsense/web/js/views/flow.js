// 흐름 화면: 알림, 요약 수치, 달력, 감정의 물결, 반복 상징·테마, 내용 지표.
import { api } from '../api.js';
import { drawTrend } from '../charts.js';
import { FAMILIES } from '../palette.js';
import { $, $$, el, barItem, label, percent, phrases, todayISO } from '../ui.js';

let period = 30;
let month = null; // Date(해당 월 1일)
let dreams = [];
let series = [];
let request = 0;

export const demoNote = (data) => (data.demo_only ? '지금 보이는 것은 예시 꿈이에요. 직접 적으면 내 꿈만 셉니다.'
  : data.demo_excluded ? `예시 꿈 ${data.demo_excluded}편은 내 통계에서 뺐어요.` : '');

function calendar() {
  const year = month.getFullYear();
  const index = month.getMonth();
  $('#cal-title').textContent = `${year}년 ${index + 1}월`;
  const byDay = new Map();
  dreams.forEach((d) => byDay.set(d.date, [...(byDay.get(d.date) || []), d]));
  const cells = ['일', '월', '화', '수', '목', '금', '토'].map((w) => el('span', { class: 'cal-head' }, w));
  for (let i = 0; i < new Date(year, index, 1).getDay(); i += 1) cells.push(el('span', { class: 'cal-day is-blank' }));
  for (let day = 1; day <= new Date(year, index + 1, 0).getDate(); day += 1) {
    const iso = todayISO(new Date(year, index, day));
    const found = byDay.get(iso);
    if (!found) {
      cells.push(el('span', { class: 'cal-day' }, el('b', {}, String(day))));
      continue;
    }
    const family = found[0].primary || 'none';
    cells.push(el('a', {
      class: 'cal-day has-dream', 'data-family': family,
      href: found.length > 1 ? `#/all/day:${iso}` : `#/dream/${found[0].id}`,
      'aria-label': `${index + 1}월 ${day}일, 꿈 ${found.length}편, ${label(found[0].primary)}`,
    }, el('b', {}, String(day)), el('i', { class: 'cal-dot' })));
  }
  $('#calendar').replaceChildren(...cells);
  const now = new Date();
  $('#cal-next').disabled = year === now.getFullYear() && index === now.getMonth();
}

function render(data) {
  $('#flow-note').textContent = demoNote(data);
  $('#flow-note').hidden = !demoNote(data);
  $('#flow-empty').hidden = data.total > 0;
  $('#flow-body').hidden = data.total === 0;
  $('#alerts').replaceChildren(...data.alerts.map((a) => el('article', { class: 'alert', 'data-level': a.level },
    el('h3', {}, phrases(a.title)), el('p', {}, phrases(a.detail)))));
  $('#stat-count').textContent = `${data.count}편`;
  $('#stat-negative').textContent = data.negative_share === null ? '–' : percent(data.negative_share);
  const delta = data.negative_delta === null ? null : Math.round(data.negative_delta * 100);
  $('#stat-negative-delta').textContent = delta === null ? ''
    : delta === 0 ? `바로 앞 ${data.period}일과 비슷` : `바로 앞 ${data.period}일보다 ${delta > 0 ? '+' : ''}${delta}%p`;
  $('#stat-nightmare').textContent = data.nightmare_rate === null ? '–' : percent(data.nightmare_rate);
  $('#stat-streak').textContent = `${data.streak}일`;
  series = data.series;
  drawTrend($('#trend-chart'), series);
  $('#trend-chart').setAttribute('role', 'img');
  $('#trend-chart').setAttribute('aria-label', `감정 비율 변화. ${FAMILIES.filter((f) => data.families[f] >= 0.05).map((f) => `${label(f)} ${percent(data.families[f])}`).join(', ')}`);
  $('#trend-legend').replaceChildren(...FAMILIES.map((f) => el('span', { class: 'legend', 'data-family': f }, `${label(f)} ${percent(data.families[f])}`)));
  const list = (selector, items, unit) => {
    const max = Math.max(1, ...items.map((i) => i.count));
    $(selector).replaceChildren(...(items.length
      ? items.map((i) => barItem(i.word || i.name, i.count, max, `${i.count}${unit}`))
      : [el('li', { class: 'muted' }, '아직 없어요')]));
  };
  list('#top-symbols', data.top_symbols.slice(0, 8), '번');
  list('#top-themes', data.top_themes, '번');
  $('#indices').replaceChildren(...data.indices.map((i) => el('div', { class: 'index-row' },
    el('dt', {}, i.label, el('small', {}, i.value === null ? '사례가 5번 이상 모이면 보여요' : `${i.total}번 중`)),
    el('dd', {}, i.value === null ? '–' : percent(i.value)))));
}

async function load() {
  const mine = ++request;
  const data = await api.insights(period);
  if (mine === request) render(data); // 늦게 온 이전 기간 응답은 버린다
}

export function init() {
  $$('#period-tabs button').forEach((button) => button.addEventListener('click', () => {
    period = Number(button.dataset.period);
    $$('#period-tabs button').forEach((b) => b.setAttribute('aria-pressed', String(b === button)));
    load();
  }));
  $('#cal-prev').addEventListener('click', () => { month = new Date(month.getFullYear(), month.getMonth() - 1, 1); calendar(); });
  $('#cal-next').addEventListener('click', () => { month = new Date(month.getFullYear(), month.getMonth() + 1, 1); calendar(); });
  let timer;
  window.addEventListener('resize', () => {
    clearTimeout(timer);
    timer = setTimeout(() => { if (!$('[data-view="flow"]').hidden) drawTrend($('#trend-chart'), series); }, 150);
  });
}

export async function enter() {
  dreams = (await api.list()).items;
  const now = new Date();
  month ||= new Date(now.getFullYear(), now.getMonth(), 1);
  calendar();
  await load();
}
