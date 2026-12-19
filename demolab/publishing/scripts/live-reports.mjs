import { existsSync, readFileSync, renameSync } from 'node:fs';
import { readFile, realpath, rm, stat } from 'node:fs/promises';
import { isAbsolute, relative, resolve, sep } from 'node:path';
import { fileURLToPath } from 'node:url';

const imageTool = fileURLToPath(new URL('../../tools/report_images.py', import.meta.url));
const hasReportStyles = root => ['article', 'slides'].some(kind => existsSync(resolve(root, 'assets', kind + '.css')));

async function prepareImages(root, source) {
  const child = Bun.spawn(['uv', 'run', '--no-project', imageTool, root], {
    stdin: new Blob([source]), stdout: 'pipe', stderr: 'inherit',
  });
  const html = await new Response(child.stdout).text();
  if (await child.exited !== 0) throw new Error('Report image preparation failed');
  return html;
}

const inside = (root, path) => {
  const rel = relative(root, path);
  return rel === '' || (!isAbsolute(rel) && rel !== '..' && !rel.startsWith(`..${sep}`));
};

function redirectDirectory(req, res, path) {
  res.statusCode = 302;
  res.setHeader('Location', `${path}/${req.url.slice(path.length)}`);
  return res.end();
}

function redirectLegacy(req, res, base, redirects) {
  const path = req.url.split('?')[0];
  const key = path.slice(base.length).replace(/\/$/, '');
  if (!path.startsWith(base) || !Object.hasOwn(redirects, key)) return false;
  res.statusCode = 302;
  res.setHeader('Location', base + redirects[key] + '/' + req.url.slice(path.length));
  res.end();
  return true;
}

// Vite preview otherwise serves directory HTML at a slashless URL, breaking relative assets.
export function previewReports({ base_path, reports, redirects = {} }) {
  const paths = new Set(reports.map(({ id }) => base_path + id));
  return {
    name: 'preview-report-directories',
    configurePreviewServer(server) {
      server.middlewares.use((req, res, next) => {
        const path = req.url.split('?')[0];
        if (redirectLegacy(req, res, base_path, redirects)) return;
        if (!paths.has(path)) return next();
        return redirectDirectory(req, res, path);
      });
    },
  };
}

// Only development uses source paths. Production still exports validated copies.
export function liveReports(stage, base, config) {
  const manifest = resolve(stage, 'live-reports.json');
  if (!existsSync(manifest)) return;
  return liveDirectories(JSON.parse(readFileSync(manifest, 'utf8')), base, base, config && { config, stage });
}

export function liveDirectories(reports, prefix, base, live) {
  return {
    name: 'live-report-directories',
    apply: 'serve',
    configureServer(server) {
      let redirects = live && existsSync(resolve(live.stage, 'catalogue.json'))
        ? JSON.parse(readFileSync(resolve(live.stage, 'catalogue.json'), 'utf8')).redirects ?? {} : {};
      let roots = Object.values(reports);
      // Reuse the exporter's markup until either the source or a figure changes.
      const imageCache = new Map();
      const reportHTML = (root, source) => {
        if (!/<img\b/i.test(source) || !hasReportStyles(root)) return source;
        if (imageCache.get(root)?.source !== source) {
          const result = prepareImages(root, source).catch(error => {
            if (imageCache.get(root)?.result === result) imageCache.delete(root);
            console.error('Serving original report:', error);
            return source;
          });
          imageCache.set(root, { source, result });
        }
        return imageCache.get(root).result;
      };
      const warm = async root => {
        if (!hasReportStyles(root)) return;
        try {
          const path = await realpath(resolve(root, 'index.html'));
          if (!inside(root, path) || !(await stat(path)).isFile()) return;
          const source = await readFile(path, 'utf8');
          if (roots.includes(root) && !imageCache.has(root)) reportHTML(root, source);
        } catch (error) {
          if (error.code !== 'ENOENT') console.error(error);
        }
      };
      roots.forEach(warm);
      server.watcher.add(roots);
      if (live) watchConfig(server, live, base, (updated, catalogue) => {
        redirects = catalogue.redirects;
        imageCache.clear();
        const paths = Object.values(updated);
        server.watcher.add(paths.filter(path => !roots.includes(path)));
        server.watcher.unwatch(roots.filter(path => !paths.includes(path)));
        reports = updated;
        roots = paths;
        roots.forEach(warm);
      });
      const timers = new Map();
      const reload = (file) => {
        const root = roots.find(root => inside(root, resolve(file)));
        if (root) {
          imageCache.delete(root);
          // A plot regeneration often writes several formats in one burst.
          clearTimeout(timers.get(root));
          timers.set(root, setTimeout(() => {
            timers.delete(root);
            warm(root);
          }, 75));
          server.ws.send({ type: 'full-reload', path: '*' });
        }
      };
      server.watcher.on('all', (_event, file) => reload(file));
      server.middlewares.use(async (req, res, next) => {
        const url = (req.url || '').split('?')[0];
        if (redirectLegacy(req, res, base, redirects)) return;
        if (!url.startsWith(prefix)) return next();
        try {
          const parts = decodeURIComponent(url.slice(prefix.length)).split('/');
          const slug = parts.shift();
          if (!Object.hasOwn(reports, slug)) return next();
          const root = reports[slug];
          if (root && parts.length === 0) {
            return redirectDirectory(req, res, url);
          }
          const name = parts.join('/') || 'index.html';
          // Expose the reading surface and optional plotting source, never siblings.
          if (!root || parts.some(p => p === '..' || p === '.' || p.startsWith('.')) ||
              name.includes('\\') || name.includes('\0') ||
              !(name === 'index.html' || name === 'figures.py' || name.startsWith('assets/'))) {
            res.statusCode = 404;
            return res.end('Not found');
          }
          const path = await realpath(resolve(root, name));
          if (!inside(root, path) || !(await stat(path)).isFile()) {
            res.statusCode = 404;
            return res.end('Not found');
          }
          let data = await readFile(path);
          let type = Bun.file(path).type || 'application/octet-stream';
          if (name === 'index.html') {
            const html = await reportHTML(root, data.toString());
            // Vite's reload client is injected only into the development response.
            data = Buffer.from(html.replace(/<\/head>/i,
              `<script type="module" src="${base}@vite/client"></script></head>`));
            type = 'text/html; charset=utf-8';
          } else if (name === 'figures.py') type = 'text/plain; charset=utf-8';
          res.setHeader('Content-Type', type);
          res.setHeader('Cache-Control', 'no-store');
          res.setHeader('X-Content-Type-Options', 'nosniff');
          return res.end(req.method === 'HEAD' ? undefined : data);
        } catch (error) {
          if (!(error instanceof URIError) && !['ENOENT', 'ENOTDIR'].includes(error.code)) console.error(error);
          res.statusCode = error instanceof URIError ? 400 : 404;
          res.end('Not found');
        }
      });
    },
  };
}

// Prepare in isolation so incomplete saves leave the current catalogue and routes intact.
function watchConfig(server, { config, stage }, base, updateRoutes) {
  server.watcher.add(config);
  const manifest = resolve(stage, 'homepage.json');
  const homepage = existsSync(manifest) && JSON.parse(readFileSync(manifest, 'utf8')).root;
  if (homepage) server.watcher.add(resolve(homepage, 'public'));
  let timer;
  let revision = 0;
  let pending = Promise.resolve();
  const refresh = async (version) => {
    if (version !== revision) return;
    const next = resolve(stage, 'refresh');
    await rm(next, { recursive: true, force: true });
    try {
      const child = Bun.spawn(['uv', 'run', '--locked', '--project', '.', 'python',
        'build.py', '--config', config, '--prepare', next, '--live'],
        { stdout: 'ignore', stderr: 'inherit' });
      if (await child.exited !== 0) throw new Error('Invalid publication configuration');
      if (version !== revision) return;
      const catalogue = JSON.parse(readFileSync(resolve(next, 'catalogue.json'), 'utf8'));
      if (catalogue.base_path !== base) throw new Error('Restart dev to change base_path');
      const updated = JSON.parse(readFileSync(resolve(next, 'live-reports.json'), 'utf8'));
      if (homepage && JSON.parse(readFileSync(resolve(next, 'homepage.json'), 'utf8')).root !== homepage)
        throw new Error('Restart dev to change homepage');
      renameSync(resolve(stage, 'public'), resolve(next, 'previous'));
      renameSync(resolve(next, 'public'), resolve(stage, 'public'));
      for (const file of ['catalogue.json', 'live-reports.json']) {
        renameSync(resolve(next, file), resolve(stage, file));
      }
      updateRoutes(updated, catalogue);
      server.ws.send({ type: 'full-reload', path: '*' });
    } finally {
      await rm(next, { recursive: true, force: true });
    }
  };
  server.watcher.on('all', (_event, file) => {
    if (resolve(file) !== config && !(homepage && inside(resolve(homepage, 'public'), resolve(file)))) return;
    clearTimeout(timer);
    const version = ++revision;
    // Serialise saves so only one refresh uses the staging directory at a time.
    timer = setTimeout(() => {
      pending = pending.then(() => refresh(version)).catch(error =>
        console.error('Keeping the previous catalogue:', error.message));
    }, 100);
  });
  server.httpServer?.once('close', () => {
    clearTimeout(timer);
    revision++;
  });
}
