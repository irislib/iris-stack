# Iris Stack status and test ownership

The [guide](iris-stack.md) describes the libraries and products. The
[ownership map](../stack.json) lists their interfaces. The
[integration lab](integration-lab.md) checks specific combinations of native
artifacts. A passing run applies only to the revisions in its receipt.

## What the lab checks

- **Shared storage.** Independent processes read verified data from the same
  pool and retain their own network connections when a local process exits.
- **Chat and Drive.** Apps can use a local provider, recover from a miss or
  shutdown and keep working independently. Drive can adopt a replacement.
- **Relayless mesh.** Chat and Drive exchange signed events across a partition
  and rejoin. Chat's anonymous reader can fetch public files but receives no
  private Drive data in the test. The lab measures idle CPU and transit traffic
  before and after the interruption.
- **Payments.** The Cashu test covers a mint outage, payer restart, replay
  rejection and settlement. The VPN test checks a signed exit offer and
  bidirectional traffic. Product tests must separately verify metering,
  delivery and billing for paid forwarding, retrieval and storage leases.

## Where to add a test

Keep protocol tests with the implementation, product behavior with the app
and cross-product failures here. Use production state machines in simulations
and shared wire examples for Rust and TypeScript.

| Owner | Test here |
| --- | --- |
| `fips` and `fips-ts` | Peer authentication, carrier changes, multipath routing, discovery, admission and bandwidth limits |
| `fips-tcp` | Loss, reordering, resets, retransmission, flow control and bounded buffers |
| `nostr-pubsub` | Filters, duplicate events, catch-up, source selection and scoped discovery |
| `nostr-double-ratchet` | Session recovery, group keys, replay handling and interoperability |
| `iris-calls` | Media encryption, forwarding and recovery when a participant leaves |
| `iris-live` | Recording formats, seek points, playlists and playback across implementations |
| `hashtree` | Hash checks, hop limits, caching, indexes, storage leases and paid routes |
| `nostr-social-graph` | Ranking, conflicting claims, device enrollment and recovery |
| `cashu-service` | Spending limits, signed receipts, settlement and restart recovery |
| `haps` | Package identity, release verification, audit policy and rollback |
| `iris-kit` | Shared sign-in, wallet requests and web integration |
| Products | Permissions, durable changes, independent operation, user experience and billing |
| `iris-stack` | Cross-process compatibility, provider failure, recovery and release evidence |

The lab consumes these components. Libraries and products must never depend
on the lab.

[July 2026 release evidence](https://github.com/irislib/iris-stack/blob/90ddac04f606b247bdbf6005a301efa70a99c5ea/docs/status-and-testing.md#reproducible-native-release-evidence)
records the earlier versions, checksums and test results.
