import { readFile } from 'node:fs/promises';
import { previewReports } from './live-reports.mjs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const project = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const args = process.argv.slice(2);
const mode = args.shift();
let selected: string | undefined;
let port: number | undefined;
let noBuild = false;
for (let index = 0; index < args.length; index++) {
  const flag = args[index];
  if (flag === '--config' && args[index + 1]) selected = resolve(args[++index]);
  else if (flag === '--port' && args[index + 1]) port = Number(args[++index]);
  else if (flag === '--no-build') noBuild = true;
  else throw new Error(`Unknown or incomplete option: ${flag}`);
}
if (!['build', 'dev', 'preview'].includes(mode || '')) throw new Error('Use build, dev or preview.');
if (port !== undefined && (!Number.isInteger(port) || port < 1 || port > 65535)) throw new Error('Invalid port.');
if (noBuild && mode !== 'preview') throw new Error('--no-build is only available for preview.');

const python = ['uv', 'run', '--locked', '--project', project, 'python', join(project, 'build.py')];
if (selected) python.push('--config', selected);
async function run(command: string[], capture = false): Promise<string> {
  const child = Bun.spawn(command, { cwd: project, stdin: 'inherit', stdout: capture ? 'pipe' : 'inherit', stderr: 'inherit' });
  const output = capture ? await new Response(child.stdout).text() : '';
  if (await child.exited !== 0) throw new Error(`Command failed: ${command.join(' ')}`);
  return output;
}

if (mode === 'build') {
  await run(python);
} else {
  const options = JSON.parse(await run([...python, '--describe'], true));
  const config: string = options.config_file;
  if (mode === 'preview') {
    if (!noBuild) await run(python);
    const metadata = JSON.parse(await readFile(join(options.output_dir, 'publication.json'), 'utf8'));
    if (metadata.schema !== 'pinglab.publication/v1' || metadata.base_path !== options.base_path) {
      throw new Error('Build the publication for this configuration before previewing.');
    }
    // Astro strips user preview plugins, so run Vite directly for directory redirects.
    const { preview } = await import('vite');
    const server = await preview({
      configFile: false, root: project, base: metadata.base_path, appType: 'mpa',
      build: { outDir: options.output_dir }, plugins: [previewReports(metadata)],
      preview: { host: '127.0.0.1', port: port ?? options.preview_port, strictPort: true },
    });
    server.printUrls();
  } else {
    const stage = join(dirname(config), '.build', 'dev');
    await run([...python, '--prepare', stage, '--live'], true);
    const child = Bun.spawn(['bun', '--bun', join(project, 'node_modules/astro/bin/astro.mjs'), 'dev', '--port', String(port ?? options.preview_port), '--ignore-lock'], {
      cwd: project, stdin: 'inherit', stdout: 'inherit', stderr: 'inherit',
      env: { ...process.env, PUBLICATION_STAGE: stage, PUBLICATION_CONFIG: config, ASTRO_TELEMETRY_DISABLED: '1' },
    });
    const stop = () => child.kill('SIGTERM');
    process.on('SIGINT', stop);
    process.on('SIGTERM', stop);
    const code = await child.exited;
    if (code !== 0 && code !== 143) process.exitCode = code;
    process.off('SIGINT', stop);
    process.off('SIGTERM', stop);
  }
}
