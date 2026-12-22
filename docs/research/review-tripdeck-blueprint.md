# TripDeck — implementation blueprint (private, sideloaded, AI-assisted)

**Date:** 22 Dec 2026 · Design only: no repo modified, no service contacted, no account used.
Issuer facts are *static* observations from `x4c-travel/re/*/REPORT.md` plus `bahnautomation/`
source read locally; acceptance is unproven until Phase 0. **The biggest unknown is not Motics:**
it is whether a second Android app can complete an OAuth code+PKCE flow for an issuer's *official
client_id* when the official app already owns the redirect scheme (`bahnbonus://…`, `dbnav://…`,
Rail Planner's scheme). Everything else is downstream — see §2.0.

## 1. Product and architecture

### 1.1 Modules (`dev.maxrink.tripdeck`, Gradle multi-module)

| Module | Contents | Rule |
|---|---|---|
| `:core:model` | `Trip, Leg, TicketAsset, BenefitSnapshot, Voucher, ClaimLink, ClaimEvent, Document, Provenance, Freshness` | pure Kotlin, no Android/IO |
| `:core:data` | Room DB, DAOs, migrations (`exportSchema=true`), `pending_actions`, `audit_events` | only module writing SQL |
| `:core:security` | `TokenVault` (Keystore AES-GCM), `DeviceIdentity`, `Redaction`, `IntegrityProbe`, `ScreenshotPolicy` | no secret logging by construction |
| `:core:net` | OkHttp factory, `PerAdapterInterceptor`, pin policy, test no-network rule | **no global auth interceptor** |
| `:core:sync` | read-only refresh scheduler, staleness, backoff, per-adapter breaker | cannot enqueue mutations |
| `:issuer:api` | `IssuerAdapter`, `ReadCap`, `WriteCap`, `AuthStrategy`, `AdapterResult<T>`, `AdapterHealth` | SPI; no issuer types leak out |
| `:issuer:{dbnav,railplanner,bahnbonus,bahnautomation}` | one adapter each: own DTOs, headers, OAuth client | delete one, app still builds |
| `:bridge:x4c` | bundle-v1 CBOR, 1-bpp renderer, `ItemPolicy`, link framing | JVM-testable; byte parity with `x4c-travel/src/x4c_travel/` |
| `:feature:{today,trips,claims,benefits,docs,reader,settings,actions}` | Compose screens | depend on model+data only |
| `:app` / `:testing:fakeissuers` / `build-logic` | nav + DI; MockWebServer fakes; convention plugins | thin shell; fakes never shipped |

DI: manual or `kotlin-inject` — no annotation-processor DI, to keep R8 keep-rules near zero.

### 1.2 Single source of truth

| Fact | Owner | TripDeck holds | Never |
|---|---|---|---|
| claim eligibility/status/deadline/PDF/filing | **Bahnautomation** | cached snapshot + `updated_at` | recompute eligibility; assume "paid" |
| own itinerary/notes/documents | **TripDeck** | authoritative | push silently to Bahnautomation |
| DB ticket credential / BC100 binding | **DB + Navigator** | metadata only | store or render the credential |
| Interrail pass lifecycle | **Rail Planner/Eurail** | metadata + `lastOnlineDate` | assert validity from a local timer |
| points/vouchers/redemption | **BahnBonus** | snapshot; voucher transient | persist a voucher payload |
| X4C generation/floor/revocation | **X4C** | mirror for UI | treat phone copy as authoritative |
| write audit | **both** (`audit_events` + `decision_logger`) | yes | rely on one |

### 1.3 Offline-first model

Tables: `trips, legs, ticket_assets, benefit_snapshots, vouchers_meta, claim_snapshots,
claim_events, documents, provenance, pending_actions, audit_events, adapter_health,
x4c_generations`. Every issuer row carries `source, observedAt, expiresAt?, etag?, adapterVersion,
schemaHash, correlationId`; a row without `observedAt` is invalid. User rows carry
`localRevision` and are never overwritten by refresh. `TicketAsset` = opaque id, adapter,
`officialPresentation`, media type, validity, `deviceBindingState`, `refreshRequirement`,
`encryptedBlobRef` (encrypted file under `filesDir/issuer/<adapter>/`, excluded from backup). No
bearer payload in SQLite, logs, crash output, or bundles.

### 1.4 Freshness, sync, navigation

`enum class Freshness { FRESH, STALE, EXPIRED, UNVERIFIED, SOURCE_UNREACHABLE, AUTH_REQUIRED, SCHEMA_DRIFT }`.
UI always renders **three separate lines**: `Source checked`, `Last transfer`, `Required action`. A
BLE/X4C ACK never advances `Source checked` (per `spec/link-v1.md` §6). `SCHEMA_DRIFT` (required field
missing / unknown enum) degrades that adapter to metadata-only with a banner, detected by a committed
`SchemaFingerprint` per endpoint.

Reads only: Bahnautomation manual + WorkManager ≥6 h jittered (ETag/`since`, backoff to 6 h);
BahnBonus manual + daily; Rail Planner manual + when `lastOnlineDate` >18 h, respecting
`ImageNotReadyException` (≤3 polls, 20 s backoff); DB manual only; X4C manual, one writer/generation.
No refresh below 15 % battery or in power-save; a failed refresh keeps old data as `STALE` and never
blanks the UI.

Bottom bar **Today · Trips · Claims · Benefits · Reader**; Docs/Settings secondary. Claims is
first-class with a badge = open deadlines ≤14 d from Bahnautomation. Today = next leg, transfer
buffer, deadlines, stale-adapter warnings, last X4C sync. One internal `tripdeck://` scheme; issuer
links are outbound intents only.

### 1.5 Adapter isolation

```kotlin
interface IssuerAdapter {
  val id: AdapterId                       // enum, not string
  suspend fun probe(): AdapterHealth       // cheap, no refresh storm
  suspend fun read(req: ReadRequest): AdapterResult<ReadPayload>
  val writes: WriteSurface?                // null unless the phase enabled it
}
sealed interface AdapterResult<out T> { data class Ok<T>(…); data class Fail(val kind: FailKind, …) }
enum class FailKind { AUTH, FORBIDDEN, RATE_LIMITED, NOT_FOUND, SCHEMA_DRIFT, NETWORK, SERVER, UNSUPPORTED }
```

`AdapterResult.Fail` is the only error crossing the SPI; adapters never throw `IOException`
upward and the shell never sees Retrofit/OkHttp types. Header tables are built inside each
adapter from its own `AuthStrategy`; a custom Detekt rule forbids `header(`/`addHeader` outside
`:issuer:*`. That is the concrete mechanism preventing `movas-DeviceId` reaching Eurail.

### 1.6 X4C publisher

```kotlin
interface X4cPublisher {
  suspend fun plan(input: SnapshotInput): SnapshotPlan   // items + budgets, no IO
  suspend fun encode(plan: SnapshotPlan): BundleBytes     // canonical CBOR
  suspend fun publish(bytes: BundleBytes, transport: LinkTransport): PublishResult
}
enum class Transport { BLE, CABLE }
```

`ItemPolicy` maps domain → bundle-v1 `kind/authority/sensitivity` and **refuses** (typed
`PolicyViolation`, shown in UI) for `payer`, `rotating`, `interrail-mobile` symbol export, any
`bearer` without a reviewed static source, and claim PDFs. Two budgets, because the specs differ and
the feasibility doc blurs them: **BLE ≤256 KiB / ≤4 assets / ≤60 s** (`spec/link-v1.md` §6) vs
**cable 4 MiB assets / 16 KiB manifest / ≤32 items / ≤64 assets** (`spec/bundle-v1.md` §2–3). One
frame is 48,000 B, so 5 frames ≈ 240 KB: `plan()` computes `estimatedBleBytes` and falls back to `CABLE`.

## 2. Issuer integration engineering

### 2.0 Blocker #1 — OAuth redirect ownership

All three issuers use an app-private redirect registered to their official client:
`bahnbonus://authentication/redirect` (BahnBonus `BuildConfig.java`), `dbnav://…` (DB manifest),
and Rail Planner's custom scheme. Therefore:

- **Never declare those schemes in TripDeck's manifest.** Doing so makes TripDeck a handler for
  the official app's redirect (hijack surface) and forces a chooser on real logins.
- The only in-app technique is a `WebView` loading the authorize URL and intercepting
  `shouldOverrideUrlLoading`. Some IdPs reject embedded WebViews (`disallowed_useragent`); Keycloak
  usually does not, Cognito hosted UI usually does not — measure, do not assume.
- If interception fails, TripDeck cannot hold issuer tokens and becomes an **import + deep-link +
  claims aggregator** — still worth building, and exactly what `REFINED_PLAN.md` §4.5 assumes for
  class E. Phase 0 output: an `issuer × {custom tab, webview-intercept, blocked}` matrix with the
  error page saved as evidence; §2.1–2.3 are conditional on "not blocked".

### 2.1 DB Navigator

Observed (`re/db-navigator/REPORT.md`): Keycloak realm `db`; base `app.services-bahn.de`;
`application/x.db.vendo.mob.auftraege.v11+json`; `mob/auftrag/materialisieren/{erst,folge}materialisierung`,
`mob/auftrag/token`, `mob/auftrag/{auftragsnummer}/kundenwunsch/{id}`,
`mob/auftraege/manuellLaden/vertrag/{aboVertragsnummer}`; headers `movas-DeviceId`,
`deviceId`, `X-AddAnonToken`; Motics `de.incloud.etmo.api.Motics` (`register`,
`requestCertificate`, `signData`, `getEticoreCopyProtectionContainer`); network
`generateChallenge`/`deviceAttestationAndroid`/`requestCertificate`/`revoke`;
`attestationChain` + `sceAttestationData`; state in `etmo_storage` prefs (Keystore AES-GCM);
lib `1.8.0.371190`; `PROD`/`TEST` (`api.motics.eticket-deutschland.de/v1sce/`).

| Option | Actually requires | Verdict |
|---|---|---|
| **A. Fresh custom enrollment** | TEE/StrongBox key, `setAttestationChallenge(nonce)`, attestation chain, cert, challenge signature, own `movas-DeviceId`. Server may inspect KeyDescription `allApplications` (package + signing-cert digest) and reject a non-official app; the SDK may hard-assert the package. | **Unknown; one spike is worth it.** Only path that is not credential theft. |
| **B. Copy/spoof** official deviceId/cert/chain | Private key is non-exportable; export needs root/instrumentation. A recorded chain fails a fresh challenge (no proof of possession). Headers alone leave the signature step unsatisfied. | **Reject.** Account-risking, revocable, and produces a credential indistinguishable from a forgery. |
| **C. Delegate** | `dbnav://`, `www.bahn.de/app/ticket`, `/app/cancel`, PDF/share where the product allows, notification capture, user-selected import | **Default for v1–v3.** Zero credential risk. |

**Honest limits of attestation:** a chain to the Google root proves *the key is in verified hardware, on
a device with the claimed patch level and lock state, for a fresh challenge*. It does **not** prove the
caller is DB Navigator — that is the `allApplications`/package check, a server policy, not a
cryptographic property. It says nothing about Play Integrity either: `PLAY_RECOGNIZED` needs a
Play-installed app, so sideloaded TripDeck reads `UNRECOGNIZED_VERSION` even with a perfect key. Keep
the two mechanisms separate in code and docs. Also reject by design **screenshotting the official
app**: DB Navigator sets `FLAG_SECURE` conditionally (`defpackage/nn4.java`, 8192); `MediaProjection` on
a secure window returns black by platform design, and a root/accessibility capture path turns a
convenience app into a credential-exfiltration tool.

**Phase 0 plan — sacrificial account, read-only first:**

1. A **second** DB account: no BC100, no travel inside the test month. Primary account and its
   BC100 stay bound in the official app, untouched.
2. Read-only: OIDC in a desktop harness (not yet TripDeck); list orders/tickets; fetch one
   `kundenwunsch` status; store scrubbed fixtures. **No materialization.**
3. Record `GeraetebindungStatus` for the test ticket and the remaining transfer allowance (the app
   states "switching … is limited each month") — that number is the whole spike budget.
4. Only if 2–3 pass: Motics against the **TEST** host, then `erstmaterialisierung` for the *test*
   ticket with a fresh `movas-DeviceId` and freshly attested key; decode the returned Aztec with an
   independent decoder (ZXing) and compare to the official app's payload. Then
   `folgematerialisierung`, then stop.
5. Restore: reopen the official app, confirm `GLEICHE_DEVICEID` or re-bind, record whether quota was
   consumed. If consumed with no restore the ticket is written off — which is why it must be a
   throwaway purchase, never the BC100, never a ticket needed that month. Kill criteria:
   `DeviceRejected`, `ANZAHL_UEBERSCHRITTEN`, or quota consumed without a documented restore → Phase 4
   stays on option C permanently.

### 2.2 Rail Planner

Observed: Cognito (`ConnectAuthInterceptor` → `CognitoAuthenticator.getIdToken()`);
`api.account`/`api.mobilepass`/`api.timetable`/`config.mobilepass`; `POST|GET mobile/devices`;
`X-Device-ID`; `GET mobile/config`; `GET mobile/passes/{passId}/travels/{travelId}/{barcode|securityImage}`
with `X-Barcode-Token|Version` (+ security variants); `ImageNotReadyException`;
`TicketData.lastOnlineDate`; `READY|NO_JOURNEY|MISSING_IMAGE|NO_CONNECTION`; caches
`barcode_image.db`/`security_image.db`; `FLAG_SECURE` via `TicketUIState.screenshotsBlocked`.

Read (Phase 3): own Cognito session → register this instance → fetch images with per-travel tokens →
encrypt at rest → display the **original image**, never re-encode or generate a barcode locally.
Write (Phase 5+, gated): pass/travel activate, `inboundoutbound`, traveller PATCH. **Never** `redeem`
or pass-move (once per device, account-level). A cached image shows `lastOnlineDate` and a
`STALE/UNVERIFIED` badge; v19's 24 h online rule is an issuer requirement, not a display preference.

### 2.3 BahnBonus

Observed: AppAuth, redirect `bahnbonus://authentication/redirect`, scopes
`openid offline_access self-impersonation`, roots under
`apis.deutschebahn.com/db/apis/bahnbonus/{loyalty,benefits,rewards,self,message,content,modular-page,co2}`-service;
`AztecCode{payload,displayIdentifier,layers,errorCorrection}`; component types
(`accountNumber, alphanumericCode, aztecCode, information, action, bahncard100, unknown`);
`AztecCodeKt` renders via ZXing; `BrightnessManager` 10 s.

Read (Phase 2): status/points/period, benefits, voucher list **with source state**
(`available`/`redeemed`/`storno`). Render Aztec with ZXing honouring `layers`/`errorCorrection`,
integer scale, 4-module quiet zone, no dithering; 15 s reveal; no persistence, no screenshot, no
bundle symbol. Redemption/cart/rewards: official app. `self-impersonation` is privileged — if the
token exchange needs a client secret or device binding, read-only fails at Phase 0; fallback is
manually typed status text.

## 3. State-changing safety

### 3.1 Taxonomy

| Action | Class | v1 policy | Why |
|---|---|---|---|
| any read/refresh | `R` | bounded | no side effects |
| `build/{leg}`, `build-all` | `W-local` | confirm first | **creates pending claims** — not a preview |
| `{id}/approve` | `W-local` | confirm + amount echo | enables filing |
| `{id}/submit` | `W-package` | allowed | returns PDF base64 + URL; does not file |
| `{id}/browser-submit` | `W-external` | dry-run first, then live, phone-only | Playwright drives bahn.de with real credentials |
| `{id}/postal-letter` | `W-money` | phone-only, cost shown, never from reader | real postage |
| `{id}/submission-result` | `W-local` | **never from app** | server records the outcome |
| Interrail travel-day/inbound/traveller edits | `W-irreversible` | official app in v1 | consumed days are not refundable |
| Interrail redeem / move pass | `W-account` | **never** | once-per-device, account-level |
| BahnBonus redemption | `W-bearer` | **never** | bearer secret |
| DB booking/payment/reservation/cancel | `W-money` | **never** | liability + business rules |
| DB materialization | `W-quota` | **never** in v1 | monthly transfer budget |
| X4C publish | `W-device` | allowed, monotonic generation | two-slot commit recovers |

### 3.2 Machinery

**Persisted intent, not fire-and-forget.** Room `pending_actions(id: UUIDv7,
idempotencyKey == id, adapter, op, targetRef, requestDigest SHA-256 of canonical redacted body,
state, expectedDiff, observedDiff, createdAt, updatedAt, attempts)`. States
`PREPARED → SENT → CONFIRMED|REJECTED|UNKNOWN`; `UNKNOWN` is terminal for automation: no retry,
blocking banner, and "reconcile now" performs a **read** then offers confirm-or-abandon.

**Confirmation UX.** Review sheet shows the *state delta* (`approved → submitted`, `day 3: not
activated → activated`), issuer, cost/quota (`uses 1 of N device transfers this month`), and the
operation id. Money/quota need slide-to-confirm; `postal-letter` also needs the amount typed.
Confirm is unreachable from the reader, from a notification action, and from a deep link without
in-app re-confirmation.

**Idempotency.** Bahnautomation has **none today** (zero `Idempotency-Key` handling in
`src/server/`). TripDeck sends the header anyway; the server must honour it before Phase 1 writes:
new `src/server/idempotency.py` (table `(user_id, key, route, request_digest, status, response_json,
created_at)`, unique `(user_id,key)`; same digest → stored response, different → `409`), migration
`src/storage/migrations/versions/<rev>_idempotency_keys.py`, applied to `build`, `build-all`,
`approve`, `deny`, `filing-queue`, `browser-submit`, `postal-letter`, `receipts`. Issuers with no
idempotency (Interrail) get **no retry**: network failure after send → `UNKNOWN`, reconcile by read.
Every write is followed by the matching read storing `observedDiff`; a nightly read-only
WorkManager job flags non-terminal `pending_actions` on Today — no auto-repair.

**Audit.** `audit_events(ts, adapter, op, targetRef, idempotencyKey, outcome, httpStatus,
correlationId, requestDigest, prevHash, hash)` — SHA-256 hash chain, append-only, exported as
JSONL; never bodies, tokens, PNRs, voucher payloads, evidence bytes. `decision_logger` exists in
`bahnautomation/src/decision_logger.py` but is **not referenced by any claims route** (grep: zero
hits in `src/server/routes/claims.py`) — wire it for TripDeck-triggered writes.

**Dry-run, fallback, kill switch, no background writes.** Use the server defaults
(`browser-submit?dry_run=true`, `filing-queue` hardcodes `dry_run=True`); TripDeck requires a
completed dry-run in the same session before enabling live. Every write screen has an
always-enabled "Open official app" button (rollback and trust anchor). `IssuerFlags` (DataStore) =
`readsEnabled`, `writesEnabled`, `minAdapterVersion`; `WriteCircuitBreaker` disables writes for the
session on `AUTH|FORBIDDEN|SCHEMA_DRIFT`, `409`, or two consecutive `SERVER` errors, with the reason
shown; `BuildConfig.EMERGENCY_DISABLE_WRITES` compiles the write UI out for a hotfix. Mutations run
in a foreground scope with a visible notification; WorkManager is restricted to a `ReadOnlyWorker`
base class, asserted by a unit test that no `WorkRequest` references a write op.

## 4. CI/CD (private GitHub repo)

### 4.1 Files to commit

`.github/workflows/{ci,release,vectors}.yml`, `.github/{dependabot.yml,CODEOWNERS}`, `SECURITY.md`,
`settings.gradle.kts` (pinned `dependencyResolutionManagement`), root `build.gradle.kts`,
`gradle.properties` (configuration cache + build cache), `gradle/libs.versions.toml` (no dynamic
ranges), `gradle/verification-metadata.xml`, `gradle/wrapper/gradle-wrapper.jar.sha256`,
`build-logic/…`, `app/build.gradle.kts` (signing from env only), `app/src/main/AndroidManifest.xml`,
`res/xml/{backup_rules,data_extraction_rules,network_security_config}.xml`,
`app/proguard-rules.pro`, `docs/{signing,release,threat-model}.md` + `docs/adr/0001-adapter-spi.md`.

### 4.2 `ci.yml`

Triggers `pull_request`, `push` to `main`, `workflow_dispatch`; `concurrency: ci-${{ github.ref }}`
with `cancel-in-progress`; workflow-level `permissions: contents: read` (no job widens it); every
`uses:` pinned by commit SHA with a `# vX.Y.Z` comment. Shared setup: `setup-java@<sha>` Temurin
**21**, `gradle/actions/setup-gradle@<sha>` (owns `~/.gradle` caching), `android-actions/setup-android@<sha>`
then explicit `sdkmanager --install "platforms;android-36" "build-tools;36.0.0" "platform-tools"`
with versions from `libs.versions.toml`, and `sdkmanager --list_installed` echoed to the log.

| Job | Command | Gate |
|---|---|---|
| `wrapper-integrity` | `shasum -a 256 -c gradle/wrapper/gradle-wrapper.jar.sha256`; `./gradlew --version` | tampered wrapper fails |
| `verify-deps` | `./gradlew --write-verification-metadata sha256` then `git diff --exit-code` | new dep without checksum fails |
| `lint` | `./gradlew spotlessCheck detekt lint` | detekt warnings are errors |
| `unit` | `./gradlew testDebugUnitTest` | no-network rule active |
| `assemble` | `./gradlew assembleDebug` | APK artifact, 7-day retention |
| `instrumented` | `android-emulator-runner`: `api-level: 34,35`, `target: google_apis`, `arch: x86_64`, `disable-animations: true`, `script: ./gradlew connectedDebugAndroidTest` | smoke only |
| `vectors` | checkout `x4c-travel` at pinned commit → `python3 scripts/verify_offline.py` → `./gradlew :bridge:x4c:test --tests '*GoldenVectorTest'` | byte parity both ways |
| `secrets` | `gitleaks detect --redact --exit-code 1` (full history) | blocks tokens/keystores |
| `fixture-guard` | reject `*.jks|*.keystore|*.p12`, known token prefixes, files >2 MiB in test resources | fixtures stay synthetic |
| `sbom+vuln` | CycloneDX plugin + `osv-scanner -r .` | high/critical fails |
| `ci-summary` | aggregate | required branch-protection check |

Cache only Gradle caches via `setup-gradle`; never `~/.android`, never `app/build`.
`make ci` = `./gradlew spotlessCheck detekt lint testDebugUnitTest assembleDebug` +
`python3 ../x4c-travel/scripts/verify_offline.py`, documented in `docs/release.md`.

### 4.3 `release.yml`

`workflow_dispatch` (inputs `versionName`, `versionCode`, `notes`) + `push: tags: ['v*']`;
`environment: release` with required reviewers (environment secrets, not repo secrets, so PR jobs
can never read them); `contents: write` only on the upload job. Steps: assert the commit is on
`main`, `./gradlew :app:assembleRelease`, `apksigner verify --print-certs`, compare the certificate
SHA-256 against `docs/signing.md` (**fail on mismatch** — this catches a wrong keystore before
shipping an uninstallable update), `sha256sum`, rename `TripDeck-<vc>-<sha>.apk`, upload.
Keystore: `umask 077`; `base64 -d > "$RUNNER_TEMP/release.jks"`; `trap 'rm -f …' EXIT`; `set +x`
around secrets; never `echo` a password. Artifacts: APK, `.sha256`, `mapping.txt`,
`sbom.cdx.json`, `apksigner-verify.txt`, `test-report.html`, `release-notes.md`; checksums in the
release body, never in git. **No AAB** — it cannot be sideloaded.

## 5. Signing and key custody

| Topic | Decision |
|---|---|
| Key | `tripdeck-release.jks`, RSA 4096, `-validity 10000`, alias `tripdeck`, PKCS12, generated **offline** on a machine that never sees issuer accounts: `keytool -genkeypair -v -keystore tripdeck-release.jks -alias tripdeck -keyalg RSA -keysize 4096 -validity 10000 -storetype PKCS12` |
| Passwords | Password manager + paper copy in a safe. CI holds a *copy*; rotation is impossible — losing it loses the identity. |
| SDK levels | **`minSdk` 32** (matches all three issuer apps; gives scoped storage, `setRecentsScreenshotEnabled`, modern Keystore). `compileSdk`/`targetSdk` 36 — do not chase BahnBonus's 37. Any change needs a `versionCode` bump + migration test. |
| Scheme versions | v2+v3 (default for `minSdk ≥ 24`). Skip v4/`.idsig` until `adb install --incremental` is actually wanted: extra artifact, no security. |
| Manifest | `allowBackup="false"`, `fullBackupContent="false"` + `dataExtractionRules`, `usesCleartextTraffic="false"`, `networkSecurityConfig` with `debug-overrides` only in debug, minimal `android:exported`, `FLAG_SECURE` + `setRecentsScreenshotEnabled(false)` on ticket/voucher/reveal screens, no storage permissions (document picker), `tools:node="remove"` for transitive permissions. |
| R8 | `minify` + `shrinkResources` on. Avoid reflective DI/serialization so keep rules stay empty. Always emit and retain `mapping.txt` — a crash without it is unreadable later. |
| Pinning | Pin **your own** Bahnautomation host and any static host you control. Do **not** pin issuer/CDN hosts: rotation becomes an outage. Rely on TLS + no cleartext + StrictMode. |
| Updates | No self-updater (`REQUEST_INSTALL_PACKAGES` = privilege escalation). Sideload `adb install -r -d app-release.apk`; keep the previous APK + a DB export; `-d` needs a lower `versionCode` and the same signature. |
| Play Integrity | Expect `UNRECOGNIZED_VERSION` when sideloaded. Test in Phase 0 with a 30-line harness that requests a token and logs the verdict, **before** building any DB feature that depends on it. Key Attestation works sideloaded — never conflate the two. |
| Key loss | Export `.tdx` → uninstall → install new-signature build with a **new** `applicationId` suffix (`.reinstall`) → import → re-auth → re-register devices. Write it down before you need it. |

## 6. Backups and DR

### 6.1 TripDeck export (`.tdx`)

Contents: `trips.json`, `legs.json`, `claim-links.json` (ids + status snapshot), `documents/`
(original bytes), `preferences.json`, `audit.jsonl`. Excluded by allow-list construction: tokens,
Keystore blobs, Motics state, voucher payloads, ticket images, claim PDFs/evidence, device IDs,
`pending_actions` in `SENT`/`UNKNOWN` (audit only). Argon2id (m=64 MiB, t=3) → AES-256-GCM with
salt/params in the header. CLI parity:

```sh
tar -C export -cf - . | age -p -o tripdeck-export-$(date +%F).tar.age
sha256sum tripdeck-export-*.age > tripdeck-export-$(date +%F).sha256
```

`allowBackup=false`: the DB holds re-derivable metadata and every restore needs re-authentication, so
an explicit encrypted export is easier to keep correct than a permanent rule set.

### 6.2 Signing key (the only truly unrecoverable asset)

```sh
age -e -r age1… -o tripdeck-release.jks.age tripdeck-release.jks
sha256sum tripdeck-release.jks tripdeck-release.jks.age > signing.sha256
# copy 1: home safe (offline USB)   copy 2: offsite (different building/media)
```

Quarterly drill: restore on a clean machine, sign a throwaway APK, `apksigner verify --print-certs`
must match `docs/signing.md`; record the date there.

### 6.3 Bahnautomation

Never `docker compose down -v`; never touch `postgres_v18` (`bahnautomation/AGENTS.md`).

```sh
docker compose exec -T postgres pg_dump -U "$POSTGRES_USER" -Fc -Z9 "$POSTGRES_DB" \
  > "data/backups/bahnautomation-$(date +%F).dump"
pg_restore -l data/backups/bahnautomation-$(date +%F).dump | head
sha256sum data/backups/*.dump >> data/backups/SHA256SUMS

export RESTIC_REPOSITORY="sftp:backup@host:/srv/restic/bahnautomation"
export RESTIC_PASSWORD_FILE="$HOME/.config/restic/bahnautomation.pass"
restic backup --tag pgdump data/backups/
restic forget --keep-daily 14 --keep-weekly 8 --keep-monthly 12 --prune
restic check --read-data-subset=5%
```

Quarterly restore drill on an isolated port: `pg_restore`, `uv run bahnautomation status`, row counts
for `claims/legs/users`, Alembic head. Tests use `_FakeStore` (`tests/test_routes_legs.py`), never the
live stack. WAL/PITR is optional at this scale; without a tested PITR, a 6-hourly dump is the honest
RPO — write that number down. The X4C evidence archive (per release: `evidence/` tarball, hashes of
`spec/{bundle,link}-v1.md`, fixture checksums, signed APK, `mapping.txt`, notes) stays
public/synthetic only and is verified with `sha256sum -c` yearly.

### 6.4 Key separation and runbooks

Four independent secrets, never reused: keystore passphrase, backup repo passphrase, CI environment
secrets, issuer credentials; backup credentials are not stored with the media.

| Loss | Runbook |
|---|---|
| Phone | `POST /auth/logout-all`; `DELETE /auth/sessions/{id}`; revoke BahnBonus in the official app; Rail Planner pass-move (once) done deliberately; DB expects a quota burn — plan the new bind; restore `.tdx`; re-enroll; never reuse an old Motics identity. |
| Signing key | New `applicationId`, uninstall/install, import, re-auth. No in-place update. |
| Token | Clear `TokenVault`, revoke sessions, rotate, inspect `audit_events` for writes in the window, re-auth. |
| Bahnautomation DB | Restore dump → verify Alembic head → reconnect → replay only `CONFIRMED` actions, never `UNKNOWN`. |
| X4C | No accounts on the reader; re-pair, publish a generation above the floor, revoke anything copied. |

## 7. Test strategy

| Layer | What | Tooling | Rule |
|---|---|---|---|
| Unit | domain, freshness, `ItemPolicy`, action state machine | JUnit5 + kotest | `:core:model` has no Android deps |
| Contract | recorded fixtures + `SchemaFingerprint` | MockWebServer + committed JSON | fingerprint change fails until fixture updated |
| Fake issuers | token endpoint, device registration, image tokens/`ImageNotReady`, 401/403/429/5xx, `GLEICHE_DEVICEID`/`ANZAHL_UEBERSCHRITTEN` | `:testing:fakeissuers` | no real hostname in test sources (grep gate) |
| Attestation | parse own `KeyDescription` (ASN.1), assert `attestationSecurityLevel`, `allApplications` digest, challenge | instrumentation, real device | fixed chain for the JVM verifier |
| Fault injection | kill SENT→CONFIRMED, double tap, lost response after commit, replayed key, 409 | JUnit + `FakeClock` | `UNKNOWN` never auto-retries |
| UI | Compose/Robolectric; confirmation shows diff; reader cannot reach a write | Roborazzi | no golden update in CI |
| Emulator | cold start, deep links, bundle build from fixtures, reinstall | `connectedDebugAndroidTest` | no policy violations |
| Bridge | golden vectors both directions | `fixtures/bundles/synthetic-g{1,2}.x4ct`, `tests/test_bundle.py` | Kotlin reproduces manifest bytes + digests |
| Field | manual checklist, real test account | `docs/field-test.md` | **no live account in CI, no automated mutations** |

Network guard, the Kotlin analogue of the Python repo's `pytest-socket`: a `NoNetworkRule` JUnit
`TestWatcher` installs an OkHttp interceptor that permits only `localhost`, plus a
`testDebugUnitTest` check that fails if `BuildConfig` holds a non-local base URL.

## 8. Phase plan (AI-assisted; days)

| Phase | Scope | Est. | Go/no-go | Fallback |
|---|---|---|---|---|
| **0 Proof** | §2.0 redirect matrix; one read per issuer; Bahnautomation Bearer+refresh; Play Integrity harness; attestation self-check | 3–5 d | token held + one 200 per issuer; refresh/logout; no secret in logs; chain parsed | import-only shell |
| **1 Core+Claims+Reader** | `:core:*`, Today/Trips/Claims, Bahnautomation read, X4C publisher, 2 vectors | 8–12 d | phone-off X4C card from a snapshot; Kotlin↔Python byte parity | phone-only app |
| **2 BahnBonus read** | status/points/benefits/vouchers, Aztec, reveal timer | 5–8 d | test voucher renders and scans on a real panel; nothing persisted | status text only |
| **3 Rail Planner read** | Cognito + device registration + images + cache | 6–12 d | image identical to the official app; `lastOnlineDate` honoured | itinerary metadata only |
| **4 DB read + Motics** | OIDC/profile/status, PDF import; §2.1 steps 1–6 | 5–15 d | TEST-host enrollment + materialization of a throwaway ticket; quota documented | official app permanently |
| **5 Selective writes** | claim approve/filing dry-run; Interrail travel-day behind a flag | 3–10 d/family | no double activation; reconciliation clean; kill switch exercised | deep links |

Anything touching attestation, unknown server semantics, or a first-time OAuth flow: multiply by
2 — that is discovery, not typing.

**Top blockers, in test order:** (1) OAuth redirect ownership; (2) Motics accepting a non-official
package; (3) BahnBonus `self-impersonation` token acquisition; (4) DB `erstmaterialisierung` quota;
(5) Play Integrity when sideloaded; (6) no idempotency in Bahnautomation; (7) Kotlin bundle parity
and the fact that `bundle-v1`'s HMAC is explicitly a test authenticator.

## 9. First-week checklist

1. `tripdeck`: commit a buildable baseline — `settings.gradle.kts`, root `build.gradle.kts`,
   `gradle.properties`, `libs.versions.toml`, `build-logic/`, `.gitignore`, manifest, one
   `MainActivity` showing "TripDeck". Choose **AGP first**, then confirm the Gradle 9.4.1 wrapper
   against the compatibility matrix (the wrapper alone proves nothing); add `gradle-wrapper.jar.sha256`.
2. `--write-verification-metadata sha256`, then prove the dry-run is a no-op in CI.
3. `docs/signing.md`: generate the keystore offline, fingerprint it, write the restore drill, make the
   age backup, store copy 2.
4. `docs/threat-model.md`: assets (ticket credentials, vouchers, tokens, claims, signing key) and
   adversaries (thief, rooted device, app claiming a redirect scheme, compromised CI). One page.
5. `:tools:oauthprobe` (debug-only): authorize via Custom Tab / WebView-intercept / external browser +
   code paste, for BahnBonus — the product go/no-go.
6. `:bridge:x4c`: decode `fixtures/bundles/synthetic-g1.x4ct`, assert manifest bytes + asset digests
   match `x4c-travel/tests/test_bundle.py`; no encoder until the decoder matches.
7. Bahnautomation MR: `src/server/idempotency.py` + migration + `_FakeStore` tests; wire it into the
   write routes; update `docs/api.md`.
8. Bahnautomation MR: `GET /api/v1/integrations/tripdeck/snapshot` (read-only, ETag, no tokens, no
   evidence bytes) — smallest surface that unblocks Phase 1.
9. Add `gitleaks` + `fixture-guard` **before** the first fixture commit.
10. `docs/field-test.md` with the §2.1 sacrificial-account preconditions.

```
tripdeck/
  settings.gradle.kts  build.gradle.kts  gradle.properties  .gitignore
  gradle/{libs.versions.toml,verification-metadata.xml,wrapper/…}
  build-logic/src/main/kotlin/{android-lib,compose,jvm}.gradle.kts
  core/{model,data,security,net,sync}/…   issuer/{api,dbnav,railplanner,bahnbonus,bahnautomation}/…
  bridge/x4c/src/{main,test}/…            feature/{today,trips,claims,benefits,docs,reader,settings,actions}/…
  app/  testing/fakeissuers/  tools/oauthprobe/  docs/  .github/workflows/
```

`x4c-travel` additions (no behaviour change): `tools/emit_vectors.py` →
`fixtures/vectors/manifests.json` (canonical manifest hex + asset digests, synthetic only) so the
Kotlin test consumes data instead of re-implementing the generator; `docs/bridge-kotlin.md` noting
that `bundle-v1`'s HMAC is a test authenticator and production uses the `link-v1` channel.

## 10. Review of `UNIFIED_APP_FEASIBILITY.md` and the scaffold

**Contradictions / drift**

1. §8 says "copy headers/device IDs … only consider cloning official app identity/process or rooted
   key access" — contradicting §1/§3.2 ("never share", "do not reuse another device's registered ID")
   and normalising credential theft as a fallback. Delete the clone/root branch; keep fresh-enrollment
   vs delegate, with the reason (§2.1).
2. §5.2: "All write endpoints require an idempotency key" — **false today**: zero `Idempotency-Key`
   handling under `bahnautomation/src/server/`. Mark it required work.
3. §5.2 calls `build-all` a "user-triggered preview" — it *creates pending claims*. The real flow is
   `build → approve → submit (PDF + URL) → browser-submit (Playwright, dry-run default) →
   submission-result`; the doc is off by a step and will yield a wrong client state machine.
4. §3.2 reduces BahnBonus to "copy the observed client/header setup"; the gate is redirect URI +
   `client_id` + `self-impersonation`, where no header table helps. Add §2.0.
5. §6.2 buries "minSdk 32" in the signing bullet and never decides `compileSdk`/`targetSdk`; §1 slice
   A says 1–2 weeks while §7 Phase 1 says 2–3; §8 conflates Play Integrity with Keystore attestation
   (they fail differently, and only one is testable without a Play-installed build).

**Missing practices** — no threat model, no per-domain retention rule, no "no analytics / no crash
upload" decision (for a private app, crash reporting is a data-egress choice); no OAuth
redirect-collision analysis (the actual blocker); idempotency, reconciliation, audit hash chain and
kill switch named but not specified; no Room `exportSchema`/migration policy, no `versionCode`
monotonic rule, no downgrade test; no note that `POST /claims/{id}/submit` returns the full claim PDF
as base64 in JSON (a client that logs bodies leaks personal data — prefer `/pdf`, forbid body logging
at the interceptor); no note that `/ws` wants the token as the **first message** (query tokens
rejected) and that a missing `Origin` is allowed, nor that `refresh_token` is accepted in the request
**body** for non-browser clients (cookie scoped to `/api/v1/auth`, `SameSite=Lax`) and that
`verify_api_csrf` short-circuits on `Authorization: Bearer` — so TripDeck must always send Bearer and
never rely on cookies; no dependency-verification/lockfile file list, no action SHA pinning, no
wrapper-jar checksum; no BLE budget split (`bundle-v1` 4 MiB vs `link-v1` 256 KiB per session — five
frames = 240 KB, §1.6).

**Over-engineering:** AAB output (uninstallable), license-report job, a generic "header table"
abstraction, the optional `request-review` endpoint, exporting reader state (the X4C is authoritative
— export a pointer, not a copy). **Under-engineering:** everything in §3.2 plus the CI file list,
signing doc and restore drills — exactly what separates "a demo that worked once" from an app you can
still update next year.

**Scaffold (`/Users/A92615428/git/GitHub/MaxRink/tripdeck`)**

- Contains **only** `gradlew`, `gradlew.bat`, `gradle/wrapper/*`, plus empty
  `app/src/main/{java,res/{values,xml}}`, `app/src/test/java/dev/maxrink`, `docs/`,
  `.github/workflows/`. No `settings.gradle.kts`, `build.gradle.kts`, `gradle.properties`,
  `.gitignore`, or manifest: it cannot build, and `git log` shows **zero commits** (all untracked).
- `gradle-wrapper.properties` pins `gradle-9.4.1-bin.zip` **with** `distributionSha256Sum` (good), but
  there is no `gradle-wrapper.jar.sha256` sidecar and no AGP known to support that Gradle version.
  Resolve AGP first, then Gradle, then commit both plus the checksum file.
- The empty `res/xml` is the right home for `backup_rules.xml`, `data_extraction_rules.xml`,
  `network_security_config.xml` — create them before the first backup-related commit.
- Treat it as a directory reservation, not a scaffold: land checklist items 1–2 in one commit with a
  green `make ci`, then stop adding bones and start Phase 0.

**Bottom line:** build TripDeck as a claims-and-itinerary hub with a strict X4C publisher and issuer
adapters that are read-only by construction. The differentiators are Bahnautomation deadlines, honest
freshness labelling, and a safe e-ink snapshot — not a second DB Navigator. The two decisions that
shape the product are the OAuth redirect answer (§2.0) and the Motics verdict (§2.1): both are cheap
to test this week and expensive to discover in month two.
