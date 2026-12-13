// Copies the design system into www/public/ds so the site serves it as static files.
import { cpSync, mkdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
const ds = fileURLToPath(new URL('../design-system/', import.meta.url));
const out = fileURLToPath(new URL('../www/public/ds/', import.meta.url));
mkdirSync(out, { recursive: true });
for (const f of ['tokens.css', 'bundle.css']) cpSync(ds + f, out + f);
for (const d of ['fonts', 'logos', 'licenses']) cpSync(ds + d, out + d, { recursive: true });
console.log('design system copied to www/public/ds');
