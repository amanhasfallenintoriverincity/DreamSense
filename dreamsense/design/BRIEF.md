# DreamSense — design brief

A private dream journal that runs on the user's own computer. You record a dream in the morning
(typing or voice), it is analysed locally in Korean (emotion model + morphological analysis +
dream-content coding), and over weeks your dreams become a night sky: each dream a star, recurring
symbols naming the constellations.

Audience: Korean high-school / university students and young adults. They use it **in bed on a phone
right after waking** (dim room, sleepy, one hand) and later on a laptop to look back.

## Direction: "a personal dream observatory"

An astronomer's night notebook: deep indigo night, warm ivory ink, hairline rules, star-chart
precision, luminous emotion hues, generous quiet space. Poetic but legible; an instrument, not a
fortune-telling app. No emoji as UI icons (use inline SVG you draw), no purple-to-blue gradient
buttons, no glassmorphism card stacks, no fake numbers, no marketing hero.

The landscapes and the constellation are **real canvas renders produced by our code** — see
`reference/canvas-frames.png`. Compose around them; do not redraw or imitate them.

Typography: `Gowun Batang` (vendored, `fonts/gowun-batang.css`, weights 400/700) for display, the
dream text itself and headings. UI text: system stack
(`-apple-system, "Apple SD Gothic Neo", "Malgun Gothic", "Noto Sans KR", system-ui, sans-serif`).
All copy is Korean; `word-break: keep-all`. Inputs ≥16px, touch targets ≥44px.

## Files

You write: `index.html`, `styles.css`, and optionally `motion.js` (decorative only; it must never
change text, ids, values, `hidden` attributes or routing).
Do **not** write or edit `js/*.js` (our app code), `fonts/*`, `reference/*`.
`index.html` loads `fonts/gowun-batang.css`, `styles.css`, then `<script type="module" src="js/app.js">`
and (if any) `<script type="module" src="motion.js">`.

Production CSP: `default-src 'self'; img-src 'self' data: blob:; object-src 'none'; base-uri 'none'`.
So: **no inline `<script>`, no `<style>` blocks, no `style=""` attributes, no external URL of any kind**
(no CDN, no web fonts over network). Inline `<svg>` markup is fine (use classes, not style attributes).

## Tokens (CSS custom properties on :root — canvas code reads these, keep the names)

`--night` (page ground, 6-digit hex), `--ink` (text, 6-digit hex), and the six emotion hues as
6-digit hex: `--e-joy` (행복), `--e-calm` (평온), `--e-fear` (불안), `--e-sadness` (슬픔),
`--e-anger` (분노), `--e-confusion` (혼란). Suggested start: night #0b0d1f, ink #f4f1ea,
joy #f2c46d, calm #7fd1c1, fear #a98bf5, sadness #6ea8ff, anger #ff7a70, confusion #e58fd0.
Emotion is never encoded by colour alone — the Korean label is always next to it.
A single theme (night) is correct for this product; set `color-scheme: dark`.

## Global structure

- Header: wordmark "DreamSense" + tiny Korean descriptor "꿈 관측소".
- `<nav id="nav">` with four links: `<a href="#/write" data-nav="write">기록</a>`,
  `data-nav="sky"` 밤하늘, `data-nav="flow"` 흐름, `data-nav="report"` 리포트, plus
  `<button id="open-settings">` (설정, icon + accessible name). On phones the nav sits at the bottom
  (thumb reach, safe-area padding); on desktop at the top. The app sets `aria-current="page"`.
- Each screen is `<section class="view" data-view="write|dream|sky|flow|report">`; all but `write`
  start with the `hidden` attribute. The app toggles `hidden`. Include `[hidden]{display:none!important}`.
- `<div id="toast" role="status" aria-live="polite" hidden></div>`

Show the sample content from "Sample values" inside your markup only where the app will overwrite it;
containers the app fills must be **empty** in your HTML (listed as "app fills").

## Screen 1 — 기록 `#/write`  (the default; recording must be possible within one thumb)

Primary job: write a dream and press one button. Everything else is secondary and quiet.

- Greeting/heading: "어젯밤, 어떤 꿈을 꿨나요?"
- `<form id="dream-form" novalidate>`
  - `<label for="dream-content">` (visually hidden is fine) and `<textarea id="dream-content" name="content" maxlength="4000">`
    placeholder: "기억나는 것부터 적어 보세요. 장소, 사람, 그때의 기분…" — large, calm, the hero of the screen.
  - `<p id="char-count">0 / 4000</p>`
  - `<button type="button" id="voice-btn" aria-pressed="false">` mic icon + "말로 기록". State class `.listening`.
  - `<p id="voice-interim" hidden></p>` (live speech text), `<p id="voice-note">` small print:
    "말로 기록은 브라우저의 음성 인식을 써요. 브라우저에 따라 음성이 제조사 서버로 전송될 수 있어요."
  - `<div id="live-chips" aria-live="polite"></div>` (app fills while typing: emotion/symbol chips) and
    `<p id="live-hint">` "적는 동안 감정과 상징을 바로 찾아 드려요."
  - A compact details row (can be a `<details id="more">` "날짜·선명도 더 적기", closed by default on phones):
    - `<input type="date" id="dream-date" name="date">` 꿈 꾼 날짜
    - `<input type="range" id="dream-clarity" name="clarity" min="1" max="10" value="5">` + `<output id="clarity-out">5</output>` 선명도
    - three toggle checkboxes: `#dream-lucid` 자각몽, `#dream-nightmare` 악몽, `#dream-recurring` 반복되는 꿈
  - `<p id="form-error" role="alert" hidden></p>`
  - `<button type="submit" id="save-btn">` "꿈 기록하기" (the single primary button). State: `[disabled]`, `.busy`.
- `<p id="engine-badge">` small status line (app fills, e.g. "분석 모델 준비 완료 · 이 컴퓨터에서만 처리").
- `<div id="demo-banner" hidden>` "예시 꿈이 섞여 있어요." + `<button type="button" id="clear-demo">예시 지우기</button>`
- Recent: heading "최근의 꿈", `<div id="recent-list">` (app fills), `<div id="recent-empty" hidden>` with copy
  "아직 기록이 없어요. 첫 꿈을 적거나, 예시로 먼저 둘러보세요." + `<button type="button" id="load-demo">예시 꿈 30편 불러오기</button>`

## Screen 2 — 꿈 상세 `#/dream/<id>`  (the reward after saving; this should feel magical)

- `<a id="back-link" href="#/write">← 돌아가기</a>`
- `<figure class="art"><canvas id="dream-art"></canvas></figure>` — full-bleed on phones, large, 16:10.
- `<p id="dream-date-label"></p>`, `<h1 id="dream-title"></h1>`, `<div id="dream-flags"></div>` (app fills `<span class="flag">`)
- `<div id="safety-box" role="note" hidden><p id="safety-text"></p></div>` (gentle support resources, not alarming)
- 감정: `<h2 id="emotion-headline"></h2>`, `<div id="emotion-bars"></div>` (app fills rows
  `<div class="bar-row" data-family="fear"><span class="bar-label">불안</span><span class="bar-track"><i class="bar-fill"></i></span><span class="bar-value">68%</span></div>`,
  widths set by script), `<div id="fine-emotions"></div>` (app fills `<span class="chip" data-family="fear">공포</span>`)
- 꿈 다시 읽기: `<p id="dream-text"></p>` (app fills `<span class="sentence" data-family="…">` with inner
  `<mark class="evidence" data-family="…">` words; style sentences subtly by family, evidence words clearly)
- 감정의 흐름: `<canvas id="emotion-arc" height="120"></canvas>` `<p id="arc-note"></p>`
- 꿈속 구성: `<div id="content-groups"></div>` (app fills `<div class="group"><h3>등장인물</h3><ul class="chips"><li class="chip">친구</li></ul></div>`)
- 자주 꾸는 꿈 테마: `<ul id="themes-list"></ul>` (app fills `<li class="theme"><strong>쫓기는 꿈</strong><span class="prevalence">…81.5%</span><span class="bar-track"><i class="bar-fill"></i></span></li>`),
  `<p id="themes-source">` citation small print (app fills).
- 닮은 꿈: `<div id="similar-list"></div>` (app fills dream rows)
- Actions: `<button id="save-card">그림 카드 저장</button>`, `<button id="edit-dream">고쳐 쓰기</button>`, `<button id="delete-dream">삭제</button>`
- `<p id="analysis-note"></p>` small print (app fills).

Desktop: art + title on top, then a two-column reading layout (text & flow | emotion, content, themes).

## Screen 3 — 밤하늘 `#/sky`

Immersive: the canvas is the screen.
- `<div class="sky-stage"><canvas id="sky-canvas" aria-label="꿈 별자리 지도"></canvas></div>` — the stage must
  have a definite height (fills viewport minus chrome); canvas is 100%×100%, `touch-action: none`,
  `font-family` on the canvas element sets the label font (use Gowun Batang).
- `<div id="sky-filters" role="group" aria-label="감정별 보기"></div>` (app fills `<button class="filter" data-family="fear" aria-pressed="false">불안</button>`)
- `<p id="sky-info" aria-live="polite">별을 누르면 그 꿈으로 이동해요.</p>`
- zoom controls: `#zoom-in`, `#zoom-out`, `#zoom-reset` (buttons with accessible names)
- `<div id="sky-empty" hidden>` "별이 아직 없어요. 꿈을 기록하면 여기에 떠올라요." + link to `#/write`
- `<details id="sky-list-box"><summary>목록으로 보기</summary><div id="sky-list"></div></details>`

## Screen 4 — 흐름 `#/flow`

- heading "꿈의 흐름", segmented `<div id="period-tabs" role="group">` buttons `data-period="30"` 30일 (aria-pressed true), `"90"` 90일, `"0"` 전체
- `<div id="flow-empty" hidden>` "기록이 쌓이면 흐름이 보여요."
- `<div id="flow-body">`
  - `<div id="alerts"></div>` (app fills `<article class="alert" data-level="watch|good|info"><h3>…</h3><p>…</p></article>`)
  - four stats: `#stat-count` 기록한 꿈, `#stat-negative` 불안·슬픔·분노 비중 (+ `#stat-negative-delta` small change text), `#stat-nightmare` 악몽 비율, `#stat-streak` 연속 기록. Each `<strong id="…">–</strong>` with a label.
  - calendar: `<button id="cal-prev">`, `<h2 id="cal-title"></h2>`, `<button id="cal-next">`, `<div id="calendar"></div>`
    (app fills a 7-column grid: `<span class="cal-head">일</span>` ×7, then `<span class="cal-day is-blank"></span>`,
    `<span class="cal-day"><b>3</b></span>` or `<a class="cal-day has-dream" data-family="fear" href="#/dream/…" aria-label="…"><b>4</b><i class="cal-dot"></i></a>`)
  - "감정의 물결": `<canvas id="trend-chart" height="220"></canvas>` `<div id="trend-legend"></div>` (app fills `<span class="legend" data-family>`)
  - "자주 나온 상징": `<ol id="top-symbols"></ol>` (app fills `<li><span class="name">바다</span><span class="bar-track"><i class="bar-fill"></i></span><span class="count">4번</span></li>`)
  - "자주 꾼 테마": `<ol id="top-themes"></ol>` (same item shape)
  - "꿈 내용 지표": `<dl id="indices"></dl>` (app fills `<div class="index-row"><dt>친숙한 인물 비율</dt><dd>62%</dd></div>`)

## Screen 5 — 리포트 `#/report`

A printable, editorial one-page summary.
- segmented `<div id="report-period" role="group">` `data-period="7"` 최근 7일 (pressed), `"30"` 30일, `"0"` 전체
- `<article id="report-body"></article>` (app fills `<header><p class="report-range">…</p><h2>…</h2></header>`, `<section><h3>…</h3><p>…</p><ul><li>…</li></ul></section>`, `<div class="report-figure"><canvas></canvas></div>`)
- `<button id="report-print">인쇄 / PDF 저장</button>`, `<button id="report-copy">글로 복사</button>`
- Print stylesheet: only the report, ink on white.

## Settings `<dialog id="settings">`

- title "설정", `<button id="close-settings">` close
- `<p id="engine-detail"></p>` (app fills)
- 데이터: `<a id="export-json" href="/api/v1/export?format=json" download>전체 백업 (JSON)</a>`,
  `<a id="export-csv" href="/api/v1/export?format=csv" download>표로 내보내기 (CSV)</a>`,
  `<label>백업 불러오기 <input type="file" id="import-file" accept="application/json,.json"></label>`,
  `<button type="button" id="load-demo-2">예시 꿈 불러오기</button>`, `<button type="button" id="clear-demo-2">예시 꿈 지우기</button>`
- 위험 구역: `<label for="delete-confirm">모두 지우려면 "삭제"를 입력하세요</label><input id="delete-confirm" autocomplete="off"><button type="button" id="delete-all" disabled>모든 기록 삭제</button>`
- 안내: "모든 기록은 이 컴퓨터의 파일에만 저장돼요. DreamSense는 재미와 자기 이해를 위한 도구이며 의학적 진단이 아니에요."

## Dream row (used by recent list, similar, sky list — app renders this exact markup; style it)

```html
<a class="dream-row" href="#/dream/ID" data-family="fear">
  <span class="dream-row-dot" aria-hidden="true"></span>
  <span class="dream-row-main">
    <strong class="dream-row-title">끝없는 계단</strong>
    <span class="dream-row-meta">12월 30일 · 불안 · 악몽</span>
  </span>
</a>
```

`data-family` may also be `none` (no clear emotion).

## Sample values

Title "학교에서 쫓기는 꿈", date "12월 30일 수요일", headline "불안이 가장 컸던 꿈",
text "시험을 보러 학교에 갔는데 복도가 끝없이 이어졌다. 뒤에서 누가 쫓아와서 너무 무서웠다."

## States to design

`.busy` on the save button (analysing), `.listening` mic, empty lists, `[aria-pressed="true"]`,
`[aria-current="page"]`, `:focus-visible` rings everywhere, `prefers-reduced-motion` (no motion).
Check layouts at 390×844 and 1440×900: no horizontal scroll, bottom nav never covers content.
