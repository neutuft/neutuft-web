// Site-wide navigation and shared facts. URL structure decided 2026-12-15 (old STUDIO URLs are 301-redirected in firebase.json).
// ナビゲーションの表記は英語（Hisato 2026-12-25「見出しとかページ名とかナビゲーション」を英語に）
// 全ページの一覧。トップのリンク集はこれを使う
export const pages = [
  { label: 'workshop', href: '/workshop' },
  { label: 'guide', href: '/guide' },
  { label: 'tufting', href: '/tufting' },
  { label: 'news', href: '/news' },
  { label: 'about', href: '/about' },
];
// グローバルナビ：guide と tufting は外し、フッターの規約系リンクと並べる（Hisato 2026-12-25 21:16）
export const nav = [pages[0], pages[3], pages[4]];
// 英語のページ（/en）は一旦削除（Hisato 2026-12-25 21:19）。戻すときは git の履歴から en.astro を戻し、ヘッダーとフッターにリンクを足す
export const lang = { label: 'English', href: '/en' };

export const footer = {
  // グロナビのリンクは1つのブロックに同じ粒度で横1列に並べる（Hisato 2026-12-26 07:02）
  columns: [
    [pages[0], pages[3], pages[4]],
  ],
  // SNS: shown as icons in their own area (Hisato 2026-12-15).
  sns: [
    { label: 'Instagram', icon: 'instagram', href: 'https://www.instagram.com/neutuft/' },
  ],
  // Legal links: small, next to the copyright, set apart from the main links.
  // guide・tufting も規約系と同じ行に置く。規約系は日本語の表記（Hisato 2026-12-25 21:16）
  // guide・tufting はフッターではページの日本語タイトルで出す（Hisato 2026-12-26）
  legal: [
    // ページ名は「ワークショップ参加案内」（Hisato 2026-12-26 01:16）
    { label: 'ワークショップ参加案内', href: '/guide' },
    { label: '自宅ではじめるホームタフティング入門', href: '/tufting' },
    { label: '特定商取引法に基づく表示', href: '/legal/tradelaw' },
    { label: 'サイトポリシー', href: '/legal/sitepolicy' },
    // サイトマップ（Hisato 2026-12-26 02:09）
    { label: 'サイトマップ', href: '/sitemap' },
  ],
  related: [
    { label: 'Neutuft 事業案内', href: 'https://biz.neutuft.jp/' },
    { label: 'Neutuft Store', href: 'https://store.neutuft.jp/' },
    { label: '工作室 もくもくはりねずみ', href: 'https://mokuhari.com/' },
  ],
};

export const line = 'https://lin.ee/ZUmjWSy';
export const lineId = '@638sysgp';
export const simulator = '/simulator/clothoid';
export const email = 'info@neutuft.jp';

// ワークショップ申込のGoogleフォーム。開催日程はこのフォームの「日程」の選択肢から読む（Hisato 2026-12-25）。
export const bookingForm = 'https://forms.gle/7fQby88iL293GsfQ8';

// フォームを読めないときの予備の日程。普段は空のままでよい。
export const schedule = [
  // { date: '2027-01-17', time: '13:00〜17:00' },
];

export const venue = {
  name: '文京区の工作室 もくもくはりねずみ',
  nameEn: 'Workshop “Mokumoku Harinezumi”',
  zip: '〒112-0005',
  address: '東京都文京区水道2丁目3-21 久保田マンション B1F',
  addressEn: '2-3-21 Suidō, Bunkyo-ku, Tokyo (basement of Kubota Mansion)',
  stations: ['江戸川橋駅（有楽町線）から徒歩10分', '飯田橋駅から徒歩15分'],
  map: 'https://maps.app.goo.gl/pUWqgnr7C1szDHjB6',
  embed: 'https://www.google.com/maps/embed?pb=!1m18!1m12!1m3!1d3239.7999958521996!2d139.74312647666505!3d35.70653907257908!2m3!1f0!2f0!3f0!3m2!1i1024!2i768!4f13.1!3m3!1m2!1s0x60188d7d906394e9%3A0x24f5253b257f5393!2zTmV1dHVmdO-8iOODjuOCpOOCv-ODleODiO-8iQ!5e0!3m2!1sja!2sjp!4v1723459984712!5m2!1sja!2sjp',
  site: 'https://mokuhari.com/',
};
