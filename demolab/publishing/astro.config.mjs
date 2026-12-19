import { defineConfig } from 'astro/config';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { liveReports } from './scripts/live-reports.mjs';

const stage = process.env.PUBLICATION_STAGE;
if (!stage) throw new Error('Use bun run dev, bun run build or bun run preview to prepare demolab.yaml first.');
const catalogue = JSON.parse(readFileSync(join(stage, 'catalogue.json'), 'utf8'));

const { root } = JSON.parse(readFileSync(join(stage, 'homepage.json'), 'utf8'));

export default defineConfig({
  output: 'static',
  devToolbar: { enabled: false },
  base: catalogue.base_path,
  site: catalogue.custom_domain ? `https://${catalogue.custom_domain}` : undefined,
  publicDir: join(stage, 'public'),
  outDir: join(stage, 'site'),
  build: { inlineStylesheets: 'always' },
  server: { host: '127.0.0.1', port: catalogue.preview_port },
  vite: {
    resolve: { alias: { 'publication-homepage': join(root, 'index.astro') }, dedupe: ['astro'] },
    plugins: [liveReports(stage, catalogue.base_path, process.env.PUBLICATION_CONFIG)],
    server: { strictPort: true, fs: { allow: [import.meta.dirname, root] } },
  },
});
