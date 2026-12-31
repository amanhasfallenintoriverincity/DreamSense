// 화면 전환(해시 라우팅), 모델 상태, 설정 창.
import { api } from './api.js';
import { $, $$, toast } from './ui.js';
import * as write from './views/write.js';
import * as dream from './views/dream.js';
import * as sky from './views/sky.js';
import * as flow from './views/flow.js';
import * as report from './views/report.js';
import * as all from './views/all.js';

const VIEWS = { write, dream, sky, flow, report, all };
const MODEL_TEXT = {
  ready: '딥러닝 감정 모델 준비 완료 · 이 컴퓨터에서만 처리',
  loading: '감정 모델을 불러오는 중… 지금 적어도 돼요',
  off: '사전 분석 사용 중 · 이 컴퓨터에서만 처리',
  failed: '감정 모델을 불러오지 못해 사전 분석을 써요',
};
let active = null;
let token = 0;
let moves = 0; // 앱 안에서 화면을 옮긴 횟수

function parse() {
  const [, name = 'write', param] = location.hash.split('/');
  return VIEWS[name] && !(name === 'dream' && !param) ? { name, param: param && decodeURIComponent(param) } : { name: 'write' };
}

async function route({ moved = true } = {}) {
  const { name, param } = parse();
  const mine = ++token;
  if (active && active !== name) VIEWS[active].leave?.();
  active = name;
  $$('.view').forEach((view) => { view.hidden = view.dataset.view !== name; });
  $$('#nav a').forEach((link) => {
    if (link.dataset.nav === (name === 'all' ? 'write' : name)) link.setAttribute('aria-current', 'page');
    else link.removeAttribute('aria-current');
  });
  if (moved) {
    window.scrollTo(0, 0);
    const title = $(`[data-view="${name}"] h1, [data-view="${name}"] h2`);
    if (title) {
      title.tabIndex = -1;
      title.focus({ preventScroll: true });
    }
  }
  try {
    await VIEWS[name].enter(param);
  } catch (error) {
    if (mine !== token) return;
    toast(error.message);
    if (error.status === 404) location.hash = '#/write';
  }
}

async function refreshStatus() {
  const status = await api.status();
  $('#engine-badge').textContent = MODEL_TEXT[status.model];
  $('#engine-detail').textContent = `${MODEL_TEXT[status.model]} · 기록 ${status.count}편 (예시 ${status.demo_count}편) · v${status.version}`;
  dream.setThemesSource(status.themes_source);
  return status;
}

async function watchModel() {
  let status = await refreshStatus();
  const wasLoading = status.model === 'loading';
  while (status.model === 'loading') {
    await new Promise((resolve) => { setTimeout(resolve, 1500); });
    status = await refreshStatus();
  }
  // 모델이 준비되면 다시 분석된 결과로 화면을 새로 그린다(쓰는 중인 글은 그대로).
  if (wasLoading && active !== 'write') route({ moved: false });
}

async function changed(message) {
  await refreshStatus();
  toast(message);
  route({ moved: false });
}

const actions = {
  loadDemo: async (event) => {
    const button = event.currentTarget;
    button.disabled = true;
    try {
      const { added } = await api.addDemo();
      await changed(added ? `예시 꿈 ${added}편을 불러왔어요.` : '예시 꿈이 이미 있어요.');
    } catch (error) { toast(error.message); }
    button.disabled = false;
  },
  clearDemo: async () => {
    try {
      const { deleted } = await api.clearDemo();
      await changed(`예시 꿈 ${deleted}편을 지웠어요.`);
    } catch (error) { toast(error.message); }
  },
};

function settings() {
  const box = $('#settings');
  $('#open-settings').addEventListener('click', () => {
    refreshStatus().catch(() => {});
    box.showModal();
  });
  $('#close-settings').addEventListener('click', () => box.close());
  box.addEventListener('click', (event) => { if (event.target === box) box.close(); });
  $('#load-demo-2').addEventListener('click', actions.loadDemo);
  $('#clear-demo-2').addEventListener('click', actions.clearDemo);
  $('#import-file').addEventListener('change', async (event) => {
    const [file] = event.target.files;
    event.target.value = '';
    if (!file) return;
    try {
      const backup = JSON.parse(await file.text());
      const { added } = await api.importBackup(backup);
      box.close();
      await changed(`${added}편을 불러왔어요.`);
    } catch (error) {
      box.close();
      toast(error instanceof SyntaxError ? 'DreamSense 백업 파일이 아니에요.' : error.message);
    }
  });
  const confirm = $('#delete-confirm');
  const remove = $('#delete-all');
  confirm.addEventListener('input', () => { remove.disabled = confirm.value.trim() !== '삭제'; });
  remove.addEventListener('click', async () => {
    try {
      const { deleted } = await api.removeAll('삭제');
      localStorage.removeItem('dreamsense-draft');
      confirm.value = '';
      remove.disabled = true;
      box.close();
      location.hash = '#/write';
      await changed(`${deleted}편을 모두 지웠어요.`);
    } catch (error) { toast(error.message); }
  });
}

write.init(actions);
all.init();
dream.init();
sky.init();
flow.init();
report.init();
settings();
window.addEventListener('hashchange', () => { moves += 1; route(); });
// '돌아가기'는 보던 곳(밤하늘·달력·검색)으로. 주소를 바로 연 경우에만 기록 화면으로.
$('#back-link').addEventListener('click', (event) => {
  if (!moves) return;
  event.preventDefault();
  history.back();
});
route({ moved: false });
watchModel().catch((error) => toast(error.message));
