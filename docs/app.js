import * as store from './store.js';

const $ = (s) => document.querySelector(s);
const main = $('main');
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const MARK = ['①', '②', '③', '④'];
const AREAS = ['理論', '無機', '有機', '高分子'];
const ROUND = 5; // ながら勉強用に、1回を5問で区切る
let D, S, byId, picked = null, saveError = false, sheet = true, open = new Set(), deck = null, ox = null, oxPool;

/* ---------- 記録 ---------- */
async function commit(replace = false) {
  try {
    const saved = await store.save(S, replace);
    S.savedAt = saved.savedAt;
    if (saved.attempts.length > S.attempts.length) S.attempts = saved.attempts; // 別画面の解答も取り込む
    saveError = false;
  } catch (e) { console.error(e); saveError = true; }
  $('#save-error').hidden = !saveError;
}
function latest() { // 元問題ごとの最新の結果
  const m = new Map();
  for (const a of S.attempts) if (a.k === 'q') m.set(a.id, a);
  return m;
}
/* 忘れたころの復習：間違えた翌日 → 3日後 → 7日後。期日に正解するたびに1段進み、3回で卒業 */
const STEP = [1, 3, 7];
const dayOf = (t) => Math.floor((t - new Date(t).getTimezoneOffset() * 60000) / 864e5);
function schedule(kind = 'q') {
  const m = new Map();
  for (const a of S.attempts) {
    if (a.k !== kind) continue;
    const d = dayOf(a.t), s = m.get(a.id);
    if (!a.ok) m.set(a.id, { stage: 0, due: d + STEP[0] });
    else if (s && d >= s.due) { // 期日より前の正解では進めない
      if (s.stage + 1 >= STEP.length) m.delete(a.id);
      else m.set(a.id, { stage: s.stage + 1, due: d + STEP[s.stage + 1] });
    }
  }
  return m;
}
const dueList = () => [...schedule()].filter(([id, s]) => byId.has(id) && s.due <= dayOf(Date.now())).sort((a, b) => a[1].due - b[1].due).map(([id]) => byId.get(id));
const areaOf = (q) => D.topics[q.t][0];
const get = (c) => (c.k === 'q' ? byId.get(c.id) : D.variants[c.id]);

/* ---------- 出題 ---------- */
function nextIn(mode, start) {
  const last = latest();
  if (mode === 'review') {
    return D.questions.filter((q) => last.has(q.id) && !last.get(q.id).ok && last.get(q.id).t < start)
      .sort((a, b) => last.get(a.id).t - last.get(b.id).t)[0];
  }
  if (mode === 'due') return dueList()[0];
  return D.questions.find((q) => !last.has(q.id) && (mode === 'all' || areaOf(q) === mode));
}
const roundOf = (start) => S.attempts.filter((a) => a.k === 'q' && a.t > start);
function go(mode, start = Date.now()) {
  if (roundOf(start).length >= ROUND) { S.current = null; commit(); return showRound(mode, start); }
  const q = nextIn(mode, start);
  S.current = q ? { mode, start, k: 'q', id: q.id, p: null } : null;
  picked = null;
  commit();
  q ? showQuestion() : roundOf(start).length ? showRound(mode, start) : showDone(mode);
}

/* ---------- 画面 ---------- */
function paint(html) { document.body.classList.remove('ruled'); main.innerHTML = html; window.scrollTo(0, 0); main.querySelector('h1')?.focus({ preventScroll: true }); }

function showHome() {
  const last = latest();
  const done = [...last.keys()].filter((id) => byId.has(id)).length;
  const wrong = [...last.values()].filter((a) => !a.ok && byId.has(a.id)).length;
  const c = S.current && get(S.current) ? S.current : null;
  const due = dueList().length;
  const dueBtn = (cls) => `<button class="${cls}" data-go="due">今日の復習<small>${due}問</small></button>`;
  const fresh = (cls) => `<button class="${cls}" data-go="all">${due ? '新しい' : ''}${ROUND}問${due ? '' : 'だけ解く'}</button>`;
  const rows = AREAS.map((name) => {
    const qs = D.questions.filter((q) => areaOf(q) === name);
    const n = qs.filter((q) => last.has(q.id)).length;
    const cells = qs.map((q) => `<i class="${last.has(q.id) ? (last.get(q.id).ok ? 'ok' : 'ng') : ''}"></i>`).join('');
    return `<button class="area" data-go="${name}" aria-label="${name}を解く。${qs.length}問中${n}問">
      <span class="area-head"><b>${name}</b><span>${n} / ${qs.length}</span></span><span class="cells" aria-hidden="true">${cells}</span></button>`;
  }).join('');
  paint(`<div class="top"><div><h1 class="name" tabindex="-1">化学 正誤ドリル</h1><p class="big">${done}<small> / ${D.questions.length}問</small></p></div>
      <p class="legend"><span><i class="ok"></i>正解 ${done - wrong}</span><span><i class="ng"></i>要復習 ${wrong}</span></p></div>
    ${installNote()}
    ${weekStrip()}
    <button class="ox-start" data-ox=""><b aria-label="○×"><i>${MARU}</i><i>${BATSU}</i></b><span>記述を1つずつ<small>${OX}問</small></span></button>
    <div class="plate">${rows}</div>
    ${weakList()}
    <div class="decks">${deckButton('color')}${deckButton('shape')}</div>
    <button class="compare" id="compare">構造式を並べて比べる</button>
    <details class="record"><summary>学習の記録</summary>
      <p>${S.attempts.length ? `これまでの解答 ${S.attempts.filter((a) => a.k !== 'c').length}回。最後の保存は${new Date(S.savedAt).toLocaleString('ja-JP', { month: 'numeric', day: 'numeric', hour: '2-digit', minute: '2-digit' })}。` : 'まだ記録はありません。'}答えるたびに、この端末へ自動で保存します。</p>
      <div class="tools"><button id="export">記録を書き出す</button><button id="import">記録を読み込む</button><button id="reset">記録を消す</button></div></details>
    <details class="record about"><summary>このアプリについて・出典</summary>
      <p>出典：大学入学共通テスト「化学」（2021〜2026年度の本試験、追・再試験、2021年度第2日程）の問題（大学入試センター <a href="https://www.dnc.ac.jp/" target="_blank" rel="noopener">https://www.dnc.ac.jp/</a>）を加工して作成。</p>
      <p>選択肢には書きかえたものがあります。解説、類題、○×、図、カードは、このアプリで作成したものです。大学入試センターが作成・監修したものではありません。</p></details>
    <p id="msg" role="status"></p>
    <div class="foot">${c ? `<button class="primary" id="resume">続きから<small>${Math.min(ROUND, roundOf(c.start).length)} / ${ROUND}問</small></button>` : due ? dueBtn('primary') : fresh('primary')}
      <div class="two">${c ? (due ? dueBtn('') : '') : (due ? fresh('') : '')}<button class="red${due ? '' : ' wide'}" id="notes">直しノート<small>${wrong}問</small></button></div></div>`);
}

/* 学習カレンダー：解答の時刻から数えるだけなので、新しい記録は増やさない */
const WEEK = ['日', '月', '火', '水', '木', '金', '土'];
const ymd = (d) => { const x = new Date(d * 864e5); return [x.getUTCFullYear(), x.getUTCMonth(), x.getUTCDate(), x.getUTCDay()]; }; // dayOf の日番号 → 年月日と曜日
let cal = null;
function daily() { // 日ごとの 解いた数・正解数・分野・カード
  const m = new Map();
  for (const a of S.attempts) {
    const d = dayOf(a.t), x = m.get(d) || { n: 0, ok: 0, card: 0, ox: 0, area: {} };
    m.set(d, x);
    if (a.k === 'c') { x.card += 1; continue; }
    x.n += 1; x.ok += a.ok ? 1 : 0; x.ox += a.k === 's' ? 1 : 0;
    const q = byId.get(a.k === 'q' ? a.id : a.from), name = a.k === 's' ? D.topics[D.options[a.id]?.[3]]?.[0] : q && areaOf(q);
    if (name) x.area[name] = (x.area[name] || 0) + 1;
  }
  return m;
}
function streak(m) { // 続けて学習した日数。今日がまだでも、昨日までの続きは切らない
  let d = dayOf(Date.now()), n = 0;
  if (!m.has(d)) d -= 1;
  while (m.has(d)) { n += 1; d -= 1; }
  return n;
}
const level = (x) => (!x ? '' : x.n >= 10 ? 'l2' : 'l1');
function todayText(m) {
  const x = m.get(dayOf(Date.now())), n = streak(m);
  const now = !x ? '今日はこれから' : [x.n ? `${x.n}問` : '', x.card ? `カード${x.card}枚` : ''].filter(Boolean).join('・');
  return `<b>${x ? `今日 ${now}` : now}</b><span>${n > 1 ? `${n}日続いています` : ''}</span>`;
}
function weekStrip() {
  const m = daily(), t = dayOf(Date.now());
  return `<button class="week" id="calendar" aria-label="学習カレンダーを開く"><span class="week-head">${todayText(m)}</span>
    <span class="week-days">${Array.from({ length: 7 }, (_, i) => t - 6 + i).map((d) => `<span class="${d === t ? 'today' : ''}">${WEEK[ymd(d)[3]]}<i class="${level(m.get(d))}">${m.get(d)?.n || (m.has(d) ? '✓' : '')}</i></span>`).join('')}</span></button>`;
}
function showCalendar() {
  const m = daily(), t = dayOf(Date.now()), { y, mo } = cal;
  const first = Date.UTC(y, mo, 1) / 864e5, len = new Date(Date.UTC(y, mo + 1, 0)).getUTCDate();
  const days = Array.from({ length: len }, (_, i) => first + i), did = days.filter((d) => m.has(d));
  const oldest = m.size ? Math.min(...m.keys()) : t;
  const cells = days.map((d) => { const x = m.get(d), k = ymd(d)[2]; return `<button data-day="${d}" class="${level(x)}${d === t ? ' today' : ''}" aria-pressed="${d === cal.day}" ${d > t ? 'disabled' : ''} aria-label="${mo + 1}月${k}日 ${x ? `${x.n}問${x.card ? ` カード${x.card}枚` : ''}` : '記録なし'}"><small>${k}</small><b>${x ? x.n || '✓' : ''}</b></button>`; }).join('');
  const x = m.get(cal.day), [, a, b, w] = ymd(cal.day);
  const sum = (k) => did.reduce((n, d) => n + m.get(d)[k], 0);
  paint(`<div class="bar"><button id="home">ホームへ</button><span>${streak(m) > 1 ? `${streak(m)}日続いています` : ''}</span></div>
    <div class="month"><button data-month="-1" aria-label="前の月" ${first <= oldest ? 'disabled' : ''}>‹</button><h1 tabindex="-1">${y}年${mo + 1}月</h1><button data-month="1" aria-label="次の月" ${first + len > t ? 'disabled' : ''}>›</button></div>
    <p class="month-sum">学習した日 <b>${did.length}</b>日　解いた問題 <b>${sum('n')}</b>問</p>
    <div class="cal"><span aria-hidden="true">${WEEK.map((v) => `<i>${v}</i>`).join('')}</span><div>${'<i></i>'.repeat(ymd(first)[3])}${cells}</div></div>
    <p class="key"><i class="l1"></i>1〜9問　<i class="l2"></i>10問以上　✓ カードだけ</p>
    <section class="day" role="status"><h2>${a + 1}月${b}日（${WEEK[w]}）</h2>${x ? `${x.n ? `<p><b>${x.n}</b>問（正解 ${x.ok}問${x.ox ? `、うち○× ${x.ox}問` : ''}）</p><p>${AREAS.filter((v) => x.area[v]).map((v) => `${v} ${x.area[v]}`).join('　')}</p>` : ''}${x.card ? `<p>カード ${x.card}枚</p>` : ''}` : '<p>この日の記録はありません。</p>'}</section>
    <div class="foot"><button class="primary" data-go="${dueList().length ? 'due' : 'all'}">${dueList().length ? `今日の復習<small>${dueList().length}問</small>` : `${ROUND}問だけ解く`}</button></div>`);
}
const openCalendar = (day = dayOf(Date.now())) => { const [y, mo] = ymd(day); cal = { y, mo, day }; showCalendar(); };

/* 直しノート：要復習の問題で選んだ記述を、学習項目ごとにまとめる */
function noteList() {
  const m = new Map();
  for (const a of [...latest().values()].filter((x) => !x.ok && byId.has(x.id)).sort((x, y) => y.t - x.t)) {
    const q = byId.get(a.id), o = D.options[q.o[a.p - 1]];
    if (!m.has(o[3])) m.set(o[3], []);
    const same = m.get(o[3]).find((x) => x.o[0] === o[0]); // 同じ記述は1つにまとめる
    same ? same.nos.push(q.no) : m.get(o[3]).push({ nos: [q.no], o });
  }
  return [...m];
}
function redText(text, keys) { // 長い語句から順に、最初に出てきた所だけを赤にする
  const hits = [];
  for (const k of [...keys].sort((a, b) => b.length - a.length)) {
    let i = text.indexOf(k);
    while (i >= 0 && hits.some(([s, e]) => i < e && i + k.length > s)) i = text.indexOf(k, i + 1);
    if (i >= 0) hits.push([i, i + k.length]);
  }
  let out = '', at = 0;
  for (const [s, e] of hits.sort((a, b) => a[0] - b[0])) { out += `${esc(text.slice(at, s))}<mark>${esc(text.slice(s, e))}</mark>`; at = e; }
  return out + esc(text.slice(at));
}
function showNotes() {
  const list = noteList(), n = list.reduce((s, [, v]) => s + v.reduce((k, x) => k + x.nos.length, 0), 0);
  const cards = list.map(([id, items]) => {
    const [area, title, text, keys] = D.topics[id], shown = !sheet || open.has(id);
    return `<li><button class="card" data-card="${id}" aria-expanded="${shown}">
      <span class="tag">${area}　${esc(title)}</span>
      <span class="hand ${shown ? '' : 'sheet'}" ${shown ? '' : 'aria-hidden="true"'}>${redText(text, keys)}</span>
      ${shown ? items.map(({ nos, o }) => `<span class="mine"><b>No.${nos.join('・')} で選んだ記述　${o[1] ? '○ 正しい' : '× 誤り'}</b>${esc(o[0])}<span>${esc(o[2])}</span></span>`).join('') : '<span class="hint">タップで答えを見る</span>'}</button></li>`;
  }).join('');
  paint(`<div class="bar"><button id="home">ホームへ</button><span>要復習 ${n}問</span></div><h1 tabindex="-1">直しノート</h1>
    ${n ? `<ul class="cards">${cards}</ul>` : '<p>今は空です。間違えた問題の要点がここにたまり、解き直して正解すると消えます。</p>'}
    <div class="foot two">${n ? `<button class="red" id="sheet" aria-pressed="${sheet}">${sheet ? '赤シートを外す' : '赤シートで隠す'}</button><button class="primary" data-go="review">解き直す</button>` : `<button class="primary wide" data-go="all">${ROUND}問だけ解く</button>`}</div>`);
  document.body.classList.add('ruled');
}
/* 色の見本と色カード */
function tube([, , state, , code], hidden) { // 沈殿は底に、水溶液は全体に、気体はびん全体に色を付ける
  const c = hidden ? 'none' : code, id = state === '気体' ? 'M9 3h22v8l5 6v34a5 5 0 0 1-5 5H9a5 5 0 0 1-5-5V17l5-6z' : 'M10 3v38a10 10 0 0 0 20 0V3';
  const fill = state === '気体' ? `<path d="${id}" fill="${c}"/>`
    : state === '水溶液' ? `<path d="M10 16v25a10 10 0 0 0 20 0V16z" fill="${c === 'none' ? '#eef4f7' : c}"/>`
    : `<path d="M10 16v25a10 10 0 0 0 20 0V16z" fill="#bfd5e0"/>${hidden ? '' : `<path d="M10 36q5-4 10-1t10-1v7a10 10 0 0 1-20 0z" fill="${c}" stroke="#7d8f96" stroke-width=".8"/>`}`;
  return `<svg class="tube" viewBox="0 0 40 58" aria-hidden="true">${fill}<path d="${id}" fill="none" stroke="#52666b" stroke-width="1.8"/>${hidden ? '<text x="20" y="38" text-anchor="middle" font-size="19" font-weight="700" fill="#52666b">?</text>' : ''}</svg>`;
}
function colorChips(option, shown) {
  const ids = (D.chips[option] || []).filter((i) => !shown.has(i));
  ids.forEach((i) => shown.add(i));
  return ids.length ? `<div class="chips">${ids.map((i) => `<span>${tube(D.colors[i])}<span>${esc(D.colors[i][0])}<b>${D.colors[i][3]}</b><small>${D.colors[i][2]}</small></span></span>`).join('')}</div>` : '';
}
function shapeChips(option, shown) {
  const ids = (D.shapes[option] || []).filter((i) => !shown.has(i));
  ids.forEach((i) => shown.add(i));
  return ids.length ? `<div class="shapes">${ids.map((i) => shape(i)).join('')}</div>` : '';
}
const tagOf = (s) => s.group.split('・').map((g) => `<em class="${/C=C|炭素間/.test(g) ? 'mt' : 'mr'}">${esc(g)}</em>`).join('');
const shape = (i, tag = true) => { const s = D.structures[i]; return `<figure>${s.svg}<figcaption>${esc(s.name)}${tag ? tagOf(s) : ''}</figcaption></figure>`; };

const topicFig = (id) => { const f = D.figs?.[id]; return f ? `<div class="fig">${f[0]}<p>${esc(f[1])}</p></div>` : ''; }; // 要点の図

/* カード（色・構造式）。記録はどちらも k:'c' で、id で区別する */
const DECKS = {
  color: { title: '色カード', flip: '色を見る', ids: () => Object.keys(D.colors) },
  shape: { title: '構造式カード', flip: '構造式を見る', ids: () => Object.keys(D.structures) },
};
function cardState() { // カードごとの最新の結果
  const m = new Map();
  for (const a of S.attempts) if (a.k === 'c') m.set(a.id, a);
  return m;
}
function deckButton(kind) {
  const m = cardState(), ids = DECKS[kind].ids(), n = ids.filter((i) => m.get(i)?.ok).length;
  const cell = (i) => (!m.get(i)?.ok ? '<i class="yet"></i>' : kind === 'color' ? `<i style="background:${D.colors[i][4] === 'none' ? '#eef4f7' : D.colors[i][4]}"></i>` : '<i class="got"></i>');
  return `<button class="colors" data-deck="${kind}" aria-label="${DECKS[kind].title}。${ids.length}枚中${n}枚を覚えた"><span class="area-head"><b>${DECKS[kind].title}</b><span>${n} / ${ids.length}</span></span>
    <span class="dotsrow" aria-hidden="true">${ids.map(cell).join('')}</span></button>`;
}
function startCards(kind) {
  const m = cardState(), s = schedule('c'), today = dayOf(Date.now());
  const rank = (i) => (s.has(i) && s.get(i).due <= today ? 0 : !m.has(i) ? 1 : !m.get(i).ok ? 2 : 3); // 期日 → 初めて → まだ → 覚えた(古い順)
  const ids = DECKS[kind].ids().map((i) => [i, Math.random()]).sort((a, b) => rank(a[0]) - rank(b[0]) || (m.get(a[0])?.t || 0) - (m.get(b[0])?.t || 0) || a[1] - b[1]);
  deck = { kind, ids: ids.slice(0, ROUND).map(([i]) => i), at: 0, open: false, ok: [] };
  showCard();
}
function colorFace(id) {
  const c = D.colors[id];
  return `<h1 tabindex="-1">${esc(c[0])}</h1><p>${esc(c[1])}</p>${tube(c, !deck.open)}
    <p class="answer" role="status">${deck.open ? `<b>${c[3]}</b>の${c[2]}` : `${c[2]}は何色？`}</p>`;
}
function shapeFace(id) {
  const s = D.structures[id];
  return `<h1 tabindex="-1">${esc(s.name)}</h1><p>${s.formula}</p>
    <div class="paper" role="status">${deck.open ? s.svg : '<span>構造式は？<br>官能基は？</span>'}</div>
    ${deck.open ? `<p>${tagOf(s)}</p><p>${esc(s.cls)}</p><ul>${s.notes.map((n) => `<li>${esc(n)}</li>`).join('')}</ul>` : ''}`;
}
function showCard() {
  const { kind, ids, at } = deck, K = DECKS[kind];
  if (at >= ids.length) {
    const n = deck.ok.filter(Boolean).length;
    return paint(`<h1 tabindex="-1">${ids.length}枚おわり</h1><p class="big">${n}<small> / ${ids.length}枚 覚えていた</small></p>
      ${kind === 'color' ? `<div class="chips wall">${ids.map((i) => `<span>${tube(D.colors[i])}<span>${esc(D.colors[i][0])}<b>${D.colors[i][3]}</b></span></span>`).join('')}</div>` : `<div class="shapes wall">${ids.map((i) => shape(i)).join('')}</div>`}
      <div class="foot"><button class="primary" data-deck="${kind}">もう${ROUND}枚</button><div class="two">${kind === 'shape' ? '<button id="compare">並べて比べる</button>' : ''}<button id="home"${kind === 'shape' ? '' : ' class="wide"'}>ホームへ</button></div></div>`);
  }
  paint(`<div class="bar"><button id="home">ホームへ</button><span>${K.title}</span></div>
    <p class="dots" role="img" aria-label="${ids.length}枚中${at + 1}枚目">${ids.map((_, i) => `<i class="${i < at ? 'on' : i === at ? 'now' : ''}"></i>`).join('')}</p>
    <div class="flash">${kind === 'color' ? colorFace(ids[at]) : shapeFace(ids[at])}</div>
    <div class="foot">${deck.open ? '<div class="two"><button class="red" data-card-ok="0">まだ</button><button class="primary" data-card-ok="1">覚えていた</button></div>' : `<button class="primary" id="flip">${K.flip}</button>`}</div>`);
}
function showCompare() { // 似た物質を並べて、違いを見る
  const step = (label, ids, end) => `<div class="step"><h3>${label}</h3>${ids.map((i) => shape(i, false)).join('<p class="arrow">↓ 酸化</p>')}<p class="arrow">${end}</p></div>`;
  const vinyl = [['H', 'エチレン', 'ポリエチレン'], ['CH₃', 'プロペン', 'ポリプロピレン'], ['Cl', '塩化ビニル', 'ポリ塩化ビニル'], ['CN', 'アクリロニトリル', 'ポリアクリロニトリル'], ['OCOCH₃', '酢酸ビニル', 'ポリ酢酸ビニル'], ['C₆H₅', 'スチレン', 'ポリスチレン']];
  const test = [['s18', '○', '×'], ['s20', '○', '○'], ['s21', '×', '○'], ['s37', '○', '×'], ['s19', '×', '○'], ['s35', '×', '×']];
  paint(`<div class="bar"><button id="home">ホームへ</button><span>構造式</span></div><h1 tabindex="-1">並べて比べる</h1>
    <h2>アルコールの酸化</h2><p>OHの付いたCに、Cが何個付いているかを見る。</p>
    ${step('第一級：Cが1個', ['s11', 's33', 's12'], 'カルボン酸まで進む')}${step('第二級：Cが2個', ['s13', 's14'], 'ケトンで止まる')}${step('第三級：Cが3個', ['s30'], '酸化されにくい')}
    <h2>エステル</h2><p>酢酸に由来する左側は同じ。酢酸ビニルにはC=Cがあり、付加重合する。</p><div class="shapes">${shape('s15')}${shape('s06')}</div>
    <h2>ビニル化合物 CH₂=CH–X</h2><p>Xだけが違う。どれもC=Cが開いて付加重合する。</p>
    <table><tr><th>X</th><th>単量体</th><th>重合体</th></tr>${vinyl.map((v) => `<tr>${v.map((x) => `<td>${x}</td>`).join('')}</tr>`).join('')}</table>
    <h2>環に付いた基と試薬</h2><p>塩化鉄(Ⅲ)はフェノール性OH、NaHCO₃はCOOHを見分ける。</p>
    <table class="tests"><tr><th>物質</th><th>FeCl₃で<br>呈色</th><th>NaHCO₃で<br>CO₂</th></tr>${test.map(([i, a, b]) => `<tr><td>${shape(i, false)}</td><td>${a}</td><td>${b}</td></tr>`).join('')}</table>
    <p>酸の強さは、安息香酸 ＞ 炭酸 ＞ フェノール。</p><div class="foot"><button class="primary" data-deck="shape">構造式カードを${ROUND}枚</button></div>`);
}
/* ○×モード：記述を1つずつ。記録は k:'s'、id は記述番号、p は 1=○ 2=× */
const OX = 10;
const MARU = '<svg class="mk" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/></svg>', BATSU = '<svg class="mk" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 4l16 16M20 4L4 20"/></svg>';
let range = ''; // '' はすべての分野
try { range = localStorage.getItem('ox-range') || ''; } catch { /* 覚えられなくても動く */ }
function startOx({ topic = '', ids } = {}) {
  if (!ids) {
    const last = new Map(), due = schedule('s'), today = dayOf(Date.now());
    for (const a of S.attempts) if (a.k === 's') last.set(a.id, a);
    const rank = (i) => (due.has(i) && due.get(i).due <= today ? 0 : !last.has(i) ? 1 : !last.get(i).ok ? 2 : 3); // 期日 → 初めて → 間違えた → 正解(古い順)
    const pool = [...oxPool.keys()].filter((i) => { const t = D.options[i][3]; return topic ? t === topic : !range || D.topics[t][0] === range; })
      .map((i) => [i, rank(i), last.get(i)?.t || 0, Math.random()]).sort((a, b) => a[1] - b[1] || a[2] - b[2] || a[3] - b[3]);
    const used = new Set(); // 1回の中では項目を重ねない（反対の記述が並ぶと答えが分かるため）
    ids = pool.filter(([i]) => { const t = D.options[i][3]; if (topic) return true; if (used.has(t)) return false; used.add(t); return true; }).slice(0, OX).map(([i]) => i);
    ids = ids.map((i) => [Math.random(), i]).sort((a, b) => a[0] - b[0]).map(([, i]) => i);
  }
  ox = { topic, ids, at: 0, p: 0, ok: [], t: 0 };
  showOx();
}
const pointBox = (id) => `<section class="point"><h2>${esc(D.topics[id][1])}</h2><p>${esc(D.topics[id][2])}</p>${topicFig(id)}</section>`;
function showOx() {
  const { ids, at, p, topic } = ox;
  if (at >= ids.length) return showOxEnd();
  const id = ids[at], [text, truth, why, t] = D.options[id], right = p && (p === 1) === !!truth, shown = new Set();
  const pick = topic ? `<span>${esc(D.topics[topic][1])}</span>` : `<select id="range" aria-label="出す分野"><option value="">すべての分野</option>${AREAS.map((v) => `<option${v === range ? ' selected' : ''}>${v}</option>`).join('')}</select>`;
  paint(`<div class="bar"><button id="home">ホームへ</button>${pick}</div>
    <p class="dots" style="grid-template-columns:repeat(${ids.length},1fr)" role="img" aria-label="${ids.length}問中${at + 1}問目">${ids.map((_, i) => `<i class="${i < at ? (ox.ok[i] ? 'on' : 'bad') : i === at ? 'now' : ''}"></i>`).join('')}</p>
    <div class="say${p ? ' done' : ''}"><p class="head">${esc(oxPool.get(id))}</p><h1 tabindex="-1">${esc(text)}</h1></div>
    ${p ? `<div role="status"><p class="result ${right ? 'ok' : 'ng'}">${right ? '正解' : '不正解'}<small>答えは ${truth ? '○（正しい）' : '×（誤り）'}</small></p><p>${esc(why)}</p>${colorChips(id, shown)}${shapeChips(id, shown)}</div>
      ${right ? `<details class="record"><summary>要点を見る</summary>${pointBox(t)}</details>` : pointBox(t)}` : ''}
    <div class="foot">${p ? `<button class="primary" id="ox-next">${at + 1 < ids.length ? '次へ' : '結果を見る'}</button>` : '<div class="two maru"><button data-tf="1" aria-label="○ 正しい">${MARU}</button><button data-tf="2" aria-label="× 誤り">${BATSU}</button></div>'}</div>`);
}
function showOxEnd() {
  const { ids, ok, topic } = ox, miss = ids.filter((_, i) => !ok[i]);
  paint(`<h1 tabindex="-1">${ids.length}問おわり</h1><p class="big">${ids.length - miss.length}<small> / ${ids.length}問 正解</small></p>
    ${miss.length ? `<ul class="cards">${miss.map((i) => { const o = D.options[i]; return `<li class="missed"><span class="tag">${esc(oxPool.get(i))}</span><p>${esc(o[0])}</p><p class="why"><b>${o[1] ? '○ 正しい' : '× 誤り'}</b>　${esc(o[2])}</p></li>`; }).join('')}</ul><p>間違えた記述は、明日からの○×で先に出ます。</p>` : ''}
    ${topic ? pointBox(topic) : ''}
    <p class="today-line">${todayText(daily())}</p>
    <div class="foot"><button class="primary" ${miss.length ? 'id="ox-miss"' : 'data-ox=""'}>${miss.length ? `間違えた${miss.length}問をもう一度` : `次の${OX}問`}</button><div class="two">${miss.length ? `<button data-ox="">次の${OX}問</button>` : ''}<button id="home"${miss.length ? '' : ' class="wide"'}>ホームへ</button></div></div>`);
}

/* つまずいている項目：項目ごとに最近5回を見て、間違いの多い3つ。続けて2回正解したら外す */
function weakTopics() {
  const m = new Map();
  for (const a of S.attempts) {
    const o = a.k === 's' ? D.options[a.id] : a.k === 'c' ? null : D.options[get(a)?.o[a.p - 1]]; // 問題では、選んだ記述の項目を見る
    if (o) m.set(o[3], [...(m.get(o[3]) || []), a].slice(-5));
  }
  return [...m].map(([id, r]) => ({ id, n: r.length, miss: r.filter((a) => !a.ok).length, t: r.at(-1).t, over: r.length > 1 && r.slice(-2).every((a) => a.ok) }))
    .filter((x) => x.miss && !x.over).sort((a, b) => b.miss - a.miss || a.n - b.n || b.t - a.t).slice(0, 3);
}
function weakList() {
  const w = weakTopics();
  return w.length ? `<section class="weak"><h2>つまずいている項目</h2>${w.map((x) => `<button data-ox="${x.id}"><span><small>${D.topics[x.id][0]}</small>${esc(D.topics[x.id][1])}</span><span class="cnt">最近${x.n}回で${x.miss}回 間違い</span></button>`).join('')}</section>` : '';
}

function nextReview(c) { // 答えた後に、次にいつ出るかを知らせる
  if (c.k !== 'q') return '';
  const s = schedule().get(c.id), n = s ? s.due - dayOf(Date.now()) : 0;
  if (!s) return c.mode === 'due' ? '<p class="when">3回とも思い出せました。この問題の復習は終わりです。</p>' : '';
  return `<p class="when">次の復習は${n <= 0 ? '今日' : n === 1 ? '明日' : `${n}日後`}です。</p>`;
}
function showRound(mode, start) {
  const r = roundOf(start), ok = r.filter((a) => a.ok).length;
  const over = mode === 'due' && !dueList().length;
  paint(`<h1 tabindex="-1">${r.length}問おわり</h1><p class="big">${ok}<small> / ${r.length}問 正解</small></p>
    <ul class="round">${r.map((a) => `<li><i class="${a.ok ? 'ok' : 'ng'}"></i><span>${esc(D.topics[byId.get(a.id).t][1])}</span></li>`).join('')}</ul>
    <p>${over ? '今日の復習はこれで終わりです。' : ''}${ok < r.length ? '間違えた問題は直しノートに入り、明日の「今日の復習」にも出ます。' : ''}ここで閉じても記録は残ります。</p>
    <p class="today-line">${todayText(daily())}</p>
    <div class="foot"><button class="primary" data-go="${over ? 'all' : mode}">${over ? `新しい${ROUND}問を解く` : mode === 'due' ? '復習を続ける' : `もう${ROUND}問`}</button><div class="two"><button id="notes">直しノート</button><button id="home">ホームへ</button></div></div>`);
}
function installNote() {
  const ios = /iPhone|iPad/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  if (store.isNative() || !ios || navigator.standalone) return '';
  return `<p class="note"><b>先にホーム画面へ追加してください。</b>Safariの共有ボタンから「ホーム画面に追加」を選び、次からはそのアイコンで開きます。Safariのままだと、しばらく使わない間に記録が消えることがあります。</p>`;
}

function showQuestion() {
  const c = S.current, q = get(c), done = c.p !== null, right = c.p === q.a;
  const rank = (n) => (n === c.p ? 0 : n === q.a ? 1 : 2); // 答えた後は、自分の答えと正解を先に見せる
  const order = q.o.map((_, i) => i);
  if (done) order.sort((a, b) => rank(a + 1) - rank(b + 1) || a - b);
  const shown = new Set(); // 同じ色見本は1問に1回だけ
  const opts = order.map((i) => {
    const id = q.o[i];
    const [text, truth, why] = D.options[id], n = i + 1;
    if (!done) return `<li><button class="opt" data-pick="${n}" aria-pressed="${picked === n}"><span class="num">${MARK[i]}</span><span>${esc(text)}</span></button></li>`;
    const cls = n === q.a ? 'ans' : n === c.p ? 'miss' : '';
    const tag = n === q.a ? '正解' : n === c.p ? 'あなたの答え' : '';
    return `<li class="opt ${cls}"><span class="num">${MARK[i]}</span><div>${tag ? `<em>${tag}</em>` : ''}<p>${esc(text)}</p>
      <p class="why"><b>${truth ? '正しい' : '誤り'}</b>　${esc(why)}</p>${colorChips(id, shown)}${shapeChips(id, shown)}</div></li>`;
  });
  const head = !done ? 4 : right ? 1 : 2; // 答えた後は、自分の答えと正解 → 要点の図 → ほかの記述 の順
  const topicId = c.k === 'q' ? q.t : D.options[q.o[q.a - 1]][3], topic = D.topics[topicId];
  const n = roundOf(c.start).length, at = n - (c.k === 'v' || done ? 1 : 0);
  const dots = `<p class="dots" role="img" aria-label="${ROUND}問中${at + 1}問目">${Array.from({ length: ROUND }, (_, i) => `<i class="${i < n ? 'on' : i === at ? 'now' : ''}"></i>`).join('')}</p>`;
  let foot = `<button class="primary" id="answer" ${picked ? '' : 'disabled'}>答える</button>`;
  if (done) foot = c.k === 'q' && !right
    ? '<div class="two"><button id="next">次の問題へ</button><button class="primary" id="retry">類題を解く</button></div>'
    : '<button class="primary" id="next">次の問題へ</button>';
  paint(`<div class="bar"><button id="home">ホームへ</button><span>${c.k === 'q' ? `No.${q.no}` : `No.${byId.get(c.from)?.no ?? ''} の類題`}　${c.mode === 'review' ? '解き直し' : c.mode === 'due' ? '今日の復習' : topic[0]}</span></div>
    ${dots}
    <h1 class="stem" tabindex="-1">${esc(q.s).replace(/(正しいもの|誤っているもの)/, '<strong>$1</strong>')}</h1>
    ${done ? `<p class="result ${right ? 'ok' : 'ng'}" role="status">${right ? '正解' : '不正解'}</p>${nextReview(c)}` : ''}
    <ol class="opts">${opts.slice(0, head).join('')}</ol>
    ${done ? `<section class="point"><h2>${esc(topic[1])}</h2><p>${esc(topic[2])}</p>${topicFig(topicId)}</section><h2>ほかの記述</h2><ol class="opts">${opts.slice(head).join('')}</ol><p class="why src">もとの問題：${(c.k === 'q' ? q : byId.get(c.from)).e}（加工あり）</p>` : ''}
    <div class="foot">${foot}</div>`);
}
function answer() {
  const c = S.current;
  if (!picked || c.p !== null) return;
  c.p = picked;
  S.attempts.push({ t: Date.now(), k: c.k, id: c.id, p: picked, ok: picked === get(c).a, ...(c.from ? { from: c.from } : {}) });
  picked = null;
  commit();
  showQuestion();
}
function retry() {
  const c = S.current;
  S.current = { mode: c.mode, start: c.start, k: 'v', id: String(get(c).r[c.p][0]), p: null, from: c.id };
  commit();
  showQuestion();
}
function showDone(mode) {
  const wrong = [...latest().values()].some((a) => !a.ok);
  paint(`<h1 tabindex="-1">${mode === 'review' ? '解き直しは一巡しました' : 'ここは全問解き終わりました'}</h1>
    <p>${wrong ? 'まだ要復習の問題が残っています。' : '要復習の問題はありません。'}</p>
    <div class="foot">${wrong ? '<button class="primary" data-go="review">間違えた問題を解き直す</button>' : ''}<button id="home">ホームへ</button></div>`);
}

/* ---------- 書き出し・読み込み ---------- */
async function exportFile() {
  const d = new Date(), ymd = [d.getFullYear(), d.getMonth() + 1, d.getDate()].map((n) => String(n).padStart(2, '0')).join('');
  const file = new File([JSON.stringify({ app: 'kagaku-drill', state: S })], `kagaku-kiroku-${ymd}.json`, { type: 'application/json' });
  if (navigator.maxTouchPoints && navigator.canShare?.({ files: [file] })) {
    try { await navigator.share({ files: [file] }); } catch (e) { if (e.name !== 'AbortError') $('#msg').textContent = '書き出せませんでした。もう一度お試しください。'; }
    return;
  }
  const a = Object.assign(document.createElement('a'), { href: URL.createObjectURL(file), download: file.name });
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 10000);
}
async function importFile(file) {
  let text = 'このファイルは読み込めませんでした。「記録を書き出す」で作ったファイルを選んでください。今の記録はそのままです。';
  try {
    const d = JSON.parse(await file.text());
    if (d.app !== 'kagaku-drill') throw new Error('別のファイル');
    const before = S.attempts.length;
    // 書き出した後に「消す」を押していても、本人が選んだ記録は戻す
    S = store.merge({ ...store.check(d.state), resetAt: 0 }, { ...S, resetAt: 0 });
    await commit(true);
    text = saveError ? '読み込みましたが、保存できていません。' : `${S.attempts.length - before}回分の解答を追加しました。`;
  } catch (e) { console.error(e); }
  showHome();
  $('.record').open = true;
  $('#msg').textContent = text;
}

/* ---------- 操作 ---------- */
main.addEventListener('click', (e) => {
  const b = e.target.closest('button');
  if (!b) return;
  if (b.dataset.go) return go(b.dataset.go);
  if (b.dataset.deck) return startCards(b.dataset.deck);
  if (b.dataset.ox !== undefined) return startOx({ topic: b.dataset.ox });
  if (b.dataset.tf) {
    const p = Number(b.dataset.tf), id = ox.ids[ox.at], ok = (p === 1) === !!D.options[id][1];
    S.attempts.push({ t: Date.now(), k: 's', id, p, ok });
    ox.p = p; ox.ok.push(ok); ox.t = e.timeStamp;
    commit();
    return showOx();
  }
  if (b.dataset.cardOk) {
    const ok = b.dataset.cardOk === '1';
    S.attempts.push({ t: Date.now(), k: 'c', id: deck.ids[deck.at], p: ok ? 1 : 2, ok });
    deck.ok.push(ok); deck.at += 1; deck.open = false;
    commit();
    return showCard();
  }
  if (b.dataset.card) {
    const id = b.dataset.card, y = window.scrollY;
    if (!sheet) return;
    open.has(id) ? open.delete(id) : open.add(id);
    showNotes();
    window.scrollTo(0, y);
    return main.querySelector(`[data-card="${id}"]`).focus({ preventScroll: true });
  }
  if (b.dataset.day || b.dataset.month) { // 押した場所のまま描き直す
    const y = window.scrollY, key = b.dataset.day ? `[data-day="${b.dataset.day}"]` : `[data-month="${b.dataset.month}"]:enabled`;
    if (b.dataset.day) cal.day = Number(b.dataset.day);
    else { const d = new Date(Date.UTC(cal.y, cal.mo + Number(b.dataset.month), 1)); cal.y = d.getUTCFullYear(); cal.mo = d.getUTCMonth(); }
    showCalendar();
    window.scrollTo(0, y);
    return main.querySelector(key)?.focus({ preventScroll: true });
  }
  if (b.dataset.pick) {
    picked = Number(b.dataset.pick);
    main.querySelectorAll('[data-pick]').forEach((x) => x.setAttribute('aria-pressed', x === b));
    $('#answer').disabled = false;
    return;
  }
  ({
    home: showHome, calendar: () => openCalendar(), compare: showCompare, flip: () => { deck.open = true; showCard(); }, notes: () => { sheet = true; open.clear(); showNotes(); },
    sheet: () => { sheet = !sheet; open.clear(); showNotes(); }, resume: showQuestion, answer, retry,
    'ox-next': () => { if (e.timeStamp - ox.t < 300) return; ox.at += 1; ox.p = 0; showOx(); }, // 二度押しで解説を飛ばさない
    'ox-miss': () => startOx({ topic: ox.topic, ids: ox.ids.filter((_, i) => !ox.ok[i]) }),
    next: () => go(S.current.mode, S.current.start),
    export: exportFile,
    import: () => $('#file').click(),
    reset: async () => {
      if (!confirm('この端末の学習記録をすべて消します。元に戻せません。よろしいですか？')) return;
      S = { ...store.emptyState(), resetAt: Date.now() };
      await commit();
      showHome();
    },
  })[b.id]?.();
});
main.addEventListener('change', (e) => {
  if (e.target.id !== 'range') return;
  range = e.target.value;
  try { localStorage.setItem('ox-range', range); } catch { /* 覚えられなくても動く */ }
  startOx();
});
$('#file').addEventListener('change', (e) => { const f = e.target.files[0]; e.target.value = ''; if (f) importFile(f); });
$('#save-retry').addEventListener('click', () => commit());

/* ---------- 起動 ---------- */
try {
  D = await (await fetch('data.json')).json();
  oxPool = new Map(Object.entries(D.ox).flatMap(([h, v]) => v.map((i) => [String(i), h]))); // 記述番号 → 主題
  byId = new Map(D.questions.map((q) => [q.id, q]));
  S = await store.load();
  store.askPersistent();
  // 閉じる前に問題を開いていたら、その画面から再開する
  S.current && get(S.current) ? showQuestion() : showHome();
} catch (e) {
  // 読めないときに空の記録で始めると上書きしてしまうため、ここで止める
  console.error(e);
  paint(`<h1 tabindex="-1">開けませんでした</h1><p>記録を守るため、学習を始めずに止めています。アプリを閉じて、もう一度開いてください。</p><p class="why">${esc(e.message)}</p>`);
}
if ('serviceWorker' in navigator && !store.isNative()) navigator.serviceWorker.register('sw.js').catch(console.error);
