import { statSync } from 'node:fs'
import path from 'node:path';

export function resolveHtreeCommand(...args) {
  return [process.env.HTREE_BIN || 'htree', ...args];
}

export function resolveNativePublishCommand(distDir, treeName, { dryRun = false, gate, entries = [] } = {}) {
  const entrypoint = gate ?? process.env.IRIS_NATIVE_RELEASE_GATE;
  if (!dryRun && (!entrypoint || !path.isAbsolute(entrypoint) || !statSync(entrypoint, { throwIfNoEntry: false })?.isFile())) {
    throw new Error('Set IRIS_NATIVE_RELEASE_GATE to the absolute path of the pinned Iris Sites gate');
  }
  const publisher = resolveHtreeCommand();
  if (publisher.length !== 1 && !dryRun) {
    throw new Error('Set HTREE_BIN to the verified standalone Hashtree publisher');
  }
  return [
    process.execPath, entrypoint ?? '<IRIS_NATIVE_RELEASE_GATE>',
    '--dist', distDir, '--tree', treeName,
    '--htree', publisher.length === 1 ? publisher[0] : '<HTREE_BIN>',
    ...entries.flatMap(entry => ['--entry', entry]),
  ];
}
