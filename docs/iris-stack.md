# Iris Stack

## A Freedom Tech Toolkit

Iris Stack lets apps exchange messages, payments, and files without a shared
platform account. Each person chooses whom to trust.

<nav class="capabilities" aria-label="Explore the stack">

- [Identity and naming](#identity) Nostr and social graphs
- [Payments](#payments) Bitcoin, Lightning, and Cashu
- [Listings, search, and markets](#listings-search-and-markets) Nostr and Hashtree indexes
- [Private messaging](#private-conversations) Nostr Double Ratchet
- [Networking](#connectivity) FIPS and reliable streams
- [Storage and content delivery](#verifiable-content-and-indexes) Hashtree files and directories

</nav>

Compare these tools with familiar services in
[Decentralize everything](../site/decentralize/index.html).

The FIPS connectivity layer can
use carrier adapters at multiple layers: Ethernet, Bluetooth LE, UDP, TCP,
WebRTC, Tor, or relays. Nostr provides
portable signed identity and publish-subscribe messaging; Hashtree verifies
content by hash; viewer-local social graphs supply trust policy; and Cashu
provides credit and settlement.
Applications combine these layers without treating a platform account, domain,
or cloud vendor as an authority.

<figure class="app-catalog">
  <a href="https://apps.iris.to/"><img src="./apps-iris-to.png" width="960" height="794" alt="Browse the Iris app catalog"></a>
  <figcaption><a href="https://apps.iris.to/">apps.iris.to</a> catalogs <a href="#products">Iris Stack products</a>, including Iris Drive, Chat, Calendar, and Nostr VPN. The <a href="https://getdrive.iris.to/">Iris Drive native app</a> can resolve Hashtree-published apps through the local <code>iris.localhost</code> resolver and cache their files for offline launch; features that depend on peers or external services still require connectivity.</figcaption>
</figure>

## 1. Capability layers

The numbered order below runs from the network-facing substrate toward
applications. Nostr identity and payments cross every layer.

| Position | Component | Role | Replaces |
| --- | --- | --- | --- |
| [Identity](#nostr-identity-and-signed-events) | [Nostr](https://github.com/nostr-protocol/nips) | Portable public-key identity and signed event format | Platform account, email address, phone number, domain name, or TLS certificate as identity |
| [Naming](#naming-and-lookups) | Nostr lookups and `nostr-social-graph` | Resolve names to identities using the viewer's social context | DNS's name-discovery role |
| [1 · datagrams](#fips-authenticated-datagrams) | [FIPS](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/fips) | Authenticated datagrams addressed by self-generated public keys, encrypted links, carrier adapters, discovery, routing, and admission | Hierarchically allocated or location-dependent addressing (domain names and IP addresses), plus transport-specific authentication and routing |
| [2 · streams](#reliable-streams-with-fips-tcp) | [`fips-tcp`](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/fips-tcp) | Reliable ordered delivery over FIPS | TCP streams bound to IP endpoints |
| [3a · publish-subscribe](#nostr-pubsub-publish-subscribe) | [`nostr-pubsub`](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/nostr-pubsub) | Subscriptions, signed-event exchange, deduplication, source selection, and real-time policy | Central message broker |
| [3b · private conversations](#nostr-double-ratchet) | [`nostr-double-ratchet`](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/nostr-double-ratchet) | End-to-end encrypted 1:1 and group Nostr events, multi-device sessions, and asynchronous delivery | Platform messaging service or always-online encrypted connection |
| [3c · content](#hashtree-files-directories-and-routes) | [Hashtree](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/hashtree) | Hash-addressed files and directories, verification, caching, content routing, apps, releases, history, and Git data | Origin server, CDN, or cloud store as content authority |
| [4a · listings and indexes](#listings-search-and-markets) | Nostr, `hashtree-nostr`, `hashtree-index`, and `@hashtree/collection` | Signed listings, portable event indexes, searchable collections, and local or federated reads | A platform-owned catalog, relay index, or search API as the only source |
| [4b · social context](#social-graph-as-local-policy) | [`nostr-social-graph`](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/nostr-social-graph) | Graph traversal, fact events, viewer-local naming, moderation, reputation, and resource-policy inputs | Central profile, ACL, moderation, or reputation database |
| [Payments](#payments) | Bitcoin, Lightning, Cashu, and `cashu-service` | Settlement, fast payments, ecash, and bounded service credit | Payment-processor accounts and closed platform balances |
| [5 · applications](#products) | Products | User experience, authorization, durable state, economics, and explicit outbound peers | Single platform as identity, policy, and egress authority |

## 2. Identity

### 2.1 Nostr identity and signed events

[Nostr](https://github.com/nostr-protocol/nips) keys provide the portable
identity shared by FIPS nodes and application events. Signed events carry
profiles, follows, mutes, messages, capability
adverts, ratings, release roots, and application-defined facts. Signatures bind
an event to its author; each application decides what that author may do.

### 2.2 Signed fact events

[Fact events](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/nostr-social-graph/nips/fact-events.md) give application data a reusable subject–predicate–object shape. A
durable subject can represent a person, organization, place, review, or other
entity; predicates such as `name`, `controls`, `same_as`, or `member_of`
describe it; and objects supply names, keys, or related entities. Apps can
update or dispute claims and assemble their own trusted view without defining a
new event type for every data model. The signature proves who made a claim, not
that the claim is universally true.

The [`nostr-social-graph`](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/nostr-social-graph)
identity tools use UUID-based rosters and facts so an identity is not tied to a
single key. If a key is lost or compromised, social-graph attestations can
associate a replacement key with the same UUID, preserving the identity.

| Example app | Usage |
| --- | --- |
| [Iris Chat](https://chat.iris.to/) | Uses Nostr identities and owner-signed AppKeys roster fact snapshots to authorize and synchronize linked devices. |
| [Iris Contacts](https://contacts.iris.to/) | Keeps one UUID subject for a contact while `name`, `controls`, and other signed facts describe names, keys, and relationships that may change. |

### 2.3 Naming and lookups

Applications can use Nostr profile and fact lookups to resolve a human-readable
name to a public key or UUID identity. [`nostr-social-graph`](https://github.com/mmalmi/nostr-social-graph)
filters candidate results using follows, graph distance, mutes, and the viewer's
chosen trust policy. The application fetches and verifies the signed records;
the graph supplies the social context for accepting them.

This fills DNS's name-discovery role for the stack. Once an identity is selected,
FIPS can address its peer key, and signed Hashtree references can identify its
published content. Names are contextual and can have multiple matches; keys and
content hashes remain the stable references. This is an application naming
layer, not a globally unique domain namespace or a DNS-compatible resolver.

## 3. Connectivity

### 3.1 FIPS authenticated datagrams

[FIPS](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/fips)
(Free Internetworking Peering System) gives each node a self-generated public-key address and authenticated,
encrypted datagrams. FIPS is not tied to one OSI layer: carrier adapters present
packet delivery, addressing, and MTU to the mesh protocol. An adapter may run
over Ethernet, Bluetooth LE, UDP, TCP, Tor, WebRTC, a relay, or another medium.
Several carriers can participate in
one routed mesh; none is required to be IP-based.

FIPS uses the same public-key type and format as a Nostr public key, so one key
can identify both a node and an event author.

Applications address a FIPS identity while the node handles peer discovery,
path selection, forwarding, admission, and link health. An IPv6 adapter lets
existing IP software reach the same identities; native applications use FIPS
service datagrams directly.

### 3.2 Reliable streams with fips-tcp

[`fips-tcp`](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/fips-tcp)
adds reliable, ordered byte streams above FIPS datagrams. It handles loss,
retransmission, ordering, flow control, and congestion control so applications
do not each invent acknowledgements, retries, and “did you get my message?”
schemes. The remote address remains an authenticated FIPS identity.

The stack uses these streams for Hashtree blob transfers, Iris Chat linked-device
sync, Iris Drive synchronization control messages, and `nostr-pubsub`
inventory/want exchanges.

| Example app | Usage |
| --- | --- |
| [Nostr VPN](https://nostrvpn.org/) | Uses FIPS identities for private mesh peers, allowing carriers to change without changing the identity referenced by routes and access policy. |
| [Iris Chat](https://chat.iris.to/) | Uses `fips-tcp` for reliable, ordered linked-device snapshots and control records. |
| [Iris Drive](https://getdrive.iris.to/) | Uses `fips-tcp` for reliable multi-frame Hashtree transfers and synchronization control messages between authenticated peers, then verifies content by hash above the stream. |

## 4. Publish-subscribe and discovery

### 4.1 nostr-pubsub publish-subscribe

[`nostr-pubsub`](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/nostr-pubsub)
carries ordinary [NIP-01](https://github.com/nostr-protocol/nips/blob/master/01.md)
subscriptions and signed events across local indexes, FIPS-connected pub/sub
peers, and optional relays. Its direct-peer wire keeps the NIP-01 filter
semantics and `REQ`, `CLOSE`, and `EVENT` message shapes. An application
subscribes once and applies local policy when choosing sources or accepting
events.

Unlike NIP-01's client–relay topology, the direct protocol does not assign
client and server roles. Peers can exchange and forward subscriptions and
events in either direction, while standard Nostr relays remain optional routes.
A peer only needs a path to another peer; it does not need to expose a public
server, register a domain, or obtain a TLS certificate. Signatures decentralize
authorship, but peer-to-peer pub/sub is what also decentralizes live delivery.

Across the FIPS-carried peer mesh, matching events use an inventory-first
exchange similar to the bandwidth-saving idea in [proposed NIP-114](https://github.com/nostr-protocol/nips/pull/1027).
A peer first sends an `INV` containing the event ID—the NIP-01 hash identifying
the event—instead of the complete event. The receiver deduplicates that ID
across peers and subscriptions and sends `WANT` only if it still needs the
payload; the provider then replies with an ordinary subscription-scoped
`EVENT`. This avoids resending a complete event that arrived earlier from local
storage or another peer, which is particularly useful when mesh fanout brings
the same inventory along multiple paths.

The [`nostr-pubsub-social-graph`](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/nostr-pubsub/crates/nostr-pubsub-social-graph)
adapter uses follows, mutes, graph distance, and signed service ratings to admit
incoming events to local storage and fanout and to prefer, throttle, or drop
peer and relay sources. These are viewer-local choices, not network-wide bans.

The same event plane carries social posts and stack coordination events:
peer adverts, machine ratings, Hashtree roots, app updates, repository
announcements, and service offers. Events announce large content by hash;
Hashtree routes carry the bytes.

### 4.2 Signed peer and service discovery

Discovery adverts are candidates, not authority. Signed, expiring transport
adverts say where a claimed FIPS identity may be reachable over Ethernet,
Bluetooth LE, UDP, WebRTC, or another carrier. Capability adverts say what a
FIPS identity offers—such as Hashtree or `nostr-pubsub`—and identify the
interface to use.

The client authenticates the remote identity through FIPS, checks the exact
capability, and applies its own author, social, and resource policy before using
the peer. Seeing an advert alone grants no access or trust.

An existing authenticated FIPS peer is one bootstrap route, not a registry.
Through `nostr-pubsub-fips`, ordinary subscriptions and signed adverts travel
over that connection. Relays, local indexes, and other pub/sub peers can answer
the same query; no source is mandatory.

| Example app | Usage |
| --- | --- |
| [Iris Chat](https://chat.iris.to/) | Uses peer-to-peer pub/sub for live message subscriptions while retaining optional relay routes. |
| [Nostr VPN](https://nostrvpn.org/) | Publishes peer, route, and service announcements; an exit node can advertise both its reachable FIPS identity and its offered service. |

## 5. Private conversations

### 5.1 nostr-double-ratchet

[`nostr-double-ratchet`](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/nostr-double-ratchet)
provides end-to-end encrypted 1:1 and group conversations over Nostr. Direct
sessions use Double Ratchet, protecting earlier messages if a current key is
compromised and recovering future secrecy after fresh ratchet steps. Groups use
per-sender key chains, and AppKeys authorize multiple devices for one identity.

Ciphertexts are Nostr events, so `nostr-pubsub` peers and ordinary relays can
carry and retain them when participants are not online together. The encrypted
payload can be any app-defined Nostr event—not only a chat line—making the same
primitive useful for private social posts, shared records, and other
group-scoped data.

This design is pairwise-ratchet-first: group sender keys are distributed over
authenticated pairwise sessions. [Marmot](https://github.com/marmot-protocol/marmot)
instead uses MLS as a continuous group key-agreement and membership-state
protocol.

| Example app | Usage |
| --- | --- |
| [Iris Chat](https://chat.iris.to/) | Uses 1:1 ratchets and group sender keys for encrypted messages across authorized devices, with Nostr routes supporting asynchronous delivery. |

## 6. Verifiable content and indexes

### 6.1 Hashtree files, directories, and routes

[Hashtree](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/hashtree)
stores files and directories. Files can be split into chunks, while directories
are encoded as manifests. Every encoded file, chunk, or directory manifest is
addressed and independently verified by hash. Hashtree presents one operation—
fetch content by hash—across configured sources. At the protocol layer, anything
that implements that operation is a `BlobRoute`. Native applications can expose
the router through `RoutedStore`: reads use those routes, while writes, pins,
limits, and garbage collection stay with one explicit application-owned store.
Same-user native processes may open the same LMDB pool when their layout,
capacity, and pool configuration match, sharing committed immutable blobs
without a daemon. Mutable pins, quotas, and garbage-collection decisions remain
application metadata. Processes that do not share a store use the same read
contract through an authenticated FIPS provider route instead.

[Blossom](https://github.com/hzrd149/blossom) provides compatible HTTP storage
for SHA-256-addressed content. Related proposals define
[client-side CHK encryption (BUD-15)](https://github.com/hzrd149/blossom/pull/104),
[directory manifests (BUD-16)](https://github.com/hzrd149/blossom/pull/105),
[chunked file and directory fanout manifests (BUD-17)](https://github.com/hzrd149/blossom/pull/106),
and [Hashtree references (BUD-18)](https://github.com/hzrd149/blossom/pull/107).
Together, these BUDs make the encoding canonical: files may be encrypted and
chunked, while directories are encoded as manifests. Client-side CHK encryption
is the default; each resulting content object remains hash-addressed and
independently verifiable. Blossom servers continue to store the underlying
content objects.

Local storage, nearby peers, and the wider mesh answer through that interface;
a future paid provider can use the same opaque route boundary. Every response
is verified against the requested hash, and a route miss leaves the other
routes available. No paid Hashtree retrieval route is shipped as of 2026-07-17:
`cashu-service` supplies the payment and recovery primitives, while their blob
pricing and negotiation protocol remains product work. `nostr-pubsub`
announces content; Hashtree routes carry the file and directory data.

### 6.2 Hashtree indexes for large datasets

- [`hashtree-index`](https://docs.rs/hashtree-index/latest/hashtree_index/)
  provides content-addressed B-tree and search indexes in Rust.
- [`hashtree-nostr`](https://docs.rs/hashtree-nostr/latest/hashtree_nostr/)
  stores and indexes Nostr events on Hashtree, retaining their signed authorship.
- [`@hashtree/index`](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/hashtree/ts/packages/hashtree-index)
  stores immutable B-trees for exact, range, prefix, and lightweight text
  queries over a content root.
- [`@hashtree/collection`](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/hashtree/ts/packages/hashtree-collection)
  adds canonical by-ID records, derived key/search roots, and a manifest.
- An indexer may curate centrally and publish snapshots through a signed
  mutable `npub/tree`; readers can fetch blocks from caches, FIPS peers, or
  compatible stores, verify them, query locally, mirror the published root, or
  derive their own root by adding or removing records while reusing unchanged
  blocks.

Once the root and its blocks are available locally or through mirrors, the
snapshot remains readable even if its maintainer goes offline. Unlike a live
Nostr relay or centralized database API, answering queries does not require the
original indexing service.

This supports reproducible Nostr-relay-like read projections. The publisher
defines the available queries and update cadence; applications can query or
federate several compatible publishers.

### 6.3 Web apps and updates as verified directories

A static web app can be published as a Hashtree directory. Its `nhash`
identifies one immutable version; a signed `npub/tree` name can advance to a
new version without invalidating the old one.

A local app runtime can serve executable sites from separate browser origins
such as `sitename.npub.iris.localhost` or `<nhash>.iris.localhost`, keeping
unrelated apps from sharing cookies, storage, or service workers. Application
sandboxing remains a separate concern.

`hashtree-updater` applies the same model to native releases. A signed root
arrives through `nostr-pubsub`; the app checks the publisher, fetches the
release through its Hashtree routes, verifies the content address, and installs
the matching artifact. Notices and artifacts can come from stack-native peers,
with relay, Blossom, and HTTPS compatibility routes available.

| Example app | Usage |
| --- | --- |
| [Iris Drive](https://getdrive.iris.to/) | Fetches verified files from a local cache, nearby peer, or remote provider, and serves Hashtree apps from isolated local origins. |
| [Iris Audio](https://audio.iris.to/) | Queries shared song, artist, and album collection/search roots directly from the browser. |
| [Iris Sites](https://apps.iris.to/) | Catalogs and launches web apps whose signed roots identify versions and whose Hashtree hashes verify the bytes. |

### 6.4 Listings, search, and markets

Listings describe what an author offers: a product, file, app, song, or service.
Nostr gives them signed authorship. `hashtree-nostr` makes event collections
portable, and `hashtree-index` supplies queryable indexes over content-addressed
data. Hashtree distributes the underlying files; FIPS connects peers; payment
adapters let applications settle purchases or metered service.

The same signed-event model supports social posts and public messages.
`nostr-pubsub` distributes live events; `hashtree-nostr` and `hashtree-index`
provide portable history and search. Applications choose moderation and ranking.

A publisher can curate a catalog, and readers can choose, mirror, combine, or
fork compatible catalogs. Search and ranking remain application and reader
policy. A verified index proves which snapshot was queried; it does not prove
that every possible listing was included or that a seller is trustworthy.

These are building blocks for marketplaces, rather than a complete replacement
for a marketplace's checkout, fulfillment, dispute handling, or reputation
policy. Iris Audio demonstrates shared music catalogs and search; Nostr VPN
provides a concrete market for paid exit bandwidth.

[Iris Market](https://market.iris.to/) brings gig-economy use cases into this
model: goods and skills, delivery and ride requests, service offers, and private
job orders. Public discovery uses signed Nostr listings; people arrange work
through private conversations. It is a [development prototype](https://github.com/irislib/iris-market),
with ordinary Nostr relays carrying discovery and messages and FIPS mesh
transport planned.

| Familiar service or dependency | Alternative in this ecosystem | Scope |
| --- | --- | --- |
| Email, phone-number, Google, or Apple sign-in | Nostr identity | Carry a public-key identity across compatible apps. |
| Banks, credit cards, and payment processors | Bitcoin, Lightning, Cashu | Payments and settlement; credit, deposit insurance, and chargebacks are separate services. Custody depends on the wallet or mint. |
| Centralized social media, public messaging, marketplaces, and search indexes | Nostr + `hashtree-nostr` + `hashtree-index` | Exchange signed posts, messages, and listings; query portable histories and catalogs. Applications supply moderation and market rules. |
| Centralized delivery and gig platforms | [Iris Market](https://market.iris.to/) | Prototype for goods, skills, delivery and ride requests, service offers, and private job orders. |
| WhatsApp, Signal, or Telegram | [`nostr-double-ratchet`](#nostr-double-ratchet) + [Iris Chat](https://irischat.org/) | End-to-end encrypted private conversations, groups, and linked devices over Nostr. |
| Tailscale private networking | [Nostr VPN / nvpn](https://nostrvpn.org/) | Connect a private device mesh using Nostr discovery and FIPS networking. |
| Cloudflare CDN content delivery | [Hashtree](https://hashtree.cc/) | Fetch and verify content from peers and caches; DNS, WAF, and edge compute are separate capabilities. |
| Dropbox or Google Drive file sync | [Iris Drive](https://getdrive.iris.to/) | Local-first files and synchronization over Hashtree. |
| GitHub repository hosting | [Hashtree Git](https://git.iris.to/quickstart.html) / [Iris Git](https://git.iris.to/about.html) | Push and fetch with Git over Hashtree. Browse repositories, issues, and pull requests in Iris Git. |

## 7. Social context and contextual naming

### 7.1 Social graph as local policy

[`nostr-social-graph`](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/nostr-social-graph)
turns follows, mutes, signed facts, and ratings into viewer-relative signals.
Each app chooses whose signals to trust, how far they travel, and how to handle
unknown identities. There is no global trust score.

| Input | Local decision |
| --- | --- |
| Follows, social distance, and mutes | Prioritize ordinary Nostr posts from authors near the viewer in the social graph; filter feeds, replies, notifications, profiles, and search results. |
| Machine observations and signed peer or service ratings | Prefer healthy FIPS and pub/sub peers, downrank degraded sources, and preserve exploration space for unknown peers. |
| UUID identity rosters, facts, and attestations | Keep identity consistent across keys and devices; rank contextual names and decide which claims an app accepts. |

The [`nostr-pubsub-social-graph`](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/nostr-pubsub/crates/nostr-pubsub-social-graph)
adapter uses social distance, nearby mutes, and signed service ratings to allow,
throttle, drop, or prioritize Nostr event authors and pub/sub peers.
[FIPS](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/fips)
publishes machine-generated peer ratings and can use selected rating authors to
order candidate peers during discovery.

[Hashtree](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/hashtree)
uses the graph for crawl scope, relay and storage access, mirror selection, and
profile search.

These signals can guide resource scheduling: Hashtree can prioritize socially
close or reputable peers, while FIPS can reserve connection slots or bandwidth.
Each node controls its schedule and can reserve capacity for unfamiliar peers.

### 7.2 Human names without a global namespace

Cryptographic keys are secure addresses but poor human names. Naming is a
signed search problem:

- Nostr profiles propose names for public keys.
- Fact events attach `name` claims to durable UUIDs and `controls` claims to
  keys, preserving identity while keys or names change.
- Hashtree stores provide exact tag lookup; `@hashtree/index` or another
  database can add tokenized search.
- Search returns candidates. Viewer-local follows, social distance, explicit
  trust, and application policy rank them.

Names are signed claims, not registrations. The same string can identify
several candidates. Each viewer resolves it through accepted authors, social
context, and private petnames while the key or UUID remains stable.

This follows the petname approach described in
[Zooko's original naming essay](https://www.cs.princeton.edu/courses/archive/spr17/cos518/papers/zooko-triangle.pdf)
and [An Introduction to Petname Systems](https://www.skyhunter.com/marcs/petnames/IntroPetNames.html):
published nicknames aid discovery; a name becomes a petname only when a viewer
adopts a private, unambiguous mapping to a secure identity.

The naming architecture combines Hashtree-backed profile search and social
ranking with `nostr-social-memory` UUID identities, petnames, aliases, and
multiple keys.

| Example app | Usage |
| --- | --- |
| [Nostr VPN](https://nostrvpn.org/) | Uses graph distance, mutes, and signed service ratings for peer and event admission. |
| [Iris Contacts](https://contacts.iris.to/) | Combines profiles, graph-ranked search, contextual names, and UUID-backed contacts encoded as fact snapshots. |
| [Iris Drive](https://getdrive.iris.to/) | Uses social context to rank profiles, search results, sharing contacts, and candidate providers. |

## 8. Payments

**Bitcoin** supplies the underlying money and on-chain settlement.
**Lightning** enables fast Bitcoin payments through payment channels.
**Cashu** adds mint-issued ecash for token transfers. These are complementary
tools with different trust models: Cashu holders trust their chosen mint to
honor redemption, while Lightning custody depends on the wallet or service.

[Cashu](https://cashu.space/) is
[Chaumian ecash](https://grokipedia.com/page/Ecash) for Bitcoin. A mint issues
[blind-signed bearer tokens](https://grokipedia.com/page/Blind_signature);
wallets pass them directly, and recipients swap or redeem them with the mint.
The mint rejects double-spends but cannot cryptographically link a redeemed
token to the withdrawal that created it.

[`cashu-service`](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/cashu-service)
adds sat-denominated useful-service receipts and bounded peer credit to that
token transfer and settlement. A node can accept a peer's credit up to a local
limit, then request settlement through an accepted Cashu mint, Lightning, or
another configured method.

Products choose pricing, credit limits, and settlement methods. The same
adapters can meter connectivity, bandwidth, storage, or routing, while free and
reciprocal routes remain available.

| Example app | Usage |
| --- | --- |
| [Nostr VPN](https://nostrvpn.org/) | Lets an exit node charge for forwarded traffic and settle the balance with Cashu. |

## 9. Products

More apps are listed at [apps.iris.to](https://apps.iris.to/).

| Product | Function | Links |
| --- | --- | --- |
| Iris Chat | Encrypted, local-first messaging without phone-number or email signup | [Product page](https://irischat.org/) · [Web app](https://chat.iris.to/) · [Source](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/iris-chat) |
| Iris Market | Marketplace prototype for goods, skills, deliveries, rides, and private orders | [Downloads](https://getmarket.iris.to/) · [Web app](https://market.iris.to/) · [Source](https://github.com/irislib/iris-market) |
| Iris Drive | Offline-first, content-addressed file sync and collaboration across devices, peers, and optional storage providers | [Product page](https://getdrive.iris.to/) · [Web app](https://drive.iris.to/) · [Native source](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/iris-drive) · [Web source](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/iris-drive-web) |
| Nostr VPN | A private mesh that connects directly when possible, and a public exit-node marketplace when you need an internet route | [Product page](https://nostrvpn.org/) · [Source](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/nostr-vpn) |
| Iris Contacts | Public-key profiles, social context, and local UUID-backed contacts without a global account directory | [Web app](https://contacts.iris.to/) · [Source](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/iris-contacts) |
| Iris Audio | A Hashtree-backed music catalog that demonstrates portable collection and search indexes | [Web app](https://audio.iris.to/) · [Source](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/iris-audio) |
| Iris Sites | A launcher and isolated browser runtime for web apps published as Hashtree directories | [App catalog](https://apps.iris.to/) · [Source](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/iris-sites) |
| Iris Git | Git repositories addressed through Nostr and Hashtree; `git-remote-htree` gives command-line Git fetch and push over `htree://` remotes | [Product page](https://git.iris.to/about.html) · [Web app](https://git.iris.to/) · [Source](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/iris-git) · [Remote helper](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/hashtree/rust/crates/git-remote-htree) |

### 9.1 Product composition

Current composition names integrations already present in product source and
ordinary product paths. Optional or in-progress paths are identified separately
and are not presented as shipped defaults.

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
| Iris Stack architecture | [iris-stack](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/iris-stack) · [GitHub mirror](https://github.com/irislib/iris-stack) |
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
| Iris Stack architecture and integration lab | [iris-stack](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/iris-stack) · [GitHub mirror](https://github.com/irislib/iris-stack) |
