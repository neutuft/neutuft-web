// sitemap.xml：公開ページとおしらせ詳細（/preview と 404 は除く）
import { getNews, isoDate } from '../lib/cms.js';
const SITE = 'https://www.neutuft.jp';
const pages = ['/', '/workshop', '/guide', '/tufting', '/tufting/basics', '/tufting/tools', '/tufting/frame', '/tufting/other', '/tufting/gun', '/tufting/yarn', '/news', '/about', '/legal/tradelaw', '/legal/sitepolicy'];
export async function GET() {
  const news = await getNews();
  const urls = [...pages.map((p) => ({ loc: SITE + p })), ...news.map((n) => ({ loc: `${SITE}/news/${n.id}`, lastmod: (n.updatedAt || n.publishedAt) ? isoDate(n.updatedAt || n.publishedAt) : '' }))];
  const body = `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${urls.map((u) => `  <url><loc>${u.loc}</loc>${u.lastmod ? `<lastmod>${u.lastmod}</lastmod>` : ''}</url>`).join('\n')}\n</urlset>\n`;
  return new Response(body, { headers: { 'Content-Type': 'application/xml' } });
}
