# Iris Stack

Iris Stack is a set of open protocols and libraries for building peer-to-peer
apps. Iris apps use Nostr for identity and signed events, FIPS for encrypted
connections and Hashtree for storage and search. Each app controls access,
chooses its peers and can run on its own.

## Documentation

- [Architecture and products](docs/iris-stack.md) · [Read online](https://stack.iris.to/)
- [Decentralize everything](https://decentralize.iris.to/) compares apps and services.
- [Ownership map](stack.json) lists components, products and protocols.
- [Status and test ownership](docs/status-and-testing.md) explains what each repository verifies.
- [Integration lab](docs/integration-lab.md) tests native processes through network outages and provider changes.

## Sites

```sh
pnpm install --frozen-lockfile
pnpm dev
pnpm test
pnpm build
```

The build renders the guide and the comparison in `site/decentralize/` as
static HTML. Both work without JavaScript. The guide also publishes Markdown
under `/docs/`, the ownership map at `/stack.json` and an index at `/llms.txt`.

[Release verification](docs/integration-lab.md#site-release-verification)
covers the shared Hashtree build and the separate `iris-stack` and
`iris-decentralize` Workers.
