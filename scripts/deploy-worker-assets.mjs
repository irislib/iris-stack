import { cp, mkdir, readFile, rm, writeFile } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import path from 'node:path';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const repoRoot = path.resolve(__dirname, '..');

function takeValue(args, option) {
  const value = args.shift();
  if (!value || value.startsWith('--')) {
    throw new Error(`Missing value for ${option}`);
  }
  return value;
}

export function parseArgs(argv) {
  const options = {
    routes: [],
    domains: [],
    wranglerVersion: '4.112.0',
  };
  const args = [...argv];

  while (args.length > 0) {
    const arg = args.shift();
    if (arg === '--script') {
      options.script = takeValue(args, arg);
      continue;
    }
    if (arg === '--assets') {
      options.assets = takeValue(args, arg);
      continue;
    }
    if (arg === '--subpath') {
      options.subpath = takeValue(args, arg).replace(/^\/+|\/+$/g, '');
      continue;
    }
    if (arg === '--name') {
      options.name = takeValue(args, arg);
      continue;
    }
    if (arg === '--compatibility-date') {
      options.compatibilityDate = takeValue(args, arg);
      continue;
    }
    if (arg === '--wrangler-version') {
      options.wranglerVersion = takeValue(args, arg);
      continue;
    }
    if (arg === '--route') {
      options.routes.push(takeValue(args, arg));
      continue;
    }
    if (arg === '--domain') {
      options.domains.push(takeValue(args, arg));
      continue;
    }
    throw new Error(`Unknown argument: ${arg}`);
  }

  for (const [key, option] of [
    ['script', '--script'],
    ['assets', '--assets'],
    ['name', '--name'],
    ['compatibilityDate', '--compatibility-date'],
  ]) {
    if (!options[key]) {
      throw new Error(`Missing required option: ${option}`);
    }
  }

  return options;
}

export function configFor(options) {
  return {
    name: options.name,
    compatibility_date: options.compatibilityDate,
    main: path.relative(repoRoot, path.resolve(repoRoot, options.script)),
    assets: {
      directory: path.relative(repoRoot, path.resolve(repoRoot, options.assets)),
      binding: 'ASSETS',
    },
  };
}

export async function stageSubpathAssets(distDir, subpath, stageDir) {
  const sourceDir = path.join(distDir, subpath);
  await mkdir(stageDir, { recursive: true });
  await cp(sourceDir, stageDir, { recursive: true });
  for (const shared of ['assets', 'favicon.svg', 'fonts']) {
    const sharedPath = path.join(distDir, shared);
    if (existsSync(sharedPath)) {
      await cp(sharedPath, path.join(stageDir, shared), { recursive: true });
    }
  }
  const indexPath = path.join(stageDir, 'index.html');
  if (existsSync(indexPath)) {
    const html = await readFile(indexPath, 'utf8');
    await writeFile(
      indexPath,
      html.replaceAll('../assets/', './assets/').replaceAll('../favicon.svg', './favicon.svg'),
    );
  }
}

export function wranglerCommandFor(options, configPath) {
  const command = [
    'exec',
    'wrangler',
    'deploy',
    '--config',
    configPath,
    '--keep-vars',
  ];
  for (const route of options.routes) {
    command.push('--route', route);
  }
  for (const domain of options.domains) {
    command.push('--domain', domain);
  }
  return ['pnpm', ...command];
}

function run(command, args, cwd) {
  console.log(`$ ${[command, ...args].join(' ')}`);
  return new Promise((resolve, reject) => {
    const child = spawn(command, args, { cwd, stdio: 'inherit' });
    child.on('error', reject);
    child.on('close', (code, signal) => {
      if (signal) {
        reject(new Error(`Cloudflare deploy interrupted by ${signal}`));
        return;
      }
      resolve(code ?? 1);
    });
  });
}

export async function deployWorkerAssets(options, runner = run) {
  const installed = JSON.parse(await readFile(path.join(repoRoot, 'node_modules/wrangler/package.json'), 'utf8'));
  if (installed.version !== options.wranglerVersion) {
    throw new Error(`Deployment requires locked Wrangler ${options.wranglerVersion}; installed ${installed.version}. Run pnpm install --frozen-lockfile.`);
  }
  const configPath = path.join(
    repoRoot,
    `.wrangler-assets-${process.pid}-${Date.now()}.json`,
  );
  const stageDir = options.subpath
    ? path.join(repoRoot, `.wrangler-assets-stage-${process.pid}-${Date.now()}`)
    : null;

  try {
    let resolvedOptions = options;
    if (stageDir) {
      await stageSubpathAssets(path.resolve(repoRoot, options.assets), options.subpath, stageDir);
      resolvedOptions = { ...options, assets: stageDir };
    }
    await writeFile(configPath, `${JSON.stringify(configFor(resolvedOptions), null, 2)}\n`);
    const [command, ...args] = wranglerCommandFor(resolvedOptions, configPath);
    const status = await runner(command, args, repoRoot);
    if (status !== 0) {
      throw new Error(`Cloudflare Worker deploy failed with exit code ${status}`);
    }
  } finally {
    await rm(configPath, { force: true });
    if (stageDir) {
      await rm(stageDir, { recursive: true, force: true });
    }
  }
}

function isMainModule() {
  return Boolean(process.argv[1] && path.resolve(process.argv[1]) === __filename);
}

if (isMainModule()) {
  deployWorkerAssets(parseArgs(process.argv.slice(2))).catch((error) => {
    console.error(error instanceof Error ? error.message : String(error));
    process.exit(1);
  });
}
