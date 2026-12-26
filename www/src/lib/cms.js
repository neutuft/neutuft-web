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

export const usingSample = !(domain && key);
// `date` (表示する日付) overrides publishedAt when set, so imported old posts keep their original dates.
export const getNews = async () => {
  const items = usingSample ? sampleNews : await getAll('news');
  return items
    .map((n) => ({ ...n, publishedAt: n.date || n.publishedAt }))
    .sort((a, b) => (a.publishedAt < b.publishedAt ? 1 : -1));
};

// microCMS の日時は UTC（例：2027-01-01 0:00 JST は 2026-12-31T15:00:00Z）。ビルドは UTC で動くので、日本時間に直してから日付にする（Hisato 2026-12-26 12:44）
const jstParts = (iso) => Object.fromEntries(new Intl.DateTimeFormat('en-US', { timeZone: 'Asia/Tokyo', year: 'numeric', month: 'numeric', day: 'numeric' }).formatToParts(new Date(iso)).map((x) => [x.type, x.value]));
export const fmtDate = (iso) => { const d = jstParts(iso); return `${d.year}.${d.month}.${d.day}`; };
// <time datetime> 用の YYYY-MM-DD（日本時間）
export const isoDate = (iso) => { const d = jstParts(iso); return `${d.year}-${d.month.padStart(2, '0')}-${d.day.padStart(2, '0')}`; };
