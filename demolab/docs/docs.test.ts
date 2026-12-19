import { expect, test } from 'bun:test';
import { readdir } from 'node:fs/promises';

const home = await Bun.file('dist/index.html').text();
const routes = {
  'python-experiment': 'python-experiment',
  'html-homepage': 'homepage',
  'html-animation': 'animation',
  'html-article': 'article',
  'html-slides': 'slides',
  'matplotlib-figures': 'matplotlib',
};

test('the catalogue links each template to its example and guide', async () => {
  const dirs = await readdir('../templates', { withFileTypes: true });
  const names = dirs.filter(d => d.isDirectory() && !d.name.startsWith('.')).map(d => d.name).sort();
  expect(Object.keys(routes).sort()).toEqual(names);
  expect(home).toContain('href="/design/base.css"');
  expect(home).not.toMatch(/<(iframe|pre|code)\b/);
  const articles = [...home.matchAll(/<article id="([^"]+)"[^>]*>([\s\S]*?)<\/article>/g)];
  expect(articles.map(match => match[1])).toEqual(Object.keys(routes));
  expect(home.match(/<button\b/g)).toHaveLength(names.length + 1);
  for (const [, name, card] of articles) {
    const slug = routes[name as keyof typeof routes];
    expect(card).toContain(`href="/${slug}/"`);
    expect(card).toContain(`href="/${slug}.txt"`);
    expect(card).toContain(`aria-label="Copy prompt for ${name}"`);
    const preview = card.match(/<img src="([^"]+)"/)?.[1];
    expect(preview).toBeDefined();
    expect(Bun.file('dist' + preview).size).toBeGreaterThan(0);
    expect(await Bun.file(`dist/${slug}.txt`).text()).toBe(await Bun.file(`../templates/${name}/README.md`).text());
  }
});

for (const [slug, format] of Object.entries({
  animation: 'slides', article: 'article', slides: 'slides', matplotlib: 'slides', 'python-experiment': 'article',
})) {
  test(`${slug} links to a portable export`, async () => {
    const dir = `dist/${slug}`;
    expect((await readdir(dir)).sort()).toEqual(['assets', 'index.html']);
    const html = await Bun.file(`${dir}/index.html`).text();
    expect(html).not.toContain('@vite/client');
    expect(await Bun.file(`${dir}/assets/${format}.css`).exists()).toBe(true);
  });
}

test('the starter links to five examples and its authoring guide', async () => {
  const page = await Bun.file('dist/homepage/index.html').text();
  expect(page).toContain('Mira Chen · Westmere Institute of Neuroscience');
  expect(page).toContain('href="mailto:mira@example.org"');
  expect(page).not.toMatch(/<(svg|img|canvas|video)\b/);
  for (const slug of Object.values(routes).filter(slug => slug !== 'homepage')) {
    expect(page).toContain(`href="../${slug}/"`);
  }
  expect(page).toContain('href="guide/"');
  for (const file of ['assets/base.css', 'assets/tokens.css', 'favicon.svg', 'guide/index.html'])
    expect(await Bun.file('dist/homepage/' + file).exists()).toBe(true);
});

test('each plotting recipe ships code and three renderings', async () => {
  const page = await Bun.file('dist/matplotlib/index.html').text();
  const names = [...page.matchAll(/data-source="(\w+)"/g)].map(m => m[1]);
  expect(new Set(names).size).toBe(12);
  for (const name of names) {
    for (const ext of ['svg', 'pdf', 'png']) {
      const file = `assets/figures/${name}.${ext}`;
      expect(page).toContain(`href="${file}"`);
      expect(Bun.file('dist/matplotlib/' + file).size).toBeGreaterThan(0);
    }
    expect(await Bun.file(`dist/matplotlib/assets/source/${name}.txt`).text()).toContain(`def ${name}(`);
  }
});

test('tutorial downloads match the runnable files', async () => {
  for (const key of ['recipe', 'compute', 'analyse', 'test', 'figures']) {
    const folder = key === 'figures' ? 'report' : 'code';
    expect(await Bun.file(`dist/python-experiment/assets/source/${key}.txt`).text())
      .toBe(await Bun.file(`../templates/python-experiment/example/${folder}/${key}.py`).text());
  }
});

const source = await Bun.file('dist/animation/assets/geometry.js').text();
const model = new Function(source + '\nreturn geometry;')();

test('the animation guide goes directly from its title to eleven scenes', async () => {
  const page = await Bun.file('dist/animation/index.html').text();
  expect(page.match(/<section class="slide/g)).toHaveLength(12);
  expect(page.match(/<canvas aria-label=/g)).toHaveLength(11);
  expect(page).not.toContain('data-title-toc');
  expect(page).toContain('id="gyre"');
});

test('the guides agree on timing, phase and circular motion', () => {
  expect(model.ease(.25)).toBeCloseTo(.15625);
  expect(model.wave(.5, 0)).toBeCloseTo(1);
  expect(model.wave(.5, .5)).toBeCloseTo(-1);
  let [x, y] = [1, 0];
  for (let i = 1; i <= 160; i++) {
    [x, y] = model.step(model.rotation, x, y, 0, model.turn / 160);
    const [u, v] = model.circle(i * model.turn / 160);
    expect(x).toBeCloseTo(u, 6);
    expect(y).toBeCloseTo(v, 6);
  }
});

for (const moving of [false, true]) {
  test((moving ? 'changing' : 'steady') + ' flow stays in bounds and converges at half steps', () => {
    const { points, count, frames, duration } = model.sample(moving);
    const field = (x: number, y: number, t: number) => model.flow(x, y, t, moving);
    const h = duration / frames / 2;
    let worst = 0;
    for (let i = 0; i < count; i++) {
      let x = points[2*i], y = points[2*i+1];
      for (let j = 1; j <= frames; j++) {
        [x, y] = model.step(field, x, y, (2*j-2)*h, h);
        [x, y] = model.step(field, x, y, (2*j-1)*h, h);
        const k = 2*(j*count+i);
        const u = points[k], v = points[k+1];
        if (!(u >= 0 && u <= 2 && v >= 0 && v <= 1)) throw Error('Tracer escaped at sample ' + k);
        worst = Math.max(worst, Math.hypot(u-x, v-y));
      }
    }
    expect(worst * 430).toBeLessThan(.05); // Canvas pixels at the displayed scale.
  });
}
