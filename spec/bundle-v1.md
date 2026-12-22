# Bundle v1 — canonical catalog and frame format

Status: **frozen for synthetic integration**. This document resolves W05's
manifest/schema decision. It is deliberately narrower than the travel plan:
it is a local, signed snapshot for a personal reader, not a payment or issuer
protocol. Production private content is blocked until W10's key-custody review.

Normative words are MUST, MUST NOT, SHOULD and MAY.

## 1. Scope

Bundle v1 carries one full snapshot of non-executable display material from one
enrolled writer to one enrolled reader. It has no delta patches, no remote
resource loading, no executable content and no credentials. The reader chooses
an item; the item points at immutable 1-bit frames or UTF-8 text.

A bundle is not evidence that an issuer accepts a displayed credential. The
`authority` field records the reviewed route, not a validator result.

## 2. Encoding

- The manifest is CBOR matching RFC 8949 **core deterministic encoding**:
  definite lengths only, shortest integer form, map keys sorted bytewise by
  their encoded form, no duplicate keys, no tags, no floats, no indefinite
  values, no trailing bytes. Strings MUST be valid UTF-8 and at most 256 bytes.
- The implementation MUST reject nesting deeper than 8 and any manifest larger
  than 16 KiB before allocating containers from untrusted counts.
- Binary identifiers are exactly 16 random bytes. Do not use display names,
  account numbers, card prefixes, PNRs or issuer serials as identifiers.
- UTC instants are signed integer seconds since the Unix epoch. Local-zone
  rules belong in the reader's itinerary view, never in a validity comparison.
- Optional unknown times MUST be explicit `null`. Do not omit a key to mean
  "unknown" and do not invent an end date. `refreshBy=null` means no publisher
  renewal promise was established.
- An item's `views` order is presentation order. Asset bytes are concatenated
  in the manifest's `assets` array order in the bundle envelope.

## 3. Root map

| Key | Type | Requirement |
| --- | --- | --- |
| `v` | uint | Exactly `1`. |
| `sender` | bytes(16) | Enrolled writer identity for this snapshot. |
| `recipient` | bytes(16) | The one reader allowed to use the snapshot. |
| `generation` | uint64 | Positive, strictly increasing per `(sender, recipient)`. |
| `created` | int | Publisher's UTC creation time. |
| `items` | array | 0–32 items. |
| `assets` | array | 0–64 asset descriptors. |
| `revoked` | array | 0–64 authenticated revocations. |

Unknown root keys MUST be rejected in v1. A future schema gets a new version;
it does not smuggle fields into v1.

## 4. Item map

| Key | Type | Requirement |
| --- | --- | --- |
| `id` | bytes(16) | Opaque, stable per right/object. |
| `rev` | uint64 | Positive item revision. A newer revision replaces the view set. |
| `kind` | text enum | `personal-id`, `bc100-bound`, `interrail-mobile`, `event`, `boarding`, `rotating`, `voucher`, `request`, `bonus-proof`, `app-only`, `itinerary`, `book-link`, `payer`, `synthetic`. |
| `source` | text enum | `manual`, `pdf`, `pkpass`, `image`, `feed`, `synthetic`. |
| `authority` | text enum | `details`, `issuer-only`, `conditional-static`, `pilot`. |
| `sensitivity` | text enum | `public`, `personal`, `bearer`. |
| `status` | text enum | `available`, `unverified`, `withdrawn`. |
| `checked` | int | Last source observation or explicit user confirmation, UTC. |
| `start` | int or null | Validity start; null means unknown. |
| `end` | int or null | Validity end; null means unknown. Never inferred from a journey. |
| `refreshBy` | int or null | Publisher renewal deadline; null means none established. |
| `leg` | bytes(16) or null | Optional opaque itinerary leg. |
| `label` | text | User-facing label, at most 256 UTF-8 bytes. Must not contain a bearer code. |
| `views` | array | 1–8 asset IDs. `details` and/or `symbol` roles as allowed below. |
| `reviewed` | bool | Publisher's assertion that the payload was reviewed for this authority route. Not user consent. |

The reader MUST NOT treat `reviewed=true` as permission to persist a symbol or
to skip issuer requirements. Sleep/reveal consent is local, bound to the
reviewed content digest and the exact item ID; sender input never grants it.

### Kind and authority matrix (v1)

| Kind | Allowed authority | Symbol view | Default reader policy |
| --- | --- | --- | --- |
| `synthetic` | `details` or `conditional-static` | Only with `conditional-static` + `reviewed=true` | Test fixtures only; never shown as a real credential. |
| `itinerary`, `book-link` | `details` | No | Local details, no admission claim. |
| `app-only`, `rotating`, `payer` | `issuer-only` | No | Reject symbol import in v1 and omit the item from the reader; the official action stays on the phone. |
| `interrail-mobile` | `issuer-only` | No in normal catalog | Rail Planner original; W38 preview is separate. |
| `bonus-proof`, `voucher`, `request` | `details` or `conditional-static` | Details only unless explicitly reviewed | Never persistent; short reveal only for a reviewed static asset. |
| `boarding`, `event` | `details` or `conditional-static` | Allowed only with `conditional-static` | Short reveal only; never persistent. |
| `personal-id` | `conditional-static` or `pilot` | Allowed after review | Persistent only with local consent and policy pass. |
| `bc100-bound` | `issuer-only` or `pilot` | Only `pilot` after written issuer check | Omit unless a self-contained details card exists; the original remains the credential and no validity is claimed. |

`payer` is **rejected** by the v1 importer, not merely hidden. A code that
authorizes spending is not display material.

### No action prompts on the reader

A details text asset or `label` MUST NOT tell the reader to use a phone or app,
and MUST NOT say an official app, original or phone is required or missing.
Unsupported items are omitted silently; the publisher does not turn the reader
into a notification surface for actions it cannot take. Permitted text is
self-contained content plus source/freshness labels such as `Checked 12:40`.
The admission/display layer MUST reject or drop offending text before
rendering; a low-level decoder may return the raw UTF-8 text to that layer.
Publishers and importers SHOULD omit offending items at build time.

## 5. Asset descriptor

| Key | Type | Requirement |
| --- | --- | --- |
| `id` | bytes(16) | Unique within the snapshot. |
| `owner` | bytes(16) | Must equal an item `id`. One owner per asset. |
| `role` | text | `details` or `symbol`. |
| `width` | uint or null | Frame width in pixels, or null for UTF-8. |
| `height` | uint or null | Frame height in pixels, or null for UTF-8. |
| `size` | uint | Exact byte length of this asset in the envelope. Each asset is at most 4 MiB. |
| `sha256` | bytes(32) | SHA-256 of the exact asset bytes. Integrity only. |

Frame assets MUST be exactly `480 × 800` or `800 × 480` pixels and 48,000
bytes: row-major, one bit per pixel, most significant bit first, `1` = black,
no row padding, no compression, no color tray. A text asset has `null`
dimensions and MUST be valid UTF-8. The reader MUST reject clipping, dithering,
interpolation, palette conversion, inversion, animation or unknown formats.

The manifest plus the concatenated asset blob MUST NOT exceed 4 MiB. The
16 KiB manifest cap applies separately, before allocation.

## 6. Revocations

`revoked` is an array of maps:

| Key | Type | Requirement |
| --- | --- | --- |
| `id` | bytes(16) | Item being revoked or deleted. |
| `rev` | uint64 | Revision at which the revocation takes effect. |

An authenticated revocation MUST take precedence over a missing item or a
failed later transfer. The reader retains a generation/revocation floor in
protected storage separate from the SD card. Replaying an older snapshot with
a higher revision does not revive an item. Revocations are never inferred from
expiry, silence or the absence of a source.

## 7. Bundle envelope

```
"MAGIC X4CT1"        5 bytes
manifest_len        4 bytes, unsigned big-endian, 1..16384
manifest            canonical CBOR bytes
asset_blob          asset bytes in manifest `assets` order
auth_tag            32 bytes
```

`auth_tag = HMAC-SHA256(key, "X4CT1-bundle-v1\0" || uint32(manifest_len) ||
manifest || asset_blob)`.

The HMAC is the **reference-kit authenticator only**. It is not a production
design and does not provide encryption or key custody. A production build must
use the reviewed authenticated channel in `spec/link-v1.md`, keep keys out of
the SD card, and bind sender, recipient, generation and manifest digest. The
test key in `fixtures/keys/synthetic.json` MUST never be used for private data.

The receiver MUST verify the tag before parsing, enforce manifest/asset caps
before allocation, reject unknown critical fields, and publish only a complete
snapshot. A digest match alone is not authentication.

## 8. Two-slot commit

The SD layout is:

```
travel-data/a/manifest.cbor
travel-data/a/assets/<sha256-hex>
travel-data/a/commit.cbor
travel-data/b/...                         # same shape
state/floor                               # 8-byte generation floor
```

Publication order: clear inactive slot → write assets → write manifest → close
and flush → read back and verify → write commit (generation and manifest
digest) → advance floor. Boot selects the highest generation whose commit,
manifest digest, asset digests and authentication all pass and whose generation
is at least the floor. If both slots are invalid or protected state is missing,
protected items MUST be hidden; the reader may still show public book content.
A failed transfer leaves the previous complete slot intact. The final ACK is
idempotent and may be repeated; it names the committed generation only.

## 9. Test vectors (normative shape)

`fixtures/bundles/` contains a synthetic full snapshot with:

- one `synthetic` item (public sensitivity, `conditional-static` authority,
  `reviewed=true`) with a details text asset and a 480×800 non-blank synthetic
  test-pattern frame (the optical Aztec/QR PBMs are separate fixtures);
- one revocation entry for a separate opaque ID that is not an active item;
- a second generation that replaces the frame asset and bumps the item
  revision;
- malformed fixtures generated by tests for duplicate keys, non-canonical
  integers, trailing bytes, wrong digest, truncated envelope, oversized
  manifest, unknown root key, orphan asset, bad frame dimensions and a
  stale-generation restore.

The committed Python-generated bundles and optical PBMs are reproducible with
`tools/make_fixtures.py`. They are not yet a schema release: an independent
C++/Kotlin decoder must produce the same manifest bytes, asset digests and
decoded payload bytes before the cross-language gate can pass.

## 10. What this format does not solve

- It does not prove issuer acceptance or current validity.
- It does not make a bound BC100 or Interrail pass phone-free.
- It does not protect a bearer code from a photograph.
- It does not provide an RTC wake source, a secure element or remote erase.
- It does not authorize payments, admission, travel or account access.

Those remain separate gates and are intentionally outside bundle v1.
