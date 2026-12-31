// 리포트 화면: 기간 요약을 읽기 좋은 한 장으로. 인쇄(PDF)와 글 복사.
import { api } from '../api.js';
import { drawTrend } from '../charts.js';
import { FAMILIES } from '../palette.js';
import { $, $$, el, formatDate, label, percent, phrases, toast } from '../ui.js';
import { demoNote } from './flow.js';

let period = 7;
let current = null;
let request = 0;
const DISCLAIMER = '이 리포트는 직접 적은 꿈을 자동으로 정리한 것으로, 의학적·심리학적 진단이 아니에요.';

function sections(data) {
  const out = [];
  if (data.alerts.length) out.push(['눈여겨볼 것', data.alerts.map((a) => `${a.title} — ${a.detail}`)]);
  const felt = FAMILIES.filter((f) => data.families[f] >= 0.05).sort((a, b) => data.families[b] - data.families[a]);
  if (felt.length) out.push(['감정 비율', felt.map((f) => `${label(f)} ${percent(data.families[f])}`)]);
  if (data.top_symbols.length) out.push(['자주 나온 것', data.top_symbols.slice(0, 6).map((s) => `${s.word} ${s.count}번`)]);
  if (data.top_themes.length) out.push(['자주 꾼 테마', data.top_themes.map((t) => `${t.name} ${t.count}번`)]);
  const indices = data.indices.filter((i) => i.value !== null);
  if (indices.length) out.push(['꿈 내용 지표', indices.map((i) => `${i.label} ${percent(i.value)}`)]);
  return out;
}

function heading(data) {
  const range = data.range ? `${formatDate(data.range.from)} – ${formatDate(data.range.to)}` : '기록 없음';
  return { range, title: data.period ? `지난 ${data.period}일의 꿈` : '지금까지의 꿈' };
}

function render(data) {
  const { range, title } = heading(data);
  const figure = el('canvas', { height: '180', role: 'img', 'aria-label': '기간 동안의 감정 변화' });
  $('#report-body').replaceChildren(
    el('header', {}, el('p', { class: 'report-range' }, `${range} · ${data.count}편`), el('h2', {}, title)),
    el('section', {}, data.summary.map((line) => el('p', {}, phrases(line)))),
    ...(data.count ? [el('div', { class: 'report-figure' }, figure,
      el('p', { class: 'report-legend' }, FAMILIES.filter((f) => data.families[f] >= 0.01)
        .map((f) => el('span', { class: 'legend', 'data-family': f }, label(f)))))] : []),
    ...sections(data).map(([name, lines]) => el('section', {}, el('h3', {}, name), el('ul', {}, lines.map((l) => el('li', {}, phrases(l)))))),
    el('footer', {}, demoNote(data) && el('p', {}, demoNote(data)), el('p', {}, DISCLAIMER)));
  if (data.count) drawTrend(figure, data.series);
}

function markdown(data) {
  const { range, title } = heading(data);
  return [`# DreamSense — ${title}`, `${range} · ${data.count}편`, '', ...data.summary,
    ...sections(data).flatMap(([name, lines]) => ['', `## ${name}`, ...lines.map((l) => `- ${l}`)]), '', DISCLAIMER].join('\n');
}

async function load() {
  const mine = ++request;
  const data = await api.insights(period);
  if (mine !== request) return;
  current = data;
  render(current);
}

export function init() {
  $$('#report-period button').forEach((button) => button.addEventListener('click', () => {
    period = Number(button.dataset.period);
    $$('#report-period button').forEach((b) => b.setAttribute('aria-pressed', String(b === button)));
    load();
  }));
  $('#report-print').addEventListener('click', () => window.print());
  let timer;
  window.addEventListener('resize', () => {
    clearTimeout(timer);
    timer = setTimeout(() => {
      const figure = $('.report-figure canvas');
      if (figure?.clientWidth && current?.count) drawTrend(figure, current.series);
    }, 150);
  });
  $('#report-copy').addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(markdown(current));
      toast('리포트를 복사했어요.');
    } catch { toast('복사하지 못했어요. 브라우저 권한을 확인해 주세요.'); }
  });
}

export const enter = load;
