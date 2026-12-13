// microCMS client used at build time only.
// Without MICROCMS_SERVICE_DOMAIN / MICROCMS_API_KEY it returns the sample data below,
// so the site can be built and previewed before microCMS is set up.
const domain = import.meta.env.MICROCMS_SERVICE_DOMAIN;
const key = import.meta.env.MICROCMS_API_KEY;

async function getAll(endpoint, query = '') {
  const items = [];
  for (let offset = 0; ; offset += 100) {
    const res = await fetch(`https://${domain}.microcms.io/api/v1/${endpoint}?limit=100&offset=${offset}${query}`, {
      headers: { 'X-MICROCMS-API-KEY': key },
    });
    if (!res.ok) throw new Error(`microCMS ${endpoint}: ${res.status}`);
    const data = await res.json();
    items.push(...data.contents);
    if (items.length >= data.totalCount) return items;
  }
}

const sampleNews = [
  { id: 'sample-1', title: '（見本）ワークショップの予約受付を開始しました。', publishedAt: '2026-07-20', category: ['おしらせ'], body: '<p>microCMS とつなぐと、ここに実際のおしらせが入ります。</p>' },
  { id: 'sample-2', title: '（見本）特別ワークショップのおしらせ', publishedAt: '2026-06-01', category: ['ワークショップ'], body: '<p>見本の本文です。</p>' },
  { id: 'sample-3', title: '（見本）お申し込み方法について', publishedAt: '2026-04-20', category: ['おしらせ'], body: '<p>見本の本文です。</p>' },
];
const sampleProjects = [
  { id: 'mokuhari', title: '文京区の工作室 もくもくはりねずみ', role: 'VI・ロゴ', date: '2023-06-01' },
  { id: 'bunkyocraftfestival2023', title: 'BUNKYO CRAFT FESTIVAL 2023', role: 'ワークショップ講師', date: '2023-11-01' },
  { id: 'pile-extra', title: '個展「Pile EXTRA」', role: '個展', date: '2023-06-01' },
  { id: 'pile', title: 'Pile（タフティングの本）', role: '写真', date: '2022-06-01' },
];

export const usingSample = !(domain && key);
export const getNews = () => (usingSample ? sampleNews : getAll('news', '&orders=-publishedAt'));
export const getProjects = () => (usingSample ? sampleProjects : getAll('projects', '&orders=-date'));

export const fmtDate = (iso) => { const d = new Date(iso); return `${d.getFullYear()}.${d.getMonth() + 1}.${d.getDate()}`; };
export const fmtMonth = (iso) => { const d = new Date(iso); return `${d.toLocaleString('en', { month: 'short' }).toUpperCase()} ${d.getFullYear()}`; };
