// 꿈 상세: 생성 그림, 감정, 다시 읽기, 흐름, 구성, 테마, 닮은 꿈.
import { api } from '../api.js';
import { paintDream } from '../art.js';
import { drawArc } from '../charts.js';
import { FAMILIES, color, mix, rgba } from '../palette.js';
import { $, $$, el, dreamRow, formatDate, label, percent, phrases, searchLink, subject, toast } from '../ui.js';

const KIND = { family: '가족', friend: '친구·지인', stranger: '낯선 사람', celebrity: '유명인', animal: '동물', supernatural: '신비한 존재' };
const BASIS = { user: '직접 고른 감정이에요.', words: '직접 적은 감정 표현을 기준으로 했어요.', events: '감정 단어가 없어 일어난 일에서 추정했어요.', mood: '감정 단어가 없어 글의 분위기로 추정했어요.' };
let dream = null;
let themesSource = '';
let observer;
let request = 0;

export const setThemesSource = (text) => { themesSource = text; };

function renderText(current) {
  // 서버의 위치는 글자(code point) 기준이라, 이모지를 두 칸으로 세는 String.slice 를 쓰면 밀린다.
  const chars = Array.from(current.content);
  const cut = (from, to) => chars.slice(from, to).join('');
  const out = [];
  let cursor = 0;
  for (const sentence of current.analysis.sentences) {
    out.push(cut(cursor, sentence.start));
    const parts = [];
    let at = sentence.start;
    for (const hit of sentence.evidence) {
      if (hit.start < at) continue;
      parts.push(cut(at, hit.start));
      parts.push(el('mark', { class: hit.negated ? 'evidence negated' : 'evidence', 'data-family': hit.negated ? 'none' : hit.family,
        title: hit.negated ? `${hit.word} (부정)` : `${hit.word} → ${label(hit.family)}` }, cut(hit.start, hit.end)));
      at = hit.end;
    }
    parts.push(cut(at, sentence.end));
    out.push(el('span', { class: 'sentence', 'data-family': sentence.primary || 'none' }, parts));
    cursor = sentence.end;
  }
  out.push(cut(cursor));
  $('#dream-text').replaceChildren(...out);
}

function renderContent(analysis) {
  // [보이는 글, 찾을 말]. 찾을 말이 있으면 같은 것이 나온 꿈으로 가는 링크가 된다.
  const group = (title, items) => items.length && el('div', { class: 'group' }, el('h3', {}, title),
    el('ul', { class: 'chips' }, items.map(([text, word]) => el('li', {},
      el(word ? 'a' : 'span', { class: 'chip', href: word && searchLink(word) }, text)))));
  const times = (word, count) => (count > 1 ? `${word} ×${count}` : word);
  const people = analysis.characters.map((c) => [times(`${c.word} · ${KIND[c.kind]}`, c.count), c.word]);
  const places = analysis.settings.map((s) => [times(s.word, s.count), s.word]);
  const things = analysis.symbols.filter((s) => ['object', 'nature', 'other'].includes(s.category)).slice(0, 14)
    .map((s) => [times(s.word, s.count), s.word]);
  const social = [
    analysis.interactions.friendliness && `다정한 행동 ${analysis.interactions.friendliness}`,
    analysis.interactions.aggression && `다툼·위협 ${analysis.interactions.aggression}`,
    analysis.fortunes.success && `성공 ${analysis.fortunes.success}`,
    analysis.fortunes.failure && `실패 ${analysis.fortunes.failure}`,
    analysis.fortunes.good_fortune && `행운 ${analysis.fortunes.good_fortune}`,
    analysis.fortunes.misfortune && `불운 ${analysis.fortunes.misfortune}`,
  ].filter(Boolean).map((text) => [text, null]);
  const groups = [group('등장인물', people), group('장소', places), group('사물과 자연', things), group('일어난 일', social)].filter(Boolean);
  $('#content-groups').replaceChildren(...(groups.length ? groups : [el('p', { class: 'muted' }, '눈에 띄는 인물이나 사물을 찾지 못했어요.')]));
}

function render(current) {
  const a = current.analysis;
  $('#dream-title').textContent = a.title;
  $('#dream-date-label').textContent = `${formatDate(current.date, true)} · 선명도 ${current.clarity}/10`;
  const flags = [current.lucid && '자각몽', current.nightmare && '악몽', current.recurring && '반복되는 꿈', current.demo && '예시 꿈'].filter(Boolean);
  $('#dream-flags').replaceChildren(...flags.map((f) => el('span', { class: 'flag' }, f)));
  $('#safety-box').hidden = !a.safety.flag;
  $('#safety-text').replaceChildren(...phrases(a.safety.flag
    ? '요즘 마음이 많이 힘들다면 혼자 견디지 않아도 돼요. 자살예방 상담 109 · 정신건강 위기상담 1577-0199 · 청소년 상담 1388(휴대폰은 지역번호+1388). 모두 24시간이에요.'
    : ''));

  $('#emotion-headline').textContent = a.primary ? `${subject(label(a.primary))} 가장 컸던 꿈` : '감정이 뚜렷하지 않은 꿈';
  const ranked = FAMILIES.filter((f) => a.families[f] >= 0.01).sort((x, y) => a.families[y] - a.families[x]);
  $('#emotion-bars').replaceChildren(...ranked.map((f) => el('div', { class: 'bar-row', 'data-family': f },
    el('span', { class: 'bar-label' }, label(f)),
    el('span', { class: 'bar-track' }, el('i', { class: 'bar-fill', width: percent(a.families[f]) })),
    el('span', { class: 'bar-value' }, percent(a.families[f])))));
  $('#fine-emotions').replaceChildren(...a.top_emotions.map((e) => el('span', { class: 'chip', 'data-family': e.family }, e.label)));

  $$('#feeling-choices button').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.family === (current.feeling || ''))));
  $('#feeling-box > summary').textContent = current.feeling ? '직접 고른 감정이에요 · 바꾸기' : '다르게 느꼈나요?';

  renderText(current);
  const flows = a.sentences.length > 1;
  $('#emotion-arc').hidden = !flows;
  $('#arc-note').textContent = flows ? '위로 갈수록 편안한 감정, 아래로 갈수록 힘든 감정이에요.' : '두 문장 이상 적으면 감정의 흐름이 보여요.';
  renderContent(a);

  $('#themes-list').replaceChildren(...(a.themes.length ? a.themes.map((t) => el('li', { class: 'theme' },
    el('a', { class: 'theme-name', href: searchLink(t.name) }, el('strong', {}, t.name)),
    el('span', { class: 'prevalence' }, `대학생 ${t.prevalence}%가 꾼 적 있어요`),
    el('span', { class: 'bar-track' }, el('i', { class: 'bar-fill', width: `${t.prevalence}%` }))))
    : [el('li', { class: 'muted' }, '흔한 꿈 테마에는 해당하지 않아요. 당신만의 장면이에요.')]));
  $('#themes-source').textContent = a.themes.length ? themesSource : '';

  $('#similar-list').replaceChildren(...(current.similar.length
    ? current.similar.map((s) => dreamRow(s, [formatDate(s.date), `함께: ${s.shared.slice(0, 4).join(', ')}`]))
    : [el('p', { class: 'muted' }, '아직 닮은 꿈이 없어요.')]));

  const engine = a.engine.startsWith('kote') ? 'KOTE 감정 모델 + 형태소 사전' : '형태소 사전';
  $('#analysis-note').textContent = `${a.basis ? BASIS[a.basis] : '감정을 단정하기 어려운 글이에요.'} 분석: ${engine}, 이 컴퓨터에서 처리. 의학적 진단이 아니에요.`;
}

function paint() {
  if (!dream) return;
  const canvas = $('#dream-art');
  if (!canvas.clientWidth) return;
  paintDream(canvas, dream, { width: canvas.clientWidth, height: canvas.clientHeight || canvas.clientWidth * 0.625 });
  canvas.setAttribute('role', 'img');
  canvas.setAttribute('aria-label', `${dream.analysis.title} — 이 꿈의 감정과 상징으로 그린 그림`);
  if (!$('#emotion-arc').hidden) drawArc($('#emotion-arc'), dream.analysis.sentences);
}

// 어절 단위로 줄을 바꾸고, 한 줄보다 긴 어절만 글자 단위로 자른다.
function wrap(g, text, x, y, width, lineHeight, maxLines) {
  const lines = [''];
  for (const word of text.split(/\s+/).filter(Boolean)) {
    const joined = lines.at(-1) ? `${lines.at(-1)} ${word}` : word;
    if (g.measureText(joined).width <= width) {
      lines[lines.length - 1] = joined;
      continue;
    }
    if (lines.at(-1)) lines.push('');
    for (const ch of word) {
      if (g.measureText(lines.at(-1) + ch).width > width) lines.push('');
      lines[lines.length - 1] += ch;
    }
  }
  lines.slice(0, maxLines).forEach((line, i) => {
    const cut = i === maxLines - 1 && lines.length > maxLines ? `${line.slice(0, -1)}…` : line;
    g.fillText(cut.trim(), x, y + i * lineHeight);
  });
}

async function saveCard() {
  const serif = '"Gowun Batang", serif';
  await Promise.all([document.fonts.load(`700 60px ${serif}`, dream.analysis.title), document.fonts.load(`400 34px ${serif}`, dream.content)]);
  const art = document.createElement('canvas');
  paintDream(art, dream, { width: 1080, height: 760, dpr: 1 });
  const card = document.createElement('canvas');
  card.width = 1080;
  card.height = 1350;
  const g = card.getContext('2d');
  const night = color('night');
  const ink = color('ink');
  g.fillStyle = night;
  g.fillRect(0, 0, 1080, 1350);
  g.drawImage(art, 0, 0);
  const fade = g.createLinearGradient(0, 600, 0, 760);
  fade.addColorStop(0, rgba(night, 0));
  fade.addColorStop(1, night);
  g.fillStyle = fade;
  g.fillRect(0, 600, 1080, 160);
  g.fillStyle = ink;
  g.font = `700 60px ${serif}`;
  g.fillText(dream.analysis.title, 72, 820);
  g.font = `400 30px ${serif}`;
  g.fillStyle = mix(night, ink, 0.7);
  g.fillText(formatDate(dream.date, true), 72, 870);
  g.font = `400 34px ${serif}`;
  g.fillStyle = ink;
  wrap(g, dream.content, 72, 945, 936, 56, 5);
  let x = 72;
  const shown = FAMILIES.filter((f) => dream.analysis.families[f] >= 0.05);
  const total = shown.reduce((sum, f) => sum + dream.analysis.families[f], 0);
  shown.forEach((f) => {
    const width = (dream.analysis.families[f] / total) * 936;
    g.fillStyle = color(f);
    g.fillRect(x, 1236, Math.max(2, width - 4), 8);
    g.font = `400 26px ${serif}`;
    if (width > 90) g.fillText(label(f), x, 1282);
    x += width;
  });
  g.fillStyle = mix(night, ink, 0.55);
  g.textAlign = 'right';
  g.font = `400 26px ${serif}`;
  g.fillText('DreamSense', 1008, 1320);
  card.toBlob((blob) => {
    const link = el('a', { href: URL.createObjectURL(blob), download: `dream-${dream.date}.png` });
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href), 1000);
    toast('그림 카드를 저장했어요.');
  }, 'image/png');
}

function setupFeelings() {
  const choices = [['', '자동 분석'], ...FAMILIES.map((f) => [f, label(f)])].map(([family, text]) => {
    const button = el('button', { type: 'button', class: 'filter', 'data-family': family || false, 'aria-pressed': 'false' }, text);
    button.dataset.family = family;
    button.addEventListener('click', async () => {
      try {
        const updated = await api.feel(dream.id, family || null);
        if (updated.id !== dream?.id) return;
        dream = updated;
        render(dream);
        paint();
        toast(family ? `이 꿈의 감정을 ‘${text}’(으)로 바꿨어요.` : '자동 분석 결과로 되돌렸어요.');
      } catch (error) { toast(error.message); }
    });
    return button;
  });
  $('#feeling-choices').replaceChildren(...choices);
}

export function init() {
  setupFeelings();
  $('#save-card').addEventListener('click', () => saveCard().catch((e) => toast(e.message)));
  $('#edit-dream').addEventListener('click', () => { location.hash = `#/write/${dream.id}`; });
  $('#delete-dream').addEventListener('click', async () => {
    if (!window.confirm('이 꿈을 지울까요? 되돌릴 수 없어요.')) return;
    try {
      await api.remove(dream.id);
      toast('꿈을 지웠어요.');
      location.replace('#/write');
    } catch (error) { toast(error.message); }
  });
  observer = new ResizeObserver(() => requestAnimationFrame(paint));
  observer.observe($('#dream-art'));
}

export async function enter(param) {
  const mine = ++request;
  dream = null;
  const loaded = await api.get(param);
  if (mine !== request) return; // 그 사이 다른 꿈을 열었다
  dream = loaded;
  $('#feeling-box').open = false;
  render(dream);
  requestAnimationFrame(paint);
}

export function leave() {
  request += 1;
}
