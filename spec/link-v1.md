# Link v1 — provisional BLE transport contract

Status: **provisional**. W23 must prove the radio role and W35 must freeze the
final UUIDs and record vectors before a client integration. This document makes
the fake peer and the host tests concrete; it is not evidence that the X4C can
advertise, bond, or sustain the session within its heap budget.

The transport carries `bundle-v1` bytes. It never carries live payer codes,
camera triggers, account sessions or plaintext private frames. Camera control
uses its own service and its own bond policy.

## 1. Roles and advertisement

Preferred topology: the X4C is the GATT **peripheral**; Android or a desktop is
the central. The reverse role (reader central, phone GATT server) is a fallback
only if W23 proves it is more reliable.

- Advertise a generic 128-bit service UUID and a resolvable private address for
  at most the manual/pairing window. Do not put the reader name, traveler,
  generation, battery level, itinerary, item count or issuer in advertising or
  scan response data. An ephemeral pairing label (e.g. `X4C-7F3A`) may appear
  only while the pairing window is open and must not become a stable identity.
- In Direction A, the reader **advertises**; it does not scan. "Automatic
  attempt windows" in the power policy are reader advertising windows; the
  phone owns discovery and its background limits apply. A 4 s window is not a
  measured discovery probability: start with 20 s on first manual attempt and
  only shorten after bench data.
- Do not boost fast advertising on every button/page turn. Fast (100 ms) is
  limited to explicit Sync/Pairing (60 s max); reconnect uses 1022.5 ms until
  the peer returns or the window closes. Never start Wi-Fi, and never retry
  because a BLE attempt failed.
- Reader-side admission limits both phone- and reader-initiated sessions:
  at most four sessions per rolling 24 h, ≥30 min apart, ≤60 s each (or a
  measured cap derived from throughput). Excess connections get a signed
  `BUSY` status and are closed; the phone cannot bypass the power budget.
- One active writer at a time. A takeover requires local physical confirmation
  and a signed takeover record carrying the old writer, generation floor and
  tombstones; clears pending resumable state for the previous writer. The new
  writer starts above the old floor.

Provisional UUIDs for the fake peer (TEST-ONLY until W23 freezes them):

| Role | UUID |
| --- | --- |
| Service | `7d3a0001-6f2a-4d5f-8a6b-1c2d3e4f5a6b` |
| RX (write with response) | `7d3a0002-6f2a-4d5f-8a6b-1c2d3e4f5a6b` |
| TX (indication) | `7d3a0003-6f2a-4d5f-8a6b-1c2d3e4f5a6b` |
| Status (read, encrypted) | `7d3a0004-6f2a-4d5f-8a6b-1c2d3e4f5a6b` |

They are deliberately unrelated to Furble's camera characteristics. Any
change requires a new service revision, not a silent reuse.

## 2. Security layers

1. **Link layer:** LE Secure Connections, authenticated pairing with numeric
   comparison shown on both screens, encryption and a recognised bond for every
   private read, write, indication or subscription. Characteristics for this
   service use `*_AUTHEN`, not `*_ENC`. Build with `SM_LEGACY=n`,
   `SM_SC_ONLY=1`, `SM_LVL=4` (Kconfig) and verify the generated
   `sdkconfig.h`; runtime `setSecurityAuth` alone cannot disable legacy pairing.
   Reject Just Works, legacy pairing, an unknown bond and a downgraded session.
   Do not use a Bluetooth address as the principal. NimBLE security settings
   are global: serialize camera and travel security changes and use separate
   service UUIDs and bond policies. Tear down unknown inbound links in ≤2 s.
2. **Application layer (baseline):** a signed manifest plus per-object AEAD
   with a pinned publisher key and recipient binding (Ed25519/ECDSA P-256
   signature, AEAD with an enrollment-derived key). The signature covers
   writer, reader, generation, manifest digest and assets; each private asset
   is independently encrypted. This protects content even if a link or bond is
   compromised and survives object-boundary resume after a fresh session.
   **Mutual TLS 1.3 is an optional experiment, not a v1 requirement.** The
   firmware's HTTP TLS stack is wolfSSL 5.7.2; Mbed TLS TLS 1.3 is disabled by
   default in ESP-IDF 5.5 and would be a second stack. Do not add it unless a
   measured heap/throughput gate justifies it.
3. **Content layer:** `bundle-v1` authentication and local storage protection.
   Link encryption alone does not make a copied SD card safe. A reference HMAC
   in this kit is a **test harness**, not a production substitute.

Do not invent cryptography. Furble's companion is **LE Just Works + optional
plaintext-NVS HMAC**, and its characteristics use `*_ENC`; that is not the
travel profile. Do not claim LESC/MITM while reusing it. If the build cannot
provide the reviewed profile, block private BLE and keep the encrypted cable
path. The public/synthetic fixture path may still run. The desktop OS may not
expose a numeric-comparison prompt through Bleak; record that limitation and
do not silently fall back to Just Works for private content.

## 3. Framing

GATT is treated as one reliable ordered byte stream in each direction. The
outer ATT segment is:

```
uint16 sequence   big-endian, starts at 0, never wraps
bytes  fragment   min(ATT_MTU - 3, 512) - 2 bytes
```

At MTU 23 the fragment carries 18 opaque bytes. A gap, duplicate, sequence
wrap, timeout or disconnect closes the session; the receiver must not splice
bytes from two sessions. A reconnect creates a fresh authenticated session and
resumes only at a durable application offset.

Inside the stream, records are length-prefixed:

```
uint8  type
uint16 body_len   big-endian, 0..4096
bytes  body       canonical CBOR map for control, or a DATA chunk
```

A sender MUST NOT queue an unbounded number of indications. One outstanding
operation per direction is sufficient for v1. The receiver applies backpressure
by delaying the next ACK.

## 4. State machine

```
IDLE -> DISCOVER -> CONNECT -> AUTH -> HELLO -> PLAN
     -> (STATUS | STAGE -> VERIFY -> COMMIT -> ACK) -> IDLE
```

- Sync must run from a dedicated sync screen that releases book/font/cache
  buffers. Before opening the radio require measured free internal memory
  ≥100 KB and largest block ≥32 KB on the target build; otherwise show
  "close the book / use cable". NimBLE host pools may live in PSRAM; controller
  buffers, task stacks, TLS/crypto temporaries and GATT objects stay internal.
  Do not run TLS in the NimBLE host callback/task. Extend CrossPoint's existing
  `RadioPolicy`/`radioVerdict` with SYNC/CAMERA states instead of adding a
  competing lease.
- `AUTH` completes link authentication and verifies the signed manifest/AEAD
  envelope. No private field is readable before it.
- `HELLO` carries protocol range, writer, reader, generation, manifest digest,
  free space and maximum record. Incompatible major versions reject.
- `PLAN` returns `accept`, the missing object digests and a status. If the
  reader's committed generation and digest match, the sender sends no artwork.
- `STAGE` transfers only absent assets, at bounded offsets. Data for an unknown
  object, wrong digest or stale generation is rejected before staging.
- `VERIFY` recomputes lengths and digests; `COMMIT` publishes atomically and
  returns the committed generation. A repeated COMMIT is idempotent; after a
  lost response the sender queries status rather than resending artwork.
- Revocations are authenticated control objects and take effect before a full
  snapshot commit. A failed transfer must not resurrect a revoked item.

## 5. Message bodies (v1, CBOR maps)

| Type | Name | Required fields |
| --- | --- | --- |
| `0x01` | HELLO | `v`, `writer`, `reader`, `generation`, `manifest`, `free`, `max_record` |
| `0x02` | PLAN | `accept`, `need` (array of 32-byte digests), `status` |
| `0x03` | STATUS | `generation`, `manifest`, `revoked_floor` |
| `0x04` | BEGIN | `object` (32-byte digest), `size`, `offset` |
| `0x05` | DATA | `object`, `offset`, `bytes` |
| `0x06` | ACK | `object`, `durable` |
| `0x07` | VERIFY | `manifest`, `assets` (array of digests) |
| `0x08` | COMMIT | `generation`, `manifest` |
| `0x09` | ABORT | `code`, `detail` (short, no private data) |
| `0x0A` | REVOKE | `id`, `rev`, `generation` |

`writer` and `reader` are the 16-byte identifiers from bundle v1. `manifest`
and object identities are SHA-256 bytes. Status messages MUST NOT contain
traveler names, PNRs, ticket payloads or issuer account data.

Error codes: `AUTH`, `VERSION`, `BUSY`, `CLOCK`, `NO_SPACE`, `BAD_OFFSET`,
`DIGEST`, `STALE`, `UNSUPPORTED`, `REVOKED`, `INTERNAL`, `INTERRUPTED`.
Messages never carry the erroneous bytes back.

## 6. Bounds and deadlines

| Operation | Bound |
| --- | --- |
| Manual sync/pairing advertising window | 20 s first attempt, pair visible ≤60 s |
| Automatic Travel-mode advertising window | 4 s after a measured discovery probability; max four sessions per rolling 24 h, ≥30 min apart |
| Two consecutive automatic misses | suspend automatic attempts until deliberate manual success |
| Pairing / numeric comparison | 60 s on explicit action; extend while pairing is in progress |
| Security handshake | 20 s (do not use a 5 s no-progress timer during ECDH/user confirmation) |
| Data progress | 10 s between durable chunks; 5 s was too aggressive for a handshake |
| Active session total | derived: handshake + object bytes / measured rate + 2×RTT + margin; **not** a fixed 60 s when TLS is used |
| Record body | 4096 bytes |
| BLE transfer cap | **256 KiB per session** (measured cap; cable/SD is 4 MiB) |
| Cable/SD bundle | 4 MiB assets, 16 KiB manifest |
| Stored sessions | one resumable generation per writer/reader |
| Revocation latency | next wake/sync while offline or asleep; never claim "immediate" |
| Time anchor | last_trusted_utc + monotonic elapsed; uncertain after RTC rollback or >24 h; phone time is "phone time" unless signed |

No periodic ping, keepalive or scheduled wake is part of v1. A connection or
an ACK proves transport progress only. It does not advance an issuer
observation, a Rail Planner check, a payment state or a camera exposure. A
revoked item is never selected for sleep and is cleared before other UI on the
next wake; an offline reader cannot learn a revocation until a later sync.

## 7. Fake peer and tests

`tests/test_link.py` exercises framing, offsets and resume against an
in-memory peer. It must not claim radio, bond, MTU or power verification.

| ID | Test | Pass evidence |
| --- | --- | --- |
| BT01 | MTU 23: every record fragmented into 18-byte fragments | Byte-identical reassembly, no out-of-bounds read |
| BT02 | Drop/duplicate/reorder a fragment and exhaust sequence | Session aborts; no partial publish; fresh session required |
| BT03 | Wrong writer, missing application auth, stale bond | No private read/indication; status hidden |
| BT04 | Interrupt at every phase; repeat final ACK | Old or new complete generation only; duplicate ACK harmless |
| BT05 | Unchanged generation | Zero frame bytes; no redraw |
| BT06 | Changed 48,000-byte frame at MTU ≥247/2M, and at MTU 23 with notifications or cable fallback | At MTU ≥247: p95 ≤10 s. At MTU 23: ≤60 s with notifications or label BLE unsupported and use cable. Measure both; do not publish one number. |
| BT07 | Phone off 72 h, desktop sender, then cable recovery; hostile phone opens extra sessions | No automatic Wi-Fi; reader admission rejects excess sessions; revoke/recheck path works; no secret in logs |
| BT08 | Takeover/re-enrollment: new writer below old floor, old phone, old SD, revoked item in newest slot | Old floor/tombstones carried; old snapshot/phone rejected; revoked item cleared before other UI on wake; no resurrection |
| BT09 | Time/RTC: rollback, >24 h offline, 72 h drift at 5°/25°C | Uncertain time hides <24 h symbols; no BLE ACK advances source observation; drift ≤2 min/day before any scheduled wake experiment |

Host tests cannot establish antenna range, OS pairing, heap, camera coexistence
or battery cost. Those remain W23/W35/W40 bench gates.

## 8. Open decisions before W35

1. Dump the **actual generated** `sdkconfig.h` for `env:x4c`: roles,
   `MAX_CONNECTIONS`, ATT MTU, `SM_LEGACY`, `SM_SC_ONLY`, `SM_LVL`,
   `HOST_TASK_STACK_SIZE`, `MSYS_*`. If the prebuilt core cannot be rebuilt
   with SC-only/authenticated LESC, block private BLE.
2. Is the X4C peripheral + page-turner central / camera bond coexistence
   available sequentially and, only if measured, concurrently? Record roles,
   bonds, MTU, internal heap and link map. Use a separate travel server;
   Furble shares its NimBLE server with Sony discovery and does not tear down
   unknown links.
3. Does the platform support authenticated LESC numeric comparison on Android
   and macOS? Desktop numeric comparison / RPA behavior through Bleak is
   unproven. If it fails, cable remains the primary path; do not fall back to
   Just Works for private content. A signed-manifest/AEAD design is the
   baseline, so mTLS is not a blocker.
4. Where are application keys stored, and what does a physical flash read
   reveal? Without a defensible answer, private content is excluded or limited
   to the explicitly accepted T1 risk. Flash encryption + secure boot require
   irreversible eFuse provisioning and change recovery; decide explicitly.
5. Can a 48 kB transfer + handshake fit the measured session cap at the chosen
   MTU? If MTU 23 cannot finish within the cap with notifications, declare BLE
   unsupported at MTU 23 and use cable. Do not promise 10 s at MTU 23.
6. Can camera and phone coexist without silently displacing the companion? If
   not, the bridge is a deliberate takeover with reconnection instructions;
   keep separate service UUIDs and bond namespaces.

These are gates, not implementation details.
