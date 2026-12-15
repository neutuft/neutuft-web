// C-41 の本文を S-02 の行に分ける：最上位の h3.nt-subhead（C-04）を左カラムの見出しにし、
// 続く内容を右カラムに入れる。最初の小見出しより前の内容は、本文幅のまま先頭に置く。
const VOID = new Set(['area','base','br','col','embed','hr','img','input','link','meta','source','track','wbr']);
export function splitBySubheads(html) {
  const tagRe = /<\/?([a-zA-Z][\w-]*)\b[^>]*?(\/?)>/g;
  let depth = 0, m, parts = [], last = 0, inHead = null;
  while ((m = tagRe.exec(html))) {
    const [tag, name, selfClose] = m; const lower = name.toLowerCase();
    const closing = tag.startsWith('</');
    if (!closing && depth === 0 && lower === 'h3' && /class="[^"]*nt-subhead/.test(tag)) {
      parts.push({ type: 'body', html: html.slice(last, m.index) });
      const end = html.indexOf('</h3>', m.index);
      const inner = html.slice(m.index + tag.length, end);
      const idm = tag.match(/\sid="([^"]+)"/);
      parts.push({ type: 'head', html: inner, id: idm ? idm[1] : null });
      tagRe.lastIndex = end + 5; last = end + 5; continue;
    }
    if (VOID.has(lower) || selfClose) continue;
    depth += closing ? -1 : 1;
  }
  parts.push({ type: 'body', html: html.slice(last) });
  const intro = parts[0].html.trim();
  const rows = [];
  for (let i = 1; i < parts.length; i += 2) rows.push({ head: parts[i].html, id: parts[i].id, body: parts[i + 1].html });
  return { intro, rows };
}
