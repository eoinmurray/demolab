import { defineConfig } from 'astro/config';
import { fileURLToPath } from 'node:url';
import { join } from 'node:path';
import { liveDirectories } from '../publishing/scripts/live-reports.mjs';

const demolab = fileURLToPath(new URL('../', import.meta.url));
const examples = {
  animation: join(demolab, 'templates/html-animation/example'),
  article: join(demolab, 'templates/html-article/example'),
  slides: join(demolab, 'templates/html-slides/example'),
  matplotlib: join(demolab, 'templates/matplotlib-figures/example'),
  'python-experiment': join(demolab, 'templates/python-experiment/example/report'),
};

export default defineConfig({
  output: 'static',
  devToolbar: { enabled: false },
  server: { host: '127.0.0.1', port: 3009 },
  vite: {
    plugins: [liveDirectories(examples, '/', '/')],
    server: { strictPort: true },
    preview: { strictPort: true },
  },
  integrations: [{
    name: 'portable-examples',
    hooks: {
      'astro:build:done': async ({ dir }) => {
        for (const [slug, source] of Object.entries(examples)) {
          const child = Bun.spawn([
            'uv', 'run', '--no-project', join(demolab, 'tools/export_report.py'),
            source, '--out', join(fileURLToPath(dir), slug),
          ], { stdout: 'inherit', stderr: 'inherit' });
          if (await child.exited !== 0) throw new Error(`Could not export ${slug}`);
        }
      },
    },
  }],
});
