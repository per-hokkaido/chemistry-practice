import * as store from './store.js';

const $ = (s) => document.querySelector(s);
const main = $('main');
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const MARK = ['①', '②', '③', '④'];
const AREAS = ['理論', '無機', '有機', '高分子'];
const ROUND = 5; // ながら勉強用に、1回を5問で区切る
let D, S, byId, picked = null, saveError = false, sheet = true, open = new Set();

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
const areaOf = (q) => D.topics[q.t][0];
const get = (c) => (c.k === 'q' ? byId.get(c.id) : D.variants[c.id]);

/* ---------- 出題 ---------- */
function nextIn(mode, start) {
  const last = latest();
  if (mode === 'review') {
    return D.questions.filter((q) => last.has(q.id) && !last.get(q.id).ok && last.get(q.id).t < start)
      .sort((a, b) => last.get(a.id).t - last.get(b.id).t)[0];
  }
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
    <div class="plate">${rows}</div>
    <details class="record"><summary>学習の記録</summary>
      <p>${S.attempts.length ? `これまでの解答 ${S.attempts.length}回。最後の保存は${new Date(S.savedAt).toLocaleString('ja-JP', { month: 'numeric', day: 'numeric', hour: '2-digit', minute: '2-digit' })}。` : 'まだ記録はありません。'}答えるたびに、この端末へ自動で保存します。</p>
      <div class="tools"><button id="export">記録を書き出す</button><button id="import">記録を読み込む</button><button id="reset">記録を消す</button></div></details>
    <p id="msg" role="status"></p>
    <div class="foot">${c ? `<button class="primary" id="resume">続きから<small>${Math.min(ROUND, roundOf(c.start).length)} / ${ROUND}問</small></button>` : `<button class="primary" data-go="all">${ROUND}問だけ解く</button>`}
      <button class="red" id="notes">直しノート<small>${wrong}問</small></button></div>`);
}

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
function showRound(mode, start) {
  const r = roundOf(start), ok = r.filter((a) => a.ok).length;
  paint(`<h1 tabindex="-1">${r.length}問おわり</h1><p class="big">${ok}<small> / ${r.length}問 正解</small></p>
    <ul class="round">${r.map((a) => `<li><i class="${a.ok ? 'ok' : 'ng'}"></i><span>${esc(D.topics[byId.get(a.id).t][1])}</span></li>`).join('')}</ul>
    <p>${ok < r.length ? '間違えた問題は直しノートに入りました。' : ''}ここで閉じても記録は残ります。</p>
    <div class="foot"><button class="primary" data-go="${mode}">もう${ROUND}問</button><div class="two"><button id="notes">直しノート</button><button id="home">ホームへ</button></div></div>`);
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
  const opts = order.map((i) => {
    const id = q.o[i];
    const [text, truth, why] = D.options[id], n = i + 1;
    if (!done) return `<li><button class="opt" data-pick="${n}" aria-pressed="${picked === n}"><span class="num">${MARK[i]}</span><span>${esc(text)}</span></button></li>`;
    const cls = n === q.a ? 'ans' : n === c.p ? 'miss' : '';
    const tag = n === q.a ? '正解' : n === c.p ? 'あなたの答え' : '';
    return `<li class="opt ${cls}"><span class="num">${MARK[i]}</span><div>${tag ? `<em>${tag}</em>` : ''}<p>${esc(text)}</p>
      <p class="why"><b>${truth ? '正しい' : '誤り'}</b>　${esc(why)}</p></div></li>`;
  }).join('');
  const topic = D.topics[c.k === 'q' ? q.t : D.options[q.o[q.a - 1]][3]];
  const n = roundOf(c.start).length, at = n - (c.k === 'v' || done ? 1 : 0);
  const dots = `<p class="dots" role="img" aria-label="${ROUND}問中${at + 1}問目">${Array.from({ length: ROUND }, (_, i) => `<i class="${i < n ? 'on' : i === at ? 'now' : ''}"></i>`).join('')}</p>`;
  let foot = `<button class="primary" id="answer" ${picked ? '' : 'disabled'}>答える</button>`;
  if (done) foot = c.k === 'q' && !right
    ? '<div class="two"><button id="next">次の問題へ</button><button class="primary" id="retry">類題を解く</button></div>'
    : '<button class="primary" id="next">次の問題へ</button>';
  paint(`<div class="bar"><button id="home">ホームへ</button><span>${c.k === 'q' ? `No.${q.no}` : `No.${byId.get(c.from)?.no ?? ''} の類題`}　${c.mode === 'review' ? '解き直し' : topic[0]}</span></div>
    ${dots}
    <h1 class="stem" tabindex="-1">${esc(q.s).replace(/(正しいもの|誤っているもの)/, '<strong>$1</strong>')}</h1>
    ${done ? `<p class="result ${right ? 'ok' : 'ng'}" role="status">${right ? '正解' : '不正解'}</p>` : ''}
    <ol class="opts">${opts}</ol>
    ${done ? `<section class="point"><h2>${esc(topic[1])}</h2><p>${esc(topic[2])}</p></section>` : ''}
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
  if (b.dataset.card) {
    const id = b.dataset.card, y = window.scrollY;
    if (!sheet) return;
    open.has(id) ? open.delete(id) : open.add(id);
    showNotes();
    window.scrollTo(0, y);
    return main.querySelector(`[data-card="${id}"]`).focus({ preventScroll: true });
  }
  if (b.dataset.pick) {
    picked = Number(b.dataset.pick);
    main.querySelectorAll('[data-pick]').forEach((x) => x.setAttribute('aria-pressed', x === b));
    $('#answer').disabled = false;
    return;
  }
  ({
    home: showHome, notes: () => { sheet = true; open.clear(); showNotes(); },
    sheet: () => { sheet = !sheet; open.clear(); showNotes(); }, resume: showQuestion, answer, retry,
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
$('#file').addEventListener('change', (e) => { const f = e.target.files[0]; e.target.value = ''; if (f) importFile(f); });
$('#save-retry').addEventListener('click', () => commit());

/* ---------- 起動 ---------- */
try {
  D = await (await fetch('data.json')).json();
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
