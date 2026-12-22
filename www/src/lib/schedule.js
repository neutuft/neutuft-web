// 次回の開催日を、今日（日本時間）以降に絞って返す。
// 日程は microCMS の「開催日程」API（エンドポイント schedule）で管理する（Hisato 2026-12-23）。
// microCMS につながらないとき・API がまだないときは data/site.js の schedule を使う（ビルドは止めない）。
// テスト環境で日程が空のときだけ、見本の日程を出して見た目を確かめられるようにする（本番には出ない）。
import { schedule as fallback } from '../data/site.js';

const staging = import.meta.env.PUBLIC_STAGING === 'true';
const domain = import.meta.env.MICROCMS_SERVICE_DOMAIN;
const key = import.meta.env.MICROCMS_API_KEY;

// microCMS の日付（日付のみ）は日本時間0時の UTC で届くので、日本時間の YYYY-MM-DD に直す
const jstDate = (iso) => new Date(new Date(iso).getTime() + 9 * 3600e3).toISOString().slice(0, 10);

async function load() {
  if (!(domain && key)) return fallback;
  try {
    const res = await fetch(`https://${domain}.microcms.io/api/v1/schedule?limit=100&orders=date`, { headers: { 'X-MICROCMS-API-KEY': key } });
    if (!res.ok) { console.warn(`[schedule] microCMS schedule: ${res.status}（site.js の日程を使います）`); return fallback; }
    const data = await res.json();
    return data.contents.filter((c) => c.date).map((c) => ({
      date: jstDate(c.date),
      time: c.time || '',
      status: (Array.isArray(c.status) ? c.status[0] : c.status) || '受付中',
    }));
  } catch (e) {
    console.warn(`[schedule] microCMS schedule: ${e.message}（site.js の日程を使います）`);
    return fallback;
  }
}

const today = new Date(Date.now() + 9 * 3600e3).toISOString().slice(0, 10);
const upcoming = (await load()).filter((s) => s.date >= today).sort((a, b) => a.date.localeCompare(b.date));
const sample = [
  { date: '2027-01-17', time: '13:00〜17:00', status: '受付中' },
  { date: '2027-01-24', time: '13:00〜17:00', status: '残りわずか' },
];

export const isSample = staging && upcoming.length === 0;
export const sessions = isSample ? sample : upcoming;
// 予約できる日が1つでもあるか（カードの「受付中」に使う）
export const accepting = sessions.some((s) => s.status !== '満席');

const wd = ['日', '月', '火', '水', '木', '金', '土'];
export function fmtSession(date) {
  const [y, m, d] = date.split('-').map(Number);
  return `${m}月${d}日（${wd[new Date(Date.UTC(y, m - 1, d)).getUTCDay()]}）`;
}
