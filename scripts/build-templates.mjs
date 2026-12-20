// Writes the token block of the layout templates (slides and A4) from design-system/tokens.json and templates/tokens.json.
// Only the part between the "tokens:start" and "tokens:end" markers in each file is replaced; the rest is hand-written CSS that reads var(--…).
// Not part of the site build: the templates are not deployed. Run `npm run templates`; `npm run templates -- --check` exits 1 if a file is out of date.
import { readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
const repo = fileURLToPath(new URL('../', import.meta.url));
const ds = JSON.parse(readFileSync(repo + 'design-system/tokens.json', 'utf8'));
const tp = JSON.parse(readFileSync(repo + 'templates/tokens.json', 'utf8'));
const check = process.argv.includes('--check');

const colorTok = name => {
  const tok = ds.color.tokens.find(t => t.name === name);
  if (!tok) throw new Error(`design-system/tokens.json に色 ${name} がありません`);
  return tok;
};
const colorVal = (name, theme) => {
  const v = colorTok(name).value;
  if (typeof v === 'string') return v;
  if (!(theme in v)) throw new Error(`色 ${name} にテーマ ${theme} の値がありません`);
  return v[theme];
};
const pick = path => path.split('.').reduce((o, k) => o?.[k], ds);
const fontVal = f => (f.from ? pick(f.from) : f.value);

// "canvas.width - 2 * margin" のような式を、同じ単位どうしで計算する
const num = s => { const m = /^(-?[\d.]+)([a-z%]*)$/.exec(s); if (!m) throw new Error(`数値にできません: ${s}`); return [Number(m[1]), m[2]]; };
const derive = (target, expr) => {
  const get = ref => (ref.startsWith('canvas.') ? target.canvas[ref.slice(7)] : target.tokens.find(t => t.name === ref)?.value);
  const m = /^([\w.-]+) - 2 \* ([\w.-]+)$/.exec(expr);
  if (!m) throw new Error(`式を読めません: ${expr}`);
  const [a, ua] = num(get(m[1])); const [b, ub] = num(get(m[2]));
  if (ua !== ub) throw new Error(`単位が違います: ${expr}`);
  return `${+(a - 2 * b).toFixed(3)}${ua}`;
};

const block = target => {
  const { color, font } = tp;
  const L = [];
  const head = `/* tokens:start — scripts/build-templates.mjs が design-system/tokens.json と templates/tokens.json から書き出す。この区間は手で直さない */`;
  const rootVars = [];
  if (target.rootTheme) for (const n of color.perTheme) rootVars.push(`  --${n}: ${colorVal(n, target.rootTheme)};`);
  for (const n of color.shared) rootVars.push(`  --${n}: ${colorVal(n, color.themes[0])};`);
  for (const [k, f] of Object.entries(font)) rootVars.push(`  --font-${k}: ${fontVal(f)};`);
  for (const t of target.tokens) rootVars.push(`  --${t.name}: ${t.value};`);
  for (const d of target.derived || []) rootVars.push(`  --${d.name}: ${derive(target, d.expr)};`);
  L.push(head, ':root {', ...rootVars, '}');
  for (const th of color.themes) {
    L.push(`.${target.themeClass}${th} {`, ...color.perTheme.map(n => `  --${n}: ${colorVal(n, th)};`), '}');
  }
  if (target.print) {
    L.push('@media print {', '  .sheet {', ...Object.entries(target.print.values).map(([k, v]) => `    --${k}: ${v};`), '  }', '}');
  }
  L.push('/* tokens:end */');
  return L.join('\n');
};

let stale = 0;
for (const key of ['slide', 'a4']) {
  const target = tp[key];
  const path = repo + target.file;
  const src = readFileSync(path, 'utf8');
  const re = /\/\* tokens:start[\s\S]*?\/\* tokens:end \*\//;
  if (!re.test(src)) throw new Error(`${target.file} に tokens:start / tokens:end の印がありません`);
  const out = src.replace(re, block(target));
  if (out === src) { console.log(`${target.file}: 変更なし`); continue; }
  if (check) { console.log(`${target.file}: トークンと食い違っています（npm run templates で直る）`); stale++; continue; }
  writeFileSync(path, out);
  console.log(`${target.file}: 書き出しました`);
}
if (stale) process.exit(1);
