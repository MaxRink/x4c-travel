# TripDeck — unified DB Navigator / Interrail / BahnBonus app feasibility

**Date:** 22 December 2026
**Assumption:** private personal use only; never app-store or commercial
distribution. The user has stated that reverse engineering and copying
headers/client behaviour from the installed apps is acceptable in their
jurisdiction. This document is an engineering assessment, not a legal opinion.
It still treats user credentials, tickets, vouchers and personal data as
secrets: no live account was touched while producing it.

**Development model:** AI-assisted build, not a multi-year product programme.
The estimates below assume an agent-assisted implementation with the existing
APK analyses, reference code and test harnesses. They are still gated by
technical unknowns (Motics/device registration, API drift, state-changing
actions), not by legal distribution.

**Inputs:** static analysis of the user's APKs — DB Navigator 26.23.2,
Rail Planner 54.11.0, BahnBonus 3.9.0b2713381 — in
`re/db-navigator/REPORT.md`, `re/rail-planner/REPORT.md`,
`re/bahnbonus/REPORT.md`; `REFINED_PLAN.md`; the X4C bundle/link specs; and
Bahnautomation's domain model.

## 1. Verdict

**Yes, a private unified app is technically feasible; "full parity in one
step" is not.** The realistic product is a new Android app, **TripDeck**, that:

1. owns a unified trip/timeline/document/claims/benefits view;
2. uses official-app deep links and exports where a feature is unsafe or
   expensive to reimplement;
3. adds native read-only adapters for the issuer APIs that are clean enough
   (first BahnBonus, then Rail Planner, then a measured DB Navigator
   experiment);
4. acts as the **only publisher** to the X4C through `bundle-v1`, so the
   e-ink reader never holds issuer tokens or account sessions;
5. reads/writes a narrow API with **Bahnautomation**, which stays the source
   of truth for passenger-rights claims and deadlines.

**Definitely buildable now:** local trips/legs/documents/imports, the claims
and deadline view over Bahnautomation, official-app deep links, and a
cable-first `bundle-v1` publisher for self-contained text/static cards.

**Conditional on Phase 0 proofs:** read-only BahnBonus, Rail Planner and DB
profile adapters. The blockers are OAuth redirect ownership
(`bahnbonus://…`, `dbnav://…`), the BahnBonus static gateway client headers,
Rail Planner device registration, and DB MOVAS/Motics enrollment — not Play
Integrity alone.

**Not feasible or not worth attempting:** reproducing a bound BC100 or Interrail
mobile pass as an independent credential, native BahnBonus redemption, DB
booking/payment, package/signature cloning, and any live bearer code on the
X4C. The BC100 may use MOVAS rather than Motics, but it remains device-bound
and the original stays required; that does not make it copyable.

Reasons not to attempt a literal three-app clone first:

- **DB Navigator** is a broad OTA/booking/payment app. Its ticket path depends
  on device binding, Motics certificates, signed ETIcore containers rendered
  to Aztec, and multiple server-side materialisation states. Booking,
  payment, seat reservations, cancellation and claims have large business
  rules and real-money consequences.
- **Rail Planner** downloads issuer-rendered ticket/security images through
  per-pass/per-travel tokens; pass activation, travel-day activation,
  inbound/outbound selection, traveller edits and device moves are
  state-changing server actions with device registration and periodic online
  checks. Reimplementing writes is possible but fragile and high consequence.
- **BahnBonus** exposes clear status/benefits/voucher models and Aztec voucher
  payloads, but rewards/cart/redemption and lounge/dining proofs have
  business rules; a voucher is a bearer secret until redeemed.
- The three apps use different auth stacks and identities: DB Keycloak/OIDC +
  `movas-DeviceId` + Motics; Rail Planner Cognito + `X-Device-ID` +
  device registration; BahnBonus OpenID + `self-impersonation` scopes. A
  merged Dex/APK would collide and remain tied to separate signatures; a new
  app with separate adapters is cleaner.

AI-assisted effort target (private build, not a promise):

| Slice | Scope | Target |
| --- | --- | --- |
| **A — TripDeck core** | Unified trip/timeline/docs, Bahnautomation read API, X4C bundle publisher, deep-link handoffs, no issuer API write actions | 1–2 weeks |
| **B — Read-only issuer adapters** | BahnBonus status/points/voucher list + Aztec render; Rail Planner pass/ticket image read; DB profile/status and PDF/static import | 2–4 weeks, incremental |
| **C — DB ticket-materialisation spike** | Motics/ETIcore/device registration and ticket retrieval on a test account | 3–10 days, uncertain/fragile |
| **D — State-changing actions** | Interrail activations/traveller edits, BahnBonus redemption, DB booking/cancel/payment | 2–6 weeks per action family, with official-app fallback |
| **E — Private full-feature shell** | everything above plus offline/edge cases, UI/UX and field validation | ~6–10 weeks AI-assisted, technical risk dominating |

These are working targets, not a schedule. The difference from the earlier
"multi-year" framing is implementation acceleration, not a reduction in API,
device-binding or reconciliation risk.

The rest of this document specifies Phase A/B first and what must be proven
before moving to C/D.

## 2. What each official app gives us

| App | Reusable for TripDeck | Hard boundary |
| --- | --- | --- |
| DB Navigator | Keycloak/OIDC login, profile, BahnBonus status, journey/trip models, ticket metadata, PDF/file sharing for some ticket types, deep links (`dbnav://…`, `www.bahn.de/app/ticket`, `/app/cancel`) | Bound tickets use device binding + Motics + signed ETIcore/Aztec; booking/payment/claims are large or closed; screenshots are conditionally blocked |
| Rail Planner | Cognito bearer auth, `X-Device-ID`, pass/trip/travel models, exact image endpoints with barcode/security tokens, offline image DB behavior | Ticket/security are server-rendered images; periodic online rules; pass/device/redeem mutations; screenshot/KeyGuard controls |
| BahnBonus | OpenID auth, loyalty/benefit/reward APIs, status/points models, Aztec voucher payload (`payload`, optional layers/error correction), ZXing render pattern, brightness helper | Redemption/cart/rewards are state-changing; app-only benefit proofs; code lifetime/rotation untested |
| Lufthansa | OneID OAuth/PKCE/DPoP, M&M status/mileage read in the same session, server-issued HTML/PKPass/PDF boarding pass, service-card QR, deep-link catalogue | Approov/DPoP and attestation; live pass is official-app only; no local boarding-pass generation |
| Miles & More | OAuth/PKCE/DPoP, loyalty status/points/statements, secure token storage | Approov/attestation and client registration; injected DB banking module is separate and its 2-hour barcode is not a loyalty artifact |
| Accor | DaVinci/Ping OIDC, GraphQL loyalty/bookings, ALL loyalty card/Google Wallet pass, deep links | No PKCE observed, exported redirect handler, PairIP/ThreatMetrix; Duve room keys and live passes stay official |

Detailed static evidence is in `re/*/REPORT.md` and
`docs/research/review-lufthansa-miles-accor.md`; the API/auth extraction is
in `docs/research/review-api-surface.md` and the implementation blueprint in
`docs/research/review-tripdeck-blueprint.md`.

### 2.1 The first blocker is OAuth redirect ownership, not Motics

All three apps use an app-private redirect registered to their official
client:

- DB Navigator: `dbnav://dbnavigator.bahn.de/login/success` (client
  `kf_mobile`).
- BahnBonus: `bahnbonus://authentication/redirect` (client `fe_bb_app`).
- Rail Planner: its own `eurail` scheme / Cognito hosted login.

A separate TripDeck app cannot simply declare those schemes: Android would
make it a handler for the official app's redirect and real logins would show a
chooser. The practical options are:

1. **In-app WebView/authorize interception** of the official scheme. Some
   IdPs allow this in private clients, some reject embedded WebViews. This is
   the first Phase 0 experiment.
2. **External browser + code paste** if the IdP exposes a copyable code (rare
   for these clients, and not guaranteed).
3. **Import/deep-link shell**: no issuer tokens; user exports/forwards selected
   documents and uses official apps for account actions. This is the guaranteed
   fallback and remains useful for Bahnautomation + X4C.

Do not declare an official redirect scheme in TripDeck until that experiment
and its security consequences are understood. The rest of the native-adapter
plan is conditional on this gate.

## 3. TripDeck architecture

```
TripDeck app (Kotlin/Compose, private package)
├── ui/                 Today, Trips, Claims, Benefits, Docs, Reader, Settings
├── domain/             Trip, Leg, TicketAsset, BenefitSnapshot, Voucher,
│                       Claim, ClaimEvent, Evidence, Deadline, Document,
│                       SourceProvenance, Freshness
├── claims/             First-class Bahnautomation client + offline claim
│                       timeline, evidence picker, deadlines, dry-run actions
├── adapters/
│   ├── bahnautomation/ REST/JWT/WebSocket client (claim system of record)
│   ├── bahnbonus/      OAuth + loyalty/benefits/vouchers adapter (read-first)
│   ├── railplanner/    Cognito + device registration + pass/image adapter
│   ├── dbnavigator/    OAuth/profile/status + static import; ticket spike later
│   ├── openboard/      optional public station departures (DB OpenBoards/etc.)
│   └── imports/        user-selected PDFs, .pkpass, images, emails
├── storage/            Room + Android Keystore-wrapped keys; token vault;
│                       asset cache; redacted logs; per-adapter namespaces
├── eink/               bundle-v1 manifest builder, 1-bpp renderer, BLE/cable
│                       publisher, snapshots and short-reveal queue
└── security/           PKCE/OAuth callbacks, device IDs, redaction, screenshot
                        policy, root/integrity observations (not bypass)
```

BahnAutomation is not a side integration: **Claims** is a top-level tab with
the same prominence as Trips and Benefits. TripDeck talks to the existing
Bahnautomation FastAPI backend (`/api/v1/auth`, `/journeys`, `/claims`,
`/tickets`, `/expenses`, `/stats`, WebSocket) using its JWT/refresh flow; it
does not reimplement claim eligibility, PDF generation, postal filing or
submission. Offline copies of claim/deadline snapshots live in TripDeck for
the reader, but Bahnautomation remains authoritative.

### 3.1 One domain model, many sources

- **Trip** → ordered **Legs** (rail/flight/ferry/transit/hotel/event) with local
  zone, UTC instant, carrier/operator, service, stations, seat/coach, booking
  reference visibility, linked asset IDs and provenance.
- **TicketAsset** → opaque ID, source adapter, `official_presentation` flag,
  media type, validity window, device-binding state, refresh requirement,
  encrypted blob reference. Never store a live bearer payload in plain logs.
- **BenefitSnapshot** → issuer, status period, tier, points, last checked,
  vouchers/benefits with state, source URL/action; distinct from a redemption.
- **ClaimLink** → Bahnautomation claim ID, status, deadline, evidence list;
  TripDeck displays and deep-links; it does not duplicate claim calculation.
- **Voucher** → provider payload + display state + expiry + “official action”
  link; considered Tier 2, short reveal only, never sleep-persisted.
- **Document** → user-selected file, content hash, MIME, extracted fields,
  original retention policy, authority badge (A–E), last check.

Every view carries **source**, **last verified / last observation**, **expiry
if known** and **required official action**. A BLE/API acknowledgment never
counts as issuer confirmation.

### 3.2 Auth and client identity

- **BahnBonus:** AppAuth/OpenID redirect `bahnbonus://authentication/redirect`
  and scopes `openid offline_access self-impersonation`; copy the observed
  client/header setup into a private adapter only, keep tokens in Keystore,
  refresh with rotation, and namespace the cache per account.
- **Rail Planner:** Cognito login; store Cognito tokens in Keystore; register
  the custom app instance as a device (`POST mobile/devices`) and retain the
  returned identity; send `Authorization: Bearer …` plus `X-Device-ID`.
  Do not reuse another device's registered ID or copy a device database.
- **DB Navigator:** Keycloak/OIDC at `accounts.bahn.de/auth/realms/db/` for
  profile/BahnBonus status where permitted; ticket materialisation needs the
  Motics/certificate path and `movas-DeviceId`/`deviceId` semantics. Keep that
  in a separate adapter and never share its certificate/device ID with the
  reader.
- **Secrets:** Android Keystore for token-encryption keys; no secrets in
  SharedPreferences plaintext, logs, X4C bundles, Bahnautomation payloads or
  git. A rooted/backup-extracted token is treated as compromised and revoked.
- **Headers:** per-adapter header table copied from the static APK analysis;
  never include a global header interceptor that sends one issuer's headers to
  another issuer. Do not log Authorization/device/ticket headers.

### 3.3 Read-only adapters before write actions

- **BahnBonus:** fetch status/points/period and voucher/benefit list; render
  Aztec vouchers from provider `payload` with ZXing, set optional
  layers/error-correction; display with a short timer and no persistence.
- **Rail Planner:** retrieve pass and ticket images via the token endpoints;
  display the original image; cache encrypted; no local Aztec regeneration and
  no hidden travel-day activation. Mutations remain deep links/official app
  until a test account proves idempotency and conflict semantics.
- **DB Navigator:** start with profile/BahnBonus status, PDF/file imports and
  deep links. Treat Motics/ETIcore as a separate gated spike. Do not put a
  bound ticket in TripDeck until the spike proves a faithful materialisation
  and an unambiguous display policy.

## 4. X4C e-ink integration

TripDeck is the **publisher**; the X4C remains a dumb, account-free display.

- Reuse `spec/bundle-v1.md`: one snapshot per generation, manifest ≤16 KiB,
  assets ≤4 MiB, frames 480×800/800×480 1 bpp, two-slot atomic commit.
- Reuse `spec/link-v1.md`: Android central → X4C peripheral; LESC
  authenticated link, signed manifest/per-object AEAD, resumable offsets,
  admission limits. Cable/microSD is always available.
- Publishable cards:
  - Today/next leg, hotel/address, transfer buffer, booking status summary;
  - BahnBonus status/tier/expiry/points snapshot (text only; no voucher code);
  - Claim/deadline summary from Bahnautomation;
  - User-approved static originals and permitted short-reveal assets.
- Not publishable to sleep/static storage: DB/Interrail live ticket payloads or
  images, BahnBonus redemption codes, payment codes, account tokens, passport/ID
  scans. A short reveal for an approved static voucher/admission is allowed
  only after the reader-side policy gate; otherwise phone-only handoff.
- **Never show “Official app required”, “Open the app”, phone prompts,
  missing-original reminders or class-E placeholders on the X4C.** The reader
  is not a notification surface for actions it cannot take. If an item cannot
  stand alone as useful local content (itinerary text, a claim deadline, a
  benefit summary, a static original or an approved short-reveal asset), omit
  it from the bundle. Phone-only actions live only in TripDeck/official-app
  UI, never in a reader frame or sleep image.
- A published card may show only its own content and source/freshness labels
  such as `Checked 12:40`; it must not say “use your phone”, “official app
  needed” or equivalent. The absence of an item is silent on the reader.
- For an in-place official ticket at inspection, TripDeck opens the official
  app/asset on the phone; the X4C pipe is for self-contained itinerary,
  deadlines, summaries and approved copies.

## 5. Bahnautomation as a first-class TripDeck module

Bahnautomation already owns journeys, legs, tickets, expenses, claim
lifecycle, evidence, PDF generation, postal/online filing, stats and the
queue. TripDeck must **not** create a second claim database. Instead:

### 5.1 In-app experience

- **Claims tab:** active/outstanding/filed/paid/denied claims with amount,
  delay, operator, deadline, status, next action and last sync; grouped by
  journey and trip. Tapping opens the claim timeline (evidence, checks,
  decisions, receipts, filing events).
- **Deadline cards:** filing/appeal/expiry windows computed by
  Bahnautomation, surfaced on Today and pushed to the X4C as text-only cards.
- **Evidence attach:** use the phone file picker to upload a selected
  document to an existing Bahnautomation claim; optional camera/file import;
  never silent mailbox scanning.
- **Seed a claim/trip:** select a TripDeck trip/leg and “Send to
  Bahnautomation” after confirmation; dedupe on a stable trip + booking hash.
- **Correct claim state machine:** `build`/`build-all` creates pending claims
  (confirm this side effect), `approve` enables filing, `GET /pdf` downloads
  the form, `submit` returns the PDF+URL, and only `browser-submit` /
  `postal-letter` / `submission-result` represent external filing. Never label
  a local build as “submitted”.
- **Dry-run first:** run the server's dry-run/PDF path and show the exact
  delta/cost before any live filing. Real filing requires explicit approval and
  Bahnautomation's existing admin/approval rules. Never auto-submit from a
  background refresh.
- **Stats/insights:** pull Bahnautomation `/claims/stats` and `/stats/*`
  (delays, compensation, routes) into TripDeck; there is no root `/stats`
  route. Do not duplicate calculation on the phone.
- **Deep link/WebView fallback:** complex admin/queue/filing views open the
  existing Bahnautomation SPA; TripDeck uses the API for native summaries and
  small actions.

### 5.2 API integration contract

Existing backend (verify prefixes against the running instance; JWT bearer +
refresh cookie/session as documented). **Important:** Bahnautomation has no
idempotency handling today, and `POST /claims/{id}/submit` returns the claim
PDF (base64) plus a URL; it does not itself file the claim. The real external
mutation is `browser-submit` (Playwright, dry-run default), `postal-letter`
(real postage) or `submission-result` (server records outcome). `build-all`
creates pending claims, not a preview. A TripDeck write client must add
idempotency keys and follow this exact chain; a “submit” button that calls the
wrong endpoint would mislead the user.

| Existing/needed endpoint | TripDeck use |
| --- | --- |
| `POST /api/v1/auth/login`, `/refresh`, `/logout`, `/sessions` | Link TripDeck to a Bahnautomation user; store tokens in Keystore; logout/revoke |
| `GET /api/v1/journeys/`, `GET /journeys/{id}` | Show journeys/legs/claims bundle; use as claim context |
| `GET /api/v1/claims/`, `GET /claims/{id}` | Claims tab, status, evidence, deadlines |
| `POST /api/v1/claims/build-all` (or targeted build) | Creates pending claims — confirm before calling; never background auto-file |
| `GET /api/v1/claims/{id}/pdf` | Preview/download claim PDF; never store on X4C; do not log body |
| `POST /api/v1/claims/{id}/approve` | Only explicit tap with confirmation and server-side approval policy |
| `POST /api/v1/claims/{id}/submit` | Returns PDF+URL; not an external filing. Do not label as submitted |
| `/api/v1/claims/{id}/browser-submit`, `/postal-letter`, `/submission-result` | Real external filing/postage/outcome; phone-only, dry-run then confirmation; never from reader |
| `GET /api/v1/expenses`, `/tickets`, `/stats` | Expense/evidence totals and travel statistics |
| WebSocket `/ws` | Live claim/queue status; token must be sent as the **first message**; fall back to polling with backoff |

**Auth details verified from source:** `verify_api_csrf` short-circuits for
`Authorization: Bearer`; the refresh token is accepted in the request body for
non-browser clients (the cookie is path-scoped to `/api/v1/auth`). TripDeck
must always send a Bearer access token and must never rely on browser cookies.
`/ws` expects the token as the first message, not a query parameter.

**Required server work before any TripDeck write:** Bahnautomation currently
has no `Idempotency-Key` handling. Add a table
`(user_id, key, route, request_digest, status, response_json, created_at)` with
a unique `(user_id,key)`, same-digest replay returning the stored response and
different-digest returning `409`; wire it into build/approve/filing/evidence
routes and document the contract. Until that exists, TripDeck must be
read-only for Bahnautomation writes.

New narrow integration endpoints (to add in Bahnautomation, proposal in the
repository; user-owned, authenticated):

- `GET /api/v1/integrations/tripdeck/snapshot?since=…` → compact trip/claim/
  deadline/next-action summary with stable IDs, `updated_at`, no tokens, no raw
  ticket payloads, no full evidence bytes. Designed for X4C frame building.
- `POST /api/v1/integrations/tripdeck/trips` → import a user-confirmed trip/
  leg set from TripDeck; dedupe by source + opaque booking hash; returns
  journey/claim candidates without auto-building a claim.
- `POST /api/v1/integrations/tripdeck/claims/{id}/evidence` → attach a
  user-selected document (same validation/size limits as existing uploads);
  preserve content hash/provenance; return attachment metadata only.
- Optional `POST /api/v1/integrations/tripdeck/claims/{id}/request-review` →
  idempotent “review this” signal; no submission/payment.

All write endpoints require an idempotency key, reject replayed keys safely,
log decisions (existing `decision_logger`), and return the authoritative state.
TripDeck never shows “filed/submitted/paid” until Bahnautomation reports it.
The integration must remain additive to existing JWT/CSRF/CORS/rate-limit
policies; no unauthenticated endpoints and no cross-user data exposure.

### 5.3 X4C reader cards from Bahnautomation

- `claims-deadline` card: text-only deadline/status/next action, generated from
  the snapshot; no claim PDF, evidence, booking reference or personal ID.
- `trip-summary` card: journey legs/transfer hints linked to claim context.
- When a claim state changes, TripDeck marks the card stale and only updates
  the X4C on the next explicit sync; offline reader cannot learn changes.
- Evidence/PDF downloads stay phone-only; reader gets a text badge and a
  “Open Bahnautomation” hint.

## 6. CI, signing and release controls

Private-only does not mean informal. TripDeck should be built like a
security-sensitive app, even though it never goes to a store.

### 6.1 CI

- Private GitHub/GitLab repo with protected `main`, required reviews and no
  direct pushes from agents.
- Pin JDK 21, Android SDK API 37/build-tools, Gradle wrapper distribution and
  all plugin/dependency versions. Commit Gradle dependency verification
  metadata and lockfiles; reject dynamic versions.
- Jobs:
  - format/lint (`ktlint`, `detekt`, Android lint), unit tests, `assembleDebug`
    on every push/PR;
  - JVM tests for domain/auth/claim adapters with fixtures; no live issuer
    calls, no personal account in CI;
  - instrumented/Robolectric UI tests on an emulator subset;
  - secret scan (`gitleaks`/equivalent), dependency vulnerability scan, SBOM
    (`cyclonedx`), license report;
  - contract tests for Bahnautomation using a fake API fixture, not the live
    Docker stack (its own rules forbid that);
  - verify `bundle-v1` manifests/frames with the `x4c-travel` vectors.
- Cache only non-secret build dependencies; never cache keystores, token
  databases, APK signing material or personal fixture data.
- Release job is manual/tag-only, runs in a protected environment with
  approval, and does not expose signing secrets to PR workflows.
- Artifacts: signed APK/AAB, SHA-256, SBOM, mapping file (if R8), test report,
  `apksigner verify --print-certs` output. Checksums are published with the
  private release notes, not committed as build output.

### 6.2 Signing

- Dedicated **private signing key** (strong password, encrypted offline backup,
  recovery owner). Never the debug key; never in git, CI logs, Gradle cache or
  an unencrypted cloud drive.
- Store keystore and passwords as protected CI environment secrets; expose only
  to the release job. Rotate and revoke if a secret or device is compromised.
- Use `apksigner` v2/v3 (v4 optional for supported devices), minSdk 32. Record
  certificate SHA-256 and keep a signed release history so updates install over
  the same package; changing applicationId/certificate is a new install.
- Release manifest: `debuggable=false`, no cleartext traffic, `allowBackup` off
  or explicit backup rules excluding token/claim databases, no exported
  components unless needed, FileProvider paths minimal.
- Private sideload updates still need a rollback plan: keep the previous signed
  APK, database migration tests, and a documented uninstall/restore path.
- If any issuer endpoint requires Play Integrity/attestation, a sideloaded
  private APK may fail. Test that on the first read-only adapter before
  investing in a full feature; keep official app handoff as fallback.
- Bahnautomation server/API CI remains separate: its existing pytest/ruff/
  frontend gates, pinned images, SBOM and signed deployment artifacts. TripDeck
  only consumes its API; do not weaken its auth/CSRF rules for convenience.

### 6.3 Backups and disaster recovery

Private does not mean disposable. Define and test backups at four levels:

| Asset | Backup | Exclusions / restore rule |
| --- | --- | --- |
| Signing key | Encrypted offline copy (age/OpenSSL + strong passphrase), second copy in a separate safe, recovery owner and checksum. | Never in git/CI cache/cloud photo sync; restore drill signs a test APK. |
| TripDeck app data | Encrypted user-initiated export of trips, documents, claim links, preferences and reader state; optional Android auto-backup rules limited to non-secret files. | Tokens, Keystore keys, Motics material, voucher codes, raw ticket images and claim evidence stay out of auto-backup. After restore, re-authenticate and re-fetch issuer data. |
| Bahnautomation | PostgreSQL `pg_dump`/base backup plus WAL, encrypted restic/borg target, retention policy; secrets/config backed up separately. | Restore into an isolated database first; tests must not touch the live stack. Verify claims, attachments, users and migration version. |
| X4C/evidence | Versioned release kit, bundle/spec versions, source register, test evidence, checksums, signed APK and mapping file. | Public/synthetic artifacts only; no private tickets, tokens or personal documents in the repo. |

- Use 3-2-1 (three copies, two media, one off-site) for signing and Bahnautomation; keep at least one offline.
- Backups are encrypted at rest and in transit; keys are separate from the backup target. Log only backup IDs/checksums, never passphrases.
- Test restore quarterly and after schema/signing changes. A backup with no verified restore is not a backup.
- On phone loss: revoke TripDeck/Bahnautomation sessions, remove device registration where supported, rotate keys if needed, restore on the new device and re-enroll issuer adapters; never reuse an old Motics identity blindly.
- On signing-key loss: the app cannot update in place; document reinstall + data export/restore. On Bahnautomation loss: restore DB before reconnecting TripDeck; queued idempotent actions must be replayed only after state reconciliation.

### 6.4 Reproducibility and evidence

Android builds are not bit-for-bit reproducible by default (timestamps,
signing, resource ordering). Record toolchain versions, Gradle inputs and
dependency locks; compare `apksigner` certificate/digest and a normalized
manifest rather than claiming bit-identical builds. Keep an evidence packet
per release: commit, CI run, SBOM, certificate fingerprint, test summary and
the X4C bundle schema version.

## 7. Delivery sequence and gates

| Phase | Deliverable | Gate before moving on |
| --- | --- | --- |
| **0 — API proof** (2–3 days) | For each issuer: own-account OAuth/login in a tiny harness; one read-only call; token storage; no ticket mutations | Own tokens work in TripDeck; logout/refresh/revoke works; no secrets leak |
| **1 — TripDeck core** (2–3 weeks) | Domain/Room model, manual/PDF import, Bahnautomation read adapter, Today/Trips/Claims UI, X4C bundle publisher + sync | Create trip, show claim deadline and itinerary on X4C with phone off; no issuer API required |
| **2 — BahnBonus read** (1–2 weeks) | Status/points/voucher list, Aztec render, expiry/state labels, official redemption handoff | Test-account voucher renders/scans; no voucher persisted to sleep; API response never marks redeemed until verified |
| **3 — Rail Planner read** (1–2 weeks) | Cognito + device registration + pass/ticket image download/display; offline cache; no mutations | Image matches official app for a test pass; screenshot/KeyGuard policy honored; expiry/online reminder accurate |
| **4 — DB Navigator read** (2–4 weeks) | OIDC/profile/BahnBonus status, import PDFs/deep links; Motics/MobilePlus spike separately | Faithful ticket display only if materialisation and policy pass; otherwise keep official handoff |
| **5 — Selective writes** (incremental) | Deep links first; API mutations only with sandbox/test account, idempotency keys, reconciliation and audit log | No double activation/redemption; official app state agrees; clear rollback path |
| **6 — Pilot** | Personal trip field trial with phone-off X4C, claim reminder, reader sync, lost/revoked token drill | Evidence packet; official apps still installed and usable as fallback |

### Initial repository decision

Create a **new private `tripdeck` repo** for the Android app (separate signing
key, separate release cadence) once Phase 0 starts. Keep `x4c-travel` as the
spec/kit/reader contract repository; add a small `x4c-tripdeck-bridge` module
or Gradle dependency for `bundle-v1` encoding. Bahnautomation receives a
narrow integration module/API, not an embedded copy of TripDeck.

## 8. Risks and mitigations

| Risk | Mitigation |
| --- | --- |
| Issuer APIs/headers change or enforce device/app integrity | Adapter isolation, versioned request fixtures, feature-off switches, official deep-link fallback |
| Device-binding/Motics flow is not automatically reproducible outside official app | Private spike: copy headers/device IDs, integrate the Motics SDK, attempt a fresh enrollment, and test a test-account ticket. Headers alone are not enough: the ticket path uses Android Keystore-backed attestation (`postAndroidKeyAttestation`, `attestationChain`, `sceAttestationData`) and an issued certificate. Try a custom enrollment first; only consider cloning official app identity/process or rooted key access if private-use tests justify it. Never ship a bypass that is mistaken for an official credential; keep official app fallback. |
| Token theft/backups/logs | Keystore, no backup of token store, redacted logging, per-adapter scopes, easy revoke/logout |
| Double activation/redemption/claim | Read-first; server idempotency; confirmation screen; never replay uncertain writes; reconcile from issuer |
| Ticket/voucher secret on e-ink | Tier 2 excluded from bundle/sleep; short reveal with local timer; no caching |
| Bahnautomation and TripDeck diverge | One owner per fact (claims = Bahnautomation, live trip = TripDeck), stable IDs, freshness + provenance |
| Battery/background refresh | Foreground/manual refresh for Phase 1–3; bounded WorkManager; no background loop; push optional |
| UI scope explosion | Phase A MVP is a timeline + claims + reader sync, not a booking engine |

## 9. Open decisions

1. Is `TripDeck` private-only forever, or should Phase 1/2 keep a clean
   separation for possible future public distribution? (Recommend private
   signing key and no copied proprietary assets in public artifacts.)
2. Which own-account test data can be used for the OAuth/API proof? Do not
   use real upcoming travel until read-only refresh is verified.
3. Is copying the Motics SDK/native library into a private APK acceptable, or
   should DB ticket materialisation remain in the official app? (Recommend
   official app until a dedicated spike says otherwise.)
4. Which initial reader cards are approved for Phase 1: Today, claim
   deadline, BahnBonus points summary, hotel/address, static documents?
5. Do we create the `tripdeck` repo now and begin Phase 0, or keep this as a
   design until the X4C Phase 1 display baseline is stable?

**Bottom line:** the unified app is worth building as a private travel hub
with incremental issuer adapters. Its differentiator is the combination of
Bahnautomation claims/deadlines, one-tap official handoffs, and a safe X4C
e-ink snapshot — not reimplementing every booking/payment screen. Start with
Phase 0/1; unlock each issuer adapter only by a measured read-only gate.
