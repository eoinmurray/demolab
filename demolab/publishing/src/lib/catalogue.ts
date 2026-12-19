import { readFileSync } from 'node:fs';
import { join } from 'node:path';

export function getCatalogue() {
  const stage = process.env.PUBLICATION_STAGE;
  if (!stage) throw new Error('Publication data has not been prepared. Run bun run dev or bun run build.');
  return JSON.parse(readFileSync(join(stage, 'catalogue.json'), 'utf8'));
}
