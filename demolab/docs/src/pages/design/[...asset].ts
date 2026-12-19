import type { APIRoute } from 'astro';
import { readdir } from 'node:fs/promises';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = fileURLToPath(new URL('../../../../design/assets/', import.meta.url));

export async function getStaticPaths() {
  const fonts = await readdir(join(root, 'fonts'));
  return ['base.css', 'favicon.svg', ...fonts.map(name => `fonts/${name}`)].map(asset => ({
    params: { asset }, props: { path: join(root, asset) },
  }));
}

export const GET: APIRoute = ({ props }) => new Response(Bun.file(props.path));
