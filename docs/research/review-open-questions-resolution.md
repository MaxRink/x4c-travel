# TripDeck / X4C / Bahn — open-question resolution matrix

**Date:** 22 Dec 2026 · **Scope:** private, sideload-only personal use. No live account, no issuer mutation, no repository change was made for this review. The only file written is this report.
**Method:** static JADX/apktool/`apksigner` on the user's split APKs; local read of `bahnautomation` and `tripdeck` sources; `x4c-travel` specs and research reports. No network calls, no logins, no ticket/voucher/claim action.

**Overall answer (one line):** **Build the private claims/itinerary/X4C hub now; treat issuer read adapters as conditional Phase-0 experiments; do not attempt bound-ticket reproduction, issuer write actions, or bearer codes on e-ink.**

- **Definitely buildable:** local trips/legs/documents/imports, Bahnautomation claims and deadlines, official-app deep links, and a cable-first X4C publisher for text cards (itinerary, claim deadline, points/status summary).
- **Conditional on Phase-0 proofs:** read-only BahnBonus, Rail Planner and DB profile adapters (OAuth redirect interception, BahnBonus gateway key, Rail Planner device registration, DB Motics/MOVAS enrollment).
- **Not feasible or not wise:** a native bound BC100/Interrail ticket, BahnBonus redemption, DB booking/payment/cancellation, or any live bearer code on the e-ink reader.

---

## 1. Evidence base, grades and limitations

| Artifact | Identity | Signing certificate (public, SHA-256) | Relevant manifest posture |
|---|---|---|---|
| DB Navigator | `de.hafas.android.db` 26.23.2 (240000920), base APK SHA-256 `286ccee8…2d8030` | DB Fernverkehr AG `4c777880da1f27ad60fd6b0fb605f419ac41483496dc5f3fa360ebe173013a93`; legacy HaCon signer `ff88ba69…80cf7f` | `allowBackup=false`; `usesCleartextTraffic=false`; no Play Integrity package |
| BahnBonus | `com.deutschebahn.bahnbonus` 3.9.0b2713381 (2713381), base APK SHA-256 `60b8af66…e45a35` | DB Systel `734a18e93ec2d1a582dd7d17cb924e790aa5e2a2830b0203b95ed6f75b6d889f` | `allowBackup=true`, `fullBackupContent=false`; cleartext false; no Play Integrity package |
| Rail Planner | `org.eurail.railplanner` 54.11.0 (568), base APK SHA-256 `3933a33c…25b98e` | Eurail `4e93e9a0c7a5ad709198c30c20139a43fbf93c77de79ee73d1b8f11b2c40fefc` | `allowBackup=true` with narrow `connect.db` rules; `usesCleartextTraffic=true`; no Play Integrity package |
| TripDeck scaffold | commit `75aca51`, package `dev.maxrink.tripdeck`, minSdk 32 / targetSdk 36 / compileSdk 37 | No release key/fingerprint recorded in the repo | `allowBackup=false` + all-domain exclusion; cleartext false; 5 unit tests, 0 lint errors in the local build output |

Grades used below: **V** = verified static code/manifest/resource; **S** = APK signature/manifest fact; **D** = official issuer document already checked in `review-travel-facts.md`; **R** = prior report; **L** = local build/test artifact. No **runtime** grade exists for any issuer flow.

Limitations that bound every conclusion: JADX names are R8-obfuscated; server policy is not observable statically; no challenge/attestation, OAuth, materialization, device registration or scan was performed; `docs/REVERSE_ENGINEERING.md`, `re/README.md` and `REFINED_PLAN.md` §5 still say “no APK” and are stale relative to the reports and the APK trees; the `tripdeck` scaffold changed after the 12:14 blueprint review (now one commit, not empty). Concurrent sessions were editing planning docs during this review; citations are to the content read on 22 Dec around 12:20–12:30 and should be re-checked before implementation.

---

## 2. Open-question inventory

### 2.1 DB Navigator, BC100 and Motics

| ID | Question / decision | Verdict | Evidence | Decisive next test |
|---|---|---|---|---|
| DB-1 | What is the exact source of a current DB ticket, and of a bound BC100? | **LIKELY** | `POST mob/auftrag/materialisieren/{erst,folge}materialisierung` at `https://app.services-bahn.de/`, content type `application/x.db.vendo.mob.auftraege.v11+json`, headers `movas-DeviceId`, `deviceId`, `X-AddAnonToken`; `Ticket.ticket` is the Base64 payload; contract products select `MOVAS`, others `MOTICS` (`MaterialisierungDeviceBindingTypeKt`). | On a throwaway account, read one order, call no mutation, and observe `GeraetebindungStatus` + `Materialisierungsart`; then one `erstmaterialisierung` on a low-value ticket only. Expected: 200 with a ticket payload, or `ABWEICHENDE_DEVICEID`/`ANZAHL_UEBERSCHRITTEN`. |
| DB-2 | Can a private app reproduce the official bound-ticket Aztec faithfully? | **MOTICS path: CONFIRMED NO. MOVAS path: LIKELY NO as an official credential; render path untested.** | The MOTICS display object is a signed ETIcore container: `k8h.getEticoreCopyProtectionContainer` builds DER application tag 112 (“VDV-ETS”), embeds `System.currentTimeMillis()/1000`, an ECDSA P-256 signature, and the issued certificate; the app does not regenerate it from visible fields (`re/db-navigator/REPORT.md` §3; `k8h.java` 97–200). MOVAS-bound contract tickets use the device-id path (`MaterialisierungDeviceBindingTypeKt`), but are still server-bound and quota-limited; whether they render a plain Aztec is not proven. | A custom app with its own Motics certificate and a freshly materialized test ticket decodes identically to the official app; for MOVAS, a fresh device-id + materialized test ticket matches the official payload. Without server materialization, no. |
| DB-3 | Can a fresh Motics enrollment from a non-official package succeed? | **UNKNOWN-NEEDS-TEST** (highest-value DB test) | `Motics`/`NetworkClient` use a server nonce (`generateChallenge`), Android Keystore `setAttestationChallenge`, `attestationChain`, `sceAttestationData`, `deviceAttestationAndroid`, then `requestCertificate`; no client secret; no local package check found (`qph.java`, `NetworkClient.java` 203–259). The server may inspect the key-description `allApplications` (package + signing-cert digest). | A 30-line sacrificial app on a real TEE phone: challenge → attestation chain → `deviceAttestationAndroid` (org 6260). Expected outcomes: 200 + `sceId` (enrollment allowed) vs 403 `DeviceRejected` (server pins package/signature or policy). Repeat once with the TEST host `api.etmo-test.incloud.de`. |
| DB-4 | Does copying `movas-DeviceId`/`deviceId`/headers alone work? | **CONFIRMED NO** for MOTICS; **LIKELY NO** for MOVAS | Header values are only identifiers. A MOTICS ticket needs a signature by the non-exportable Keystore key and a certificate; a recorded chain fails a fresh challenge. A MOVAS-bound contract ticket is server-linked to the device identifier and subject to `ABWEICHENDE_DEVICEID` / `ANZAHL_UEBERSCHRITTEN`; copying values needs root/instrumentation (the DB app disables backup), which is credential theft and outside the approved path. | Positive test only: same headers plus a valid signature/cert from the same installation; otherwise expected 403/409. Do not test by extracting the official app’s keys. |
| DB-5 | What exactly are `deviceId` and `movas-DeviceId`? | **CONFIRMED** in part | `movas-DeviceId` = `Settings.Secure.ANDROID_ID`, fallback random UUID persisted as `installationId` in `com.deutschebahn.abolib.device_info` (`sl4.java` → `v02.java` 15405–15431). `deviceId` is the Motics identity, supplied as `moticsDeviceId` in the Retrofit signatures (`lx0.java` 31/45/59); the ETMO storage’s `sceId` is server-issued during attestation (`NetworkClient.java` 247–252), so `deviceId` is **LIKELY** the `sceId`; the generator was not traced. | Instrument a test enrollment and compare the returned `sceId` with the `deviceId` header on the next materialization. |
| DB-6 | Is Play Integrity / SafetyNet or app-signature checking used? | Play Integrity: **CONFIRMED NO**. Package/signature policy: **UNKNOWN-NEEDS-TEST** | No `com.google.android.play.core.integrity` package and no SafetyNet client class was observed in the static pass; DB has only `play.core.common`/`review`. Android Key Attestation is present and its `allApplications` record can carry the package/signing digest; server enforcement is not visible. | The same DB-3 probe answers it: a non-official package either receives `sceId` or 403. A separate Play Integrity harness is unnecessary for these versions. |
| DB-7 | Is cloning the official package/signature realistic on a spare phone? | **CONFIRMED NO** for a clean private app; **OUT-OF-SCOPE** for rooted patching | The official APK is signed by DB Fernverkehr/HaCon; a private app cannot sign with that key. Re-signing changes the certificate and the attestation `allApplications` digest. Installing a modified official APK requires uninstalling the original (losing its data/binding) and root-level signature bypass; that is not a private-app path and risks the account. | No test recommended; it is a credential/identity attack, not interoperability. |
| DB-8 | Can a private app use DB OIDC for profile/BahnBonus status? | **LIKELY YES**, with a redirect caveat | Public client `kf_mobile`, PKCE S256, issuer `https://accounts.bahn.de/auth/realms/db/`, redirect `dbnav://dbnavigator.bahn.de/login/success` (`xx0.java` 16–21). The two non-hijack techniques are an in-app WebView intercept or an external browser plus code-paste; Custom Tabs would require declaring the official scheme, which is rejected by design. IdP WebView policy is untested. | WebView-intercept or code-paste harness with the test account: authorize → intercept/paste → exchange code → `GET` one profile endpoint. Expected: token + 200, or an IdP `disallowed_useragent`/redirect error. Fallback: official deep link only. |
| DB-9 | Is there a PDF/share/print export for a bound ticket? | **CONFIRMED NO** | PDF-only products route to bahn.de (`ticketMobileTicketUnavailableWeb`, `reiseketteTicketDetailsTicketsOnlyAsPdf`); `choosePdf` is an attachment picker (`xwh.java`), not a ticket export; no `ACTION_SEND`/share path for an issued ticket; pre-binding BC100 PDF is a customer-service, irreversible route (D, §3.2.3.1–3.2.3.2). | Check web order details for a PDF-only test order; do not request a BC100 PDF. |
| DB-10 | Are screenshots blocked by default? | **CONFIRMED NO** (default allowed; conditional block exists) | `SCREENSHOTS_ENABLED` defaults `true` (`hvd.java`); `gvd.java` and `nn4.java` add/clear numeric flag `8192` when disabled. The API review’s “no FLAG_SECURE” is a string-search artifact; the numeric flag is present. | Toggle the setting on a test device, screenshot a non-sensitive test ticket, confirm black/clear. |
| DB-11 | Is native booking/payment/cancel/claims feasible? | **CONFIRMED NO / OUT-OF-SCOPE** | Huge business-rule surface, real money, and no public claim API; the app only links to `www.bahn.de/link_fahrgastrechte`, `/app/cancel`, `/app/ticket`. | Deep link only; no test. |

### 2.2 Interrail / Rail Planner

| ID | Question / decision | Verdict | Evidence | Decisive next test |
|---|---|---|---|---|
| RP-1 | What are the exact image endpoints and headers? | **CONFIRMED YES** | `GET mobile/passes/{passId}/travels/{travelId}/barcode` with `X-Barcode-Token`/`X-Barcode-Version`; `GET …/securityImage` with `X-Security-Image-Token`/`X-Security-Image-Version` (`PassApi.java` 31–83). | No live pass needed to confirm the contract; the test is whether image tokens are issued for a custom device. |
| RP-2 | Can a custom app register a device? | **LIKELY YES** | Device identity is app-generated: a UUID (with an `ANDROID_ID`-derived Cognito identity); registration body `{id, name=Build.MODEL, os="Android"}` to `POST mobile/devices`; `X-Device-ID` on reads (`RegisterDeviceRequest`, `DeviceRepository`, `review-api-surface.md` §5.5). | Register a fresh UUID on a sacrificial test account; then `GET mobile/devices/{id}` and `GET mobile/config`. Expected 200; 401/403/409 means server-side restriction. |
| RP-3 | Can a custom app fetch pass/barcode images? | **LIKELY YES**, but only for a pass redeemed/registered to that device | Pass response carries `TravelVersion{barcodeToken, barcodeVersion, securityImageToken, securityImageVersion}`; images are server-rendered, never locally encoded; stored encrypted in `barcode_image.db`/`security_image.db`. | With a low-cost test pass, register the custom installation, redeem/attach the pass, fetch one image, compare bytes with the official app. Expected: identical image; `MISSING_IMAGE`/`NO_CONNECTION` otherwise. |
| RP-4 | Can activation / travel-day / inbound-outbound / traveller edit / device move be automated safely? | **CONFIRMED NO for v1 / OUT-OF-SCOPE** | Server mutations (`activate`, `travels/activate`, `inboundoutbound`, `travellers`, `redeem`); device move is a once-per-device, account-level QR handshake; consumed travel days are not refundable. | No test on a real pass; if ever, only a throwaway test pass with a written restore plan. |
| RP-5 | May the issued image be reproduced on the X4C/e-ink? | **CONFIRMED NO** | Issuer conditions: mobile inspection only in Rail Planner; screenshots/images/copies expressly excluded (v19 §12.1.1–12.1.2, D); the image is a bearer credential. | None; this is a rule, not a technical gap. Keep itinerary/labels only. |
| RP-6 | Is a paper Pass a phone-free alternative? | **CONFIRMED YES** where offered, but not zero-setup | Paper pass requires the original plus My Trip/Pass Cover; purchase/start-date rules apply; v19 removed the old activation clause (D). | Buy/verify a paper pass only if the route is offered; record its setup rules. |

### 2.3 BahnBonus

| ID | Question / decision | Verdict | Evidence | Decisive next test |
|---|---|---|---|---|
| BB-1 | Can a custom app read status/points/vouchers? | **LIKELY YES**, conditional | AppAuth client `fe_bb_app` (`fw.java` 96–97, `dw.java` 28), PKCE S256, redirect `bahnbonus://authentication/redirect`, scopes `openid offline_access self-impersonation` (`BuildConfig.java`); gateway headers `DB-Client-Id`/`DB-Api-Key` are static build values added only to `*.apis.deutschebahn.com` (`AppBuildConfigValues`, `ApiKeyInterceptor` 38/40). | WebView-intercept or code-paste login on a test account; call `GET v3/customer/loyalty` with the gateway headers. Expected 200; 401/403 means the gateway/client identity is restricted or rotated. |
| BB-2 | Do voucher Aztec payloads rotate, and how long do they live offline? | **UNKNOWN-NEEDS-TEST** | `AztecCode{payload, displayIdentifier, layers, errorCorrection}` is server-supplied and rendered locally by ZXing; no local rotation timer; state changes arrive by message-service push and `VoucherUpdateDataObject`; `VouchersRepository` filters expired rows. | On a test account, open the same unredeemed voucher twice (t0, t+10 min) and compare the payload hash; then scan once at a partner. Expected static hash and one accepted scan; a changed hash means rotation. Do not redeem a real benefit. |
| BB-3 | Can a redeemable voucher be put on e-ink/sleep? | **CONFIRMED NO** for sleep; short reveal only after review | Voucher is a bearer redemption asset; `bundle-v1` allows `voucher` details only unless explicitly reviewed, never persistent; the app raises brightness for 10 s (`BrightnessManager`), implying a scanner interaction. | Only a synthetic/static voucher on a real panel; no live code on the reader. |
| BB-4 | Can redemption/cart/rewards be automated? | **CONFIRMED NO** | `POST v1/swap-offers/{id}/redemptions`, `PUT v1/pocResponse`, rewards `cart/*`, `order/place` are state-changing and app-only; status benefits are redeemed in the BahnBonus app, not DB Navigator (D). | Official app handoff only. |
| BB-5 | Is the scan-and-collect points code static? | **CONFIRMED YES** | `ScanAndCollectPointsViewModel$…map$1` builds a fixed `BB`-prefix + member number; rendered locally with fixed layers/error-correction; this is a personal loyalty identifier, not a spend token. | Render the same payload twice; hashes identical. It may be publishable only as a reviewed `personal-id`/`bonus-proof`, not as a spend code. |
| BB-6 | Are BahnBonus screens screenshot-protected? | **CONFIRMED YES** on voucher detail and digital card; other screens not covered | `ActivityExtensionsKt.a(window)` adds numeric `8192` when `BahnBonusApp.Companion.c()` (prod), called from `DigitalVoucherDetailsScreenKt$…` and `DigitalCardScreenKt$…`. The earlier “no FLAG_SECURE” report is a string-search artifact. | Toggle/screenshot on a test voucher; verify black; check other screens separately. |

### 2.4 E-ink / X4C

| ID | Question / decision | Verdict | Evidence | Decisive next test |
|---|---|---|---|---|
| EI-1 | Which assets may the reader carry? | **CONFIRMED YES** (spec), with hard exclusions | `bundle-v1` §4: `bc100-bound` symbol only `pilot` after written issuer check; `app-only`/`rotating`/`payer` reject symbols; `voucher` details only unless reviewed; `personal-id` persistent only with local consent; frames 480×800/800×480, 48,000 bytes 1-bpp; manifest ≤16 KiB; assets ≤4 MiB. | Build a synthetic bundle and verify the policy matrix with the Kotlin/Python decoders before any real card. |
| EI-2 | Can the X4C replace a bound BC100 or mobile Interrail pass? | **CONFIRMED NO** | Bound BC100 = class E; Interrail mobile = class E; the e-ink copy is not an accepted inspection credential (D + issuer rules). | No test; keep phone/original as the inspection path. |
| EI-3 | Is BLE security and throughput proven? | **UNKNOWN-NEEDS-TEST** | `link-v1` is provisional; LESC + `*_AUTHEN` + `SM_LEGACY=n`/`SM_SC_ONLY=1`/`SM_LVL=4` must be verified in generated `sdkconfig.h`; at MTU 23, 48 kB takes tens to ~120 s; BLE cap 256 KiB/session vs cable 4 MiB. | Role/heap probe, 30 connects per role, 48 kB transfer at MTU ≥247/2M and MTU 23. Expected ≤10 s at high MTU; otherwise cable-only. |
| EI-4 | Is there a trusted time / timed-wake source? | **CONFIRMED NO** verified | No documented BM8563 INT route; ESP32-S3 RTC defaults to 136 kHz RC; no 32 kHz crystal documented; v1 has no timed expiry/autonomous reminder; reader stores `last_trusted_utc` + monotonic anchor. | 72 h drift/INT test on a spare; if no INT, timed wake stays disabled. Expected drift/INT failure → no timed mode. |
| EI-5 | Is the reader theft-resistant? | **CONFIRMED NO** | No verified secure element/secure boot/flash encryption; NVS/SD extractable by a physical attacker; T1 is accepted risk, T2 excluded. | No fix by fuse writing; keep T2 off and document the T1 risk. |

### 2.5 Bahnautomation API and claims

| ID | Question / decision | Verdict | Evidence | Decisive next test |
|---|---|---|---|---|
| BA-1 | Which API contracts actually exist? | **CONFIRMED YES** (see table below) | `API_PREFIX = "/api/v1"`; routers for auth, journeys, claims, tickets, expenses, stats, ws (`src/server/app.py` 476–522). | Contract tests against `_FakeStore` or an ephemeral DB; never the live stack. |
| BA-2 | Are the proposed TripDeck integration endpoints implemented? | **CONFIRMED NO** | No `/api/v1/integrations/...` in `src/server/routes`; the proposal is documentation only (`docs/proposals/2026-12-22-…`). | Implement a read-only `/integrations/tripdeck/snapshot` first; test with ETag and no evidence bytes. |
| BA-3 | Is idempotency implemented for writes? | **CONFIRMED NO** | No `Idempotency-Key` handling under `src/server/`; claims have an external-filing overlap preflight, not a generic idempotency store. | Add `src/server/idempotency.py` + migration + `_FakeStore` tests; verify duplicate `build`/`approve`/`postal-letter` requests return one result/409. |
| BA-4 | Is claim data scoped per user? | **CONFIRMED NO** (design gap) | `Claim` has no `user_id`; `GET /claims/` accepts `user` only for authentication and does not filter by it; `approve-all`/`build-all` are global, not per-user. | Decide single-tenant vs multi-tenant; if multi-tenant, add `user_id` scope before exposing claims to TripDeck. Do not call `build-all`/`approve-all` from the app. |
| BA-5 | Are PDF and filing available? | **CONFIRMED YES**, with real-world gates | `GET /claims/{id}/pdf` generates from a template (503 if missing); `POST /claims/{id}/submit` returns PDF+URL; `browser-submit` drives bahn.de (dry-run default); `postal-letter` costs real postage; it has a CSRF dependency that Bearer bypasses (`verify_api_csrf`). | Preview PDF on a test claim; dry-run only; never postal-filing a test. |
| BA-6 | Is WebSocket auth suitable for a native client? | **CONFIRMED YES** | `/ws`; token must be the first JSON message (`type=auth`), query-string tokens rejected, Origin optional, JWT validated (`src/server/routes/ws.py` 21–90). | Connect with a test JWT, confirm auth, disconnect/reconnect with backoff; never put the token in the URL. |
| BA-7 | Does `GET /api/v1/stats` exist? | **CONFIRMED NO** | There is no root `stats` route; use `GET /api/v1/claims/stats` and `GET /api/v1/stats/{delays,financial,claims,cancellations,travel}`. | Correct the docs/API-MAP and client paths. |

**Confirmed Bahnautomation surface (all paths under `/api/v1`):** `POST /auth/login|refresh|logout|logout-all`; `GET /auth/sessions|me`; `GET|POST /journeys/`; `GET /journeys/{id}`; `GET /claims/`, `/claims/{id}`, `/claims/{id}/history`; `POST /claims/build/{leg_id}` (targeted) and `/claims/build-all` (global, creates pending claims); `POST /claims/{id}/approve|deny|submit`; `GET /claims/{id}/pdf`; `POST /claims/{id}/receipts`; `POST /claims/{id}/postal-letter`; `GET /tickets`; `GET /expenses`; `GET /claims/stats`; `WS /ws`. Not present: `/integrations/*`, root `/stats`, idempotency keys, per-user claim scoping.

### 2.6 CI, signing and backup

| ID | Question / decision | Verdict | Evidence | Decisive next test |
|---|---|---|---|---|
| CI-1 | Is TripDeck CI complete? | **CONFIRMED NO** (partial scaffold) | `ci.yml` does wrapper checksum, forbidden-file scan, unit tests, lint, assemble, artifact; actions are SHA-pinned; no gitleaks, dependency verification, SBOM, instrumented tests, bundle vectors, or release tests. JDK 21 + `jvmToolchain(17)` is a likely “no matching toolchain” failure on CI; local `make` forces JDK 17. | Run the workflow on a private remote (or `act`); fix the toolchain (install JDK 17 or set `jvmToolchain(21)`); add the missing jobs. |
| CI-2 | Is TripDeck signing complete? | **CONFIRMED NO** (runbook only) | `docs/SIGNING.md` + env-based Gradle config + `apksigner --print-certs` + cert fingerprint check exist; no evidence in the repo of a created key or recorded fingerprint, no restore-drill evidence; release has no “commit is on main/tag” assertion and no tests. | Generate the key offline, record the fingerprint in `docs/SIGNING.md`, run the restore drill on a clean machine, add main/tag + tests to `release.yml`. |
| CI-3 | Is TripDeck app-data backup implemented? | **CONFIRMED NO** (design only) | `docs/BACKUP.md` defines a future `.tdx` export; `allowBackup=false` and all-domain exclusion are implemented; no exporter/importer or restore test. | Implement export → wipe emulator → import → verify trips/claims/preferences; assert tokens/tickets/vouchers are absent. |
| CI-4 | Is Bahnautomation DB backup adequate? | **CONFIRMED YES partial** | Real `scripts/backup.sh` (`pg_dump` piped to `gzip`, retention) + `restore.sh` (`gunzip` piped to `psql`); **gaps:** unencrypted, local only, no WAL/PITR, no offsite copy, default `PGPASSWORD` fallback, restore not automatically verified; `docs/BACKUP.md` shows `pg_restore` for a custom-format `.dump`, which does not match the current `.sql.gz` script. | Change to `pg_dump -Fc` + `age` + restic offsite, or use `gunzip` piped to `psql`; restore into a disposable DB and compare users/journeys/legs/claims/attachments + Alembic head. |
| CI-5 | Are X4C artifacts backed up? | **CONFIRMED NO** (fixtures only) | Synthetic bundles/fixtures/checksums and `scripts/check.py` exist; no release evidence archive, signed APK, mapping file, or yearly `sha256sum -c` drill. | Create an `evidence/` tarball per release with hashes, spec versions, APK, mapping and test summary; verify yearly. |

### 2.7 Product and user decisions still open (not statically decidable)

| ID | Decision from the docs | Recommendation / verdict | Trigger / note |
|---|---|---|---|
| PD-1 | Private-only forever, or clean separation for possible public distribution? | **Recommend private-only**; keep clean adapter boundaries; never ship copied proprietary assets/SDKs in a public artifact. | Public distribution would require issuer permission and a licence review; not planned. |
| PD-2 | Which own-account test data? | **Sacrificial second account** with no BC100/upcoming travel; throwaway low-value tickets/passes; never the primary BC100. | Needed before any Phase-0 test; not available today. |
| PD-3 | Copy/integrate the Motics SDK into a private APK? | **Do not copy the proprietary `sce-lib_release`**; either use the official app or implement the observed protocol clean-room after DB-3 acceptance. | Copying is a licence/attestation risk; enrollment acceptance is untested. |
| PD-4 | Which initial reader cards? | **Today, itinerary/transfer, claim deadline, BahnBonus points/status text, hotel/address, approved static docs.** | Exclude vouchers/tickets/codes; text only for the first pilot. |
| PD-5 | Create the TripDeck repo now? | **CONFIRMED YES** — `tripdeck` exists at `75aca51`; next is CI/toolchain fix, not more scaffolding. | Already done; see §6. |
| PD-6 | BC100 binding state / pre-binding PDF already issued? | **UNKNOWN (user check)**; default class E, no PDF request. | Requesting PDF is irreversible (D §3.2.3.2). |
| PD-7 | T1 personal-ID consent and sleep persistence? | **Default T0 / sleep Off**; allow T1 only with explicit user consent and physical-theft acceptance. | No secure element; T2 excluded. |
| PD-8 | Interrail purchase date / paper Pass available? | **User check before any Interrail plan**; mobile = class E, paper = independent route where offered. | v19 applies by purchase date; paper setup rules apply. |
| PD-9 | Camera body / hardware spares / PPK2 / test accounts? | **Camera OUT-OF-SCOPE** for TripDeck; spare phone/test account required for Phase 0. | Camera is a separate Furble project. |

### 2.8 X4C hardware and recovery items that gate e-ink publishing

| ID | Open item | Verdict | Evidence / decisive test |
|---|---|---|---|
| HW-1 | Unit recovery and CN install path | **UNKNOWN-NEEDS-TEST; flash blocked** | Official web installer omits X4 Classic; CN unlock attempts fail (`BadCertificate`); native SD updater requires CrossPoint already in a slot and accepts untagged images. Test: read-only unit inventory, pogo data test, panel ID; no fuse write. |
| HW-2 | Power budget / 21-day claim | **UNKNOWN-NEEDS-TEST** | 29.79 mAh/day budget after 15% floor; vendor says up to 10 days; measure 3 day traces + 7-day soak before any 21-day claim. Fallback: measured lower claim. |
| HW-3 | Optical first-read rate for Aztec/QR | **UNKNOWN-NEEDS-TEST** | Real panel, dim/daylight/oblique, ≥29/30 within 2 s on synthetic codes; simulator screenshots are layout-only. Fallback: no optical claim; keep phone. |
| HW-4 | T1 key custody | **UNKNOWN / ACCEPTED RISK** | No verified secure element/secure boot; NVS/SD extractable; decide T0 vs T1 with the user. T2 stays off. |
| HW-5 | Camera capture | **OUT-OF-SCOPE** for TripDeck | Separate Furble/bridge project; no camera feature on the travel reader. |

---

## 3. Capability matrix by app/feature

Legend: **N** = TripDeck native now (no issuer API); **C** = native only after custom enrollment/test; **O** = official app/deep link; **X** = cannot/should not (reason).

| Area / feature | N | C | O | X / hard limit |
|---|---|---|---|---|
| DB itinerary, bookings metadata, PDF import | ✅ | — | — | — |
| DB profile / BahnBonus status | — | ✅ | ✅ | OIDC redirect/WebView policy; no ticket credential |
| DB bound BC100 / online ticket display | — | — | ✅ | Motics/MOVAS device binding, signed ETIcore, quota; e-ink symbol prohibited |
| DB pre-binding BC100 PDF | — | — | ✅ | Customer-service request; irreversible loss of Navigator Handy-Ticket |
| DB booking / payment / seat / cancel | — | — | ✅ | Real money/liability; out of scope |
| DB passenger-rights claim | — | ✅ | ✅ | No public DB claim API; Bahnautomation is system of record |
| Interrail itinerary/legs/reservations | ✅ | — | — | — |
| Interrail pass metadata/status | — | ✅ | ✅ | Read-only snapshot only; no local validity claim |
| Interrail ticket/barcode image | — | ✅ | ✅ | Server-rendered bearer image; official app for inspection; no e-ink |
| Interrail activation / travel day / inbound / traveller edit | — | — | ✅ | Consumed days non-refundable; high consequence |
| Interrail redeem / move pass | — | — | ✅ | Once-per-device, account-level |
| Interrail paper pass | ✅ | — | ✅ | Original only; setup/start-date rules |
| BahnBonus status/points/period | — | ✅ | ✅ | OAuth client + gateway key; text snapshot only |
| BahnBonus voucher list/state/expiry | — | ✅ | ✅ | Metadata only; no code persistence |
| BahnBonus voucher Aztec | — | ✅ | ✅ | Phone-only short reveal; no e-ink |
| BahnBonus redemption/cart/rewards | — | — | ✅ | State-changing bearer asset |
| BahnBonus lounge/dining/companion | — | ✅ | ✅ | Metadata/reminders; official proof |
| BahnBonus scan-and-collect code | — | ✅ | ✅ | Static personal identifier; reviewed phone-only if ever |
| X4C Today/itinerary/hotel/claim deadline | ✅ | — | — | Text cards; no bearer |
| X4C BC100 / Interrail symbol | — | — | — | ⛔ Issuer rule + class E |
| X4C voucher/payment code | — | — | — | ⛔ Bearer secret; short reveal on phone only |
| X4C passport/ID scan | — | — | — | ⛔ T2; no secure element |
| Bahnautomation claims read/timeline | ✅ | — | — | Needs user-scoping decision |
| Bahnautomation evidence attach | ✅ | — | — | Existing `/claims/{id}/receipts`; confirmation required |
| Bahnautomation build/preview PDF | ✅ | — | — | `build` creates pending claims; explicit action only |
| Bahnautomation approve/submit/postal | ✅ | — | ✅ | Confirmation, dry-run, cost/quota echo; `postal-letter` phone-only |
| Bahnautomation stats | ✅ | — | — | Use `/claims/stats` + `/stats/*` |

**Interpretation.** “N” is the smallest useful product and is not gated by any issuer auth. “C” rows are all Phase-0 experiments, not commitments. “O” is the default for anything that creates, activates, redeems, pays or proves a credential. “X” is a rule/bearer/law boundary, not an implementation backlog item.

**Custom-app vs official-fallback rule.** Build native only when the operation is a read/reconcile of metadata the user can verify and the server tolerates a second client. Use the official app whenever the action creates, activates, redeems or proves a credential, spends money, or is a once-per-device/account operation. Use local import when the source is a user-selected document. Never build when the only path is a bearer secret, a device-bound signature, or an issuer write that cannot be reconciled.

---

## 4. Motics / device-binding deep resolution

### 4.1 What the static code proves

1. **Key generation is Android Keystore + hardware attestation, not a random app secret.** `qph.d()` builds `KeyGenParameterSpec` for EC `secp256r1`, purpose sign, SHA-256; `qph.b()` calls `setAttestationChallenge(serverNonce)` and exports the certificate chain (`qph.java` 60–170). `NetworkClient` posts `attestationChain`, `sceAttestationData` (OS version/model/build), `alreadyRejected`, timestamp and `sceId` to `deviceAttestationAndroid`; a 403 becomes `DeviceRejected` (`NetworkClient.java` 203–259).
2. **The Motics identity and certificate are server-issued and device-bound.** A successful attestation returns `sceId`, stored encrypted in `etmo_storage`; `requestCertificate` sends `ownerId` (6260 for DB), lifespan, timestamp, `sceId`, signature, and receives `cert` + `notAfter` (`NetworkClient.java` 300–347). `MoticsFactory` caches instances by `(orgId, environment)` and clears state on environment change.
3. **The displayed container is issued-device material, not a local barcode.** `k8h.getEticoreCopyProtectionContainer` assembles a DER application-112 structure with “VDV-ETS”, version, random data, current time, time offset, application data, ECDSA-SHA256, and the certificate; it refuses >32 KiB or >32 bytes random data (`k8h.java` 97–200). The app’s own `cgf`/`uqi` path can encode a `MobilePlus` Aztec, but the signed ETIcore path is what carries copy protection.
4. **The DB app does not gate on Play Integrity and has no local package check.** No `com.google.android.play.core.integrity` package or SafetyNet client class was observed in the static pass; no signature check on the ticket path. Only the server can enforce package/signature via the attestation record.
5. **`movas-DeviceId` is not random per request.** It is `ANDROID_ID` or a persisted `installationId` (`sl4`/`v02`). `deviceId` is the separate Motics identity; it is **likely** the `sceId` (server-issued) but the exact generator was not traced.

### 4.2 Answers to hypotheses (a)–(d)

| Hypothesis | Verdict | Reason |
|---|---|---|
| (a) Random app-generated device id | **Partially true only for a fallback**: `movas-DeviceId` can be a random persisted `installationId` when `ANDROID_ID` is unavailable; the Motics `deviceId` is not random. | `v02.java` 15405–15431; `NetworkClient` stores `sceId`. |
| (b) Android Keystore key + attestation | **CONFIRMED YES** | `setAttestationChallenge`, EC P-256, certificate chain; no client secret. |
| (c) Server-issued and device-bound | **CONFIRMED YES** | `sceId` + `requestCertificate` + `GeraetebindungStatus` (`GLEICHE_DEVICEID`, `ABWEICHENDE_DEVICEID`, `ANZAHL_UEBERSCHRITTEN`); MOVAS vs MOTICS binding type. |
| (d) Package/signature/Play Integrity gated | **Play Integrity: CONFIRMED NO. Package/signature: UNKNOWN.** | No integrity SDK in the APK. The key-description `allApplications` field can carry package + signing-cert digest; server enforcement is untested and is the one decisive DB experiment. |

### 4.3 Can a new private app enroll a new device?

- **Technically yes, conditionally.** The Motics protocol has no client secret; it needs a hardware-backed Keystore key, the server’s challenge, the attestation chain, and a certificate request. A private app can generate its own `installationId` (or use `ANDROID_ID`) for `movas-DeviceId`; no root is required.
- **The server decides.** It may accept any hardware-attested app for org 6260, or reject a non-official package/signing digest. The static code cannot tell. A 200 + `sceId` proves acceptance; a 403 `DeviceRejected` proves the gate.
- **The ticket still needs server materialization.** Even with a certificate, the ticket payload must be issued/materialized to that device; the BC100 quota/`GeraetebindungStatus` applies. A certificate alone does not produce a ticket.
- **BC100 nuance:** static binding-type selection is `MOVAS` for contract products and `MOTICS` otherwise (`MaterialisierungDeviceBindingTypeKt`). A BahnCard 100 is a contract product, so the BC100 path may use **MOVAS device-id binding, not a Motics certificate**. The exact BC100 branch is a runtime question; do not assume Motics is the BC100 blocker. Test with a throwaway contract/ticket and read `GeraetebindungStatus` first.

### 4.4 Does copying headers alone work? Is cloning realistic?

- **Copying `movas-DeviceId`/`deviceId`/`Authorization` alone: NO for MOTICS.** The server can challenge the key; a copied identifier cannot sign. **LIKELY NO for MOVAS:** the identifier is bound to the order/device state and a different installation gets `ABWEICHENDE_DEVICEID`; copying values requires root/instrumentation (the DB app disables backup), which is credential theft.
- **Cloning the official package/signature: NO.** The APK is signed by DB Fernverkehr/HaCon; a private key is not available. Re-signing changes the certificate and the attestation application record. A modified official APK cannot pass normal signature verification; root-level patching is out of scope and does not produce a clean private app.
- **Official app on a spare phone:** this is the supported fallback, not a clone. Use it for the bound ticket and inspection.

### 4.5 Exact missing runtime experiments

1. `generateChallenge` on the Motics **TEST** host; verify a nonce is returned without an app credential.
2. Attestation from a **non-official** package on a TEE phone; observe `sceId` vs 403; repeat with a package name/signature deliberately different to prove the gate.
3. `requestCertificate` after success; verify `notAfter` and cert chain; then one `erstmaterialisierung` on a **throwaway** ticket; decode the returned Aztec with ZXing and compare with the official app.
4. `folgematerialisierung`/manual load; record `GeraetebindungStatus`, remaining quota, and whether the official app still shows `GLEICHE_DEVICEID`.
5. MOVAS branch: fresh `installationId` + contract ticket; observe whether a certificate is requested at all.
6. `TicketSicherheit.showCounter`/`anzeigeAb/Bis`/`anzeigeDauer`: capture payload hashes over time to see whether the container/time offset rotates.
7. Screenshot behavior: toggle `SCREENSHOTS_ENABLED`, check the numeric `8192` flag on the ticket screen.
8. No test on the real BC100; the quota is not a lab resource.

---

## 5. Architecture decision table for TripDeck

| Feature | Recommended path | Why / gate |
|---|---|---|
| Trips, legs, hotels, documents, notes | **Native (Room + file picker/share)** | No issuer dependency; highest value/effort ratio. |
| Today / itinerary / claim deadline on X4C | **Native `bundle-v1` publisher, cable first** | Spec-complete; no bearer data; phone-off useful. |
| Bahnautomation claims/deadlines/PDF | **Native read + explicit-action writes** | Existing API; add idempotency and user scoping first. |
| BahnBonus status/points/expiry | **Native after OAuth + gateway proof; else manual snapshot** | Client `fe_bb_app` + `DB-Client-Id`/`DB-Api-Key`; WebView intercept. |
| BahnBonus vouchers | **Native list/metadata; official app for code** | Bearer asset; phone-only short reveal after review. |
| Rail Planner itinerary/pass metadata | **Native read after Cognito/device proof; else deep link** | Device registration is app-generated; pass binding may require redeem/move. |
| Rail Planner ticket image | **Official app only; optional phone-only read later** | Bearer image; no e-ink; issuer inspection rule. |
| DB profile/BahnBonus status | **Optional OIDC read; else deep link** | `kf_mobile` + `dbnav://` WebView intercept or code-paste; untested IdP policy. |
| DB bound ticket / BC100 | **Official app deep link; “Copy • Navigator backup” text only** | Motics/MOVAS binding; no faithful reproduction; quota. |
| DB booking/payment/cancel/claims | **Official app/web; no native** | Money/liability/business rules. |
| Interrail activation/device move | **Official app; no native in v1** | Irreversible/once-per-device. |
| X4C live ticket/voucher code | **Do not build** | Bearer + e-ink persistence + no secure element. |

### 5.1 Smallest viable private “everything app” (genuinely useful)

A single-module Kotlin/Compose app with:
1. **Local Trip/Leg/Document model** and user-selected PDF/image import (no mailbox scan).
2. **Today, Trips, Claims, Docs** screens; claims are read from Bahnautomation (JWT + refresh body; Bearer only) with deadlines and a PDF preview.
3. **Official handoffs:** DB ticket/booking, Interrail Rail Planner, BahnBonus redemption.
4. **X4C publisher:** `bundle-v1` encoder + cable transfer for Today/itinerary/claim deadline/BahnBonus text; fail-closed policy gate; no issuer token on the reader.
5. **Safety:** `allowBackup=false`, Keystore token vault (when issuer auth is added), redacted logs, no background writes.

Effort: 1–2 weeks AI-assisted after Phase 0 (the core is not gated by any issuer API). The differentiator is the claim/deadline + e-ink combination, not a second DB Navigator.

### 5.2 Stretch list (in order)

1. BahnBonus read (status/points/vouchers) + phone-only Aztec reveal.
2. Rail Planner metadata read + `lastOnlineDate` display; optional image read on the phone.
3. DB OIDC profile/BahnBonus status read; optional Motics spike.
4. BLE sync (after LESC/heap/throughput gates) and reader admission control.
5. Interrail synthetic preview (never a real pass) and claim evidence workflows.
6. Camera/Furble bridge (separate project; do not couple to travel security).

### 5.3 Non-goals

No issuer write actions in v1; no DB materialization on the real card; no Interrail redeem/move; no BahnBonus redemption; no payment/booking; no raw ticket/voucher/token in logs, backups, bundles or e-ink sleep.

---

## 6. CI, signing and backup proof

### 6.1 Current state vs best practice

| Control | Current evidence | Verdict / missing control |
|---|---|---|
| Protected `main`, review, no agent pushes | `docs/CI.md` states it; no remote/branch protection verified | **Design only.** Configure GitHub branch protection/ruleset and CODEOWNERS. |
| Pinned toolchain | JDK 21, API 37, Gradle 9.4.1 wrapper with `distributionSha256Sum`; actions SHA-pinned | Good; but `jvmToolchain(17)` + CI JDK 21 can fail. Install JDK 17 or use toolchain 21. |
| Wrapper integrity | `gradle-wrapper.jar.sha256` + CI check | Good. |
| Dependency verification/lockfiles | `docs/CI.md` says “when the first external dependencies arrive”; some Compose deps already exist | **Missing** `gradle/verification-metadata.xml` + `--write-verification-metadata sha256` dry-run. |
| Unit tests/lint/assemble | CI runs `testDebugUnitTest lintDebug assembleDebug`; local output 5 tests, 0 lint errors | Good baseline; no instrumented/Robolectric, no bundle-vector tests. |
| Secret scan | `scripts/check-forbidden.sh` (private keys, known token prefixes, tracked keystores) | **Missing** `gitleaks` full-history; add before first fixture/issuer adapter. |
| SBOM/vulnerability | none | **Missing** CycloneDX + `osv-scanner`/`pip-audit` equivalent. |
| Release gate | `release.yml`: manual, protected `release`, four/five secrets, `assembleRelease`, `apksigner --print-certs`, cert fingerprint grep, checksum, mapping | Good, but no “commit is on `main`/tag” assertion, no tests/lint, no `versionCode` monotonic check, no SBOM; `mapping.txt` upload is conditional. |
| Signing key | Runbook: RSA 4096/PKCS12, offline generation, age/OpenSSL copies, v2/v3, cert fingerprint | **Missing** evidence of a created key/fingerprint, restore-drill evidence, rotation/package-migration runbook. Never commit the key. |
| App backup | `allowBackup=false`, `dataExtractionRules` excludes all domains | Good; **missing** user-initiated `.tdx` export/import implementation and test. |
| Bahnautomation DB backup | `scripts/backup.sh` plain `pg_dump` piped to `gzip` + retention; `restore.sh` `gunzip` piped to `psql`; no encryption/offsite/WAL | **Partial.** Add `-Fc` + `age` + restic offsite, or keep `.sql.gz` and make the docs match; verify restore. |
| Bahnautomation secrets/config | `secrets.json` mounted read-only; docs say back up encrypted | **Missing** encrypted secret backup procedure; default `PGPASSWORD`/POSTGRES password fallback is a risk. |
| X4C evidence | synthetic fixtures/checksums, `scripts/check.py` | **Missing** per-release evidence tarball (APK, mapping, SBOM, cert, spec hashes) + yearly checksum drill. |
| Reproducibility | docs say not bit-identical; record commit/JDK/AGP/Gradle/cert | Good; **missing** the actual record template and a rebuild comparison. |

### 6.2 Concrete files/commands to add

```sh
# Signing (offline; never in repo)
keytool -genkeypair -v -keystore tripdeck-release.jks -alias tripdeck-release \
  -keyalg RSA -keysize 4096 -validity 10000 -storetype PKCS12
age -p -o tripdeck-release.jks.age tripdeck-release.jks
sha256sum tripdeck-release.jks tripdeck-release.jks.age
apksigner verify --print-certs app/build/outputs/apk/release/app-release.apk

# Dependency verification (commit the result)
./gradlew --write-verification-metadata sha256
git diff --exit-code gradle/verification-metadata.xml

# Secret/SBOM gates
gitleaks detect --redact --exit-code 1
./gradlew cyclonedxDirectBom   # or the chosen CycloneDX task
osv-scanner -r .

# Bahnautomation backup (custom format + encryption + offsite)
pg_dump --format=custom --file=bahnautomation.dump "$DATABASE_URL"
age -r "$BACKUP_RECIPIENT" -o bahnautomation.dump.age bahnautomation.dump
pg_restore --list bahnautomation.dump
restic backup --tag pgdump bahnautomation.dump.age
restic check --read-data-subset=5%

# Restore into a disposable DB
createdb bahnautomation_restore
pg_restore --dbname=bahnautomation_restore --clean --if-exists bahnautomation.dump
uv run alembic current
```

### 6.3 Restore drills and failure paths

| Asset | Drill | Failure path |
|---|---|---|
| Signing key | Decrypt on a clean machine, sign a dummy APK, compare `apksigner` SHA-256 with the recorded fingerprint. | Key lost → cannot update in place; export `.tdx`, uninstall, install a new-signature build with a new `applicationId`, import, re-auth/re-enroll. |
| TripDeck data | Export `.tdx` → wipe emulator → import → verify trips/claims/preferences and absence of tokens/tickets/vouchers. | Corrupt export → keep the previous APK and the last good export; never restore a `SENT`/`UNKNOWN` pending action. |
| Bahnautomation DB | Restore dump into isolated DB; compare users/journeys/legs/claims/attachments counts and Alembic head; run read-only smoke tests. | Restore failure → keep the live DB untouched; do not `docker compose down -v`; replay only `CONFIRMED` actions after reconciliation. |
| X4C/evidence | `sha256sum -c` the release tarball; re-publish a generation above the floor; verify two-slot rollback. | Both slots invalid → hide private items, show public book content; re-enroll writer. |

---

## 7. Top 10 tests to run first (information per day)

All tests use a **sacrificial test account**, a **spare Android device**, and synthetic/throwaway tickets. Never the real BC100, a live voucher, a real Interrail pass, or the live Bahnautomation stack.

| # | Test | Est. | Information gained | Boundary / do-not-touch |
|---|---|---|---|---|
| 1 | **OAuth redirect matrix** for BahnBonus (`fe_bb_app`, `bahnbonus://…`) via WebView intercept vs Custom Tab vs code paste. | 1 d | Decides whether any issuer token adapter is possible; the actual #1 blocker. | No official scheme in TripDeck manifest; test account; no voucher. |
| 2 | **BahnBonus read**: `GET v3/customer/loyalty` + `GET v1/digital-vouchers` with `DB-Client-Id`/`DB-Api-Key`. | 1 d | Proves gateway + `self-impersonation` acceptance. | Read-only; no redemption; no real code persisted. |
| 3 | **Motics TEST-host enrollment** from a non-official package + attestation. | 2–3 d | Decides DB native-read feasibility and package/signature policy. | TEST host first; spare phone/identity; no real ticket; one attempt, no retry storm. |
| 4 | **DB OIDC + `GeraetebindungStatus`** read on a throwaway account. | 0.5 d | Confirms `kf_mobile`/redirect and the binding state model. | No materialization; no BC100; record quota only. |
| 5 | **DB `erstmaterialisierung`** on a throwaway low-value ticket (MOVAS vs MOTICS). | 2–3 d | Answers the MOVAS-vs-MOTICS branch and quota cost for a throwaway ticket; BC100 still needs its own read-only status check. | Throwaway purchase; kill on `DeviceRejected`/`ANZAHL_UEBERSCHRITTEN`/quota burn. |
| 6 | **Rail Planner Cognito + `POST mobile/devices`** + one pass metadata read. | 1–2 d | Proves custom device registration and pass binding. | Test account; no activation/redeem/move; no real pass image. |
| 7 | **BahnBonus voucher snapshot** at t0/t+10 min; compare payload hash. | 0.5 d | Rotation/offline lifetime; scanner behavior only with a safe voucher. | No redemption; no real code on e-ink; stop on any state change. |
| 8 | **Bahnautomation contract**: login/refresh, journeys, claims, PDF, WS; idempotency and user-scope review. | 1 d | Final API map and the missing-server work list. | Ephemeral DB/`_FakeStore`; never `localhost:8000/5433` live. |
| 9 | **X4C phone-off synthetic**: bundle → cable → phone off → sleep/wake/rollback/leak search. | 3–5 d | Proves the product’s differentiator and the two-slot safety. | Synthetic only; T0; no real ticket/voucher; one writer. |
| 10 | **Signing/backup/restore drill** + optical scan of a synthetic Aztec/QR on the real panel. | 1–2 d | Proves update/recovery and the e-ink optical path. | Dummy key/export; synthetic code; no live credential. |

Order rationale: #1–2 unlock or kill a whole adapter in a day; #3–5 resolve the DB binding model; #6–7 are read-only issuer checks; #8 is pure contract work; #9–10 are the hardware/product gates. Do not start UI or issuer writes before #1 and #3 have written outcomes.

---

## 8. Residual unknowns (static analysis cannot answer)

| Unknown | Exact experiment | Expected outcomes | Fallback |
|---|---|---|---|
| Does the Motics server accept a non-official package? | DB-3 probe on TEST host. | 200+`sceId` / 403 `DeviceRejected` / 409 quota. | Official app only; no DB ticket adapter. |
| Is `deviceId` exactly `sceId`? | Compare attestation `sceId` with the `deviceId` header on the next request. | Equal / different. | Treat as separate opaque IDs; never share. |
| Does BC100 use MOVAS or MOTICS? | Read `GeraetebindungStatus`/`Materialisierungsart` for a throwaway contract ticket; no mutation. | MOVAS / MOTICS / mixed. | No BC100 native path; official app. |
| Is DB OIDC usable in a WebView? | WebView-intercept authorize + token exchange. | 200 / `disallowed_useragent` / redirect error. | Official deep link; profile not native. |
| Does BahnBonus accept the copied gateway key for a new client? | BB-1 read with the test account. | 200 / 401/403 / rotated key. | Manual status text; official app. |
| Do vouchers rotate or expire offline? | BB-2 two snapshots + one safe scan. | Static / rotating / rejected after time. | Phone-only fresh fetch; no e-ink. |
| Does Rail Planner accept a fresh custom device and image fetch? | RP-2/RP-3 with a low-cost test pass. | 200 images / 401/409 / redeem required. | Itinerary metadata only; official app. |
| Is X4C BLE role/heap/throughput viable? | `sdkconfig.h` + 30 connects + 48 kB at MTU 23/247. | Pass at high MTU / slow at 23 / role conflict. | Cable-only build. |
| Is there a timed wake source? | 72 h BM8563 INT/drift test. | Works / no INT / drift too high. | No timed expiry/reminders. |
| Is the reader theft-resistant? | Physical flash/NVS/SD extraction on a spare. | Keys extractable / not. | T1 accepted risk; T2 off. |
| Is Bahnautomation multi-user? | Code/schema review + two-user test on ephemeral DB. | Scoped / shared. | Single-tenant only; add `user_id` before exposure. |
| Does `postal-letter`/`browser-submit` double-file under retry? | Idempotency test with a fake server/claim. | One filing / duplicate. | No retries; manual reconcile. |
| Does Android auto-backup capture BahnBonus `AuthState.json`? | Test-device backup/restore with a test account; inspect the restore. | Captured / excluded. | Do not use app backups as an integration source; revoke on loss. |
| Is the Motics certificate pin enforced in release? | Proxy/MITM on a test device with a user CA; no live account. | Pin failure / system TLS accepted. | Keep system TLS; never bypass a pin on a real account. |
| Which DB branch (HTML / MobilePlus / MOTICS) does a given product use? | Per-product test-account matrix; read `mediaType`/`rawBarcode`/binding. | Predictable mapping / mixed. | Treat every DB ticket as device-bound. |
| Is Rail Planner `deviceKey` bound to the Cognito identity or only the device UUID? | Register the same UUID under two test accounts; compare responses. | Identity-bound / device-only. | One account per device; official app for moves. |

---

## 9. Confidence ledger and document corrections

### 9.1 Confidence by claim

| Claim | Evidence type | Confidence | Limitation |
|---|---|---|---|
| DB uses Android Keystore EC P-256 + `setAttestationChallenge` for Motics | V (JADX `qph`, `NetworkClient`) | High | Obfuscation; no runtime chain parsed. |
| Motics `sceId`/certificate are server-issued | V (response model, storage) | High | Server policy/acceptance untested. |
| Bound BC100 cannot be faithfully reproduced by a new app | V + D | High | Exact BC100 MOVAS/MOTICS branch untested. |
| Official package/signature cloning is not realistic | S (APK certs) + platform rule | High | Rooted patching out of scope. |
| No Play Integrity in DB/BB/RP | V (package inventory) | High | Server could use another signal. |
| RP images are server-rendered and token-gated | V (`PassApi`, `TravelVersion`) | High | Device registration/acceptance untested. |
| BB gateway uses static `DB-Client-Id`/`DB-Api-Key` | V (`AppBuildConfigValues`, `ApiKeyInterceptor`) | High | Values deliberately not reproduced; rotation unknown. |
| BB vouchers are server payloads with no local rotation | V (`AztecCode`, repository) | Medium | Payload lifetime/rotation untested. |
| Bahnautomation writes lack idempotency | V (source grep) | High | External-filing overlap check is partial mitigation. |
| Bahnautomation claims are not user-scoped | V (`Claim` model, list route) | High | Intentional single-tenant design may exist. |
| X4C cannot carry a live BC100/Interrail/voucher | D + spec (`bundle-v1`) | High | Spec is synthetic; policy is a design rule. |
| CI/signing/backup are only partially implemented | L (repo files, workflows, scripts) | High | Local build artifacts only; no remote CI run. |

### 9.2 Corrections / drift found in current docs

1. **`re/bahnbonus/REPORT.md` §4** says no `FLAG_SECURE` found; the numeric `8192` flag is added on voucher detail and digital card (`ActivityExtensionsKt` + call sites). The correct statement is: protected on those two screens in prod builds; other screens not covered.
2. **`review-api-surface.md` §3.6/§4.6** says DB/BahnBonus have no `FLAG_SECURE`; that is a string-search result. DB uses numeric `8192` conditionally (`gvd`, `nn4`), default screenshots allowed; BahnBonus uses `8192` on two screens.
3. **`UNIFIED_APP_FEASIBILITY.md` §5.2** calls `build-all` a preview; it **creates pending claims**. The real flow is `build/{leg}` → `approve` → `submit` (PDF+URL) → `browser-submit` (dry-run default) → `submission-result`.
4. **`UNIFIED_APP_FEASIBILITY.md` §5.2** says “all write endpoints require an idempotency key”; **false today** (no `Idempotency-Key` handling).
5. **`UNIFIED_APP_FEASIBILITY.md` §5.2** lists `GET /api/v1/stats`; there is no root route. Use `/claims/stats` and `/stats/*`.
6. **`docs/REVERSE_ENGINEERING.md`, `re/README.md`, `REFINED_PLAN.md` §5, `PLAN_CORRECTIONS.md` §6** still say “no APK/blocked”; the APK trees and three reports now exist. Update the status or the evidence chain is ambiguous.
7. **`review-tripdeck-blueprint.md` §2.1** implies Motics is the BC100 blocker; static `MaterialisierungDeviceBindingTypeKt` says contract products use MOVAS. Treat BC100 as “MOVAS likely, MOTICS possible, test first”.
8. **`docs/PHASE0.md` §0.4** still allows “package/signature clone or rooted/process bridge” as a fallback; this contradicts the blueprint/UNIFIED policy to reject cloning/root. Delete that branch; the clean choices are fresh enrollment or official app.
9. **`tripdeck/docs/BACKUP.md`** shows `pg_restore` for a custom-format `.dump`, but Bahnautomation’s actual `scripts/backup.sh` writes plain `.sql.gz` and restores with `psql`. Align the scripts and docs.
10. **`tripdeck/docs/CI.md`** says JDK 21 and API 37 while the Makefile forces JDK 17 and `jvmToolchain(17)`; CI is untested and may fail toolchain resolution. Pick one JDK story.
11. **`tripdeck/ReaderPayloadPolicy`** is more permissive than `bundle-v1`: `SHORT_REVEAL_CODE` is publishable for 1–30 s without a `reviewed`/`authority` field, and `STATIC_ORIGINAL` is publishable without review. Add `authority`/`reviewed`/`kind` mapping before the first real bundle.
12. **`tripdeck` scaffold** was reported empty at 12:14; it now has one commit (32 files). The blueprint’s “zero commits” statement is stale; the CI/release gaps above remain.

### 9.3 What would change the overall answer

- If DB-3 (Motics non-official enrollment) passes **and** a throwaway ticket materializes, DB native read becomes a real (but still quota-bound) option; it still does not make the BC100 a phone-free e-ink credential.
- If #1 (OAuth redirect) fails for all three, TripDeck becomes an **import + claims + deep-link + e-ink** app; that is still the recommended MVP and is not a failure.
- If Bahnautomation adds idempotency and user scoping, claims writes can move from “explicit, dry-run, phone-only” to a normal native flow; until then, treat writes as high-risk.

**Bottom line:** the private “everything app” is worth building, but its honest core is the claims/itinerary/e-ink hub. The issuer adapters are optional, individually gated, and must never be allowed to turn a convenience app into a credential-copying tool.
