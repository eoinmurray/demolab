import type { APIRoute } from 'astro';
import { templates } from '../templates';

export function getStaticPaths() {
  return templates.map(({ slug, guide }) => ({
    params: { name: slug }, props: { guide },
  }));
}

export const GET: APIRoute = ({ props }) =>
  new Response(props.guide, { headers: { 'Content-Type': 'text/plain; charset=utf-8' } });
