import { mkdir, readFile, writeFile, copyFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { createServer } from 'vite';
import { svelte } from '@sveltejs/vite-plugin-svelte';

const root = resolve(import.meta.dirname, '..');
const dist = resolve(root, 'dist');
const origin = 'https://stack.iris.to';

// Compile the same component for static HTML and client hydration. No server
// runtime, duplicate guide, or browser is needed in the published artifact.
const server = await createServer({
  configFile: false,
  root: resolve(root, 'site'),
  plugins: [svelte()],
  optimizeDeps: { noDiscovery: true, include: [] },
  server: { middlewareMode: true, watch: null },
  appType: 'custom',
});
try {
  const { default: App } = await server.ssrLoadModule('/src/App.svelte');
  const { render } = await server.ssrLoadModule('svelte/server');
  const { body, head } = render(App);
  const indexPath = resolve(dist, 'index.html');
  const template = await readFile(indexPath, 'utf8');
  if (!template.includes('<div id="app"></div>')) {
    throw new Error('Build discovery requires the fresh Vite HTML entry');
  }
  await writeFile(indexPath, template
    .replace('<div id="app"></div>', () => `<div id="app" data-prerendered>${body}</div>`)
    .replace('</head>', () => `${head}</head>`));
} finally {
  await server.close();
}

await mkdir(resolve(dist, 'docs'), { recursive: true });
for (const name of ['iris-stack', 'integration-lab', 'status-and-testing']) {
  const source = await readFile(resolve(root, 'docs', `${name}.md`), 'utf8');
  const markdown = source
    .replaceAll('../site/decentralize/index.html', `${origin}/decentralize/`)
    .replaceAll('./apps-iris-to.png', `${origin}/apps-iris-to.png`)
    .replaceAll('../stack.json', `${origin}/stack.json`)
    .replace(/\]\((integration-lab|status-and-testing|iris-stack)\.md\)/g, `](${origin}/docs/$1.md)`)
    .replace(/\]\(#([^)]*)\)/g, `](${origin}/#$1)`);
  await writeFile(resolve(dist, 'docs', `${name}.md`), markdown);
}
await copyFile(resolve(root, 'stack.json'), resolve(dist, 'stack.json'));

function sitemap(urls) {
  return `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${urls.map((url) => `  <url><loc>${url}</loc></url>`).join('\n')}\n</urlset>\n`;
}
for (const [directory, siteOrigin] of [['', origin], ['decentralize', 'https://decentralize.iris.to']]) {
  await writeFile(resolve(dist, directory, 'robots.txt'), `User-agent: *\nAllow: /\n\nSitemap: ${siteOrigin}/sitemap.xml\n`);
  await writeFile(resolve(dist, directory, 'sitemap.xml'), sitemap([`${siteOrigin}/`]));
}

// Product links come from the architecture guide rather than a second catalog.
const guide = await readFile(resolve(dist, 'docs/iris-stack.md'), 'utf8');
const productRows = guide.split('## 9. Products\n')[1]?.split('### 9.1')[0];
if (!productRows) throw new Error('Expected the product index in the architecture guide');
await writeFile(resolve(dist, 'llms.txt'), `# Iris Stack

> Permissionless building blocks for identity, payments, listings and search, private messaging, networking, and storage.

## Documentation

- [Architecture guide](${origin}/docs/iris-stack.md): Capability boundaries, product composition, limitations, and repository links.
- [Rendered guide](${origin}/): The same architecture as readable HTML.
- [Historical status and testing](${origin}/docs/status-and-testing.md): Dated engineering snapshot and test ownership; use product documentation and registries for current releases.
- [Integration lab](${origin}/docs/integration-lab.md): Released-artifact process tests.
- [Ownership map](${origin}/stack.json): Machine-readable components, products, and contracts.
- [Decentralize everything](https://decentralize.iris.to/): Capabilities and familiar alternatives.

## Existing products
${productRows.trim()}
`);
console.log('Generated static guide, Markdown, ownership map, robots, sitemaps, and documentation index.');
