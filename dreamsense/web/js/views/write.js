// 기록 화면: 일어나자마자 적거나 말하고, 적는 동안 바로 분석 결과가 보인다.
import { api } from '../api.js';
import { $, el, dreamRow, label, todayISO, toast } from '../ui.js';

const DRAFT = 'dreamsense-draft';
const RECENT = 8;
const edits = new Map(); // 고치다 만 글(다른 화면에 다녀와도 남는다)
let editing = null;
let dateTouched = false;
let visit = 0;
let previewTimer;
let previewAbort;
let recognition = null;
let listening = false;

const form = () => $('#dream-form');
const field = () => $('#dream-content');

function read() {
  return {
    content: field().value,
    date: $('#dream-date').value || todayISO(),
    clarity: Number($('#dream-clarity').value),
    lucid: $('#dream-lucid').checked,
    nightmare: $('#dream-nightmare').checked,
    recurring: $('#dream-recurring').checked,
  };
}

function fill(data) {
  field().value = data.content || '';
  $('#dream-date').value = data.date || todayISO();
  dateTouched = false;
  $('#dream-clarity').value = data.clarity || 5;
  $('#dream-lucid').checked = Boolean(data.lucid);
  $('#dream-nightmare').checked = Boolean(data.nightmare);
  $('#dream-recurring').checked = Boolean(data.recurring);
  sync();
}

function sync() {
  $('#clarity-out').textContent = $('#dream-clarity').value;
  $('#char-count').textContent = `${field().value.length} / 4000`;
}

// 밤새 켜 둔 화면이 어제 날짜로 저장하지 않게, 직접 고르지 않았으면 오늘로 맞춘다.
function refreshDate() {
  $('#dream-date').max = todayISO();
  if (!editing && !dateTouched) $('#dream-date').value = todayISO();
}

const loadDraft = () => {
  try { return { ...JSON.parse(localStorage.getItem(DRAFT)), date: '' }; } catch { return {}; }
};

// 반쯤 쓴 꿈을 잃지 않게 이 브라우저에만 임시 저장한다.
function saveDraft() {
  if (editing) return;
  const data = read();
  try {
    if (data.content.trim()) localStorage.setItem(DRAFT, JSON.stringify({ ...data, date: '' }));
    else localStorage.removeItem(DRAFT);
  } catch { /* 저장 공간이 막혀 있어도 기록은 계속할 수 있다 */ }
}

function preview() {
  clearTimeout(previewTimer);
  previewAbort?.abort();
  const content = field().value.trim();
  if (content.length < 3) {
    $('#live-chips').replaceChildren();
    $('#live-hint').hidden = false;
    return;
  }
  previewTimer = setTimeout(async () => {
    previewAbort = new AbortController();
    try {
      const result = await api.analyze(content, previewAbort.signal);
      const chips = [];
      if (result.primary) chips.push(el('span', { class: 'chip', 'data-family': result.primary }, label(result.primary)));
      result.themes.slice(0, 2).forEach((t) => chips.push(el('span', { class: 'chip' }, t.name)));
      result.symbols.filter((s) => s.category !== 'other').slice(0, 5)
        .forEach((s) => chips.push(el('span', { class: 'chip' }, s.word)));
      $('#live-chips').replaceChildren(...chips);
      $('#live-hint').hidden = chips.length > 0;
    } catch (error) {
      if (error.name !== 'AbortError') $('#live-chips').replaceChildren();
    }
  }, 600);
}

// 말하던 마지막 문장이 인식될 때까지 기다린다.
function stopVoice() {
  listening = false;
  const active = recognition;
  recognition = null;
  $('#voice-btn').classList.remove('listening');
  $('#voice-btn').setAttribute('aria-pressed', 'false');
  $('#voice-interim').hidden = true;
  if (!active) return Promise.resolve();
  return new Promise((resolve) => {
    active.addEventListener('end', resolve, { once: true });
    setTimeout(resolve, 1500);
    active.stop();
  });
}

function setupVoice() {
  const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!Recognition) {
    $('#voice-btn').hidden = true;
    $('#voice-note').textContent = '이 브라우저는 말로 기록을 지원하지 않아요. Chrome 이나 Safari 에서 쓸 수 있어요.';
    return;
  }
  $('#voice-btn').addEventListener('click', () => {
    if (listening) return void stopVoice();
    const session = new Recognition();
    session.lang = 'ko-KR';
    session.continuous = true;
    session.interimResults = true;
    session.onresult = (event) => {
      let interim = '';
      for (let i = event.resultIndex; i < event.results.length; i += 1) {
        const text = event.results[i][0].transcript.trim();
        if (event.results[i].isFinal) {
          const current = field().value;
          field().value = `${current}${current && !/\s$/.test(current) ? ' ' : ''}${text}`.slice(0, 4000);
          field().dispatchEvent(new Event('input', { bubbles: true }));
        } else interim += text;
      }
      $('#voice-interim').textContent = interim;
      $('#voice-interim').hidden = !interim || !listening;
    };
    session.onerror = (event) => {
      if (event.error === 'no-speech') return;
      stopVoice();
      toast(event.error === 'not-allowed' ? '마이크 권한을 허용해 주세요.' : '음성 인식이 멈췄어요. 다시 눌러 주세요.');
    };
    // Chrome 은 잠깐 조용하면 끊기므로, 사용자가 멈추기 전까지 다시 켠다.
    session.onend = () => { if (listening && recognition === session) try { session.start(); } catch { stopVoice(); } };
    recognition = session;
    listening = true;
    $('#voice-btn').classList.add('listening');
    $('#voice-btn').setAttribute('aria-pressed', 'true');
    session.start();
  });
}

function setMode() {
  $('#write-heading').textContent = editing ? '꿈 고쳐 쓰기' : '어젯밤, 어떤 꿈을 꿨나요?';
  $('#save-btn').textContent = editing ? '고친 꿈 저장' : '꿈 기록하기';
  $('#cancel-edit').hidden = !editing;
}

async function refreshRecent(mine) {
  const { items } = await api.list();
  if (mine !== visit) return;
  $('#recent-list').replaceChildren(...items.slice(0, RECENT).map((item) => dreamRow(item)));
  $('#recent-empty').hidden = items.length > 0;
  $('#demo-banner').hidden = !items.some((item) => item.demo);
  $('#all-link').hidden = items.length === 0;
  $('#all-link').textContent = `모든 꿈 ${items.length}편 · 검색하기`;
}

async function save() {
  const button = $('#save-btn');
  if (button.disabled) return;
  button.disabled = true;
  button.classList.add('busy');
  try {
    await stopVoice();
    refreshDate();
    const data = read();
    if (!data.content.trim()) {
      $('#form-error').textContent = '기억나는 장면을 한 줄이라도 적어 주세요.';
      $('#form-error').hidden = false;
      field().focus();
      return;
    }
    field().readOnly = true; // 저장하는 동안 친 글자가 사라지지 않게
    const target = editing;
    const dream = target ? await api.update(target, data) : await api.create(data);
    if (target) edits.delete(target);
    else localStorage.removeItem(DRAFT);
    editing = null;
    fill({});
    setMode();
    preview();
    // 고치기는 상세 화면에서 왔으므로 기록을 덮어써 '돌아가기'가 편집창으로 가지 않게 한다.
    if (target) location.replace(`#/dream/${dream.id}`);
    else location.hash = `#/dream/${dream.id}`;
  } catch (error) {
    $('#form-error').textContent = error.message;
    $('#form-error').hidden = false;
  } finally {
    field().readOnly = false;
    button.disabled = false;
    button.classList.remove('busy');
  }
}

export function init(actions) {
  setupVoice();
  form().addEventListener('input', (event) => {
    if (event.target.id === 'dream-date') dateTouched = true;
    sync();
    saveDraft();
    $('#form-error').hidden = true;
    if (event.target === field()) preview();
  });
  field().addEventListener('keydown', (event) => {
    if (event.key === 'Enter' && (event.metaKey || event.ctrlKey)) {
      event.preventDefault();
      form().requestSubmit();
    }
  });
  form().addEventListener('submit', (event) => {
    event.preventDefault();
    save();
  });
  $('#cancel-edit').addEventListener('click', () => {
    const target = editing;
    edits.delete(target);
    editing = null;
    fill(loadDraft());
    setMode();
    location.replace(`#/dream/${target}`);
  });
  document.addEventListener('visibilitychange', () => { if (!document.hidden) refreshDate(); });
  $('#load-demo').addEventListener('click', actions.loadDemo);
  $('#clear-demo').addEventListener('click', actions.clearDemo);
}

export async function enter(param) {
  const mine = ++visit;
  $('#dream-date').max = todayISO();
  if (param) {
    if (editing !== param) {
      const dream = await api.get(param);
      if (mine !== visit) return;
      editing = dream.id;
      fill(edits.get(dream.id) || dream);
    }
  } else if (editing) {
    edits.set(editing, read());
    editing = null;
    fill(loadDraft());
  } else if (!field().value) {
    fill(loadDraft());
  }
  refreshDate();
  setMode();
  preview();
  await refreshRecent(mine);
}

export function leave() {
  visit += 1;
  stopVoice();
}
