// 次回の開催日を、今日（日本時間）以降に絞って返す。
// 日程はワークショップ申込のGoogleフォームから読む（Hisato 2026-12-25）。
// ・フォームが閉じている（回答を受け付けていない）とき：日程なし（「現在受け付け期間外です」）
// ・開いているとき：「日程」の質問の選択肢（例 8/25（火）13：00 - 17：00）を日程にする。「その他」は除く
// フォームの公開ページに埋め込まれたデータ（FB_PUBLIC_LOAD_DATA_）を読む非公式な方法なので、
// 読めないときはビルドを止めず data/site.js の schedule（普段は空）を使う。
// テスト環境で日程が空のときだけ、見本の日程を出して見た目を確かめられるようにする（本番には出ない）。
import { schedule as fallback, bookingForm } from '../data/site.js';

const staging = import.meta.env.PUBLIC_STAGING === 'true';
const nowJst = new Date(Date.now() + 9 * 3600e3);
const today = nowJst.toISOString().slice(0, 10);

// 「8/25（火）13：00 - 17：00」→ { date: 'YYYY-MM-DD', time: '13:00〜17:00' }。年は今日に近い方を選ぶ
function parseChoice(text) {
  const t = text.normalize('NFKC');
  const m = t.match(/(\d{1,2})\s*\/\s*(\d{1,2})/);
  if (!m) return null;
  const mon = Number(m[1]), day = Number(m[2]);
  let y = nowJst.getUTCFullYear();
  if (mon < nowJst.getUTCMonth() + 1 - 6) y += 1; // 12月に読んだ「1/10」は翌年
  const date = `${y}-${String(mon).padStart(2, '0')}-${String(day).padStart(2, '0')}`;
  const tm = t.slice(m.index + m[0].length).match(/(\d{1,2}:\d{2})\s*[-~〜–ー]\s*(\d{1,2}:\d{2})/);
  return { date, time: tm ? `${tm[1]}〜${tm[2]}` : '' };
}

async function load() {
  try {
    const res = await fetch(bookingForm, { redirect: 'follow' });
    const url = res.url || '';
    const html = await res.text();
    if (/closedform/.test(url) || !html.includes('FB_PUBLIC_LOAD_DATA_')) {
      console.log(`[schedule] フォームは受付終了です（${res.status} ${url}）`);
      return [];
    }
    const raw = html.match(/FB_PUBLIC_LOAD_DATA_\s*=\s*([\s\S]*?);\s*<\/script>/);
    const data = JSON.parse(raw[1]);
    const items = data[1][1] || [];
    const q = items.find((it) => typeof it[1] === 'string' && /日程|session/i.test(it[1]) && it[4]?.[0]?.[1]);
    if (!q) { console.warn('[schedule] フォームに「日程」の質問が見つかりません（site.js の日程を使います）'); return fallback; }
    const choices = q[4][0][1].filter((c) => c[0] && !c[4]).map((c) => c[0]);
    const list = choices.map(parseChoice).filter(Boolean);
    console.log(`[schedule] フォームの日程：${choices.join(' / ') || 'なし'}`);
    return list;
  } catch (e) {
    console.warn(`[schedule] フォームを読めません：${e.message}（site.js の日程を使います）`);
    return fallback;
  }
}

const upcoming = (await load()).filter((s) => s.date >= today).sort((a, b) => a.date.localeCompare(b.date));
const sample = [
  { date: '2027-01-17', time: '13:00〜17:00' },
  { date: '2027-01-24', time: '13:00〜17:00' },
];

export const isSample = staging && upcoming.length === 0;
export const sessions = isSample ? sample : upcoming;
// 申込を受け付けている日が1つでもあるか（カードの「受付中」に使う）
export const accepting = sessions.length > 0;

const wd = ['日', '月', '火', '水', '木', '金', '土'];
// トップ右下の案内用：「1.12 sun」の形（Hisato 2026-12-25）
const wdEn = ['sun', 'mon', 'tue', 'wed', 'thu', 'fri', 'sat'];
export function fmtShort(date) {
  const [y, m, d] = date.split('-').map(Number);
  return `${m}.${d} ${wdEn[new Date(Date.UTC(y, m - 1, d)).getUTCDay()]}`;
}
export function fmtSession(date) {
  const [y, m, d] = date.split('-').map(Number);
  return `${m}月${d}日（${wd[new Date(Date.UTC(y, m - 1, d)).getUTCDay()]}）`;
}
