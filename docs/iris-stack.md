# Iris Stack

## A Freedom Tech Toolkit

Iris Stack lets apps combine open building blocks without a platform account.
You choose whom to trust and where to keep your data.

- [**Identity and naming**](#identity) — use your Nostr identity across apps.
- [**Payments**](#payments) — send Bitcoin, Lightning or Cashu payments.
- [**Markets and search**](#listings-search-and-markets) — list offers and search independent catalogs.
- [**Private conversations**](#private-conversations) — encrypt messages and calls end to end.
- [**Networking**](#connectivity) — connect devices directly or through a FIPS mesh.
- [**Storage and delivery**](#verifiable-content-and-indexes) — verify files from any source with Hashtree.

> [Decentralize everything](../site/decentralize/index.html) compares these tools with familiar services.

<figure class="app-catalog">
  <a href="https://apps.iris.to/"><img src="./apps-iris-to.png" width="960" height="794" alt="Iris Apps launcher showing Social, Chat, Drive, Meet and other apps"></a>
  <figcaption>Browse <a href="#products">products</a> or open them in <a href="https://apps.iris.to/">Iris Apps</a>. <a href="https://irisdrive.org/">Iris Drive</a> can launch cached apps offline.</figcaption>
</figure>

## 1. Capability layers

When you send a file in Iris Chat, an encrypted Nostr message tells the
recipient which file to fetch. Hashtree retrieves and verifies the bytes.
FIPS can carry both transfers, directly or through other peers.

| Task | Component | Responsibility |
| --- | --- | --- |
| [Sign](#nostr-identity-and-signed-events) | Nostr | Identify the key that signed an event. |
| [Find and rank](#social-graph-as-local-policy) | `nostr-social-graph` | Interpret names, follows, mutes and claims from your point of view. |
| [Connect](#fips-authenticated-datagrams) | FIPS | Route encrypted packets between public keys. |
| [Stream bytes](#reliable-streams-with-fips-tcp) | `fips-tcp` | Deliver bytes reliably and in order. |
| [Subscribe](#nostr-pubsub-publish-subscribe) | `nostr-pubsub` | Find matching events and discard duplicates. |
| [Communicate privately](#private-conversations) | `nostr-double-ratchet` and `iris-calls` | Encrypt messages and calls end to end. |
| [Store and search](#hashtree-files-directories-and-routes) | Hashtree | Verify files, history and indexes by hash. |
| [Distribute software](#web-apps-and-updates-as-verified-directories) | Hashtree and Haps | Verify releases from a chosen publisher. |
| [Settle](#payments) | `cashu-service` | Track service receipts, credit limits and payments. |

## 2. Identity

### 2.1 Nostr identity and signed events

A [Nostr](https://github.com/nostr-protocol/nips) key can sign profiles,
messages, offers and software releases across apps. Anyone can verify the
signature. Each app decides what the signer may do. Devices and network
sessions can use separate keys.

### 2.2 Signed fact events

A [fact event](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/nostr-social-graph/nips/fact-events.md) records a signed
claim about a subject, such as a name for a contact or a device linked to a
profile. Others can dispute a claim. Its author can withdraw it.

The [identity continuity draft](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/nostr-social-graph/nips/identity-continuity.md)
lets a profile keep its ID as keys change. A reader verifies the profile's
UUID and founding event, then checks the signed device history. A new device
must accept its specific enrollment. In Iris Contacts, reporting a lost device
warns readers. Removing its access requires a separate roster change.

### 2.3 Naming and lookups

A search for “Alex” can return several signed profiles. Apps can rank matches
using [your social graph](#social-graph-as-local-policy). Once you choose a
match, keep its key or verified profile ID so a name change won't break the link.

## 3. Connectivity

### 3.1 FIPS authenticated datagrams

[FIPS](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/fips) (Free Internetworking Peering System) addresses a device by
public key. It encrypts traffic between neighbors and again between endpoints,
so an intermediate node can forward packets without reading the payload.

One mesh can span Ethernet, Bluetooth LE, UDP, TCP, Tor, WebSockets and WebRTC.
Native apps can send packets directly. An IPv6 adapter connects existing IP
software. For sustained transfers, FIPS can try a second route and shift traffic
to it while delivery improves.

Peers can set a free bandwidth limit for forwarding and file uploads
combined. The allowance refills continuously. Peers that contribute verified
data can earn extra capacity without a wallet. Operators can also enable
[paid forwarding](#payments).

### 3.2 Reliable streams with fips-tcp

[`fips-tcp`](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/fips-tcp) handles packet loss, ordering and flow control.
Chat uses these streams to sync linked devices and Drive uses them for
files. Only the recipient's app can confirm delivery or mark a message as seen.

## 4. Publish-subscribe and discovery

### 4.1 nostr-pubsub publish-subscribe

With [`nostr-pubsub`](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/nostr-pubsub), an app subscribes once using
[Nostr filters](https://github.com/nostr-protocol/nips/blob/master/01.md).
It can read from local indexes, FIPS peers and relays. Either peer can
subscribe or publish.

Over `fips-tcp`, peers announce matching event IDs (`INV`). The receiver
requests only missing events (`WANT`). The sender returns signed `EVENT`
messages. The same exchange handles live updates and catch-up.

### 4.2 Signed peer and service discovery

Signed announcements describe where a peer may be reachable and which
services it offers. Apps can also opt into [local network discovery](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/nostr-pubsub/crates/nostr-pubsub-fips)
with DNS-SD. This exposes the advertised identity, address, scope and service
to the local network. Native Iris Games can use it to find a nearby host
and fetch a signed game from the host's cache without internet access.

FIPS authenticates the peer. The app checks the service and permissions.
Native apps on one device can find each other over loopback and keep their
own external connections if a local peer exits.

## 5. Private conversations

### 5.1 nostr-double-ratchet

[`nostr-double-ratchet`](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/nostr-double-ratchet) encrypts Nostr events
end to end. In a direct conversation, the two devices advance their keys
as they exchange messages. In a group, each sender distributes keys over
private sessions, then publishes one encrypted event per ordinary message.

Iris Chat uses AppKeys to authorize linked devices. Relays support first
contact and catch-up after time offline. Connected devices can also exchange
live events over FIPS. Anyone with a private invitation link can read its
encrypted Hashtree record because the link contains the key.

### 5.2 Voice and video calls

[`iris-calls`](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/iris-calls) carries encrypted audio, video and screen
sharing over FIPS in Chat and Meet. In larger groups, peers can forward
encrypted media for other participants to reduce each sender's upload.
Iris Games uses the same library for voice chat.

## 6. Verifiable content and indexes

### 6.1 Hashtree files, directories, and routes

[Hashtree](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/hashtree) splits large files into chunks and stores directories
as lists of named entries. It encrypts data by default. Each hash identifies
the exact bytes to fetch. A cache, a peer or a [Blossom](https://github.com/hzrd149/blossom)
server can supply them. The [format specification](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/hashtree-spec) is a draft.

- **Reads.** `BlobRouter` checks every reply by hash. A miss applies only to
  that route. Each Hashtree forward consumes one hop of the search budget
  (HTL), even if FIPS crosses several network links to reach the next peer.
- **Writes.** `RoutedStore` directs writes, pins and cleanup to the app's
  chosen store. Compatible native apps can share immutable data in a local
  `PoolStore` without a daemon.
- **Paid retrieval.** The Rust router tries [paid providers](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/hashtree/docs/paid-retrieval.md)
  only if enabled and free routes return no data. A buyer can cap spending
  and use Cashu or agreed peer credit. A provider can fetch missing data
  from another peer within the hop limit. A separate storage lease pays
  a host to keep data for a fixed period.

### 6.2 Hashtree indexes for large datasets

A publisher can turn millions of records into a searchable snapshot. Readers
fetch just the blocks needed for a query. They can mirror a snapshot for
offline use, combine catalogs or publish a fork that reuses unchanged blocks.

[`hashtree-index`](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/hashtree/rust/crates/hashtree-index) and
[`@hashtree/index`](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/hashtree/ts/packages/hashtree-index) provide searchable
trees. [`hashtree-nostr`](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/hashtree/rust/crates/hashtree-nostr) indexes
signed events. [`@hashtree/collection`](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/hashtree/ts/packages/hashtree-collection)
groups records and indexes under one root. Iris Audio uses it to search
songs by title, artist or album.

### 6.3 Web apps and updates as verified directories

An `nhash` pins one version of an app. A publisher can sign a new root for
`npub/tree` when a version changes. Iris Drive checks the files and serves
apps on separate `iris.localhost` origins so they keep separate browser storage.

The experimental [Haps](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/haps) package manager
identifies software by publisher key and package name.
It verifies the signed release and files, then checks the user's audit policy
before installation. [`hashtree-updater`](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/hashtree/rust/crates/hashtree-updater)
supports both Haps packages and signed Hashtree release directories.

### 6.4 Listings, search, and markets

Iris Social combines live posts from `nostr-pubsub` with searchable history
from independent Hashtree indexes. A hash lets you verify which snapshot you
searched. Each publisher chooses what to include.

The Iris Market prototype ranks signed offers and requests locally. Its web
app can share public data over FIPS alongside Nostr relays. Buyers and sellers
use encrypted chat for orders. Optional Cashu escrow requires two of three
signatures to release funds.

### 6.5 Live video and torrents

[`iris-live`](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/iris-live) indexes a broadcast as it is recorded to Hashtree.
Viewers can join late, rewind or replay the recording at the same link.
Iris Video and Iris Games use it for streams.

Iris Torrents finds signed [NIP-35](https://github.com/nostr-protocol/nips/blob/master/35.md)
listings. It can stream Hashtree files from peers or Blossom and reach
traditional BitTorrent swarms through a Nostr VPN exit.

## 7. Social context and contextual naming

### 7.1 Social graph as local policy

[`nostr-social-graph`](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/nostr-social-graph) starts from a key you choose.
It uses follows, mutes, reports and personalized PageRank to decide how far
to explore the network. Two readers can see different results for the same
query.

Apps use these signals to rank posts, sellers and search results.
[`nostr-pubsub-social-graph`](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/nostr-pubsub/crates/nostr-pubsub-social-graph)
can also prioritize or limit events and peers using social distance and
signed service ratings.

### 7.2 Human names without a global namespace

Two people can publish the same name. A **petname** is a private label you
assign to one key or profile, such as “Alex from choir”. Iris Contacts keeps
your labels and notes local, separate from signed profiles and group lists.

## 8. Payments

Bitcoin provides on-chain settlement. Lightning moves bitcoin through payment
channels. [Cashu](https://cashu.space/) lets wallets exchange digital cash
issued by a mint. Holders rely on that mint to honor its tokens.

[`cashu-service`](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/cashu-service) handles token transfers. `cashu-credit`
tracks service receipts and caps how much a peer can owe. With
[`peer-payments`](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/cashu-service/crates/peer-payments), two peers can
offset what they owe each other without a mint.

A FIPS operator can charge a neighboring node to forward its traffic.
Nostr VPN's experimental market lets users buy internet access from an exit
node and pay by the byte through a Cashu channel. The exit can see destination
IP addresses.

## 9. Products

| Product | How it uses the stack | Links |
| --- | --- | --- |
| Iris Chat | Encrypt messages and calls, sync linked devices and share Hashtree attachments. | [Product page](https://irischat.org/) · [Web app](https://chat.iris.to/) · [Web source](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/iris-chat) · [Native source](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/iris-chat-rs) |
| Iris Meet | Join encrypted FIPS calls by link and share your screen. | [Web app](https://meet.iris.to/) · [Source](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/iris-meet) |
| Iris Drive | Sync files, share folders and back up to a friend's device or leased storage. | [Product page](https://irisdrive.org/) · [Web app](https://drive.iris.to/) · [Native source](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/iris-drive) · [Web source](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/iris-drive-web) |
| Nostr VPN | Connect approved devices over FIPS or reach private services through a local SOCKS5 or HTTP CONNECT proxy. | [Product page](https://nostrvpn.org/) · [Source](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/nostr-vpn) |
| Iris Login | Choose a saved Nostr account or connect a remote signer. | [Web app](https://login.iris.to/) · [Source](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/iris-kit/apps/login-bridge) |
| Iris Contacts | Keep private contacts and verify signed device histories. | [Web app](https://contacts.iris.to/) · [Source](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/iris-contacts) |
| Nostr Social Graph | Explore Nostr follow paths and distances. | [Web app](https://graph.iris.to/) · [Source](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/iris-graph) |
| Iris Social | Search indexed history, follow live posts and queue posts offline. | [Web app](https://social.iris.to/) · [Source](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/iris-social) |
| Iris Market | List goods and services or arrange deliveries and rides. | [Downloads](https://getmarket.iris.to/) · [Web app](https://market.iris.to/) · [Source](https://github.com/irislib/iris-market) |
| Iris Wallet | Send and receive Cashu and Lightning payments. | [Web app](https://wallet.iris.to/) · [Source](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/iris-wallet) |
| Iris Audio | Search and publish music catalogs on Hashtree. | [Web app](https://audio.iris.to/) · [Source](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/iris-audio) |
| Iris Video | Publish videos, watch live and rewind a broadcast. | [Web app](https://video.iris.to/) · [Source](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/iris-video) |
| Iris Torrents | Find, stream and share torrents from Nostr listings. | [Web app](https://torrents.iris.to/) · [Source](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/iris-torrents) |
| Iris Games | Play signed Haps games, join FIPS sessions and keep local saves. | [Web app](https://games.iris.to/) · [Source](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/iris-games) |
| Iris Calendar | Publish availability and manage bookings on Nostr. | [Web app](https://calendar.iris.to/) · [Source](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/iris-calendar) |
| Iris Boards | Organize shared tasks on Kanban boards. | [Web app](https://boards.iris.to/) · [Source](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/iris-boards) |
| Iris Maps | Use Hashtree maps offline. | [Web app](https://maps.iris.to/) · [Source](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/iris-maps) |
| Iris Apps | Launch Hashtree web apps on isolated origins. | [App catalog](https://apps.iris.to/) · [Source](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/iris-apps) |
| Iris App Store | Find and install signed Haps packages. | [Downloads](https://appstore.iris.to/) · [Source](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/haps) |
| Hashtree CLI | Publish files, mirror content and host Git repositories with `htree`. | [Product page](https://hashtree.cc/) · [Source](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/hashtree/rust/crates/hashtree-cli) |
| Iris Git | Browse Hashtree repositories and collaborate through Nostr issues and pull requests. | [Product page](https://git.iris.to/about.html) · [Web app](https://git.iris.to/) · [Source](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/iris-git) · [Git setup](https://git.iris.to/quickstart.html) |

### 9.1 Product composition

Apps choose their own permissions, storage and network connections.
[Iris Kit](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/iris-kit) lets web apps share sign-in and account switching.
With [`@iris/wallet`](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/iris-kit/packages/wallet),
approved apps can request payments from Iris Wallet without receiving the
recovery phrase.

Hashtree Git uses `git-remote-htree` to push and fetch over `htree://`.
The `htree issue` and `htree pr` commands share [NIP-34](https://github.com/nostr-protocol/nips/blob/master/34.md)
issues and pull requests with Iris Git.

## 10. Repository index

See the [ownership map](../stack.json) for protocol boundaries and the
[integration lab](integration-lab.md) for cross-product tests.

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
| Service credit and payments | [cashu-service](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/cashu-service) |
| Private-message ratchet | [nostr-double-ratchet](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/nostr-double-ratchet) · [GitHub mirror](https://github.com/irislib/nostr-double-ratchet) |
| Encrypted calls | [iris-calls](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/iris-calls) |
| Live streaming | [iris-live](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/iris-live) |
| Signed packages | [haps](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/haps) |
| Shared web integration | [iris-kit](https://git.iris.to/#/npub1xdhnr9mrv47kkrn95k6cwecearydeh8e895990n3acntwvmgk2dsdeeycm/iris-kit) · [GitHub mirror](https://github.com/mmalmi/iris-kit) |
