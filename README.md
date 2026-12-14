# Iris Stack

Iris Stack is a set of permissionless building blocks for identity, payments,
listings and search, networking, and storage. Applications combine them with
communication and viewer-local social trust. Independent
participants cooperate under the same rules without making a platform account,
domain, server, or payment provider their authority.

The native integration lab exercises released products across relayless transit,
network partitions, provider replacement, and shared storage.

## Documentation

- [Architecture and capability layers](docs/iris-stack.md)
- [Status, repository boundaries, and test ownership](docs/status-and-testing.md)
- [Integration lab](docs/integration-lab.md)
- [Rendered architecture guide](https://stack.iris.to/)
- [Decentralize everything](https://stack.iris.to/decentralize/)
- [Machine-readable ownership map](stack.json)

## Site

The architecture website renders `docs/iris-stack.md` into static HTML during
the build, then hydrates navigation in the browser. The complete guide and its
product links remain readable without JavaScript. The compact
“Decentralize everything” overview lives in `site/decentralize/` and is built
alongside it at `/decentralize/`. Both use the same portable assets and release
pipeline.

The same build publishes Markdown under `/docs/`, the ownership map at
`/stack.json`, `/robots.txt`, `/sitemap.xml`, and `/llms.txt` as a documentation
index. Product descriptions and links come from the existing guide rather than a
separate marketing catalog.

The default `release:site` target deploys to `stack.iris.to`.

```sh
pnpm install
pnpm dev
pnpm test
pnpm build
```
