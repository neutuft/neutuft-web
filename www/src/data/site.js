// Site-wide navigation and shared facts. URL structure decided 2026-12-15 (old STUDIO URLs are 301-redirected in firebase.json).
export const nav = [
  { label: 'ワークショップ', href: '/#workshop' },
  { label: '参加案内', href: '/guide' },
  { label: 'タフティングとは', href: '/tufting' },
  { label: 'おしらせ', href: '/news' },
];
export const lang = { label: 'English', href: '/en' };

export const footer = {
  columns: [
    [nav[0], nav[1]],
    [nav[2], nav[3], { label: 'English', href: '/en' }],
  ],
  // SNS: shown as icons in their own area (Hisato 2026-12-15).
  sns: [
    { label: 'Instagram', icon: 'instagram', href: 'https://www.instagram.com/neutuft/' },
  ],
  // Legal links: small, next to the copyright, set apart from the main links.
  legal: [
    { label: '特定商取引法に基づく表示', href: '/legal/tradelaw' },
    { label: 'サイトポリシー', href: '/legal/sitepolicy' },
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

// 次回の開催日（トップとワークショップの1画面目に出す）。決まったら足す。
// 過ぎた日は毎朝5時のビルドで自動的に表示から外れる。空のときは「日程を調整中」と出す。
// status は '受付中' / '残りわずか' / '満席' のどれか。
// 開催日程は microCMS の「開催日程」API で管理する（2026-12-23〜）。ここは microCMS につながらないときの予備。
export const schedule = [
  // { date: '2027-01-17', time: '13:00〜17:00', status: '受付中' },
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
