# Integration lab

Iris Stack runs independent processes against production APIs. The libraries
own discovery, framing, retries, routing and verification. Each process has
its own identity. Tests use isolated loopback ports and disable host-LAN
discovery in product scenarios.

## Process topology

```text
anchor   ─┐
provider ─┼─ independent UDP links ─ external peer
consumer ─┘

provider or replacement → shared LMDB PoolStore → consumer BlobRouter
```

The first process binds the loopback rendezvous port exclusively. Others
learn a public-key hint and verify it through Noise IK. The provider and
consumer open the same pool with matching storage limits. The consumer reads
immutable blobs directly and checks their hashes. Product identities and
private indexes stay separate.

## Failure matrices

`same_host_processes` tests graceful shutdown and forced termination of the
anchor and provider. The reader must keep old data, see new writes from a
replacement process and retain its direct UDP link. A miss before a write
applies only to that route.

## Released-product gate

The lab runs three scenarios with the pinned `htree` executable and the
Chat and Drive test programs from their respective repositories. These
programs call the production attachment reader and file sync code.

1. **Drive provider replacement.** Kill a local provider, then start a new
   provider with a different identity. Check that Drive fetches the expected
   files and keeps its authenticated UDP connection.
2. **Chat and Drive.** Both apps fetch a file available only from a shared
   local provider. Drive also fetches a file one Hashtree hop beyond that
   provider. Check the provider's cache and the independent remote store.
   After a local miss and again after provider death, Chat reads from its
   configured HTTP source and Drive uses its own UDP route.
3. **Relayless mesh.** Interrupt the only path between peers, then verify
   recovery and measure idle resource use.

The Hashtree tests own the exact hop-limit rule. One Hashtree forward
reduces the budget from 10 to 9. FIPS routing hops leave it unchanged.

## Native relayless mesh gate

```text
Chat A ────────────────┐
                       │
anonymous reader ── transit B ── Drive C
                       │
                public provider P
```

`relayless_mesh_product` runs four processes. Chat's attachment reader has a
separate network identity. Only the transit node's physical address is
available to the endpoints. Public relays, WebSocket seeds, WebRTC and LAN
discovery are disabled. The transit node has no Drive access or application
subscription.

- Chat and Drive exchange signed events in both directions. The reader
  fetches a public blob, requests a known private blob from Drive's cache,
  then fetches another public blob. Drive must read its own private bytes
  while the reader gets none. This cannot distinguish an explicit denial
  from an unavailable route.
- The lab kills transit, queues one event at each endpoint and adds a public
  blob at P. It restarts only B with its original identity and addresses.
  The original subscriptions must deliver both queued events within the
  60-second rejoin window. The reader must also fetch the new blob.
- The lab verifies four signed events and three public blobs in total.
  It observes the reader's connection without attributing individual
  requests to a specific provider connection.

Before the interruption and after recovery, the lab allows up to 120 seconds
for startup negotiations to finish, then samples 65 seconds of idle activity.
Combined transit traffic must stay **below 4 KiB/s**. Each process may use
**at most 5% of one CPU core**. The lab records link counters, CPU samples
and recovery timings. Release runs require CPU measurements. Diagnostic runs
can override `IRIS_STACK_IDLE_MAX_CPU_PERCENT`.

[Earlier benchmarks](https://github.com/irislib/iris-stack/blob/c715481672e063ea0df982e24604731d1e5583ec/docs/integration-lab.md#native-relayless-mesh-gate)
used a three-process topology.

## Cashu service-payment recovery gate

`cashu_payment_product` runs two loopback CDK mints and SQLite wallets.
Only the Lightning backend is simulated. Building CDK requires `protoc`.

1. Fund the payer with 64 sats. Authorize 32 sats for a service plus up to
   one sat in fees.
2. Stop the destination mint. The payment must fail without moving funds
   or losing the authorization.
3. Restart the mint. Kill the payer after it records the token but before
   the recipient acknowledges it.
4. Resume with a new payer process and the same token. The provider must
   receive 32 sats once. The mint must reject a second wallet's replay.
5. Check settlement after acknowledgement. The source retains 31 sats,
   the destination holds 32 and the fee accounts for one.

This checks payment recovery. Product tests must verify the service delivered
for each charge.

## Nostr VPN released-product gate

`scripts/vpn-product-lab.sh` verifies the pinned public commit and runs
Nostr VPN's own `scripts/e2e-connect-docker.sh`. Two VPN processes exchange
traffic over their own UDP links while a signed kind-37196 exit offer crosses
TCP/FIPS pub/sub. The harness requires Docker Compose, privileged containers
and `jq`.

```sh
scripts/vpn-product-lab.sh
```

For a candidate, set `IRIS_STACK_NVPN_REV` to its full commit and
`IRIS_STACK_NVPN_GIT_URL` to the public repository URL.

## Run the lab

```sh
cargo test --locked --all-targets
cargo clippy --locked --all-targets -- -D warnings
cargo fmt --check
```

The default suite includes shared storage and Cashu recovery. Run the three
external product scenarios separately with `scripts/product-lab.sh`. Its
Python launcher, `scripts/product-lab.py`, pins the public sources and builds
with locked dependencies. Use Python 3.8 or later and a separate
`IRIS_STACK_PRODUCT_INSTALL_ROOT` for concurrent runs.

For a release, start from a clean checkout at the exact lab revision required
by the product. Set the candidate and companion revisions to the product's
required pins. Use `IRIS_STACK_HTREE_VERSION` for an exact registry version
in place of `IRIS_STACK_HTREE_REV` when required.

```sh
IRIS_STACK_RELEASE_GATE=1 \
IRIS_STACK_LAB_REV="$(git rev-parse HEAD)" \
IRIS_STACK_DRIVE_REV="${DRIVE_COMMIT:?}" \
IRIS_STACK_HTREE_REV="${HTREE_COMMIT:?}" \
IRIS_STACK_CHAT_REV="${CHAT_COMMIT:?}" \
scripts/product-lab.sh
```

The reusable `product-lab.yml` workflow requires `lab_rev` to match its
`uses` revision. The launcher writes `receipt.json` only after all three
scenarios and cleanup succeed. It records source revisions, executable hashes
and measurements. Match it to the release inputs, including the lab commit.
`product-inputs.json` alone records preparation.

Local binary overrides are for diagnostics only. Release mode rejects them
and repository overrides.

```sh
IRIS_STACK_HTREE_BIN=/path/to/htree \
IRIS_STACK_DRIVE_FIXTURE_BIN=/path/to/iris-drive-stack-fixture \
IRIS_STACK_CHAT_FIXTURE_BIN=/path/to/iris-chat-stack-fixture \
scripts/product-lab.sh
```

## Site release verification

Install with `pnpm install --frozen-lockfile` and run `pnpm test`.
Set `IRIS_NATIVE_RELEASE_GATE` to the absolute path of the pinned Iris Apps
`scripts/native-release-gate.mjs`. The site requires `htree` 0.2.100 via
`HTREE_BIN` or `PATH` and Wrangler 4.112.0 from the lockfile.

`pnpm run release:site` builds and tests one portable directory. The native
gate opens both pages through a fresh Iris Drive profile before publishing
the live Hashtree root. The release then deploys `stack.iris.to` and
`decentralize.iris.to` in sequence. It retrieves the immutable `nhash`
into an empty store and compares every file with `dist/`.

A failure can leave earlier steps live. Verify the published files and both
domains before reporting success.
