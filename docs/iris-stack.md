# Iris Stack

## A Freedom Tech Toolkit

Iris Stack lets apps combine open building blocks without treating a platform
account, domain, or cloud vendor as an authority. Nostr publish-subscribe
communication and viewer-local social trust connect six core capabilities:

- [**Identity and naming**](#identity) — portable signed keys on Nostr, with
  viewer-local social graphs for trust policy and filtering.
- [**Payments**](#payments) — Bitcoin, Lightning, and Cashu for credit and
  settlement.
- [**Listings, search, and markets**](#listings-search-and-markets) — signed
  listings and search indexes with Nostr, `hashtree-nostr`, and
  `hashtree-index`.
- [**Private messaging**](#private-conversations) — end-to-end encryption with
  `nostr-double-ratchet`.
- [**Networking**](#connectivity) — FIPS over multi-layer carrier adapters:
  Ethernet, Bluetooth LE, UDP, TCP, WebRTC, Tor, or relays.
- [**Storage and content delivery**](#verifiable-content-and-indexes) —
  hash-verified content with Hashtree.

> For a compact map and familiar alternatives, see
> [Decentralize everything](../site/decentralize/index.html). This guide covers
> the architecture, ownership boundaries, and product integrations behind that
> map.

<figure class="app-catalog">
  <a href="https://apps.iris.to/"><img src="./apps-iris-to.png" width="960" height="794" alt="Browse the Iris app catalog"></a>
  <figcaption><a href="https://apps.iris.to/">apps.iris.to</a> catalogs <a href="#products">Iris Stack products</a>, including Iris Drive, Chat, Calendar, and Nostr VPN. The <a href="https://getdrive.iris.to/">Iris Drive native app</a> resolves Hashtree-published apps locally through <code>iris.localhost</code> and caches their files for offline launch; features that need peers or external services still require connectivity.</figcaption>
</figure>

## 1. Capability layers

Layers run from the network substrate up to applications. Nostr identity and
payments span every layer.

| Position | Component | Role | Replaces |
| --- | --- | --- | --- |
| [Identity](#nostr-identity-and-signed-events) | [Nostr](https://github.com/nostr-protocol/nips) | Portable public-key identity and signed event format | Platform accounts, email, phone numbers, domains, or TLS certificates as identity |
| [Naming](#naming-and-lookups) | Nostr lookups and `nostr-social-graph` | Resolve names to identities using viewer-local social context | DNS name discovery |
| [1 · datagrams](#fips-authenticated-datagrams) | [FIPS](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/fips) | Self-generated public-key addresses, encrypted authenticated datagrams, carrier adapters, discovery, routing, and admission | Hierarchical or location-dependent addresses (domains, IP addresses) and transport-specific authentication and routing |
| [2 · streams](#reliable-streams-with-fips-tcp) | [`fips-tcp`](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/fips-tcp) | Reliable, ordered byte streams over FIPS | IP-bound TCP streams |
| [3a · publish-subscribe](#nostr-pubsub-publish-subscribe) | [`nostr-pubsub`](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/nostr-pubsub) | Subscriptions, signed-event exchange, deduplication, source selection, and real-time policy | Central message brokers |
| [3b · private conversations](#nostr-double-ratchet) | [`nostr-double-ratchet`](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/nostr-double-ratchet) | End-to-end encrypted 1:1 and group Nostr events, multi-device sessions, and asynchronous delivery | Platform messaging services or always-online encrypted connections |
| [3c · content](#hashtree-files-directories-and-routes) | [Hashtree](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/hashtree) | Hash-addressed files and directories, verification, caching, content routing, apps, releases, history, and Git data | Origin servers, CDNs, or cloud stores as content authorities |
| [4a · listings and indexes](#listings-search-and-markets) | Nostr, `hashtree-nostr`, `hashtree-index`, and `@hashtree/collection` | Signed listings, portable event indexes, searchable collections, and local or federated reads | Platform-owned catalogs, relay indexes, or single-source search APIs |
| [4b · social context](#social-graph-as-local-policy) | [`nostr-social-graph`](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/nostr-social-graph) | Graph traversal, fact events, viewer-local naming, moderation, reputation, and resource-policy inputs | Central profile, ACL, moderation, or reputation databases |
| [Payments](#payments) | Bitcoin, Lightning, Cashu, and `cashu-service` | Settlement, fast payments, ecash, and bounded service credit | Payment-processor accounts and closed platform balances |
| [5 · applications](#products) | Products | User experience, authorization, durable state, economics, and explicit outbound peers | Single platforms as identity, policy, and egress authorities |

## 2. Identity

### 2.1 Nostr identity and signed events

[Nostr](https://github.com/nostr-protocol/nips) keys provide one portable
identity shared by FIPS nodes and application events. Signed events carry
profiles, follows, mutes, messages, capability adverts, ratings, release roots,
and application-defined facts. A signature proves who authored an event; each
app decides what that author may do.

### 2.2 Signed fact events

[Fact events](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/nostr-social-graph/nips/fact-events.md)
give app data a reusable **subject–predicate–object** shape:

- **Subject**: a durable entity such as a person, organization, place, or
  review.
- **Predicate**: an attribute or relation such as `name`, `controls`, `same_as`,
  or `member_of`.
- **Object**: a value such as a name, key, or linked entity.

Apps can update or dispute claims and build their own trusted view without
defining a new event type for each data model. A signature proves who made a
claim, not that it is universally true.

[`nostr-social-graph`](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/nostr-social-graph)
uses UUID-based rosters and facts so an identity is not tied to one key. If a
key is lost or compromised, social-graph attestations can link a replacement key
to the same UUID so the identity survives.

| Example app | Usage |
| --- | --- |
| [Iris Chat](https://chat.iris.to/) | Uses Nostr identities and owner-signed AppKeys roster fact snapshots to authorize and sync linked devices. |
| [Iris Contacts](https://contacts.iris.to/) | Keeps one UUID subject per contact while `name`, `controls`, and other signed facts track changing names, keys, and relationships. |

### 2.3 Naming and lookups

Apps resolve human-readable names to public keys or UUID identities via Nostr
profiles and fact lookups. The app fetches and verifies the signed records,
while [`nostr-social-graph`](https://github.com/mmalmi/nostr-social-graph)
filters candidates using follows, graph distance, mutes, and the viewer's trust
policy.

This fills DNS's name-discovery role: once an identity is chosen, FIPS reaches
its peer key and signed Hashtree references point to its published content.
Names are contextual and can have multiple matches, so keys and content hashes
remain the stable references. This is an application naming layer—not a globally
unique domain namespace or DNS resolver.

## 3. Connectivity

### 3.1 FIPS authenticated datagrams

[FIPS](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/fips)
(Free Internetworking Peering System) gives each node a self-generated
public-key address and encrypted, authenticated datagrams. It uses the same key
type and format as Nostr, so one key can identify both a node and an event
author.

FIPS is not tied to one OSI layer. Carrier adapters expose packet delivery,
addressing, and MTU over Ethernet, Bluetooth LE, UDP, TCP, Tor, WebRTC, relays,
or other media. Multiple carriers can participate in one routed mesh without
requiring IP.

Apps address a FIPS identity while the node handles peer discovery, path
selection, forwarding, admission, and link health. Native apps send FIPS service
datagrams directly; an IPv6 adapter lets existing IP software reach the same
identities.

### 3.2 Reliable streams with fips-tcp

[`fips-tcp`](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/fips-tcp)
adds reliable, ordered byte streams over FIPS datagrams—handling loss,
retransmission, ordering, flow control, and congestion control—so apps do not
each invent custom acknowledgement and retry schemes. The remote endpoint
remains an authenticated FIPS identity.

The stack uses these streams for Hashtree blob transfers, Iris Chat
linked-device sync, Iris Drive sync control messages, and `nostr-pubsub`
inventory/want exchanges.

| Example app | Usage |
| --- | --- |
| [Nostr VPN](https://nostrvpn.org/) | Addresses private mesh peers by FIPS identity, so routes and access policy survive carrier changes. |
| [Iris Chat](https://chat.iris.to/) | Uses `fips-tcp` for reliable, ordered linked-device snapshots and control records. |
| [Iris Drive](https://getdrive.iris.to/) | Uses `fips-tcp` for multi-frame Hashtree transfers and sync control messages between authenticated peers, verifying content by hash above the stream. |

## 4. Publish-subscribe and discovery

### 4.1 nostr-pubsub publish-subscribe

[`nostr-pubsub`](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/nostr-pubsub)
carries standard [NIP-01](https://github.com/nostr-protocol/nips/blob/master/01.md)
subscriptions and signed events across local indexes, FIPS pub/sub peers, and
optional relays. Its direct-peer wire keeps NIP-01 filter semantics and `REQ`,
`CLOSE`, and `EVENT` messages. An app subscribes once and applies local policy
when choosing sources or accepting events.

Unlike NIP-01's client–relay split, direct peers have symmetric roles: either
side can exchange and forward subscriptions and events, while standard relays
remain optional routes. A peer needs only a path to another peer—no public
server, domain, or TLS certificate. Signatures decentralize authorship;
peer-to-peer pub/sub decentralizes live delivery.

Over the FIPS mesh, matching events use an inventory-first exchange (similar to
[proposed NIP-114](https://github.com/nostr-protocol/nips/pull/1027)) to avoid
resending duplicates across multi-path fanout:

1. The sender announces matching event IDs (NIP-01 hashes) in an `INV` message
   instead of sending full events.
2. The receiver deduplicates IDs across local storage, peers, and subscriptions,
   sending `WANT` only for payloads it still needs.
3. The sender replies with ordinary subscription-scoped `EVENT` messages.

The [`nostr-pubsub-social-graph`](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/nostr-pubsub/crates/nostr-pubsub-social-graph)
adapter uses follows, mutes, graph distance, and signed service ratings to admit
events to local storage and fanout and to prefer, throttle, or drop peers and
relays. These are viewer-local choices, never network-wide bans.

One event plane carries both social posts and stack coordination: peer adverts,
machine ratings, Hashtree roots, app updates, repository announcements, and
service offers. Events announce large content by hash; Hashtree routes carry the
bytes.

### 4.2 Signed peer and service discovery

Discovery adverts are candidates, not authority:

- **Transport adverts** (signed and expiring) indicate where a claimed FIPS
  identity may be reachable over Ethernet, Bluetooth LE, UDP, WebRTC, or another
  carrier.
- **Capability adverts** declare what a FIPS identity offers—such as Hashtree or
  `nostr-pubsub`—and which interface to use.

Seeing an advert grants no access or trust. Before using a peer, the client
authenticates its FIPS identity, checks the exact capability, and applies local
author, social, and resource policy.

Any existing authenticated FIPS peer can bootstrap discovery by carrying
ordinary subscriptions and adverts over `nostr-pubsub-fips`, alongside relays,
local indexes, and other pub/sub peers. No single source is mandatory.

| Example app | Usage |
| --- | --- |
| [Iris Chat](https://chat.iris.to/) | Uses peer-to-peer pub/sub for live message subscriptions while keeping relays as optional routes. |
| [Nostr VPN](https://nostrvpn.org/) | Publishes peer, route, and service adverts so an exit node can announce its FIPS identity and offered service. |

## 5. Private conversations

### 5.1 nostr-double-ratchet

[`nostr-double-ratchet`](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/nostr-double-ratchet)
provides end-to-end encrypted 1:1 and group conversations over Nostr:

- **1:1 sessions** use Double Ratchet, protecting past messages if a current key
  leaks and recovering future secrecy after fresh ratchet steps.
- **Groups** distribute per-sender key chains over authenticated pairwise
  sessions. (By contrast, [Marmot](https://github.com/marmot-protocol/marmot)
  uses MLS for continuous group key agreement and membership state.)
- **Multi-device** sessions use AppKeys to authorize multiple devices under one
  identity.

Ciphertexts are ordinary Nostr events, so `nostr-pubsub` peers and relays can
deliver and retain them when participants are offline. Any app-defined Nostr
event can be encrypted—not just chat lines—supporting private social posts,
shared records, and other group data.

| Example app | Usage |
| --- | --- |
| [Iris Chat](https://chat.iris.to/) | Uses 1:1 ratchets and group sender keys for encrypted messages across authorized devices, with Nostr routes for asynchronous delivery. |

## 6. Verifiable content and indexes

### 6.1 Hashtree files, directories, and routes

[Hashtree](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/hashtree)
stores files (chunked when needed) and directories (encoded as manifests). Every
file, chunk, and manifest is addressed and independently verified by hash.

Every source that fetches content by hash implements one protocol interface:
`BlobRoute`. Native apps wrap routes in `RoutedStore`: reads span local storage,
nearby peers, the wider mesh, or a future paid provider, while writes, pins,
limits, and garbage collection stay in one explicit app-owned store. Every reply
is hash-checked, and a route miss leaves other routes available.

Same-user native processes with matching layout, capacity, and pool settings can
open one shared LMDB pool to share committed immutable blobs without a
daemon—keeping mutable pins, quotas, and garbage collection app-local. Processes
without a shared store use the same read contract over an authenticated FIPS
provider route.

[Blossom](https://github.com/hzrd149/blossom) adds compatible HTTP storage for
SHA-256 content. Four proposals define the canonical encoding:
[client-side CHK encryption (BUD-15)](https://github.com/hzrd149/blossom/pull/104)
(the default),
[directory manifests (BUD-16)](https://github.com/hzrd149/blossom/pull/105),
[chunked file and directory fanout manifests (BUD-17)](https://github.com/hzrd149/blossom/pull/106),
and [Hashtree references (BUD-18)](https://github.com/hzrd149/blossom/pull/107).
Blossom servers simply store the resulting hash-addressed, verifiable objects.

`nostr-pubsub` announces content; Hashtree routes move the bytes. No paid
Hashtree retrieval route is shipped as of 2026-07-17: `cashu-service` provides
payment and recovery primitives, while blob pricing and negotiation remain
product work.

### 6.2 Hashtree indexes for large datasets

- [`hashtree-index`](https://docs.rs/hashtree-index/latest/hashtree_index/):
  content-addressed B-tree and search indexes in Rust.
- [`hashtree-nostr`](https://docs.rs/hashtree-nostr/latest/hashtree_nostr/):
  stores and indexes Nostr events on Hashtree, keeping their signed authorship.
- [`@hashtree/index`](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/hashtree/ts/packages/hashtree-index):
  immutable B-trees for exact, range, prefix, and lightweight text queries over
  a content root.
- [`@hashtree/collection`](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/hashtree/ts/packages/hashtree-collection):
  canonical by-ID records, derived key/search roots, and a manifest.

An indexer can curate centrally and publish snapshots to a signed mutable
`npub/tree`. Readers fetch and verify blocks from caches, FIPS peers, or
compatible stores—then query locally, mirror the root, or fork it by adding or
removing records while reusing unchanged blocks.

Once cached or mirrored, a snapshot stays readable even if its maintainer goes
offline—unlike a live Nostr relay or central API. Publishers define the
supported queries and update cadence, and apps can query or federate across
compatible publishers as reproducible relay-like read views.

### 6.3 Web apps and updates as verified directories

Static web apps publish as Hashtree directories: an `nhash` pins one immutable
version, while a signed `npub/tree` advances to newer versions without
invalidating older ones.

A local app runtime can serve executable sites on isolated browser origins—such
as `sitename.npub.iris.localhost` or `<nhash>.iris.localhost`—preventing
unrelated apps from sharing cookies, storage, or service workers. (Application
sandboxing remains a separate concern.)

`hashtree-updater` applies the same model to native releases: a signed root
arrives via `nostr-pubsub`, the app verifies the publisher, fetches and
hash-checks the release over Hashtree routes, and installs the matching
artifact. Notices and artifacts can come from stack-native peers, with relay,
Blossom, and HTTPS compatibility routes.

| Example app | Usage |
| --- | --- |
| [Iris Drive](https://getdrive.iris.to/) | Fetches verified files from local caches, nearby peers, or remote providers, and serves Hashtree apps on isolated local origins. |
| [Iris Audio](https://audio.iris.to/) | Queries shared song, artist, and album collection/search roots directly in the browser. |
| [Iris Sites](https://apps.iris.to/) | Catalogs and launches web apps whose signed roots identify versions and whose Hashtree hashes verify the bytes. |

### 6.4 Listings, search, and markets

Signed Nostr events support both social posts and marketplace listings
(products, files, apps, songs, or services):

- **Live exchange**: `nostr-pubsub` delivers real-time posts and listings.
- **Portable history and search**: `hashtree-nostr` and `hashtree-index` provide
  queryable, verifiable snapshots.
- **Files, peers, and settlement**: Hashtree delivers files, FIPS connects
  peers, and payment adapters settle purchases or metered services.

Publishers can curate catalogs while readers choose, mirror, combine, or fork
them—applying their own moderation, search, and ranking policy. A verified index
proves *which snapshot* was queried, not that every possible listing was
included or that a seller is trustworthy.

These are marketplace building blocks rather than a turnkey replacement for
checkout, fulfillment, dispute handling, or reputation policy. Iris Audio
demonstrates shared music catalogs and search; Nostr VPN applies the model to
paid exit bandwidth.

[Iris Market](https://market.iris.to/)
([development prototype](https://github.com/irislib/iris-market)) extends this
to gig-economy use cases—goods, skills, delivery and ride requests, service
offers, and private job orders—pairing public Nostr listings with private
conversations. It currently uses ordinary Nostr relays, with FIPS mesh transport
planned.

| Familiar service or dependency | Alternative in this ecosystem | Scope |
| --- | --- | --- |
| Email, phone-number, Google, or Apple sign-in | Nostr identity | Carry a public-key identity across compatible apps. |
| Banks, credit cards, and payment processors | Bitcoin, Lightning, Cashu | Payments and settlement; credit, deposit insurance, and chargebacks are separate services. Custody depends on the wallet or mint. |
| Centralized social media, public messaging, marketplaces, and search indexes | Nostr + `hashtree-nostr` + `hashtree-index` | Exchange signed posts, messages, and listings; query portable histories and catalogs. Apps supply moderation and market rules. |
| Centralized delivery and gig platforms | [Iris Market](https://market.iris.to/) | Prototype for goods, skills, delivery and ride requests, service offers, and private job orders. |
| WhatsApp, Signal, or Telegram | [`nostr-double-ratchet`](#nostr-double-ratchet) + [Iris Chat](https://irischat.org/) | End-to-end encrypted private conversations, groups, and linked devices over Nostr. |
| Tailscale private networking | [Nostr VPN / nvpn](https://nostrvpn.org/) | Connect a private device mesh using Nostr discovery and FIPS networking. |
| Cloudflare CDN content delivery | [Hashtree](https://hashtree.cc/) | Fetch and verify content from peers and caches; DNS, WAF, and edge compute are separate capabilities. |
| Dropbox or Google Drive file sync | [Iris Drive](https://getdrive.iris.to/) | Local-first files and synchronization over Hashtree. |
| GitHub repository hosting | [Hashtree Git](https://git.iris.to/quickstart.html) / [Iris Git](https://git.iris.to/about.html) | Push and fetch with Git over Hashtree; browse repositories, issues, and pull requests in Iris Git. |

## 7. Social context and contextual naming

### 7.1 Social graph as local policy

[`nostr-social-graph`](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/nostr-social-graph)
turns follows, mutes, signed facts, and ratings into viewer-relative signals—there
is no global trust score. Each app chooses whose signals to trust, how far they
travel, and how to handle unknown identities.

| Input | Local decision |
| --- | --- |
| Follows, social distance, and mutes | Prioritize Nostr posts from nearby authors; filter feeds, replies, notifications, profiles, and search results. |
| Machine observations and signed peer or service ratings | Prefer healthy FIPS and pub/sub peers, downrank degraded sources, and leave exploration room for unknown peers. |
| UUID identity rosters, facts, and attestations | Keep identity stable across keys and devices; rank contextual names and decide which claims an app accepts. |

Across the stack, nodes apply these local signals to admission, routing, and
resource scheduling while reserving capacity for unfamiliar peers:

- [`nostr-pubsub-social-graph`](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/nostr-pubsub/crates/nostr-pubsub-social-graph):
  allows, throttles, drops, or prioritizes event authors and pub/sub peers using
  social distance, nearby mutes, and signed service ratings.
- [FIPS](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/fips):
  publishes machine-generated peer ratings, orders discovery candidates using
  chosen raters, and can reserve connection slots or bandwidth.
- [Hashtree](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/hashtree):
  uses the graph for crawl scope, relay and storage access, mirror selection,
  profile search, and prioritizing socially close or reputable peers.

### 7.2 Human names without a global namespace

Cryptographic keys are secure addresses but poor human names, so naming is a
signed search problem:

- **Nostr profiles** propose names for public keys.
- **Fact events** attach `name` claims to durable UUIDs and `controls` claims to
  keys, preserving identity as keys or names change.
- **Search indexes** resolve queries: Hashtree stores support exact tag lookup,
  while `@hashtree/index` or another database can add tokenized search.
- **Social ranking** orders candidate matches using viewer-local follows, social
  distance, explicit trust, and app policy.

Names are signed claims, not global registrations, so multiple identities can
share the same string. Following
[Zooko's original naming essay](https://www.cs.princeton.edu/courses/archive/spr17/cos518/papers/zooko-triangle.pdf)
and [An Introduction to Petname Systems](https://www.skyhunter.com/marcs/petnames/IntroPetNames.html),
published nicknames aid discovery; a name becomes a **petname** only when a
viewer adopts a private, unambiguous mapping to a stable key or UUID.

Together, Hashtree-backed profile search, social ranking, and
`nostr-social-memory` support UUID identities, petnames, aliases, and multiple
keys.

| Example app | Usage |
| --- | --- |
| [Nostr VPN](https://nostrvpn.org/) | Uses graph distance, mutes, and signed service ratings for peer and event admission. |
| [Iris Contacts](https://contacts.iris.to/) | Combines profiles, graph-ranked search, contextual names, and UUID-backed contacts stored as fact snapshots. |
| [Iris Drive](https://getdrive.iris.to/) | Uses social context to rank profiles, search results, sharing contacts, and candidate providers. |

## 8. Payments

Three complementary layers handle payments, each with a different trust model:

- **Bitcoin**: base money and on-chain settlement.
- **Lightning**: fast Bitcoin payments over payment channels (custody depends on
  the wallet or service).
- **[Cashu](https://cashu.space/)**: [Chaumian ecash](https://grokipedia.com/page/Ecash)
  for Bitcoin. Mints issue
  [blind-signed bearer tokens](https://grokipedia.com/page/Blind_signature) that
  wallets pass directly and recipients swap or redeem at the mint; the mint
  rejects double-spends without cryptographically linking redemptions to
  withdrawals, while holders trust their chosen mint to honor redemption.

[`cashu-service`](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/cashu-service)
adds sat-denominated useful-service receipts and bounded peer credit. A node can
accept peer credit up to a local limit and settle through an accepted Cashu
mint, Lightning, or another configured method.

Products set their own pricing, credit limits, and settlement methods. The same
adapters can meter connectivity, bandwidth, storage, or routing while keeping
free and reciprocal routes available.

| Example app | Usage |
| --- | --- |
| [Nostr VPN](https://nostrvpn.org/) | Lets exit nodes charge for forwarded traffic and settle balances with Cashu. |

## 9. Products

More apps are listed at [apps.iris.to](https://apps.iris.to/).

| Product | Function | Links |
| --- | --- | --- |
| Iris Chat | Encrypted, local-first messaging without phone-number or email signup | [Product page](https://irischat.org/) · [Web app](https://chat.iris.to/) · [Source](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/iris-chat) |
| Iris Market | Marketplace prototype for goods, skills, deliveries, rides, and private orders | [Downloads](https://getmarket.iris.to/) · [Web app](https://market.iris.to/) · [Source](https://github.com/irislib/iris-market) |
| Iris Drive | Offline-first, content-addressed file sync and collaboration across devices, peers, and optional storage providers | [Product page](https://getdrive.iris.to/) · [Web app](https://drive.iris.to/) · [Native source](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/iris-drive) · [Web source](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/iris-drive-web) |
| Nostr VPN | Private mesh that connects directly when possible, plus a public exit-node marketplace for internet routes | [Product page](https://nostrvpn.org/) · [Source](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/nostr-vpn) |
| Iris Contacts | Public-key profiles, social context, and local UUID-backed contacts without a global directory | [Web app](https://contacts.iris.to/) · [Source](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/iris-contacts) |
| Iris Audio | Hashtree-backed music catalog demonstrating portable collection and search indexes | [Web app](https://audio.iris.to/) · [Source](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/iris-audio) |
| Iris Sites | Launcher and isolated browser runtime for web apps published as Hashtree directories | [App catalog](https://apps.iris.to/) · [Source](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/iris-sites) |
| Iris Git | Git repositories addressed through Nostr and Hashtree; `git-remote-htree` adds CLI fetch and push over `htree://` remotes | [Product page](https://git.iris.to/about.html) · [Web app](https://git.iris.to/) · [Source](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/iris-git) · [Remote helper](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/hashtree/rust/crates/git-remote-htree) |

### 9.1 Product composition

*Current composition* lists integrations already in product source and default
paths; *Optional or in progress* lists non-default or planned capabilities
separately.

| Product | Current composition | Optional or in progress |
| --- | --- | --- |
| Iris Chat | [Nostr](#nostr-identity-and-signed-events) events, [`nostr-pubsub`](#nostr-pubsub-publish-subscribe) routing, [`nostr-double-ratchet`](#nostr-double-ratchet) messages, [FIPS](#fips-authenticated-datagrams) live links, [`fips-tcp`](#reliable-streams-with-fips-tcp) linked-device sync, and [Hashtree](#hashtree-files-directories-and-routes) attachments | Ordinary Nostr relay routes remain compatible |
| Iris Market | Nostr listings and relay discovery, [`nostr-double-ratchet`](#nostr-double-ratchet) private enquiries, [Hashtree](#hashtree-files-directories-and-routes) maps and indexes, and [social graph](#social-graph-as-local-policy) filtering | Cashu wallet is optional; FIPS and nearby mesh transport are planned |
| Iris Drive | [Hashtree](#hashtree-files-directories-and-routes) files, directories, adaptive content routes and pooled storage; [FIPS](#fips-authenticated-datagrams) authenticated peers and relay/WebRTC bootstrap; [`fips-tcp`](#reliable-streams-with-fips-tcp) file streams; and the native `iris.localhost` resolver | Paid storage routes remain optional |
| Nostr VPN | [FIPS](#fips-authenticated-datagrams) private and routed mesh, [`nostr-pubsub`](#nostr-pubsub-publish-subscribe) control events, and [social graph](#social-graph-as-local-policy) peer policy | [Cashu](#payments) settlement for paid exits is optional |
| Iris Contacts | [Nostr](#nostr-identity-and-signed-events) profiles, [social graph](#social-graph-as-local-policy), and UUID-backed fact snapshots | — |
| Iris Audio | [Hashtree](#hashtree-files-directories-and-routes) media, [search indexes and collections](#hashtree-indexes-for-large-datasets), and Nostr mutable-root announcements | FIPS content routes are optional |
| Iris Sites | [Hashtree](#hashtree-files-directories-and-routes) app directories, Nostr mutable roots, isolated web origins, and the Iris Drive resolver | — |
| Iris Git | Nostr repository roots, [Hashtree](#hashtree-files-directories-and-routes) Git data, [social graph](#social-graph-as-local-policy) context, and [`git-remote-htree`](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/hashtree/rust/crates/git-remote-htree) | — |

## 10. Repository index

| Component | Source |
| --- | --- |
| Iris Stack architecture and integration lab | [iris-stack](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/iris-stack) · [GitHub mirror](https://github.com/irislib/iris-stack) |
| Nostr specifications | [nostr-protocol/nips](https://github.com/nostr-protocol/nips) |
| FIPS (Rust) | [fips](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/fips) · [GitHub mirror](https://github.com/mmalmi/fips) |
| FIPS (TypeScript) | [fips-ts](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/fips-ts) · [GitHub mirror](https://github.com/mmalmi/fips-ts) |
| Reliable FIPS streams | [fips-tcp](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/fips-tcp) · [GitHub mirror](https://github.com/mmalmi/fips-tcp) |
| Decentralized pub/sub | [nostr-pubsub](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/nostr-pubsub) · [GitHub mirror](https://github.com/mmalmi/nostr-pubsub) |
| Content-addressed storage and routing | [hashtree](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/hashtree) · [GitHub mirror](https://github.com/mmalmi/hashtree) |
| Git remote helper for `htree://` URLs | [`git-remote-htree`](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/hashtree/rust/crates/git-remote-htree) · [GitHub mirror](https://github.com/mmalmi/hashtree/tree/master/rust/crates/git-remote-htree) |
| Content-addressed search indexes | [`@hashtree/index`](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/hashtree/ts/packages/hashtree-index) · [GitHub mirror](https://github.com/mmalmi/hashtree/tree/master/ts/packages/hashtree-index) |
| Content-addressed collections | [`@hashtree/collection`](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/hashtree/ts/packages/hashtree-collection) · [GitHub mirror](https://github.com/mmalmi/hashtree/tree/master/ts/packages/hashtree-collection) |
| App updates over Hashtree | [`hashtree-updater`](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/hashtree/rust/crates/hashtree-updater) · [GitHub mirror](https://github.com/mmalmi/hashtree/tree/master/rust/crates/hashtree-updater) |
| Social graph and fact events | [nostr-social-graph](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/nostr-social-graph) · [GitHub mirror](https://github.com/mmalmi/nostr-social-graph) |
| Cashu service primitives | [cashu-service](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/cashu-service) |
| Private-message ratchet | [nostr-double-ratchet](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/nostr-double-ratchet) · [GitHub mirror](https://github.com/irislib/nostr-double-ratchet) |
| Shared web integration | [iris-kit](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/iris-kit) · [GitHub mirror](https://github.com/mmalmi/iris-kit) |
