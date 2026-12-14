// Generates design-system/tokens.css from design-system/tokens.json.
// Olive is the default theme (:root); each theme also has a [data-theme="id"] block so sections can switch back and forth.
import { readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
const root = fileURLToPath(new URL('../design-system/', import.meta.url));
const t = JSON.parse(readFileSync(root + 'tokens.json', 'utf8'));
const [first, ...rest] = t.color.themes.map(th => th.id);
const colorVal = (tok, theme) => (typeof tok.value === 'string' ? tok.value : tok.value[theme] ?? tok.value[first]);
const lines = [`/* ${t.name} — generated from tokens.json */`];
for (const f of t.type.fonts) {
  lines.push(`@font-face { font-family: "${f.family}"; src: url("./fonts/${f.file.split('/').pop()}") format("woff2"); font-weight: ${f.weight}; font-style: ${f.style || 'normal'}; font-display: swap;${f.unicodeRange ? ` unicode-range: ${f.unicodeRange};` : ''} }`);
}
const rootVars = [];
for (const tok of t.color.tokens) rootVars.push(`  --${tok.name}: ${colorVal(tok, first)};`);
for (const [k, v] of Object.entries(t.type.families)) rootVars.push(`  --font-${k}: ${v};`);
for (const [fam, body] of Object.entries(t)) {
  if (['name', 'version', 'color', 'type'].includes(fam) || !body?.tokens) continue;
  for (const tok of body.tokens) rootVars.push(`  --${tok.name}: ${tok.value};`);
}
lines.push(':root {', ...rootVars, '}');
for (const th of [first, ...rest]) {
  lines.push(`[data-theme="${th}"] {`, ...t.color.tokens.map(tok => `  --${tok.name}: ${colorVal(tok, th)};`), '}');
}
writeFileSync(root + 'tokens.css', lines.join('\n') + '\n');
console.log('tokens.css written');
