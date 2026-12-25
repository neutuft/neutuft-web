// ページID（Hisato 2026-12-26 06:09）
// 先頭の英字：G＝グローバルナビにあるページ、S＝それ以外のページ。00 はトップ。
// 下の階層のページは、所属するディレクトリのIDのあとに -01, -02… を付ける（例：/tufting が S02、/tufting/basics が S02-01）。
// /legal のようにページのないディレクトリにもIDを振り、中のページはその下の番号にする。
export const pageIds = [
  { id: '00',    path: '/' },
  { id: 'G01',   path: '/workshop' },
  { id: 'G02',   path: '/news' },
  { id: 'G02-xx', path: '/news/（記事）', note: '記事ごとに G02-01, G02-02…' },
  { id: 'G03',   path: '/about' },
  { id: 'S01',   path: '/guide' },
  { id: 'S02',   path: '/tufting' },
  { id: 'S02-01', path: '/tufting/basics' },
  { id: 'S02-02', path: '/tufting/loop' },
  { id: 'S02-03', path: '/tufting/tools' },
  { id: 'S02-04', path: '/tufting/frame' },
  { id: 'S02-05', path: '/tufting/other' },
  { id: 'S02-06', path: '/tufting/gun' },
  { id: 'S02-07', path: '/tufting/yarn' },
  { id: 'S03',   path: '/legal', note: 'ページなし（ディレクトリのみ）' },
  { id: 'S03-01', path: '/legal/tradelaw' },
  { id: 'S03-02', path: '/legal/sitepolicy' },
  { id: 'S04',   path: '/sitemap' },
  { id: 'S05',   path: '/simulator/clothoid' },
  { id: 'S06',   path: '/preview', note: 'ナビに出さないツール（noindex）' },
  { id: 'S99',   path: '404' },
];

// ページのパスからIDを引く。トップ以外の画面に装飾として出す（Hisato 2026-12-26 06:23）
export const pageIdFor = (pathname = '') => {
  const p = pathname.replace(/\.html$/, '').replace(/\/$/, '') || '/';
  const hit = pageIds.find((x) => x.path === p || (p === '/404' && x.path === '404'));
  return hit ? hit.id : '';
};
