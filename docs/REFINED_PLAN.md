# X4C Travel + Camera — Refined Implementation Plan

**Revision 2 · 22 December 2026 · personal pilot for Max Rink**

This document is the authoritative plan. It supersedes the schedule, gate
wording and several factual claims in
[`X4C-Travel-Camera-Plan.md`](X4C-Travel-Camera-Plan.md). The original remains
valuable for its detailed research and architecture; its corrections and
unresolved claims are listed in [`PLAN_CORRECTIONS.md`](PLAN_CORRECTIONS.md).

**Status of this revision:** desk research, source checks and host fixtures
only. No personal device, account, camera, ticket or terminal was tested; no
firmware was flashed; no payment, booking, admission or account action was
taken. All future-tense engineering work below is a proposal.

---

## 0. Decision in one page

1. **Build a cable-first offline travel display on the X4 Classic; treat BLE
   as a conditional optimisation.** The reader must be useful with the phone
   off after setup: open the book where it was left, show a reviewed local
   itinerary/pass card, and return to the book. Android is the first optional
   sender; desktop import and microSD/USB are the recovery path.
2. **The trip is not phone-free for a bound BC100 or a mobile Interrail Pass.**
   A Navigator-bound BC100 is class E; its Aztec copy, if a legitimate source
   exists, is a personal convenience display labelled “Copy • Navigator
   backup”, with the original available. A pre-binding BC100 PDF/print route
   is a customer-service-requested, irreversible alternative — not a fallback
   after binding. Interrail mobile inspection needs Rail Planner; paper Pass
   is the independent route only where offered and after its own setup rules.
3. **Do not start with firmware or camera work.** Spend the first week on the
   two product-killing questions: (a) exact unit recovery/install route and
   key-custody tier; (b) whether a legitimate, fresh BC100 symbol source exists
   and what its refresh/renewal behaviour is. Camera is a later, explicitly
   optional phase with one named body.
4. **Make the security boundary honest.** The reader has no verified secure
   element, no proven secure boot/flash-encryption setup and a plaintext NVS /
   SD environment. Tier 0 (public/synthetic) is always allowed; Tier 1
   (personal ID) is a consciously accepted device-theft risk; Tier 2 (bearer
   or live payment credentials) is out of scope until key isolation is proven.
5. **Cut or defer the high-cost, low-certainty work from v1:** payer payment
   codes, live flight/DB feeds, timed wake/expiry promises, autonomous
   reminders, rotating/app-only tickets, desktop BLE publishing, multi-server
   library automation, multiple camera profiles, geotagging/IMU gestures/bulb,
   and any plan that requires a phone prompt while claiming “phone off”.
6. **One schedule, not three:** roughly **13–16 engineer-weeks** to the first
   field-pilot gates plus a 4-week elapsed measurement tail (7-day soak and a
   21-day run). A minimal reader MVP is **5–7 weeks**. The original 8-week
   core and 15–20-week hero claims cannot both stand.

### What success looks like for the first pilot

On a charged X4C with the phone powered off, server stopped and Wi-Fi disabled:

- open the book at its exact prior location, hold the chosen travel gesture
  and see the reviewed local journey card or eligible synthetic/test symbol;
- Back restores the book; no unrelated page turn, screenshot, shutter or
  network start occurs;
- reboot/cold boot returns to the book, not to an armed shutter or a lost
  catalog; a failed update restores the previous complete generation;
- the screen reports source time, last check, and what the phone or original
  is still required for;
- none of the acceptance claims below are made if the corresponding hardware
  or issuer gate did not run.

---

## 1. Scope, non-goals and data tiers

### In scope for the first pilot (in order)

| Workstream | First-pilot deliverable | Explicit boundary |
| --- | --- | --- |
| Recovery and baseline | Read-only unit inventory, source lock, recoverable-spare decision, CN install/unlock decision | No blind flashing, fuse writes or partition experiments |
| Reader display | Local catalog, one shortcut, journey deck, exact return to book, sanitized sleep state | Synthetic/public first; personal ID only after consent + review |
| Bundle/store | `bundle-v1` canonical CBOR, 48 kB frames, two-slot atomic publish, tombstones and floor | Authenticated reference HMAC is not production crypto |
| Ingestion | Desktop file picker/importer; Android share/document picker; cable recovery | No mailbox scanning, scraping, protected-screen capture or account bots |
| Optional BLE | Role/heap/MTU probe, then LESC `*_AUTHEN` link + signed manifest/per-object AEAD, resumable offsets | Cable-only label is the fallback; mTLS 1.3 is optional; no silent Wi-Fi fallback |
| Travel content | Itinerary cards, class A–E readiness, manual static snapshots, original-document reminders | Bound BC100 = E; Interrail mobile = app required; no “valid” claim from a local timer |
| Books | Jellyfin/Calibre/OPDS or direct EPUB delivery, read-only progress experiment | No new EPUB renderer; no unverified bidirectional progress writes |
| Camera (later) | Furble portable export → bridge capture → one direct owned body | No hardware/body means experimental only; bridge is not phone-free camera |
| Power/bench | Synthetic optical fixtures, fake link/store tests, measured power protocol | No 21-day claim without full run; simulator is not optical/energy evidence |
| App/APK research | Static artifact inventory and precise source/export questions | No auth bypass, token extraction, secret storage or live inspection |

### Explicit non-goals for v1

- No general-purpose payment credential, payer-side Alipay/Weixin code,
  contactless terminal, NFC, “Paid” inference, or stored spend token.
- No live Lufthansa/DB status feed on the reader. The bounded power model
  cannot support a five-minute freshness promise; the 5-minute rule applies
  only to a live observation received in the same session. Cached snapshots
  show “last checked”, and the reader never claims live status.
- No autonomous/timed wake, periodic reminder alarm or “expires at 03:00”
  guarantee. Reminders are evaluated at wake and shown as due; a timed sleep
  option stays experimental until a wake source is proven.
- No desktop BLE publisher in the default build. Desktop uses cable/SD;
  Android is the only optional BLE sender initially.
- No Interrail pass reproduction for inspection, no Rail Planner code
  generation and no app instrumentation beyond an explicitly reviewed static
  artifact study.
- No claim that a bound BC100 copy is valid. No automatic conversion of a
  bound card; no request for a pre-binding PDF without understanding that it
  disables Navigator Handy-Ticket use.
- No payment receive screen in v1. A payment-request card is deferred research;
  a displayed request is never “paid”.
- No multi-profile camera support, no DJI stills, no LUMIX/Sony promise, no
  geotag while moving, no IMU gesture shutter, no bulb without a body-side
  limit, no automatic intervalometer resume.
- No multi-server library automation (*arr/BookOrbit/Grimmory) or Cloud/account
  credentials on the reader. One working Jellyfin or Calibre path is enough.

### Data tiers and key custody

| Tier | Examples | v1 rule | Required control |
| --- | --- | --- | --- |
| **T0 public/synthetic** | EPUB, public itinerary text, synthetic QR/Aztec PBMs, FOSDEM agenda, fake admission passes | Allowed on SD/cable/host from day one | Integrity/digest, bounded parser, no executable content |
| **T1 personal ID** | Reviewed BC100 pilot copy, personal itinerary, hotel/seat details, static booking reference | Allowed only after local confirmation and acceptance of device-theft risk | Encrypted SD/application-layer auth; keys not on SD; explicit label; retention/purge; clear transient frames |
| **T2 bearer/secret** | Single-use event/payment code, live wallet token, rotating boarding pass, account session, document number/passport scan | **Excluded** until key isolation and issuer terms are established | Separate security review; no “just encrypt the SD card” claim |

The current unit has no verified secure element or secure-boot/flash-encryption
posture. A physical flash reader can extract NVS/SD keys. Therefore T1 is a
privacy/retention convenience, not protection against a determined thief; T2
is not made safe by adding a display. Do not write fuses or erase the chip to
solve this; resolve the policy first.

---

## 2. Facts that changed the design

The following corrections come from the dated review reports in
[`research/`](research/) and the source audit in
[`SOURCE_AUDIT.md`](SOURCE_AUDIT.md). They are not optional editorial notes;
each changes a requirement or a claim.

| Topic | Original v1 claim | Checked result and required change |
| --- | --- | --- |
| X4C connector | “two ports”, “USB-C”, data cable | X4C has **no USB-C**; one 4-pin magnetic pogo connector/adapter. Test both magnet orientations, not two ports. |
| Recovery | Only web/unlocker + SD backup mentioned | Pinned CrossPoint has a native **SD firmware updater** (`SdFirmwareUpdateActivity`, Power+Down at boot, validates image, writes inactive slot, switches `otadata`); requires CrossPoint already in a slot and accepts untagged images. |
| CN install | Treated as routine after unlock | Official web-installer list omits X4 Classic on pin and develop; open CN unlock attempts failed (`BadCertificate`). Treat flashing as blocked until a dated, unit-specific check passes. Do not both “use the unlocker” and “never write fuses”. |
| Debug vs release | `x4c` build used for latency | `[env:x4c]` waits 250 ms for serial, enables test hooks, `LOG_LEVEL=2`, and lacks tuned sdkconfig. Measure on `x4c-gh_release`; travel overlay should extend release flags. |
| Screenshot paths | Only “remove serial test hooks” | `CMD:SCREENSHOT` dumps the framebuffer over serial and is **not** guarded by `CROSSPOINT_SERIAL_TEST_HOOKS`. Block/compile it out for private views. |
| Sleep frames | Guard two Quick Resume predicates | Also guard **Transparent/cover sleep modes**; `saveSleepFrameBuffer()` writes 48 kB plaintext to SD. Guard the implementation, not just predicates, and test power loss mid-sleep. |
| Confirm hold | 650 ms Confirm hold is free | Confirm-hold is already occupied (menu long press; CrossPoint Sync ~1 s; 400/700 ms holds). Use a Home-only Confirm gesture plus a distinct in-reader chord after auditing remaps. |
| Any wake/timer | “Until a chosen time”, 18h/24h reminders, periodic wake | No verified RTC/timer wake source. v1 has no timed expiry or autonomous reminder; evaluate at wake. Sleep option is Off/Until I change it; timed option is a disabled experiment. |
| Sleep eligibility | “name-only, non-spendable ID” intended for BC100 | A BC100 Aztec is an inspection credential, not name-only. Persist only a specifically reviewed ID after written issuer confirmation; default Off. |
| Low battery | Below 5% clear private pixels | CW2017 error is ±3%, so 5% can be 2%; clearing at 5% can brown out mid-refresh and erase the backup. Suppress unattended sync at 15%, require ≥20% for manual sync unless explicitly confirmed, clear transient frames at **8–10%** with a verified full refresh, and warn before clearing a static ID; keep the approved persistent ID. |
| Power budget | 21 days at 35.05 mAh/day with 15% floor | 35.05 mAh/day reaches the 15% floor around day 17.9. On the 80%-usable basis with 15% of usable charge still held back: **29.79 mAh/day (1.24 mA)** and a **1.49 mAh/day** auto-sync cap (5%). Vendor advertises “up to 10 days”. Treat 21 days as a stretch goal; measure. |
| BLE roles | X4C peripheral preferred + 4 s “discovery” + 4 attempts/day | A peripheral advertises; the phone discovers. Reader-side auto attempts are **advertising windows**; the phone owns scanning. Add a reader-side admission controller (≤4 sessions/day, ≥30 min apart, ≤60 s each) so a phone cannot bypass the cap. |
| BLE throughput | p95 ≤10 s per 48 kB at MTU 23; 4 MiB over BLE; 60 s total session | At MTU 23/writes-with-response, 48 kB is tens to ~120 s and does not fit a fixed 60 s cap with TLS. Targets: ≤10 s at MTU ≥247/2M; at MTU 23 ≤60 s with notifications or **cable-only**. 4 MiB is a cable/SD cap; BLE per-session cap ≤256 KiB. |
| TLS stack and crypto | “linked Mbed TLS” / mTLS requirement; reuse Furble Just Works | Firmware HTTP stack is **wolfSSL 5.7.2**; OPDS/KOSync call `setInsecure()`. Mbed TLS TLS 1.3 is off by default in ESP-IDF 5.5. Baseline: LESC + bond + `*_AUTHEN`, signed manifest + per-object AEAD with pinned publisher key; mTLS is optional. Furble companion is **Just Works + app HMAC**, not MITM; its security config is global, so no concurrent camera/travel security changes. |
| Radio ownership | New `RadioLease` beside existing policy | CrossPoint already has `radioVerdict`/`RadioPolicy` (heap thresholds/restart). Extend that single source of truth with SYNC/CAMERA states; do not create a competing lease. |
| Wake/RTC | BM8563 listed; timed wake scheduled | No INT line is documented on the X4C; ESP32-S3 RTC defaults to a 136 kHz RC clock and no 32 kHz crystal is documented. BM8563 INT routing/drift must be proven before any timed wake; keep scheduled mode off and v1 has no timed expiry. |
| Revocation & offline | “Revocation immediately suppresses”; protected floors | A sleeping/offline reader learns revocation at **next wake/sync**; a revoked item must never be selected for sleep and clears before other UI. Floors in NVS are not protected against physical flash access; anti-rollback protects app images, not travel data. Add signed takeover carrying old floor/tombstones. |
| Key isolation / identity | “Keys off SD” + “avoid irreversible provisioning” | Without flash encryption + secure boot (eFuse-provisioned, irreversible), NVS/SD keys are extractable by a physical attacker. Choose low-sensitivity T1 with documented clone/theft risk, or a dedicated provisioned unit with a recovery plan. A Flashable PIN is a shoulder-surfing deterrent, not a theft control. |
| Trusted time | “Trusted time on authenticated sync” for an offline wake | Store `last_trusted_utc` + monotonic anchor; estimate now = RTC + monotonic elapsed. Time is uncertain on RTC rollback or >24 h without a verified sync: hide symbols whose validity is shorter than 24 h, show “time unverified”, never advance source observation from a BLE ACK. Phone-supplied time is “phone time” unless signed. |
| Advertising / bonds | Copy Furble's 100 ms fast window / generic bond | Do not boost fast advertising on page turns or every button; only explicit Sync/Pairing, ≤60 s, then 1022.5 ms reconnect. Ephemeral pairing label only inside the window. Separate travel/camera services and bond budget; tear down unknown inbound links in ≤2 s; global NimBLE security settings must be serialized. |
| FreeInk pin | H1 source `dae6a49` | CrossPoint submodule is `564922d`; X4C facts are identical at both, but record the build pin `564922d` and do not call H1 the effective SDK revision. |
| Furble pin | Portable subset = 3 TUs | Three TUs pass, but `CompanionAuth` and time headers are also portable; add them. A CMake target cannot be consumed by PlatformIO/Arduino; vendor via symlink/pinned copy. |
| Camera bridge | “Use a configured password” | Password is **optional** in Furble and plaintext in NVS; with none set, any Just Works bonded central can shutter. Make it mandatory on both ends for the bridge. One companion link only; phone monitoring is displaced. |
| Camera profiles | Broad profile matrix | DJI has no still-capture command (video toggle only); LUMIX uses session registration, not SMP; Fujifilm Basic is superseded; Sony discovery needs the peripheral role; PENTAX support is limited. Pick one owned body. |
| Intervalometer | Reuse Furble scheduler | Furble auto-resumes; the plan’s “no auto-resume” is a behavior **removal**. Self-timer is new code; sleep-between-shots needs a proven wake source (not present on X4C). |
| BC100 PDF | “Official PDF with permitted paper presentation” fallback | PDF is only available **before binding**, requested from DB customer service, sent by email, and issuing it stops Navigator Handy-Ticket use. After binding, prints/digital copies are not valid. |
| Deutschlandticket | “Included” from 14 June 2026 | A separate voluntary benefit with no legal entitlement, usable only as a Handy-Ticket in DB Navigator; do not model as a guaranteed BC100 entitlement. |
| BahnBonus companion | “Two … return-trip benefits” | Two **single** companion journeys (outbound + return) for one person in first class — one round trip for one companion, not two. |
| EVENTIM.Pass | Load days before for offline use | Admission QR normally appears only **24 hours before** the event; open online within that window, then keep offline. |
| Ticketmaster | “Do not snapshot or cache” | Moving barcode refreshes ~15 s, but the authorized app automatically caches the ticket offline and wallet passes work offline. Rule: do not screenshot/extract into the X4C; use app/wallet cache. |
| Interrail inspection | “Inspection still requires Rail Planner” | Mobile Pass requires Rail Planner; **paper Pass** inspection uses the original paper pass plus My Trip/Pass Cover where required, no app. Paper still has setup/start-date rules. |
| Payments | Mainland/overseas accounts conflated | Huawei watch pages require **mainland China version devices**; overseas account/foreign funding eligibility is untested. Beijing now supports five card networks at all gates; Shanghai requires eligible ODA card and small-amount password-free payment. Pagopace/Revolut links were unverified. |
| Library stack | Neutral catalogue of servers | Jellyfin OPDS plugin v7 targets 10.11/net9; v8 targets 12.0/net10 — match versions. Calibre default auth is Digest; set Basic over TLS for CrossPoint. Chaptarr is beta/Docker-only. BookOrbit has AGPL additional terms and a trust/licence concern; treat as a decision, not default. |

The full evidence, URLs and access-failure notes are in
[`research/review-hardware-firmware.md`](research/review-hardware-firmware.md),
[`research/review-camera-furble.md`](research/review-camera-furble.md),
[`research/review-travel-facts.md`](research/review-travel-facts.md),
[`research/review-plan-coherence.md`](research/review-plan-coherence.md),
[`research/review-ble-power.md`](research/review-ble-power.md),
[`research/review-api-surface.md`](research/review-api-surface.md),
[`research/review-deep-apk-integration.md`](research/review-deep-apk-integration.md),
[`research/review-tripdeck-blueprint.md`](research/review-tripdeck-blueprint.md)
and
[`research/review-open-questions-resolution.md`](research/review-open-questions-resolution.md).

---

## 3. One schedule and gate model

### Effort and calendar

| Phase | Engineering input | Elapsed tail | Main output |
| --- | --- | --- | --- |
| 0 — Decide | 5 days | — | Written decisions, unit/recovery status, BC100 source answer, camera body named or deferred, key tier |
| 1 — Display MVP | 5–6 weeks | — | Recovery-safe reader shortcut, store, cable import, optical synthetic bench, privacy clear |
| 2 — Optional sync | 2–3 weeks | — | Role/memory probe, LESC `*_AUTHEN` + signed manifest/AEAD, resumable transfer, takeover/revocation, Android sender |
| 3 — Travel content | 1–2 weeks (can overlap) | — | Manual journey deck, class/readiness labels, static cards, original fallbacks |
| 4 — Camera | 3–4 weeks | — | Furble portable export, bridge capture, one direct owned body |
| 5 — Prove | included above | **4 weeks** | 72 h phone-off, 7-day soak, 21-day run, field log, release/rollback packet |

Totals: **~13–16 engineer-weeks** for this reduced scope, plus the elapsed
tail. Adding deferred breadth (more camera profiles, payments, live feeds,
multi-server automation) returns to **20+ engineer-weeks**. Percentages in
reports are not a substitute for a gate; a high overall coverage with one
missing mandatory step is still blocked.

### Gate table

| Gate | Question | Pass evidence | Failure action |
| --- | --- | --- | --- |
| **G0** Decide & recover | Can this exact unit be recovered, what data tier is allowed, where does the BC100 symbol come from, which body is being used? | Dated unit record; source lock; CN unlock/install disposition; written data-tier decision; BC100 source answer; camera body or explicit deferral | Host/stock work continues; no flash and no T1/T2 personal content on blocked unit |
| **G1** Display MVP | Can a charged reader show a reviewed item and return to the exact book with phone/server/Wi-Fi off, while surviving writes and sleep? | Build log on release env; simulator + real panel screenshot for at least one controller; 100-press UI suite; two-slot fault suite; optical synthetic ≥29/30; no leaked frame in sleep/SD/serial | Ship details-only/cable or keep host-only; never claim optical acceptance |
| **G2** Optional sync | Do BLE roles/memory fit with page turner/camera, and does an authenticated interrupted/revoked transfer fail safe? | Generated `sdkconfig.h` roles/MTU/SM flags; sync-screen memory ≥100 KB free/32 KB block; 30 connects per role + 100 owner swaps; 48 kB ≤10 s at MTU ≥247, or measured ≤60 s at MTU 23/cable fallback; auth denial, wrong bond/service, takeover floor, commit/resume/ACK tests; 72 h phone-off if Android built | Label build **cable-only**; do not weaken crypto, add a second TLS stack or add Wi-Fi fallback |
| **G3** Travel content | Are all mandatory legs labelled with A–E class, source time and fallback? | Mixed synthetic trip reconciled; signed-off policy tests; field acceptance log for any real inspection; original/phone fallback visible | Drop the unsupported card; keep timeline/original reminder |
| **G4** Camera safety | Does one deliberate capture work on a named body without uncommanded exposures? | Bridge 20 shots (if bridge used) and direct 100 shots on named body/firmware; file-count + EXIF delta; zero on reconnect/Back/lock/low power; mandatory password; real capture evidence | Bridge-only or no camera; do not call simulator captures hardware-verified |
| **G5** Pilot & power | Is the advertised battery/field claim true for the tested workload? | Three comparable day traces; 7-day soak; 72 h phone-off; full 21-day run before any 21-day claim; rollback rehearsal; redacted evidence packet | Publish measured lower claim or withdraw; keep opportunistic mode disabled |

### Test-ID crosswalk

- **HW/UI/TR/FS**: `HW01` unit/recovery map; `UI01` key/wake matrix;
  `TR01` bytes/encoding/CJK/time cases; `TR02` real-panel optical read rate;
  `FS01` two-slot/fault injection.
- **BT**: `BT01` MTU-23 framing; `BT02` role/lease swaps; `BT03` auth denial;
  `BT04` interrupt/resume/duplicate ACK; `BT05` unchanged/changed delta;
  `BT06` bench connect measurements; `BT07` 72 h phone-off/revocation.
- **CA**: `CA01` golden trigger/arm/disarm; `CA02` physical shot/file counts.
- **PW/PR/PA**: `PW01` power traces/soak; `PR01` leak/default-deny tests;
  `PA01` synthetic payment-request only (no live funds).
- Every result lives under a build-specific evidence path; an unrun bench is
  “untested”, never “passed”.

---

## 4. Architecture and workstream decisions

### 4.1 Unit, recovery and build baseline

- Record per-unit: board tag, controller VER ID, NVS `hw_calib/screenType`,
  orientation/insets, buttons, battery, stock version, magnetic pogo data
  test, recovery route, whether an unlocker was ever run.
- Treat the CN install/unlock path as **blocked until proven**. The native SD
  updater is the recovery route to use only after CrossPoint is in one slot;
  do not make the unlocker’s one-way fuse/provisioning step a casual task.
- Pin the build: CrossPoint `ba853763…`, submodule FreeInk `564922d…`, Furble
  `c0080868…`, and later the simulator/other imported components. Record
  compiler, PlatformIO, resolved SDK config, map and sizes. Use release flags
  for latency/power claims; debug `x4c` numbers are labelled debug.
- Inspect generated `sdkconfig.h` for actual NimBLE roles/MTU before any BLE
  claim; the tuned profiles and the x4c base differ.

### 4.2 Key map and UX contract

| Context | Action | Behaviour |
| --- | --- | --- |
| Book | Home-only Confirm long hold (audit remaps first) | Open travel Today/pinned view after release; no page change; suppress opening release |
| Book | In-reader chord (proposal: bottom Left+Right after audit) | Open travel view; if the chord is occupied, choose another explicit binding, never steal a recovery/page turn silently |
| Travel view | Side keys | Move cards/legs; never change the book position |
| Travel view | Confirm | Show details/reveal when policy permits; a new press required for each short reveal |
| Any travel/private view | Back | Clear transient pixels and restore exact book chapter/page/rotation/font; never restore a camera command |
| Any private view | Power+Down | Recovery/screenshot chord must not leak private pixels; block screenshot while private view is foreground |
| Camera (later) | Separate Home tile; hold Confirm to arm, release, fresh press to fire | Only CameraActivity accepts; Back cancels/disarms; reconnect/lock/low power disarms |
| Sleep | Settings → Sleep display | Default Off; `Until I change it` only after per-item review and local confirmation; no sender-granted consent |

Additional rules:

- **Reveal timer:** use a **15-second** default for short reveals, with one
  explicit extension; keep the exact number configurable and test both. The
  original 45-second default is too long for a bearer-like admission code.
- **Sleep:** reconstruct an approved frame from scratch in `SleepActivity`,
  or render neutral. Guard the `saveSleepFrameBuffer()` call, both Quick
  Resume predicates and transparent/cover modes. Test power loss mid-sleep by
  searching SD for frame bytes/strings.
- **Low battery:** treat CW2017 ±3% error conservatively. Suppress unattended
  sync at 15%; require ≥20% for manual sync unless the user explicitly
  confirms; "battery unknown" disables unattended actions. At 8–10% clear
  transient/private frames with a verified full refresh and warn before
  clearing a static ID; keep the single approved persistent ID if configured.
  State clearly that an unpowered e-paper cannot erase itself and there is no
  remote wipe.
- **No periodic work:** UI never blocks on network/radio on local paths.
  Sync/transfer opens a bounded window only on explicit action or a measured
  Travel-mode opportunity; no background scanning/keepalive.
- **No action prompts on e-ink:** never publish “Official app required”,
  “Open the app”, “Phone required”, “Missing original” or similar
  placeholders to the reader or its sleep image. Only self-contained local
  content is publishable; omit unsupported items silently. Phone-only
  instructions belong on the phone, not in a bundle/frame.

### 4.3 Bundle, storage and link

- `spec/bundle-v1.md` is the frozen synthetic contract for this repo:
  deterministic CBOR, bounded manifest, 48,000-byte frames, two-slot commit,
  tombstones and generation floor. Host tests currently pass for CBOR,
  bundle, store, frame and a fake link. This does **not** make C++/Kotlin
  implementations conformant; independent decoder vectors are still required.
- No encrypted SD key may live on the same SD card. For T1, key material must
  be in a reviewed device store and its physical-extraction limits documented;
  otherwise keep content T0 or accept the stated risk.
- `spec/link-v1.md` is provisional. Prove the radio role first. Direction A is
  the baseline: X4C **advertises** (peripheral) and Android scans/connects. A
  peripheral does not discover; a reader "automatic attempt" is an
  advertising window, and the phone owns scanning. Direction B (reader scans a
  foreground phone GATT server) is a fallback. Never put itinerary names/IDs
  in advertising; use an ephemeral pairing label only inside the window.
- Link baseline: LESC + bond + `*_AUTHEN` characteristics, built with
  `SM_LEGACY=n`, `SM_SC_ONLY=1`, `SM_LVL=4` verified in the generated
  `sdkconfig.h`; Just Works is rejected for this service. **Furble's companion
  is Just Works + plaintext NVS HMAC**, so reusing it is not MITM protection.
  NimBLE security config is global: serialize camera/travel security changes,
  keep separate service/bonds, and tear down unknown inbound links in ≤2 s.
- Application baseline: **signed manifest + per-object AEAD** with a pinned
  publisher key and recipient binding. mTLS 1.3 is an optional experiment
  using wolfSSL if memory/throughput gates pass; do not add a second Mbed TLS
  TLS stack. Never claim "Just Works plus a challenge" is LESC/MITM.
- Memory: sync runs from a dedicated sync screen that releases book/font/cache
  buffers. Require measured free internal ≥100 KB and largest block ≥32 KB
  before opening the radio; otherwise show "close book / use cable". Controller,
  task stacks, TLS/crypto temporaries stay internal; NimBLE host pools may use
  PSRAM. Do not run TLS in the NimBLE host callback/task. Extend the existing
  `RadioPolicy`/`radioVerdict` with SYNC/CAMERA states; do not add a second
  competing radio lease.
- Throughput caps: split the gate. MTU ≥247/2M + notifications: 48 kB ≤10 s
  p95 is a reasonable target. At MTU 23/writes-with-response, 48 kB takes tens
  to ~120 s and a fixed 60 s cap with TLS cannot pass; set a measured cap or
  label BLE unsupported at that MTU and use cable. 4 MiB is the cable/SD cap;
  cap BLE at **256 KiB per session** and derive session timeout from measured
  rate + handshake.
- Reader-side admission: max 4 sessions/day, ≥30 min apart, ≤60 s each (or
  measured cap), reject excess with busy, so a phone-initiated connection
  cannot bypass the power budget. Do not boost fast advertising on page turns;
  explicit Sync/Pairing only, ≤60 s fast then 1022.5 ms reconnect.
- One writer per catalog. A takeover is signed and carries the old writer,
  generation floor and tombstones; new writer generation must exceed the floor.
  Resumable transfers are keyed by writer, reader, generation and manifest
  digest; control messages are authenticated; revocation commits even if the
  remaining transfer aborts. A final ACK is idempotent; after a lost ACK query
  status rather than resend artwork. Never send a delta patch for code pixels.
- Revocation latency is **next wake/sync**, not "immediate" on an offline or
  sleeping reader; a revoked item is never selected for sleep and clears before
  any other UI on wake. Floors in NVS protect against accidental corruption and
  naive rollback, not a physical flash attacker. SD filenames are opaque, no
  private paths in thumbnails/search/covers, full-file encryption from creation,
  secure erase on revoke. Re-enrollment deletes old bond/key/catalog/floor and
  rejects old SD snapshots.
- Existing CrossPoint `setInsecure()` calls are a hard blocker for any private
  network source. Cable/SD import remains independent. No Wi-Fi fallback on
  ticket sync.

### 4.4 Phone source, importer and issuer eligibility

- **Day-1 BC100 spike:** identify whether the card is already Navigator-bound,
  whether an official PDF route is still available, and what the user’s
  purchase date means for the separate Deutschlandticket. Do not request a
  PDF before deciding: it irreversibly disables Navigator Handy-Ticket use.
- Import only user-selected files via document picker/share sheet; never scan
  a mailbox or read another app’s sandbox. Validate signatures/hashes, enforce
  size/path/traversal/resource caps, rasterize untrusted documents in an
  isolated worker.
- Preserve original bytes; parse/encode on the publisher where possible. For
  binary Aztec, preserve raw payload, NULs and byte order; prefer original
  matrix when available, integer scale, full clean refresh, 4-module quiet
  zone (or verified requirement), no dithering/interpolation. Decode the
  final bitmap with an independent decoder before calling it evidence.
- Show `Source checked`, `Last transfer` and `Required action` separately.
  A BLE ACK never advances issuer freshness or extends validity.
- APK/app research follows [`REVERSE_ENGINEERING.md`](REVERSE_ENGINEERING.md):
  static, user-supplied artifacts first; no live secrets. DB Navigator
  26.23.2, Rail Planner 54.11.0 and BahnBonus 3.9.0b2713381 have static
  reports and an API-surface report. Lufthansa, Miles & More and Accor now
  have a deep static report (`docs/research/review-lufthansa-miles-accor.md`);
  EVENTIM.Pass, Ticketmaster and the payment apps are not deeply analyzed.
  No Alipay/WeChat artifact was pulled. Runtime OAuth/device-binding
  experiments remain untested.

### 4.5 Travel content rules

- Assign every item an independence class:
  - **A**: local EPUB, itinerary, bookmarks, static synthetic/permitted card
    with reader-only display; merchant/issuer validation may still be online.
  - **B**: original passive backup: physical bank card, cash, paper pass or
    original printout; no personal powered electronics.
  - **C**: separate provisioned powered device (eligible watch wallet,
    separate Furble controller); setup/expiry may need the phone.
  - **D**: network required for a participant (direct OPDS, refreshed status,
    counterparty scanning a request); cached result is a snapshot.
  - **E**: issuer requires phone/live action/app binding: bound Navigator
    BC100 as official proof, Interrail mobile Pass, BahnBonus app benefits.
- Bound BC100: class E. A pilot copy may be shown only after a legitimate
  source check; label it and keep the original. Sleep persistence only after
  written issuer confirmation; default Off.
- Deutschlandticket: separate voluntary Handy-Ticket in Navigator; do not
  assume it is included or persistent. Pre-14 June 2026 deliveries were
  emailed; recheck per product.
- Interrail: apply v19 by purchase date; mobile inspection requires Rail
  Planner, opening online at least daily; paper Pass is the independent route
  where offered but is not automatic. Keep journey cards, reservation/print
  flags and class E labels; never claim a local timer makes a pass valid.
- BahnBonus: model status period; downgrade/upgrade replaces allowance rather
  than adds to it. Correct companion benefit wording (two single journeys).
  Dining calculator (30% vs free drink) is optional local math; no redemption
  or “used” claim until confirmed. Vouchers/points/coupons are distinct types;
  keep redemption actions in the official app.
- Events: 40C3 may be a static test pass but is not guaranteed static; test
  actual `.pkpass`/PDF, brightness and room lighting without frontlight. Keep
  wristband/merch/transit rights separate. EVENTIM.Pass requires opening
  online within 24 h; Ticketmaster uses authorized app/wallet offline cache,
  never a manual X4C copy. No admission code on sleep screen.
- Flights: static issuer-issued PDF/pkpass/printout is the goal; check
  operating carrier (not marketing carrier), documents, seat/terminal/rail
  feeder. Live status is opt-in snapshot only and marked stale after its
  source window; never needed for phone-free boarding. Keep bag/lounge/account
  actions on the phone or original.
- Books: pin plugin/server versions; match Jellyfin 10.11↔OPDS v7 or
  12.0↔v8; Calibre server Basic auth over TLS; explicit low-privilege user.
  Progress is read-only unless an edition-matched round trip with conflicts
  passes; local bookmarks always win.

### 4.6 Camera (conditional, after travel display)

1. **Portable export first:** at `c0080868`, add `CompanionAuth` and pure
   time headers to the three passing codecs; run the existing `tests/camera`
   and host targets. Use symlink/pinned copy for CrossPoint; CMake is only
   for the Furble host suite.
2. **Bridge (if a Furble board exists):** X4C central talks to unmodified
   Furble companion; companion password is mandatory, one link at a time,
   release on disable/Back/timeout; validate against `peer-fuji-secure-write`
   and golden triggers. Hardware file-count evidence only.
3. **Direct body:** spend 2–3 days on a NimBLE-Arduino vs esp-nimble-cpp
   compile spike before choosing port vs rewrite. Name one owned body; avoid
   DJI for stills, do not assume LUMIX/Sony or PENTAX breadth. Sony discovery
   needs peripheral role. Implement arm/release/fresh-press/release-first
   cancellation; never retry an uncertain exposure.
4. **No timers in v1 direct camera:** self-timer, intervalometer, bulb and
   geotag are separate follow-on changes; intervalometer stays awake between
   shots unless a wake source is proven; geotag is phone-present only and
   excluded from phone-free claims.

### 4.7 Power and bench

- Do not mix budget bases. `920 mAh × 0.80 / 21 = 35.05 mAh/day` ignores the
  15% floor and reaches it around day 17.9. On the 80%-usable basis while still
  holding back 15% of usable charge: **625.6 mAh / 21 = 29.79 mAh/day**
  (1.24 mA average); 5% for automatic sync is **1.49 mAh/day**. The vendor's
  current “up to 10 days” claim is the honest floor until measured. Verify the
  exact 15% convention in the power spreadsheet before publishing.
- Measure on a spare with a PPK2 or matched discharges; sum
  `current_mA × seconds / 3600` over non-overlapping complete day traces.
  Count failures, security setup, discovery and shutdown as energy spent.
  Report camera/travel workloads separately. The CW2017 gauge reports SOC
  (±3%)/trend, not current, and needs its BATINFO profile uploaded.
- First target profile: 21-day light travel is a **stretch goal**, not a
  promise; a measured radio-off baseline must first be ≤28.3 mAh/day before
  enabling automatic windows. No 21-day claim without a full run; no automatic
  wake attempts until cost and a proven wake source exist; two consecutive
  automatic misses suspend auto attempts.
- Wake/time: no verified BLE in deep sleep; no scheduled wake in v1. BM8563
  INT routing is undocumented and ESP32-S3 RTC defaults to a 136 kHz RC clock
  with no documented 32 kHz crystal; test ≤2 min/day drift and INT wiring over
  72 h before any scheduled experiment. Store `last_trusted_utc` + monotonic
  anchor; after 24 h or RTC rollback mark time uncertain, hide <24 h validity
  codes, show “time unverified”, and call phone-supplied time “phone time”
  unless signed. Never advance source observation from a BLE ACK.
- Optical bench: at least one actual panel/controller; synthetic Aztec, QR
  (and only needed formats) with exact raw payload decode; dim-train/daylight,
  oblique and after dense page; target ≥29/30 first reads within 2 s. Test
  simulator screenshots for layout only, never optical contrast or power.
- Simulator naming: `simulator_x4_classic` (SSD1677), `_uc8179`, `_uc8279`;
  pin `crosspoint-simulator` (`841f1db` at review) and Furble sim; simulator
  excludes flasher/OTA/NimBLE memory code. Use Bumble for virtual peer/fault
  matrices; the ESP emulator cannot prove RF or energy.

---

## 5. Reverse engineering and app-research plan

The user's Pixel was attached on 22 Dec 2026; DB Navigator 26.23.2, Rail
Planner 54.11.0 and BahnBonus 3.9.0b2713381 split APKs were pulled and
statically analyzed. Reports are in `re/*/REPORT.md` and
`docs/research/review-api-surface.md`; the deep implementation design is in
`docs/research/review-tripdeck-blueprint.md`. Lufthansa/Miles & More/Accor
have a deep static report; EVENTIM.Pass/Ticketmaster and Alipay/WeChat (no
artifact) are still unanalyzed. Dynamic OAuth/Motics tests are untested. The executable plan remains [`REVERSE_ENGINEERING.md`](REVERSE_ENGINEERING.md).

| Step | Target/artifact | Question | Gate/output |
| --- | --- | --- | --- |
| RE0 | Pulled split sets | Package/version/hash and provenance | **Done static**; artifacts outside git |
| RE1 | DB Navigator (`de.hafas.android.db`) | Device binding/Motics, materialization, ticket model, PDF exceptions | **Static report done**; runtime enrollment/acceptance unknown |
| RE2 | Interrail Rail Planner | Cognito/device, pass/ticket image endpoints, offline/lifecycle | **Static report done**; image/lifecycle runtime test pending |
| RE3 | BahnBonus (`com.deutschebahn.bahnbonus`) | OIDC, loyalty/benefits/vouchers, Aztec/brightness/backup | **Static report done**; voucher lifetime/redemption pending |
| RE4 | Lufthansa/Miles & More/Accor | Issuer/static export vs app-only; rotating/offline rules; deep links | **Static reports done**; live pass/key/attestation tests pending |
| RE4b | EVENTIM.Pass/Ticketmaster | Static vs rotating, transfer, offline and screenshot rules | Next deep-analysis target |
| RE5 | Alipay/WeChat/transit | Payer vs payee code paths, provisioning/offline claims, official handoff actions | Read-only matrix; never store/replay codes |

All static analysis uses `tools/apk_inventory.sh` + `jadx`/`apkanalyzer` on
copies outside the repo; artifacts, tokens, raw codes and personal data never
enter commits. An APK finding cannot by itself establish issuer acceptance.

---

## 6. Open decisions and required inputs

| ID | Decision/input needed | Owner | Default if unanswered |
| --- | --- | --- | --- |
| D-01 | Exact trip start date (T-0) and destinations/legs; feature/content freeze dates | User | No trip-specific claim; synthetic work only |
| D-02 | Exact X4C unit, stock build, whether unlocker was tried, recovery route, ownership/distribution of build | User + hardware check | Block flashing; host/stock only |
| D-03 | BC100 issue type (bound vs pre-binding), purchase date, whether a PDF was already issued; willingness to request one (irreversible) | User + app/source check | Class E, original only; no PDF request |
| D-04 | Camera body exact model/firmware/lens; whether a Furble-compatible controller exists | User | Camera deferred; sensor/bridge work synthetic only |
| D-05 | Data-tier consent: allow T1 personal ID given physical-theft caveat? Approve sleep persistence for which ID, if any? | User | T0 only; sleep Off |
| D-06 | Available hardware/accounts: spare X4C? spare S3/M5Stick? Pixel? PPK2? 2D imager? accounts/issuer test access? | User | Mark unavailable; gates remain untested |
| D-07 | Distribution intent: personal private build vs upstreamable public fork; license/notice approval | User | Local/private; no push |
| D-08 | Deep-RE scope: EVENTIM.Pass/Ticketmaster/payment apps and a sacrificial test account/spare device for dynamic OAuth/attestation/Motics tests | User | Static reports only; no live account or mutation |
| D-09 | Interrail purchase date/paper Pass availability; willingness to obtain legal advice on §7.8.2 | User | Mobile Pass = E; no code reproduction |

T-0 dates once D-01 is set: feature freeze T-14, content freeze T-3, fallback
rehearsal T-7. Without T-0, use relative days only.

---

## 7. First ten working days

1. Write the decision memo (D-01–D-04, D-07) and record data tier; record
   current kit tests and build pins.
2. Read-only unit/recovery inventory: pogo data test, panel ID/orientation,
   live partition dump if accessible, CN unlocker status check; stop if any
   recovery claim is uncertain.
3. BC100 source spike: classify bound/pre-binding; inspect authorized app
   export/PDF path; do not request PDF or change binding.
4. Apply the key/radio gate on a spare/dev board: `x4c-gh_release` build exists;
   inspect `sdkconfig.h`; measure NimBLE peripheral/peripheral+central heap,
   MTU and bond memory; run `BT02` role-swap experiment if spare available.
5. Verify source locks and test baselines: CrossPoint release build, Furble
   three portable TUs + host tests, simulator pin; copy reports to evidence.
6. Finish `bundle-v1` independent vectors (C++/Kotlin or second decoder) and
   run `scripts/verify_offline.py`; keep W05 open until cross-language match.
7. Build the reader shortcut/wake/privacy shell with a synthetic card; run the
   100-press matrix and sleep-frame leak search.
8. Connect two-slot store + cable fixture + synthetic optical card; run optical
   bench on the actual panel/controller if a safe test unit exists.
9. Build only the Android import/render path that is reachable with available
   test artifacts; keep BLE off if the role/crypto gate is unresolved.
10. Review G1/G2 results and freeze what ships: cable-only vs BLE, T1 consent,
    camera go/no-go. Only then start camera bridge/direct work.

---

## 8. What remains research (not scheduled as implementation)

- Whether a fresh BC100 symbol can be obtained legitimately and accepted by DB
  outside the Navigator flow; exact renewal/refresh life of the payload.
- Whether the X4C can host peripheral + central roles and a reviewed session
  within measured heap/power without breaking page-turner/camera policies.
- Whether a reliable wake source exists (BM8563 INT/alarm or other); timed
  expiry and autonomous reminders stay off until then.
- Interrail symbology/lifecycle and whether any secondary display is permitted;
  legal advice on §7.8.2 and DB/Navigator terms.
- One owned camera body’s direct command set on NimBLE-Arduino vs rewrite.
- Any issuer/payment partner path or wearable provisioning for this account;
  no eligibility is assumed from a consumer page.
- Real-panel optical first-read rate, contrast/ghosting and pogo/power behaviour.
- Static APK findings for the targets in §5 once artifacts are supplied.

**Bottom line:** keep the original plan’s good architecture (single publisher,
immutable assets, two-slot commit, radio policy, capability table, fail-closed
policies), publish one honest schedule, and let the two day-one decisions —
recovery/key tier and BC100 source — reshape scope before more code is written.
A phone-off travel display that still carries the original and labels what it
cannot replace is useful even if BLE, payments and the camera are never
finished.

---

## 9. Repositories and prepared artifacts (22 Dec 2026)

| Path | State |
| --- | --- |
| `~/git/GitHub/MaxRink/x4c-travel` | New local repo: refined plan, corrections, source audit, research reports, bundle/link specs, Python reference implementation, synthetic bundles and optical fixtures, tests, RE protocol, refined task queue. Initial local commit only; not pushed. |
| `~/git/GitHub/MaxRink/crosspoint-x4c` | Local fork-ready baseline at `ba853763…` on branch `baseline/pinned`, FreeInk submodule `564922d`; notes in `docs/x4c/BASELINE.md`; no upstream source modified or committed, not pushed. |
| `~/git/GitHub/MaxRink/tripdeck` | New private Android shell scaffold: fail-closed reader policy, Phase 0 plan, API map/blueprint, CI, signing/backup/threat-model docs; debug build/test verified; no issuer adapters and no signing key yet. |
| `bahnautomation/docs/proposals/` | Two untracked proposal documents: app-integration findings and evidence JSON; no application code changed. |
| `~/git/GitHub/MaxRink/furble` | Existing repo untouched; pinned commit `c0080868` verified and portable checks reproduced from a clean archive. Local detached `8feaf591` is an ancestor, not a divergent branch. |
| `~/Downloads/X4C-Travel-Camera-Plan.pdf` | Original 70-page plan with 701 link annotations; extracted source register used for audit. |
| `~/Downloads/X4C-Implementation-Kit.zip` | Original kit; integrated here with refined specs, reference code and fixtures. |

Host verification on this date: `scripts/check.py` reports 49 tests, with 48
passing and one optional optical test skipped in stdlib-only mode, and all 49
passing with optional optical deps; `scripts/verify_offline.py` PASS; 51/51
exact pinned GitHub files resolved; Furble nine-file checksums match and 3
portable checks pass. Hardware, optical bench, issuer, radio, camera and APK
gates remain untested/blocked as listed above.
