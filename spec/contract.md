# Cross-platform boundaries for the first implementation

> **Refined 22 Dec 2026:** this was the original kit baseline. The authoritative
> concrete contracts are now [`bundle-v1.md`](bundle-v1.md) and
> [`link-v1.md`](link-v1.md), and the delivery decisions are in
> [`../docs/REFINED_PLAN.md`](../docs/REFINED_PLAN.md). Where this file and the
> refined documents differ: 15 s default reveal (not 45 s); timed expiry is
> experimental; revocation latency is next wake/sync; baseline security is
> signed manifest + per-object AEAD over LESC `*_AUTHEN` (mTLS optional);
> 4 MiB is cable/SD cap while BLE is capped at 256 KiB/session; the 5% wipe is
> replaced by 8–10% with a keep-approved-ID rule; and schemas use the refined
> root/asset/revocation field names. Keep this file for historical context.

The kit is a design baseline with synthetic examples. It contains no production tokens. Every new issuer integration starts in details-only mode. The publication protocol is provisional until W05 freezes the cross-language vectors and W10 reviews the security implementation.

## Policy and consent

Use five independent fields for authority, availability, sensitivity, freshness and user consent. A QR decoder never grants authorization. A departure time is not a ticket expiration unless the issuer makes it so. A stale live gate must not invalidate an otherwise current pass. If time is unknown hide validity-sensitive symbols. Use the original action for any app-only item. Never classify receipt of funds from a displayed request.

Temporary reveal defaults to 15 seconds with one manual extension (30 s maximum) and immediate Back clear. For a personally reviewed BC100 pilot the UI must explicitly identify the copy. A user can choose persistent display only for the reviewed, low-risk ID or this pilot after checking the payload. Remember approval on the reader against a stable item and the reviewed content digest. Sender input must never grant sleep consent. At every sleep reconstruct the approved frame from scratch or clear to neutral. Disable cached resume images and screenshots of sensitive views. On power loss the last image may remain visible.

## Version 1 package

Start with full snapshots only. No delta acceptance before full snapshots and tombstones survive fault injection. Encode the manifest with a maintained deterministic CBOR implementation, RFC 8949 core deterministic ordering. Reject indefinite lengths, duplicate keys, tags, floats, trailing bytes, unknown keys and nesting over eight. Strings are UTF-8 bounded to 256 bytes. Identifiers are random 16-byte binary values. UTC is integer seconds. Use explicit null for unknown optional times. Never allow absolute paths, credentials, PNRs, passport numbers or active content.

| Object | Required keys |
| --- | --- |
| Root | v=1, sender, recipient, generation (positive uint64), created, items, assets, revoked |
| Item | id, rev, kind, source, authority, checked, start, end, refreshBy, leg, label, views |
| Asset descriptor | id, owner, role, width, height, size, sha256 |
| Revocation | id, rev |

Kinds include personal-id, bc100-bound, interrail-mobile, event, boarding, rotating, voucher, request, bonus-proof, app-only, itinerary, book-link and payer. Reject payer and live secret payloads at import. Authority takes details, issuer-only, conditional-static or pilot. Use opaque IDs for linked asset views and optional leg IDs. Item view roles are details or symbol. Enforce one owner per asset. No orphan or duplicate entries. A phone-only card can have a redacted details frame, never a symbol. Books travel separately by OPDS or direct file copy.

Manifest cap 16 KiB, 32 items, at most 64 assets, 64 revocations and 4 MiB total transfer. A frame is exactly 480 by 800 or 800 by 480 pixels, 48,000 bytes, row-major 1 bpp, most significant bit first, black = 1. Reject a short, oversize or mismatched asset and out-of-range references. Compute SHA-256 integrity with standard libraries. Digests do not authenticate a publisher. Bind manifest and assets to an authenticated sender and recipient using an established reviewed implementation, with independent storage keys. Preflight total before allocation. No private enrollment or content until security review. Do not design new cryptography.

## Transfers and commit

The state machine is IDLE → HELLO → PLAN → STAGE → VERIFY → COMMIT → ACK. Single writer, idempotent final ACK and resumable durable offset by sender, generation and manifest digest. Query last committed generation after a lost response. Preserve the active snapshot on interruption. Separately authenticated revocations immediately suppress items, including after a failed transfer. Store generation and revocation floor away from removable storage. A failure to read trusted state hides protected items. At minimum MTU support transport fragmentation down to 20 available ATT bytes. No secrets in URLs or advertisements. Use app-specific UUIDs generated once and frozen in spec/link-v1.md during W23. Never reuse the camera characteristics.

Only the opt-in LAN experiment supports a conditional GET of /v1/readers/{opaqueId}/latest followed by immutable per-generation blobs referenced by opaque ID on the same origin. Authenticate the reader and authorize every object. Validate time, certificate and hostname. No catalog discovery of personal files. No device LAN listener is needed. The public test profile rejects all non-synthetic inputs.

## Typed failures

ClockUnknown, WrongOwner, MissingOriginal, NeedsIssuer, Unverified, Revoked, StaleMetadata, UnsupportedFormat, CorruptAsset, NoSpace, Busy, TransferInterrupted, SessionLost and OutcomeUnknown. Map each to a local message and recovery action. Never retry a shutter or a payment after an uncertain result. An expired boarding pass cannot be selected as the sleep fallback. On any failure restore the previous book position and leave the camera disarmed.

## Fixtures to add in W05

Encode one full snapshot with a single details card, one rotated two-view item, one tombstone and an empty catalog. Independently decode and compare fields and frame bytes in desktop and C++. Add Kotlin vectors in W24. Keep the synthetic inputs and expected results separate from the implementation. No real tickets in tests. Preserve the frozen outputs across all codebases.

## Encrypted Bluetooth edition

Apply spec/radio.md for primary ticket and status transfer. The standard interrail-mobile type stays issuer-only. W38 uses a separate isolated preview profile specified in docs/interrail.md. Never import that profile into a production catalog.
