import test from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';

const root = resolve(import.meta.dirname, '..');
const dist = resolve(root, 'dist');
for (const entry of ['index.html', 'decentralize/index.html']) {
  const html = readFileSync(resolve(dist, entry), 'utf8');
  const entryDirectory = resolve(dist, entry, '..');
  test(`${entry} is portable below an htree path`, () => {
    assert(!html.includes('src="/assets/'), 'script asset paths must be relative');
    assert(!html.includes('href="/assets/'), 'stylesheet asset paths must be relative');
    const otherTags = html.replace(/<link\b[^>]*\bas="font"[^>]*>/g, '');
    assert(!otherTags.includes('crossorigin'), 'cross-origin module hints break portable delivery');
    assert(!html.includes('modulepreload'), 'module preload hints break portable delivery');
  });

  test(`every local asset referenced by ${entry} exists`, () => {
    const references = [...html.matchAll(/(?:src|href)="(\.{1,2}\/[^"?#]+)"/g)].map((match) => match[1]);
    assert(references.length > 0, 'expected built asset references');
    for (const reference of references) {
      assert(existsSync(resolve(entryDirectory, reference)), `missing built asset ${reference}`);
    }
  });
}

