// Builds the shared style guide (www / works / store) into works/public/styleguide/.
// 1. Screenshots every module listed in styleguide/modules.json from the real pages
//    (www: built site in www/dist, works: works/public). store images are captured by hand
//    from store.neutuft.jp and kept in styleguide/img/store-*.png.
// 2. Writes works/public/styleguide/index.html (noindex) with each module's ID, name, purpose and pictures.
// Usage: node styleguide/build.mjs [path to built www dist]   (needs playwright + google-chrome)
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import http from 'node:http';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const reg = JSON.parse(fs.readFileSync(path.join(root, 'styleguide/modules.json'), 'utf8'));
const out = path.join(root, 'works/public/styleguide');
const imgOut = path.join(out, 'img');
fs.mkdirSync(imgOut, { recursive: true });
const sites = { www: path.resolve(process.argv[2] || path.join(root, 'www/dist')), works: path.join(root, 'works/public') };

function serve(dir) {
  const types = { '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.js': 'text/javascript', '.png': 'image/png', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.jpg': 'image/jpeg' };
  const srv = http.createServer((req, res) => {
    let p = decodeURIComponent(req.url.split('?')[0]);
    let f = path.join(dir, p);
    if (fs.existsSync(f) && fs.statSync(f).isDirectory()) f = path.join(f, 'index.html');
    if (!fs.existsSync(f) && fs.existsSync(f + '.html')) f += '.html';
    if (!fs.existsSync(f)) { res.writeHead(404); return res.end(); }
    res.writeHead(200, { 'content-type': types[path.extname(f)] || 'application/octet-stream' });
    fs.createReadStream(f).pipe(res);
  });
  return new Promise(r => srv.listen(0, () => r(srv)));
}

const servers = {};
for (const [k, dir] of Object.entries(sites)) servers[k] = await serve(dir);
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
const ctxPc = await browser.newContext({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 1 });
const ctxSp = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 });
// block anything outside the local servers (maps, video, fonts CDN) so shots are stable
for (const c of [ctxPc, ctxSp]) await c.route('**/*', r => (new URL(r.request().url()).hostname === 'localhost' ? r.continue() : r.abort()));

const shots = {};
for (const m of reg.modules) {
  for (const u of m.use) {
    const name = `${m.id}-${u.site}${u.mobile ? '-sp' : ''}.png`;
    if (u.img) { fs.copyFileSync(path.join(root, 'styleguide/img', u.img), path.join(imgOut, name)); shots[m.id + u.site] = name; continue; }
    if (u.noshot) continue;
    const page = await (u.mobile ? ctxSp : ctxPc).newPage();
    await page.goto(`http://localhost:${servers[u.site].address().port}/${u.page}`, { waitUntil: 'load' });
    await page.addStyleTag({ content: '.site-staging,[class*=staging]{display:none!important} *{animation:none!important;transition:none!important}' });
    const loc = page.locator(u.sel).nth(u.nth || 0);
    if (u.mobile) await loc.evaluate(e => { (e.matches('details') ? e : e.querySelector('details')).open = true; });
    if (u.open === 'dialog') await loc.evaluate(e => { e.show(); e.style.position = 'static'; e.style.margin = '0'; });
    await loc.scrollIntoViewIfNeeded();
    if (u.row) {
      const box = await loc.evaluate(e => { const r = e.getBoundingClientRect(), w = e.closest('.pt-wrap').getBoundingClientRect(); return { x: w.left, y: r.top + scrollY, width: w.width, height: r.height }; });
      await page.screenshot({ path: path.join(imgOut, name), clip: box, fullPage: true });
    } else await loc.screenshot({ path: path.join(imgOut, name) });
    shots[m.id + u.site] = name;
    await page.close();
  }
}
await browser.close();
for (const s of Object.values(servers)) s.close();

const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const siteName = { www: 'www（ワークショップサイト）', works: 'works（事業案内）', store: 'store（Neutuft Store）' };
let toc = '', body = '';
for (const g of reg.groups) {
  const ms = reg.modules.filter(m => m.id.startsWith(g.key + '-'));
  toc += `<li><p>${g.key}　${esc(g.name)}</p><ul>${ms.map(m => `<li><a href="#${m.id}"><b>${m.id}</b>${esc(m.name)}</a></li>`).join('')}</ul></li>`;
  body += `<section class="g" id="g-${g.key}"><h2><span>${g.key}</span>${esc(g.name)}</h2><p class="gn">${esc(g.note)}</p>`;
  for (const m of ms) {
    const tags = [...new Set(m.use.map(u => u.site))].map(s => `<span class="tag">${s}</span>`).join('');
    const pics = m.use.map(u => {
      const f = shots[m.id + u.site];
      const cap = `${siteName[u.site]}${u.mobile ? '・スマホ' : ''}${u.page ? '　' + u.page.replace('.html', '').replace('index', 'トップ') : ''}`;
      return f ? `<figure class="${u.mobile ? 'sp' : ''}"><img src="img/${f}" alt="${esc(m.name)}（${esc(u.site)}）" loading="lazy"><figcaption>${esc(cap)}</figcaption></figure>`
               : `<figure class="none"><p>見本の画像はありません（外部の埋め込み）</p><figcaption>${esc(cap)}</figcaption></figure>`;
    }).join('');
    body += `<article class="m" id="${m.id}"><header><p class="id">${m.id}</p><div><h3>${esc(m.name)}</h3><p>${esc(m.note)}</p><p class="tags">${tags}</p></div></header><div class="pics">${pics}</div></article>`;
  }
  body += '</section>';
}
const today = new Date().toISOString().slice(0, 10);
fs.writeFileSync(path.join(out, 'index.html'), `<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>Neutuft スタイルガイド</title>
<link rel="stylesheet" href="../css/tokens.css">
<style>
  body { margin: 0; background: #f4f1ea; color: #2b2c28; font-family: "EB Garamond", "Shippori Mincho B1", serif; }
  .top, .toc, .g > h2, .gn, .m { max-width: 1200px; margin-left: auto; margin-right: auto; padding-left: 32px; padding-right: 32px; }
  .top { padding-top: 56px; }
  .top h1 { margin: 0 0 12px; font-size: 36px; font-weight: 500; letter-spacing: .04em; }
  .top p { margin: 0 0 8px; font-size: 15px; line-height: 1.9; color: #55574f; max-width: 760px; }
  .top code { font-size: 13px; background: #e9e5da; padding: 1px 4px; }
  .toc > ul { list-style: none; margin: 32px 0 56px; padding: 0; display: grid; gap: 24px; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); }
  .toc p { margin: 0 0 6px; font-size: 12px; letter-spacing: .1em; color: #6b6d66; }
  .toc ul ul { list-style: none; margin: 0; padding: 0; }
  .toc a { display: block; padding: 5px 0; border-top: 1px solid #d8d4c8; color: inherit; text-decoration: none; font-size: 14px; }
  .toc a:hover { color: #42443f; text-decoration: underline; }
  .toc b { display: inline-block; width: 3.4em; font-weight: 500; }
  .g { border-top: 1px solid #2b2c28; padding-bottom: 24px; }
  .g > h2 { margin-top: 48px; margin-bottom: 4px; font-size: 26px; font-weight: 500; }
  .g > h2 span { margin-right: 12px; }
  .gn { margin-top: 0; font-size: 14px; color: #55574f; }
  .m { margin-top: 40px; margin-bottom: 40px; }
  .m header { display: flex; gap: 20px; align-items: flex-start; margin-bottom: 16px; }
  .id { margin: 0; min-width: 4.4em; padding: 6px 10px; background: #42443f; color: #fff; font-size: 20px; letter-spacing: .06em; text-align: center; }
  .m h3 { margin: 2px 0 4px; font-size: 20px; font-weight: 500; }
  .m header p { margin: 0 0 4px; font-size: 14px; line-height: 1.8; }
  .tag { display: inline-block; margin-right: 6px; padding: 0 8px; border: 1px solid #b9b5a8; font-size: 12px; color: #55574f; }
  .pics { display: flex; flex-direction: column; gap: 20px; }
  figure { margin: 0; }
  figure img { display: block; max-width: 100%; height: auto; border: 1px solid #d8d4c8; background: #fff; }
  figure.sp img { max-width: 320px; }
  figure.none p { margin: 0; padding: 24px; border: 1px dashed #b9b5a8; font-size: 13px; color: #6b6d66; }
  figcaption { margin-top: 6px; font-size: 12px; color: #6b6d66; }
  @media (max-width: 640px) { .top, .toc, .g > h2, .gn, .m { padding-left: 20px; padding-right: 20px; } .m header { flex-direction: column; gap: 8px; } }
</style>
</head>
<body>
<div class="top">
  <h1>Neutuft スタイルガイド</h1>
  <p>www（ワークショップサイト）・works（事業案内）・store（Neutuft Store）で使っているモジュールの一覧です。どのモジュールにも、3サイト共通の ID がついています。</p>
  <p>ページの構成を考えるときは、「H-04 ページタイトル → S-02 セクション（見出し左）→ C-07 手順」のように ID で指定してください。同じデザインはサイトが違っても同じ ID です。</p>
  <p>見本は実際のページから撮っています（${today} 時点）。www と works のページの HTML には <code>data-module="C-09"</code> のように同じ ID が入っています。</p>
</div>
<nav class="toc" aria-label="モジュール一覧"><ul>${toc}</ul></nav>
${body}
</body>
</html>
`);
console.log('wrote', path.relative(root, path.join(out, 'index.html')), reg.modules.length, 'modules');
