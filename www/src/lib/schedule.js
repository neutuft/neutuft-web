// 次回の開催日を、今日（日本時間）以降に絞って返す。
// テスト環境で日程が空のときだけ、見本の日程を出して見た目を確かめられるようにする（本番には出ない）。
import { schedule } from '../data/site.js';

const staging = import.meta.env.PUBLIC_STAGING === 'true';
const today = new Date(Date.now() + 9 * 3600e3).toISOString().slice(0, 10);
const upcoming = schedule.filter((s) => s.date >= today).sort((a, b) => a.date.localeCompare(b.date));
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
