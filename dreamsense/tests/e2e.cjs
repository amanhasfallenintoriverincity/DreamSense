// 실제 브라우저로 전체 흐름을 돌린다. 빈 DB 로 띄운 서버가 필요하다(내용을 모두 지운다).
//   python run.py --no-open --port 8599 --db /tmp/e2e.db
//   NODE_PATH=<playwright, @axe-core/playwright 가 있는 node_modules> node tests/e2e.cjs http://127.0.0.1:8599 /tmp/shots
const fs = require('fs');
const path = require('path');
const { chromium, webkit, devices } = require('playwright');
const AxeBuilder = require('@axe-core/playwright').default;

const base = process.argv[2] || 'http://127.0.0.1:8599';
const out = process.argv[3] || 'e2e-shots';
fs.mkdirSync(out, { recursive: true });

const results = [];
const check = (name, ok, detail = '') => results.push({ name, ok: Boolean(ok), detail: String(detail) });
const DREAM = '학교에서 시험을 보는데 시험지가 하얗게 비어 있었다. 뒤에서 누가 쫓아와서 너무 무서웠어. 문을 열었더니 바다였고 마음이 편안해졌다.';

function watch(page, problems) {
  page.on('pageerror', (e) => problems.push(`pageerror: ${e.message}`));
  page.on('console', (m) => {
    // WebKit 스크린샷이 주입하는 style 때문에 생기는 CSP 메시지는 앱 오류가 아니다.
    if (m.type() === 'error' && !(page.context().browser().browserType().name() === 'webkit' && /style-src/.test(m.text()))) {
      problems.push(`console: ${m.text()}`);
    }
  });
}

const overflow = (page) => page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
const painted = (page, selector) => page.$eval(selector, (c) => {
  const { data } = c.getContext('2d').getImageData(0, 0, c.width, c.height);
  const seen = new Set();
  for (let i = 0; i < data.length; i += 4 * 97) seen.add(`${data[i]},${data[i + 1]},${data[i + 2]},${data[i + 3] > 0}`);
  return seen.size;
});
const text = (page, selector) => page.locator(selector).first().innerText();

// 안내 문장이 문장부호로 시작하는 줄로 바뀌면 안 된다(WebKit 은 keep-all 이어도 문장부호 앞에서 끊는다).
const strays = (page, selector) => page.$$eval(selector, (nodes) => nodes.flatMap((node) => {
  const walker = document.createTreeWalker(node, NodeFilter.SHOW_TEXT);
  const lines = [];
  let top = null;
  for (let t = walker.nextNode(); t; t = walker.nextNode()) {
    for (let i = 0; i < t.length; i += 1) {
      const range = document.createRange();
      range.setStart(t, i);
      range.setEnd(t, i + 1);
      const rect = range.getClientRects()[0];
      if (!rect) continue;
      if (top === null || rect.top - top > 8) { lines.push(''); top = rect.top; }
      lines[lines.length - 1] += t.data[i];
    }
  }
  return lines.filter((line, i) => (i && /^[,.)’%]/.test(line)) || (i < lines.length - 1 && /[(‘]\s*$/.test(line)));
}));

async function axe(page, label) {
  await page.waitForTimeout(900); // 등장 애니메이션이 끝난 뒤 대비를 잰다
  const { violations } = await new AxeBuilder({ page }).withTags(['wcag2a', 'wcag2aa', 'wcag21aa', 'wcag22aa']).analyze();
  const bad = violations.filter((v) => ['serious', 'critical'].includes(v.impact));
  check(`접근성 ${label}`, bad.length === 0, bad.map((v) => `${v.id}: ${v.nodes.slice(0, 3).map((n) => n.target.join(' ')).join(', ')}`).join(' | '));
}

async function shoot(page, name, fullPage = true) {
  await page.waitForTimeout(600);
  await page.screenshot({ path: path.join(out, `${name}.png`), fullPage });
}

// 하늘(WebGL)의 지금 모습을 작은 그림으로 읽는다.
const skyPixels = (page) => page.$eval('#sky-gl', (gl) => {
  const c = document.createElement('canvas');
  c.width = 200;
  c.height = Math.round((200 * gl.height) / gl.width);
  const g = c.getContext('2d');
  g.drawImage(gl, 0, 0, c.width, c.height);
  return Array.from(g.getImageData(0, 0, c.width, c.height).data);
});
const changed = (a, b) => {
  let n = 0;
  for (let i = 0; i < a.length; i += 4) if (Math.abs(a[i] - b[i]) + Math.abs(a[i + 1] - b[i + 1]) + Math.abs(a[i + 2] - b[i + 2]) > 24) n += 1;
  return n / (a.length / 4);
};

// 화면 가운데에서 가장 크고 밝은 별(하얀 심)의 위치.
const brightStar = (page) => page.$eval('#sky-gl', (gl) => {
  const c = document.createElement('canvas');
  c.width = gl.width;
  c.height = gl.height;
  const g = c.getContext('2d');
  g.drawImage(gl, 0, 0);
  const { data } = g.getImageData(0, 0, c.width, c.height);
  const cells = new Map();
  for (let y = Math.floor(c.height * 0.18); y < c.height * 0.8; y += 1) {
    for (let x = Math.floor(c.width * 0.08); x < c.width * 0.92; x += 1) {
      const i = (y * c.width + x) * 4;
      if (Math.min(data[i], data[i + 1], data[i + 2]) < 215) continue;
      const key = `${Math.floor(x / 24)},${Math.floor(y / 24)}`;
      const cell = cells.get(key) || [0, 0, 0];
      cells.set(key, [cell[0] + 1, cell[1] + x, cell[2] + y]);
    }
  }
  const [n, sx, sy] = [...cells.values()].sort((p, q) => q[0] - p[0])[0] || [0];
  const rect = gl.getBoundingClientRect();
  return n ? { x: rect.left + (sx / n) * (rect.width / gl.width), y: rect.top + (sy / n) * (rect.height / gl.height) } : null;
});

const DREAM_LINE = /^(\d+년 )?\d+월 \d+일 · /;

// 가장 밝은 별을 연다. 마우스는 올려 보고 누르고, 손가락은 한 번 눌러 확인한 뒤 다시 누른다.
async function openStar(page, touch) {
  const spot = await brightStar(page);
  if (!spot) return { opened: false };
  if (touch) await page.touchscreen.tap(spot.x, spot.y);
  else await page.mouse.move(spot.x, spot.y);
  await page.waitForTimeout(120);
  const preview = await page.locator('#sky-info').textContent();
  const stayed = /#\/sky/.test(page.url());
  if (touch) await page.touchscreen.tap(spot.x, spot.y);
  else await page.mouse.click(spot.x, spot.y);
  await page.waitForURL(/#\/dream\//, { timeout: 4000 }).catch(() => {});
  return { opened: /#\/dream\//.test(page.url()), previewed: stayed && DREAM_LINE.test(preview), preview };
}

async function openSky(page) {
  await page.waitForSelector('#sky-filters button');
  await page.waitForTimeout(900);
}

const openList = async (page) => {
  if ((await page.getAttribute('#sky-list-box', 'open')) === null) await page.click('#sky-list-box summary');
};

// 목록에서 별자리를 골라 날아간 뒤의 모습.
async function flyToFirstGroup(page) {
  await openList(page);
  await page.locator('.sky-group').first().click();
  await page.waitForTimeout(2000);
}

async function flows(browser, label, options, deep) {
  const chrome = browser.browserType().name() === 'chromium';
  const context = await browser.newContext({ baseURL: base, locale: 'ko-KR', ...options, acceptDownloads: true });
  if (chrome) await context.grantPermissions(['clipboard-read', 'clipboard-write'], { origin: base });
  const page = await context.newPage();
  const problems = [];
  watch(page, problems);
  await page.addInitScript(() => {
    window.__csp = [];
    document.addEventListener('securitypolicyviolation', (e) => window.__csp.push(`${e.violatedDirective} ${e.blockedURI}`));
  });
  const go = async (hash) => { await page.goto(`/${hash}`); await page.waitForTimeout(350); };

  await go('#/write');
  await page.waitForFunction(() => /준비 완료|사전 분석/.test(document.querySelector('#engine-badge').textContent), null, { timeout: 60000 });
  await page.request.delete('/api/v1/dreams', { data: { confirm: '삭제' }, headers: { origin: base } });
  await page.evaluate(() => localStorage.clear());
  await page.reload();
  await page.waitForSelector('#recent-empty:not([hidden])');
  check(`${label} 빈 상태`, true);
  await shoot(page, `${label}-write-empty`);
  await axe(page, `${label} 기록(빈)`);

  await page.click('#load-demo');
  await page.waitForSelector('#recent-list .dream-row');
  check(`${label} 예시 불러오기`, (await page.locator('#recent-list .dream-row').count()) === 8 && await page.locator('#demo-banner').isVisible()
    && /모든 꿈 \d+편/.test(await text(page, '#all-link')));

  // --- 예시만 있을 때의 흐름과 리포트
  await go('#/flow');
  await page.waitForFunction(() => document.querySelector('#stat-count').textContent.trim() !== '–');
  let days = await page.locator('#calendar .has-dream').count();
  const symbols = await page.locator('#top-symbols li').count();
  const alerts = await page.locator('#alerts .alert').count();
  check(`${label} 예시 안내`, (await text(page, '#flow-note')).includes('예시'), await text(page, '#flow-note'));
  check(`${label} 감정 물결`, (await painted(page, '#trend-chart')) > 5);
  await shoot(page, `${label}-flow`);
  await axe(page, `${label} 흐름`);
  await page.click('#period-tabs button[data-period="0"]');
  await page.waitForFunction(() => parseInt(document.querySelector('#stat-count').textContent, 10) >= 30);
  check(`${label} 전체 기간`, true);
  await page.click('#cal-prev');
  const previousMonth = await page.evaluate(() => { const d = new Date(); return `${new Date(d.getFullYear(), d.getMonth() - 1, 1).getMonth() + 1}월`; });
  check(`${label} 이전 달`, (await text(page, '#cal-title')).includes(previousMonth), await text(page, '#cal-title'));
  days += await page.locator('#calendar .has-dream').count();
  check(`${label} 흐름 수치`, days > 5 && symbols > 3 && alerts >= 1, JSON.stringify({ days, symbols, alerts }));

  await go('#/report');
  await page.waitForSelector('#report-body h2');
  await page.click('#report-period button[data-period="30"]');
  await page.waitForFunction(() => document.querySelector('#report-body h2').textContent.includes('30일'));
  check(`${label} 리포트`, (await page.locator('#report-body section').count()) >= 3 && (await page.locator('.report-legend .legend').count()) >= 3);
  const broken = await strays(page, '#report-body p, #report-body li');
  check(`${label} 리포트 줄바꿈`, broken.length === 0, JSON.stringify(broken));
  await shoot(page, `${label}-report`);
  await axe(page, `${label} 리포트`);
  if (chrome) {
    await page.click('#report-copy');
    const copied = await page.evaluate(() => navigator.clipboard.readText());
    check(`${label} 글로 복사`, copied.startsWith('# DreamSense') && copied.includes('진단이 아니에요'), copied.slice(0, 60));
  }
  if (deep) {
    await page.emulateMedia({ media: 'print' });
    await page.pdf({ path: path.join(out, 'report.pdf'), format: 'A4' });
    await page.emulateMedia({ media: 'screen' });
  }

  // --- 내 꿈 기록
  await go('#/write');
  await page.fill('#dream-content', DREAM);
  await page.waitForSelector('#live-chips .chip', { timeout: 15000 });
  check(`${label} 적는 동안 분석`, true, await text(page, '#live-chips'));
  await shoot(page, `${label}-write`);
  await axe(page, `${label} 기록`);
  await page.click('#save-btn');
  await page.waitForURL(/#\/dream\//, { timeout: 30000 });
  await page.waitForSelector('#emotion-bars .bar-row');
  await page.waitForTimeout(500);
  const mine = page.url();
  const detail = {
    title: await text(page, '#dream-title'),
    headline: await text(page, '#emotion-headline'),
    sentences: await page.locator('#dream-text .sentence').count(),
    evidence: await page.locator('#dream-text .evidence').count(),
    themes: await page.locator('#themes-list .theme').count(),
    similar: await page.locator('#similar-list .dream-row').count(),
  };
  check(`${label} 상세 내용`, detail.title && detail.sentences >= 3 && detail.evidence >= 2 && detail.themes >= 2, JSON.stringify(detail));
  check(`${label} 본문 보존`, (await text(page, '#dream-text')).replace(/\s+/g, ' ').trim() === DREAM);
  check(`${label} 그림 생성`, (await painted(page, '#dream-art')) > 30);
  check(`${label} 흐름 그래프`, (await painted(page, '#emotion-arc')) > 5);
  await shoot(page, `${label}-dream`);
  await axe(page, `${label} 상세`);

  // --- 감정 직접 고치기
  await page.click('#feeling-box > summary');
  await page.click('#feeling-choices button[data-family="joy"]');
  await page.waitForFunction(() => document.querySelector('#emotion-headline').textContent.includes('행복'));
  await axe(page, `${label} 감정 고치기`);
  await page.reload();
  await page.waitForFunction(() => document.querySelector('#emotion-headline').textContent.includes('행복'));
  check(`${label} 고른 감정 유지`, (await text(page, '#analysis-note')).includes('직접 고른'));
  await page.click('#feeling-box > summary');
  await page.click('#feeling-choices button[data-family=""]');
  await page.waitForFunction((was) => document.querySelector('#emotion-headline').textContent === was, detail.headline);
  check(`${label} 자동 분석으로 되돌리기`, true);

  // --- 상징을 눌러 찾기, 검색, 감정 거르기
  await page.locator('#content-groups a.chip').first().click();
  await page.waitForURL(/#\/all\//);
  await page.waitForSelector('#all-list .dream-row');
  const word = await page.inputValue('#all-search');
  check(`${label} 상징으로 찾기`, word && (await page.locator('#all-list .dream-row').count()) >= 1, word);
  await page.click('#all-clear');
  await page.waitForFunction(() => /전체 \d+편/.test(document.querySelector('#all-count').textContent));
  const total = await page.locator('#all-list .dream-row').count();
  await page.fill('#all-search', '바다');
  await page.waitForFunction(() => document.querySelector('#all-count').textContent.includes('찾은'));
  const found = await page.locator('#all-list .dream-row').count();
  check(`${label} 검색`, total >= 31 && found > 0 && found < total, `${found}/${total}`);
  await page.click('#all-filters button[data-family="fear"]');
  await page.waitForTimeout(400);
  check(`${label} 감정 거르기`, (await page.locator('#all-list .dream-row:not([data-family="fear"])').count()) === 0);
  await page.fill('#all-search', '');
  await page.waitForTimeout(500);
  await shoot(page, `${label}-all`, false);
  await axe(page, `${label} 모든 꿈`);

  // --- 밤하늘: 우주를 돌려 보고, 별자리로 날아가고, 별을 눌러 연다
  await go('#/sky');
  await openSky(page);
  const canvas = page.locator('#sky-canvas');
  check(`${label} WebGL 우주`, (await canvas.getAttribute('data-renderer')) === 'webgl2' && new Set(await skyPixels(page)).size > 40,
    await canvas.getAttribute('data-renderer'));
  check(`${label} 별자리 선과 이름`, (await painted(page, '#sky-canvas')) > 30);
  await shoot(page, `${label}-sky`, false);
  await axe(page, `${label} 밤하늘`);
  const box = await canvas.boundingBox();
  const still1 = await skyPixels(page);
  await page.mouse.move(box.x + box.width * 0.75, box.y + box.height * 0.5);
  await page.mouse.down();
  await page.mouse.move(box.x + box.width * 0.3, box.y + box.height * 0.42, { steps: 12 });
  await page.mouse.up();
  await page.waitForTimeout(200);
  const turned = changed(still1, await skyPixels(page));
  check(`${label} 끌어서 돌리기`, turned > 0.02 && /#\/sky/.test(page.url()), turned.toFixed(3));
  await page.click('#zoom-reset');
  await page.waitForTimeout(1600);
  const far = await skyPixels(page);
  await page.click('#zoom-in');
  await page.click('#zoom-in');
  await page.waitForTimeout(200);
  check(`${label} 확대`, changed(far, await skyPixels(page)) > 0.02);
  await page.click('#zoom-reset');
  await page.waitForTimeout(1600);
  await flyToFirstGroup(page);
  const focus = await canvas.getAttribute('data-focus');
  check(`${label} 별자리로 날아가기`, /자리$/.test(focus) && (await page.locator('#sky-info').textContent()).includes(focus), focus);
  await page.evaluate(() => window.scrollTo(0, 0));
  await page.waitForTimeout(400);
  await shoot(page, `${label}-sky-focus`, false);
  const star = await openStar(page, Boolean(options.hasTouch));
  check(`${label} 별 눌러 열기`, star.opened, star.preview);
  if (options.hasTouch) check(`${label} 첫 탭은 미리보기`, star.previewed, star.preview);
  await page.click('#back-link');
  await page.waitForURL(/#\/sky/, { timeout: 4000 }).catch(() => {});
  check(`${label} 돌아가기 → 밤하늘`, /#\/sky/.test(page.url()), page.url());
  await openSky(page);
  if (!options.hasTouch) {
    // 하늘에서 선이나 이름을 눌러도 날아가고, Esc 로 돌아온다.
    const area = await canvas.boundingBox();
    let found = false;
    for (let y = area.y + 90; y < area.y + area.height - 80 && !found; y += 18) {
      for (let x = area.x + 40; x < area.x + area.width - 40 && !found; x += 18) {
        await page.mouse.move(x, y);
        if (!(await page.locator('#sky-info').textContent()).includes('누르면 가까이')) continue;
        await page.mouse.click(x, y);
        found = true;
      }
    }
    check(`${label} 하늘에서 별자리 누르기`, found && /자리$/.test(await canvas.getAttribute('data-focus')));
    await canvas.focus();
    await page.keyboard.press('Escape');
    check(`${label} Esc 로 돌아오기`, (await canvas.getAttribute('data-focus')) === '');
    const keys = await skyPixels(page);
    await page.waitForTimeout(1600);
    for (let i = 0; i < 4; i += 1) await page.keyboard.press('ArrowLeft');
    await page.waitForTimeout(200);
    check(`${label} 화살표 키로 돌리기`, changed(keys, await skyPixels(page)) > 0.02);
  }
  const unfiltered = await skyPixels(page);
  await page.click('#sky-filters button >> nth=0');
  await page.waitForTimeout(200);
  check(`${label} 감정 필터`, (await page.getAttribute('#sky-filters button >> nth=0', 'aria-pressed')) === 'true'
    && changed(unfiltered, await skyPixels(page)) > 0);
  await openList(page);
  await page.locator('#sky-list .dream-row').first().click();
  await page.waitForURL(/#\/dream\//);
  check(`${label} 목록으로 열기`, true);

  if (deep) {
    await page.goto(mine);
    await page.waitForSelector('#emotion-bars .bar-row');
    const [download] = await Promise.all([page.waitForEvent('download'), page.click('#save-card')]);
    const file = path.join(out, `${label}-card.png`);
    await download.saveAs(file);
    const head = fs.readFileSync(file).subarray(16, 24);
    check(`${label} 카드 저장`, head.readUInt32BE(0) === 1080 && head.readUInt32BE(4) === 1350, `${head.readUInt32BE(0)}x${head.readUInt32BE(4)}`);

    // --- 고쳐 쓰기: 잠깐 나갔다 와도 유지, 취소, 저장
    await page.click('#edit-dream');
    await page.waitForFunction(() => document.querySelector('#dream-content').value.length > 0);
    check(`${label} 고치기 화면`, (await page.inputValue('#dream-content')) === DREAM && (await text(page, '#write-heading')).includes('고쳐')
      && await page.locator('#cancel-edit').isVisible());
    await page.fill('#dream-content', `${DREAM} 덧붙임`);
    await page.click('#nav a[data-nav="sky"]');
    await page.waitForSelector('#sky-filters button');
    await page.goBack();
    await page.waitForURL(/#\/write\//);
    await page.waitForTimeout(400);
    check(`${label} 고치던 글 유지`, (await page.inputValue('#dream-content')).endsWith('덧붙임'));
    await page.click('#cancel-edit');
    await page.waitForURL(/#\/dream\//);
    await page.waitForSelector('#dream-text .sentence');
    check(`${label} 고치기 취소`, !(await text(page, '#dream-text')).includes('덧붙임'));
    await page.click('#edit-dream');
    await page.waitForFunction(() => document.querySelector('#dream-content').value.length > 0);
    check(`${label} 취소한 글은 버림`, (await page.inputValue('#dream-content')) === DREAM);
    await page.fill('#dream-content', '바닷가에서 친구랑 놀아서 정말 행복했다.');
    await page.click('#save-btn');
    await page.waitForURL(/#\/dream\//);
    await page.waitForFunction(() => document.querySelector('#emotion-headline').textContent.includes('행복'));
    check(`${label} 고친 결과 반영`, true);
    await page.click('#back-link');
    await page.waitForTimeout(600);
    check(`${label} 고친 뒤 돌아가기`, !/#\/write\//.test(page.url()), page.url());
    await go('#/write');
    check(`${label} 고친 뒤 입력창 비움`, (await page.inputValue('#dream-content')) === '' && (await text(page, '#save-btn')) === '꿈 기록하기');
  }

  await go('#/flow');
  await page.waitForFunction(() => document.querySelector('#stat-count').textContent.trim() !== '–');
  const mineOnly = { count: await text(page, '#stat-count'), note: await text(page, '#flow-note') };
  check(`${label} 내 꿈만 통계`, mineOnly.count === '1편' && mineOnly.note.includes('뺐어요'), JSON.stringify(mineOnly));

  await page.click('#open-settings');
  await page.waitForSelector('#settings[open]');
  check(`${label} 삭제 잠금`, await page.locator('#delete-all').isDisabled());
  await page.fill('#delete-confirm', '삭제');
  check(`${label} 삭제 확인 입력`, await page.locator('#delete-all').isEnabled());
  await page.fill('#delete-confirm', '');
  await shoot(page, `${label}-settings`, false);
  await axe(page, `${label} 설정`);
  const backup = await (await page.request.get('/api/v1/export?format=json')).json();
  check(`${label} 백업`, backup.app === 'dreamsense' && backup.dreams.length >= 31, backup.dreams.length);
  await page.click('#close-settings');

  if (deep) {
    await go('#/write');
    // 빠르게 두 번 저장해도 한 편만.
    await page.route('**/api/v1/dreams', async (route) => {
      if (route.request().method() === 'POST') await new Promise((r) => { setTimeout(r, 800); });
      await route.continue();
    });
    await page.fill('#dream-content', '두 번 누르기 확인용 꿈');
    await page.press('#dream-content', 'Control+Enter');
    await page.press('#dream-content', 'Control+Enter');
    await page.waitForURL(/#\/dream\//);
    await page.waitForTimeout(1200);
    await page.unroute('**/api/v1/dreams');
    const twice = await (await page.request.get(`/api/v1/dreams?q=${encodeURIComponent('두 번 누르기')}`)).json();
    check('중복 저장 방지', twice.items.length === 1, twice.items.length);

    // 이모지가 있어도 근거 표시가 밀리지 않고, HTML 은 실행되지 않는다.
    await go('#/write');
    const attack = '🐶🐶🐶 <img src=x onerror="window.__xss=1"> 너무 행복했어 😭 <script>window.__xss=2</script> 그런데 무서웠어';
    await page.fill('#dream-content', attack);
    await page.click('#save-btn');
    await page.waitForURL(/#\/dream\//);
    await page.waitForSelector('#dream-text .evidence');
    const marks = await page.locator('#dream-text .evidence').allInnerTexts();
    check('이모지 뒤 근거 위치', marks.some((m) => m.startsWith('행복')) && marks.some((m) => m.startsWith('무서')), marks.join(','));
    check('XSS 차단', (await page.evaluate(() => window.__xss)) === undefined && (await page.locator('#dream-text img').count()) === 0
      && (await text(page, '#dream-text')).includes('<img'));
    page.once('dialog', (d) => d.accept());
    await page.click('#delete-dream');
    await page.waitForURL(/#\/write/);
    check('삭제', true);
    // 스스로를 해치고 싶다는 글에는 상담전화를 보여 준다.
    await go('#/write');
    await page.fill('#dream-content', '꿈에서 깼는데 요즘 그냥 죽고 싶어');
    await page.click('#save-btn');
    await page.waitForURL(/#\/dream\//);
    await page.waitForSelector('#safety-box:not([hidden])');
    const help = await text(page, '#safety-text');
    check('상담전화 안내', ['109', '1577-0199', '1388'].every((n) => help.includes(n)), help);
    page.once('dialog', (d) => d.accept());
    await page.click('#delete-dream');
    await page.waitForURL(/#\/write/);
    await go('#/dream/no-such-dream');
    await page.waitForURL(/#\/write/, { timeout: 5000 }).then(() => check('없는 꿈 → 기록으로', true)).catch(() => check('없는 꿈 → 기록으로', false));
    await page.click('#clear-demo');
    await page.waitForFunction(() => document.querySelector('#demo-banner').hidden);
    check('예시만 지우기', true);
  }

  for (const hash of ['#/write', '#/all', '#/sky', '#/flow', '#/report']) {
    await go(hash);
    check(`${label} 가로 넘침 ${hash}`, (await overflow(page)) <= 0, await overflow(page));
    if (options.hasTouch) {
      const small = await page.evaluate(() => [...document.querySelectorAll('button, a[href], input, summary')]
        .filter((n) => n.offsetParent && !n.closest('dialog:not([open])') && !['checkbox', 'file'].includes(n.type))
        .map((n) => [n.id || n.textContent.trim().slice(0, 12) || n.tagName, Math.round(n.getBoundingClientRect().width), Math.round(n.getBoundingClientRect().height)])
        .filter(([, w, h]) => w < 44 || h < 44));
      check(`${label} 터치 영역 44px ${hash}`, small.length === 0, JSON.stringify(small.slice(0, 6)));
    }
  }
  const csp = await page.evaluate(() => window.__csp);
  const real = problems.filter((p) => !/404 \(Not Found\)|status of 404/.test(p));
  check(`${label} 콘솔 오류 0`, real.length === 0, real.slice(0, 4).join(' | '));
  if (chrome) check(`${label} CSP 위반 0`, csp.length === 0, csp.slice(0, 3).join(' | '));
  await context.close();
}

// 화면을 밤새 켜 두었다가 아침에 저장하면 오늘 날짜여야 한다.
async function overnight(browser) {
  const context = await browser.newContext({ baseURL: base, locale: 'ko-KR' });
  const page = await context.newPage();
  const now = new Date();
  await page.clock.setFixedTime(new Date(now.getTime() - 86400000));
  await page.goto('/#/write');
  await page.waitForTimeout(400);
  await page.clock.setFixedTime(now);
  await page.fill('#dream-content', '밤새 켜 둔 화면 확인');
  await page.click('#save-btn');
  await page.waitForURL(/#\/dream\//);
  const saved = await (await page.request.get(`/api/v1/dreams/${page.url().split('/').pop()}`)).json();
  const today = await page.evaluate(() => { const d = new Date(); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`; });
  check('밤새 켜 둔 화면의 날짜', saved.date === today, `${saved.date} vs ${today}`);
  await context.close();
}

// 말하는 도중에 저장해도 마지막 문장이 남고, 늦게 온 응답이 지금 화면을 덮지 않아야 한다.
async function timing(browser) {
  const context = await browser.newContext({ baseURL: base, locale: 'ko-KR' });
  const page = await context.newPage();
  // 가짜 음성 인식: 멈추라는 말을 들은 뒤에야 마지막 문장을 돌려준다.
  await page.addInitScript(() => {
    window.SpeechRecognition = class extends EventTarget {
      start() {}

      stop() {
        setTimeout(() => {
          const result = [{ transcript: '바닷가에서 고래를 봤어' }];
          result.isFinal = true;
          this.onresult({ resultIndex: 0, results: [result] });
          this.onend();
          this.dispatchEvent(new Event('end'));
        }, 300);
      }
    };
  });
  await page.goto('/#/write');
  await page.waitForTimeout(400);
  await page.click('#voice-btn');
  await page.click('#save-btn');
  await page.waitForURL(/#\/dream\//);
  const spoken = await (await page.request.get(`/api/v1/dreams/${page.url().split('/').pop()}`)).json();
  check('말하던 마지막 문장까지 저장', spoken.content === '바닷가에서 고래를 봤어', spoken.content);

  const make = async (content) => (await page.request.post('/api/v1/dreams', { data: { content, date: '2026-12-01' }, headers: { origin: base } })).json();
  const slow = await make('느리게 도착하는 첫 번째 꿈');
  const fast = await make('바로 도착하는 두 번째 꿈');
  await page.route(`**/api/v1/dreams/${slow.id}`, async (route) => {
    await new Promise((r) => { setTimeout(r, 1500); });
    await route.continue();
  });
  await page.evaluate((id) => { window.location.hash = `#/dream/${id}`; }, slow.id);
  await page.waitForTimeout(200);
  await page.evaluate((id) => { window.location.hash = `#/dream/${id}`; }, fast.id);
  await page.waitForTimeout(2200);
  check('늦게 온 응답 무시', (await text(page, '#dream-text')).includes('두 번째'), await text(page, '#dream-text'));
  await context.close();
}

// 움직임을 줄인 환경에서는 하늘이 멈춰 있고, 그렇지 않으면 살아 움직인다.
async function motion(browser) {
  for (const reducedMotion of ['reduce', 'no-preference']) {
    const context = await browser.newContext({ baseURL: base, locale: 'ko-KR', reducedMotion });
    const page = await context.newPage();
    await page.goto('/#/sky');
    await openSky(page);
    const first = await skyPixels(page);
    await page.waitForTimeout(3000);
    const moved = changed(first, await skyPixels(page));
    if (reducedMotion === 'reduce') check('움직임 줄이기: 하늘 정지', moved === 0, moved);
    else check('평소에는 하늘이 흐름', moved > 0.001, moved);
    await context.close();
  }
}

// WebGL 을 못 쓰는 환경에서도 별자리는 보여야 한다.
async function flat() {
  const browser = await chromium.launch({ channel: 'chrome', args: ['--disable-3d-apis'] });
  const page = await (await browser.newContext({ baseURL: base, locale: 'ko-KR' })).newPage();
  const problems = [];
  page.on('pageerror', (e) => problems.push(e.message));
  await page.goto('/#/sky');
  await openSky(page);
  const renderer = await page.getAttribute('#sky-canvas', 'data-renderer');
  check('WebGL 없이도 별자리', renderer === '2d' && (await painted(page, '#sky-canvas')) > 30 && !problems.length, `${renderer} ${problems.join(' | ')}`);
  await shoot(page, 'no-webgl-sky', false);
  await browser.close();
}

(async () => {
  const chrome = await chromium.launch({ channel: 'chrome' });
  await flows(chrome, 'desktop', { viewport: { width: 1440, height: 900 } }, true);
  await overnight(chrome);
  await timing(chrome);
  await flows(chrome, 'phone', { viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true, deviceScaleFactor: 2 }, false);
  await chrome.close();
  const safari = await webkit.launch();
  await flows(safari, 'webkit-phone', { ...devices['iPhone 14'] }, false);
  await safari.close();
  const again = await chromium.launch({ channel: 'chrome' });
  await motion(again);
  await again.close();
  await flat();
  fs.writeFileSync(path.join(out, 'results.json'), JSON.stringify(results, null, 2));
  const failed = results.filter((r) => !r.ok);
  console.log(`${results.length - failed.length}/${results.length} 통과`);
  failed.forEach((r) => console.log(`✗ ${r.name} — ${r.detail.slice(0, 400)}`));
  process.exit(failed.length ? 1 : 0);
})().catch((error) => {
  console.error(error);
  results.filter((r) => !r.ok).forEach((r) => console.log(`✗ ${r.name} ${r.detail.slice(0, 300)}`));
  console.log('마지막 통과:', results.slice(-4).map((r) => r.name).join(' / '));
  process.exit(2);
});
