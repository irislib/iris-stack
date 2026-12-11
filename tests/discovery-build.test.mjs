import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';

const root = resolve(import.meta.dirname, '..');
const built = (name) => readFileSync(resolve(root, 'dist', name), 'utf8');

test('the initial HTML contains the guide, navigation, and existing product pages', () => {
  const html = built('index.html').replace(/<script\b[^>]*>[\s\S]*?<\/script>/g, '');
  assert.match(html, /<article[^>]+id="document"/);
  assert.match(html, /Free Internetworking Peering System/);
  assert.match(html, /id="hashtree-files-directories-and-routes"/);
  assert.match(html, /href="#nostr-identity-and-signed-events"/);
  for (const url of ['https://irischat.org/', 'https://nostrvpn.org/', 'https://getdrive.iris.to/', 'https://getmarket.iris.to/', 'https://git.iris.to/about.html']) {
    assert(html.includes(url), `missing existing product page ${url}`);
  }
  assert.match(html, /class="table-cell-label"/);
  assert.match(html, /href="\.\/docs\/iris-stack.md"/);
});

test('public documentation and ownership data are generated from their source files', () => {
  assert.deepEqual(JSON.parse(built('stack.json')), JSON.parse(readFileSync(resolve(root, 'stack.json'), 'utf8')));
  for (const name of ['iris-stack', 'integration-lab', 'status-and-testing']) {
    const markdown = built(`docs/${name}.md`);
    assert.match(markdown, /^# /);
    assert.doesNotMatch(markdown, /\/Users\/|~\/src\/|mission-control|\.keys\//i);
  }
  const guide = built('docs/iris-stack.md');
  assert(guide.includes('https://stack.iris.to/decentralize/'));
  assert(guide.includes('https://stack.iris.to/apps-iris-to.png'));
  assert(guide.includes('https://stack.iris.to/#hashtree-files-directories-and-routes'));
});

test('discovery files expose canonical pages and useful documentation', () => {
  const robots = built('robots.txt');
  assert.match(robots, /User-agent: \*\nAllow: \//);
  assert.match(robots, /Sitemap: https:\/\/stack\.iris\.to\/sitemap.xml/);
  assert.match(built('sitemap.xml'), /<loc>https:\/\/stack\.iris\.to\/<\/loc>/);
  assert.match(built('decentralize/sitemap.xml'), /<loc>https:\/\/decentralize\.iris\.to\/<\/loc>/);
  assert.match(built('decentralize/robots.txt'), /Sitemap: https:\/\/decentralize\.iris\.to\/sitemap.xml/);
  const index = built('llms.txt');
  assert(index.includes('https://stack.iris.to/docs/iris-stack.md'));
  assert(index.includes('https://stack.iris.to/stack.json'));
  assert(index.includes('https://irischat.org/'));
});
