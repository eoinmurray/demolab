import { afterEach, expect, test } from 'bun:test';
import { mkdtemp, mkdir, writeFile, rm, symlink, realpath } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { createServer } from 'node:http';
import { EventEmitter } from 'node:events';
import { liveReports, previewReports } from './live-reports.mjs';

const cleanups: (() => Promise<unknown>)[] = [];
afterEach(async () => { for (const cleanup of cleanups.splice(0).reverse()) await cleanup(); });

test('static preview redirects only selected directories and preserves the query', () => {
  let handle: any;
  previewReports({ base_path: '/pinglab/', reports: [{ id: 'fixture' }] })
    .configurePreviewServer({ middlewares: { use(fn: any) { handle = fn; } } });
  const res = {
    statusCode: 0,
    setHeader(name: string, value: string) { expect([name, value]).toEqual(['Location', '/pinglab/fixture/?slide=2']); },
    end() { return 'redirect'; },
  };
  expect(handle({ url: '/pinglab/fixture?slide=2' }, res)).toBe('redirect');
  expect(res.statusCode).toBe(302);
  for (const url of ['/fixture', '/pinglab/fixture/', '/pinglab/fixture/assets/style.css', '/pinglab/draft']) {
    expect(handle({ url }, res, () => 'next')).toBe('next');
  }
});

test('live report routes read edits, reload clients and contain source access under a Pages prefix', async () => {
  const root = await realpath(await mkdtemp(join(tmpdir(), 'live-reports-')));
  cleanups.push(() => rm(root, { recursive: true, force: true }));
  const report = join(root, 'report');
  await mkdir(join(report, 'assets'), { recursive: true });
  await writeFile(join(root, 'private.txt'), 'private evidence');
  await writeFile(join(report, 'index.html'), '<html><head></head><body>First</body></html>');
  await writeFile(join(report, 'assets/style.css'), 'body{color:black}');
  await writeFile(join(report, 'figures.py'), 'print("source")');
  await writeFile(join(root, 'live-reports.json'), JSON.stringify({ fixture: report }));
  await symlink(join(root, 'private.txt'), join(report, 'assets/leak.txt'));
  const watcher = new EventEmitter() as EventEmitter & { add: (paths: string[]) => void };
  watcher.add = paths => expect(paths).toEqual([report]);
  const reloads: unknown[] = [];
  let middleware: any;
  liveReports(root, '/pinglab/').configureServer({ watcher, ws: { send: (msg: unknown) => reloads.push(msg) },
    middlewares: { use: (fn: any) => { middleware = fn; } } });
  const server = createServer((req, res) => middleware(req, res, () => { res.statusCode = 404; res.end(); }));
  await new Promise<void>(resolve => server.listen(0, '127.0.0.1', resolve));
  cleanups.push(() => new Promise(resolve => server.close(resolve)));
  const base = `http://127.0.0.1:${(server.address() as any).port}/pinglab/fixture/`;
  const redirect = await fetch(base.slice(0, -1) + '?slide=2', { redirect: 'manual' });
  expect(redirect.status).toBe(302);
  expect(redirect.headers.get('location')).toBe('/pinglab/fixture/?slide=2');
  const response = await fetch(base);
  expect(response.headers.get('cache-control')).toBe('no-store');
  expect(await response.text()).toContain('/pinglab/@vite/client');
  await writeFile(join(report, 'index.html'), '<head></head><body>Edited</body>');
  expect(await (await fetch(base)).text()).toContain('Edited');
  await writeFile(join(report, 'assets/style.css'), 'body{color:blue}');
  expect(await (await fetch(`${base}assets/style.css`)).text()).toContain('blue');
  watcher.emit('all', 'change', join(report, 'index.html'));
  expect(reloads).toEqual([{ type: 'full-reload', path: '*' }]);
  expect((await fetch(`${base}figures.py`)).headers.get('content-type')).toContain('text/plain');
  for (const path of ['assets/leak.txt', 'assets/%2e%2e%2f%2e%2e%2fprivate.txt', 'secret.txt', 'assets/%5c..%5cprivate.txt']) {
    expect((await fetch(`${base}${path}`)).status).toBe(404);
  }
  expect((await fetch(`${base}assets/%ZZ`)).status).toBe(400);
});

test('legacy redirects preserve the base path and query in preview', () => {
  let handle: any;
  previewReports({ base_path: '/lab/', reports: [], redirects: { 'notes/fyp': 'exp184' } })
    .configurePreviewServer({ middlewares: { use(fn: any) { handle = fn; } } });
  const res = {
    statusCode: 0,
    setHeader(name: string, value: string) { expect([name, value]).toEqual(['Location', '/lab/exp184/?ref=old']); },
    end() {},
  };
  handle({ url: '/lab/notes/fyp/?ref=old' }, res);
  expect(res.statusCode).toBe(302);
});

test('saving the YAML replaces catalogue data and live report watches together', async () => {
  const stage = await realpath(await mkdtemp(join(tmpdir(), 'catalogue-')));
  cleanups.push(() => rm(stage, { recursive: true, force: true }));
  const config = join(stage, 'custom.yaml');
  const old = join(stage, 'old');
  const report = join(stage, 'new');
  await mkdir(join(stage, 'public'));
  await mkdir(report);
  await writeFile(join(report, 'index.html'), '<title>New report</title>');
  await writeFile(join(stage, 'live-reports.json'), JSON.stringify({ old }));
  await writeFile(config, 'schema_version: 1\nreports: []');
  const watched = new Set<string>();
  const watcher = Object.assign(new EventEmitter(), {
    add(paths: string | string[]) { for (const path of [paths].flat()) watched.add(path); },
    unwatch(paths: string[]) { for (const path of paths) watched.delete(path); },
  });
  const reloads: unknown[] = [];
  const ready = Promise.withResolvers<void>();
  liveReports(stage, '/', config).configureServer({
    watcher, middlewares: { use() {} },
    ws: { send(msg: unknown) { reloads.push(msg); ready.resolve(); } },
  });
  expect(watched.has(config)).toBe(true);
  await writeFile(config, 'schema_version: 1\nreports:\n  - {id: new, path: new, format: article, publish: true}\n');
  watcher.emit('all', 'unlink', config);
  watcher.emit('all', 'add', config);
  await ready.promise;
  expect(watched).toEqual(new Set([config, report]));
  expect(await Bun.file(join(stage, 'live-reports.json')).json()).toEqual({ new: report });
  const catalogue = await Bun.file(join(stage, 'catalogue.json')).json();
  expect(catalogue.reports[0].title).toBe('New report');
  expect(await Bun.file(join(stage, 'public/publication.json')).json()).toEqual(catalogue);
  watcher.emit('all', 'change', join(old, 'index.html'));
  expect(reloads).toHaveLength(1);
  watcher.emit('all', 'change', join(report, 'index.html'));
  expect(reloads).toHaveLength(2);
});

test.each(['article', 'slides'])('%s preview uses export sizing and invalidates it on figure edits', async kind => {
  const root = await realpath(await mkdtemp(join(tmpdir(), 'article-images-')));
  cleanups.push(() => rm(root, { recursive: true, force: true }));
  const report = join(root, 'report');
  await mkdir(join(report, 'assets/figures'), { recursive: true });
  await writeFile(join(root, 'live-reports.json'), JSON.stringify({ fixture: report }));
  await writeFile(join(report, 'assets', kind + '.css'), '');
  const source = '<head></head><img src="assets/figures/a.svg" alt="Plot">';
  await writeFile(join(report, 'index.html'), source);
  const figure = join(report, 'assets/figures/a.svg');
  await writeFile(figure, '<svg viewBox="0 0 640 480"/>');
  const watcher = Object.assign(new EventEmitter(), { add() {} });
  let middleware: any;
  liveReports(root, '/').configureServer({
    watcher, middlewares: { use(fn: any) { middleware = fn; } }, ws: { send() {} },
  });
  const read = () => middleware({ url: '/fixture/' }, {
    setHeader() {}, end(data: Buffer) { return data.toString(); },
  });
  const first = await read();
  expect(first).toContain('loading="lazy"');
  expect(first).toContain('width="640" height="480"');
  expect(await read()).toBe(first);
  await writeFile(figure, '<svg width="200" height="100"/>');
  watcher.emit('all', 'change', figure);
  expect(await read()).toContain('width="200" height="100"');
  expect(await Bun.file(join(report, 'index.html')).text()).toBe(source);
});
