// Site-wide navigation. Paths match the current www.neutuft.jp so old links keep working.
export const nav = [
  {
    label: 'ワークショップ・教室', href: '/workshop',
    sub: [
      { label: 'チェアラグのワークショップ', href: '/workshop/chairrug' },
      { label: '自由制作', href: '/workshop/freedesign' },
      { label: '参加案内', href: '/workshop/guide' },
      { label: 'タフティングとは', href: '/tufting' },
    ],
  },
  { label: 'プロジェクト', href: '/project' },
  { label: 'Neutuftについて', href: '/about' },
  { label: 'おしらせ', href: '/news' },
];
export const lang = { label: 'English', href: '/forvisitors' };

export const footer = {
  columns: [
    [nav[0]],
    [nav[1], nav[2], nav[3], { label: 'For visitors（English）', href: '/forvisitors' }],
    [
      { label: 'Instagram', href: 'https://www.instagram.com/neutuft/', external: true },
      { label: '特定商取引法に基づく表示', href: '/tradelaw' },
      { label: 'サイトポリシー', href: '/sitepolicy' },
    ],
  ],
  related: [
    { label: 'Neutuft 事業案内', href: 'https://works.neutuft.jp/' },
    { label: 'Neutuft Store', href: 'https://store.neutuft.jp/' },
    { label: '工作室 もくもくはりねずみ', href: 'https://mokuhari.com/' },
  ],
};

export const line = 'https://lin.ee/ZUmjWSy';
