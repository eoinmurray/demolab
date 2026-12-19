const guides = import.meta.glob<string>('../../templates/*/README.md', {
  eager: true, query: '?raw', import: 'default',
});

// List known templates in display order, followed by new guides alphabetically.
const routes: Record<string, string> = {
  'python-experiment': 'python-experiment',
  'html-homepage': 'homepage',
  'html-animation': 'animation',
  'html-article': 'article',
  'html-slides': 'slides',
  'matplotlib-figures': 'matplotlib',
};
const order = new Map(Object.keys(routes).map((name, index) => [name, index]));

export const templates = Object.keys(guides).map(path => {
  const name = path.split('/').at(-2)!;
  const slug = routes[name] ?? name;
  return { name, slug, href: routes[name] ? `/${slug}/` : `/${slug}.txt`, guide: guides[path] };
}).sort((a, b) =>
  (order.get(a.name) ?? order.size) - (order.get(b.name) ?? order.size)
  || a.name.localeCompare(b.name));
