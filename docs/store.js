// 学習記録の保存を受け持つファイル。画面側(app.js)は load / update / merge だけを使う。
// ・ブラウザ → IndexedDB
// ・App Store版(Capacitor) → 端末のアプリ専用フォルダのファイル
// 問題データ(data.json)とは完全に別なので、問題を更新しても記録は残る。

export const emptyState = () => ({ v: 1, resetAt: 0, savedAt: 0, attempts: [], current: null });

const keyOf = (a) => `${a.t}|${a.k}|${a.id}`;

export function check(s) {
  const ok = s && s.v === 1 && Array.isArray(s.attempts) &&
    s.attempts.every((a) => a && Number.isFinite(a.t) && ['q', 'v', 'c', 's'].includes(a.k) && // 問題・類題・カード。s は廃止した○×の記録（読めるように残す）
      typeof a.id === 'string' && [1, 2, 3, 4].includes(a.p) && typeof a.ok === 'boolean');
  if (!ok) throw new Error('記録の形式が正しくありません');
  return s;
}

// 2つの記録を、どちらの解答も失わずに合わせる（2画面で開いたとき、バックアップを読み込むとき）
export function merge(a, b) {
  const resetAt = Math.max(a.resetAt || 0, b.resetAt || 0);
  const all = new Map();
  for (const x of [...a.attempts, ...b.attempts]) if (x.t > resetAt) all.set(keyOf(x), x);
  return { ...b, resetAt, attempts: [...all.values()].sort((x, y) => x.t - y.t) };
}

/* ---------- ブラウザ ---------- */
function openDB() {
  return new Promise((res, rej) => {
    const r = indexedDB.open('kagaku-progress', 1);
    r.onupgradeneeded = () => r.result.createObjectStore('kv');
    r.onsuccess = () => res(r.result);
    r.onerror = () => rej(r.error);
  });
}
const web = {
  async load() {
    const db = await openDB();
    return new Promise((res, rej) => {
      const r = db.transaction('kv').objectStore('kv').get('state');
      r.onsuccess = () => { db.close(); res(r.result || null); };
      r.onerror = () => { db.close(); rej(r.error); };
    });
  },
  // 読む→合わせる→書くを1つの処理で行う。途中で閉じられたら、直前の状態がそのまま残る
  async save(state, replace) {
    const db = await openDB();
    return new Promise((res, rej) => {
      const tx = db.transaction('kv', 'readwrite', { durability: 'strict' });
      const kv = tx.objectStore('kv');
      let out;
      const r = kv.get('state');
      r.onsuccess = () => { out = r.result && !replace ? merge(r.result, state) : state; kv.put(out, 'state'); };
      tx.oncomplete = () => { db.close(); res(out); };
      tx.onabort = tx.onerror = () => { db.close(); rej(tx.error); };
    });
  },
};

/* ---------- App Store版 ---------- */
// 2つのファイルへ交互に書く。書き込み中に電源が落ちても、もう片方が残る
const DIR = 'progress';
const where = { directory: 'LIBRARY', encoding: 'utf8' };
let seq = 0;
const native = (fs) => ({
  async load() {
    const root = await fs.readdir({ path: '', directory: 'LIBRARY' });
    if (!root.files.some((f) => f.name === DIR)) return null; // 初回起動
    const { files } = await fs.readdir({ path: DIR, directory: 'LIBRARY' });
    const found = [];
    for (const f of files) {
      try {
        const { data } = await fs.readFile({ path: `${DIR}/${f.name}`, ...where });
        const d = JSON.parse(data);
        check(d.state);
        found.push(d);
      } catch { /* 壊れた側は使わない */ }
    }
    if (files.length && !found.length) throw new Error('保存ファイルを読めません');
    if (!found.length) return null;
    const last = found.sort((a, b) => b.seq - a.seq)[0];
    seq = last.seq;
    return last.state;
  },
  async save(state) {
    const n = seq + 1;
    await fs.writeFile({ path: `${DIR}/${n % 2 ? 'a' : 'b'}.json`, data: JSON.stringify({ seq: n, state }), recursive: true, ...where });
    seq = n;
    return state;
  },
});

export const isNative = () => !!globalThis.Capacitor?.isNativePlatform?.();
function backend() {
  if (!isNative()) return web;
  const fs = globalThis.Capacitor.Plugins?.Filesystem;
  if (!fs) throw new Error('保存用の部品(@capacitor/filesystem)が入っていません');
  return native(fs);
}

export async function load() {
  const s = await backend().load();
  return s ? check(s) : emptyState();
}

let queue = Promise.resolve();
// 書き込みは必ず1件ずつ、順番どおりに。replace はバックアップ復元用（消した時刻も含めて置きかえる）
export function save(state, replace = false) {
  const snap = structuredClone({ ...state, savedAt: Date.now() });
  const job = queue.then(() => backend().save(snap, replace));
  queue = job.catch(() => {});
  return job;
}

export async function askPersistent() {
  try { return (await navigator.storage.persisted()) || (await navigator.storage.persist()); }
  catch { return false; }
}
