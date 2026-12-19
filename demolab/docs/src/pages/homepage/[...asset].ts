import type { APIRoute } from 'astro';
import { readdir } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import { join } from 'node:path';

const root = fileURLToPath(new URL('../../../../templates/html-homepage/starter/public/', import.meta.url));

export async function getStaticPaths() {
  const files = await readdir(root, { recursive: true, withFileTypes: true });
  return files.filter(file => file.isFile()).map(file => {
    const path = join(file.parentPath, file.name);
    return { params: { asset: path.slice(root.length) }, props: { path } };
  });
}

export const GET: APIRoute = ({ props }) => new Response(Bun.file(props.path));
