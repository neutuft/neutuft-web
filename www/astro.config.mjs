import { defineConfig } from 'astro/config';

export default defineConfig({
  site: 'https://www.neutuft.jp',
  trailingSlash: 'never',
  build: { format: 'file' },
});
