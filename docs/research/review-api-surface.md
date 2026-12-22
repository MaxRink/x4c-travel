# Static API / Auth / Transport Review — DB Navigator, BahnBonus, Rail Planner

Date: 2026-12-22 · Scope: shipped APKs only, no live traffic, no repository changes.
Artifacts: `x4c-re/db` (DB Navigator), `x4c-re/bb` (BahnBonus), `x4c-re/rp` (Rail Planner),
decompiled with JADX/apktool; manifests and resources read from apktool output.

Conventions used below:

- **[S]** static observation directly visible in the artifact.
- **[I]** inference from code structure (stated as such, not proven at runtime).
- **[U]** unknown / not conclusively traced in the artifact.

No token, API key, keystore secret, account number or personal data is reproduced.
Public OAuth/Cognito client identifiers are named only where needed to describe a flow.

---

## 2. Executive summary

- The apps share a category (ticketing / loyalty / pass wallet) but not a stack: DB
  Navigator is a DB-Vendo client with Keycloak-style OIDC; BahnBonus is a Compose/Koin
  loyalty app on the shared DB API gateway; Rail Planner is a Eurail AWS app with Cognito,
  AppSync and server-rendered barcode images.
- All three use OAuth/OIDC authorization-code + PKCE with no client secret in the APK;
  none contains a long-lived credential beyond the user's own refresh token.
- Ticket material differs fundamentally: DB Navigator gets a document plus a
  `MOBILE_PLUS` payload it encodes locally into Aztec; BahnBonus gets an Aztec payload and
  renders it with ZXing; Rail Planner downloads server-rendered barcode and security
  images and never sees a payload.
- Posture differs: DB Navigator disables backup and has no unconditional
  `FLAG_SECURE` (numeric `8192` is applied conditionally in a dialog/window
  wrapper); BahnBonus enables backup, stores OIDC `AuthState` as plaintext JSON
  and adds `FLAG_SECURE` on voucher-detail/digital-card screens in production
  builds; Rail Planner blocks screenshots by default behind the device
  credential but allows cleartext and backup.
- A unified app is feasible as a shell (shared navigation, storage and token
  abstractions) but identity providers, ticket contracts and entitlements stay distinct;
  see §6.

## 3. DB Navigator 26.23.2

### 3.1 Package and architecture

- **[S]** `de.hafas.android.db`, versionCode `240000920`, versionName `26.23.2`,
  minSdk 32, targetSdk 36; native Android Activities/Fragments with `ComposeView` in
  several feature screens; Java/Kotlin; R8-obfuscated code under `defpackage`.
- **[S]** Embedded native ticketing library `de.incloud.etmo` (Motics/SCE) with its own
  BouncyCastle copy and `network/NetworkClient`.
- **[I]** Client of the DB "Vendo/HAAS" backend family; content types are versioned
  (`application/x.db.vendo.mob.*+json`), which is the DB mobile API convention.

### 3.2 Manifest surface

- **[S]** Permissions: INTERNET, ACCESS_NETWORK_STATE, fine/coarse location,
  POST_NOTIFICATIONS, FOREGROUND_SERVICE (+ location/dataSync variants), NFC, CAMERA,
  WAKE_LOCK, RECEIVE_BOOT_COMPLETED, READ_EXTERNAL_STORAGE (maxSdk 32), READ_PHONE_STATE,
  ACCESS_WIFI_STATE, FCM (`MESSAGING_EVENT`).
- **[S]** Exported entry points and deep links:
  - scheme `dbnav` host `dbnavigator.bahn.de`:
    `/start`, `/katalog/bahncard`, `/katalog/deutschlandticket`, `/profil/...`,
    `/login`, `/fahrgastrechte`, `/reisen/details`, `/emlogin`, `/threedsflow`,
    `/payPalBillingAgreement`, `/msp`; bare host `dbnavigator`.
  - `https://www.bahn.de/`: `/jumpback`, `/link_auftragdetails`, `/buchung/start`,
    `/buchung/kundenkonto/vorteile`, `/buchung/upgrade`, `/link_umgebung`;
    plus `https://abo.bahn.de/app/ticket`, `https://www.bahn.de/app/ticket`,
    and `int.bahn.de` variants of the same paths.
  - exported broadcast action `de.bahn.app.android.PUSH_RECEIVED`; several exported
    `START_*` activities used as internal entry points.
- **[S]** FileProviders: `de.hafas.android.db.fileprovider` and
  `de.hafas.android.db.abolib.fileprovider`, both `exported=false`,
  `grantUriPermissions=true`, with internal path configs.
- **[S]** `allowBackup=false`; `usesCleartextTraffic=false`; network security config trusts
  only system CAs (no user CA, no pin set).

### 3.3 API bases and transport

- **[S]** Retrofit bases: `https://app.services-bahn.de/` (main Vendo mobile API),
  `https://accounts.bahn.de/` (OIDC), `https://cms.services-bahn.de/` (content),
  `https://kiana.services-bahn.de/api/v2` (Kiana), and Motics
  `https://api.motics.eticket-deutschland.de/v1sce/` (test
  `https://api.etmo-test.incloud.de/v1sce/`).
- **[S]** Retrofit interfaces are obfuscated (`lx0`, `d99`, `n86`, …), created in
  `oy3.java` around lines 583–593; Gson + Scalars converters; OkHttp with app
  interceptors.
- **[S]** Versioned content types observed, e.g.
  `application/x.db.vendo.mob.verbindungssuche.v9+json`,
  `application/x.db.vendo.mob.auftraege.v11+json`.
- **[S]** Endpoint families (representative):
  - search/booking: `mob/angebote/{fahrplan,recon,recon/autonomereservierung,umtausch,upgrade,tagesbestpreis}`,
    `mob/trip/{recon,weitereabfahrten,rtdisruption/details}`;
  - orders/tickets: `mob/auftrag/materialisieren/{erst,folge}materialisierung`,
    `mob/auftrag/{nr}/manuellLaden` and `.../manuellLaden/nvs`,
    `mob/auftraege/manuellLaden/vertrag/{aboVertragsnummer}`, `mob/auftrag/token`,
    `mob/auftrag/{nr}/kundenwunsch/{id}`;
  - subscriptions and the rest: `mob/aboVertragsstatus/{vertragsnummer}`,
    `mob/aboVertragsstatusAnonym`, carts, bookings, payments, profile, BahnBonus, KCI and
    station boards.
- **[S]** Feature headers seen on requests: `X-Feature-TweVersion`, `X-AddGkKontext`,
  `X-AddAnonToken`, `If-None-Match`, `movas-DeviceId`, `deviceId`.
- **[S]** Interceptors add: `User-Agent: DBNavigator/Android/26.23.2`,
  `X-Correlation-ID` (generated via `fn3`), `X-Device-Os-Name: Android`,
  `X-Device-Os-Version` (SDK_INT), `X-Device-Model`, `X-App-Version`,
  `Accept-Language`, `X-INSTANA-ANDROID`.
- **[S]** `n86` removes `X-AddAnonToken`/`X-AddGkKontext` before forwarding and, when the
  order token maps to a manually loaded order that carries an access token, adds
  `Authorization: Bearer <order token>` for the materialization call (lines 43–62).

### 3.4 Auth, OIDC and device identity

- **[S]** OIDC issuer `https://accounts.bahn.de/auth/realms/db/`, discovery
  `.well-known/openid-configuration`.
- **[S]** Authorization request to `/auth`: `response_type=code`, client `kf_mobile`,
  PKCE `S256`, `prompt=login`, scope `offline_access`, redirect
  `dbnav://dbnavigator.bahn.de/login/success`, cancel
  `dbnav://dbnavigator.bahn.de/login/back`.
- **[S]** Token endpoint `/token`: form fields `client_id`, `code`, `code_verifier`,
  `redirect_uri`, `grant_type` (authorization_code or refresh_token). Logout `/logout`.
  No client secret is present in the app.
- **[S]** "Everyday Mobility" uses a second PKCE flow with redirect
  `dbnav://dbnavigator.bahn.de/emlogin/success` and its own token exchange
  (`mob/amp/login/v1/token`).
- **[S]** AboLib device id (`sl4.a()`, logged as `deviceId`): `Settings.Secure.ANDROID_ID`;
  fallback random UUID persisted as `installationId` in SharedPreferences
  `com.deutschebahn.abolib.device_info` (`v02.java` 15405–15431, `sl4.java` 16–22).
- **[I]** That is the value the app supplies as `movas-DeviceId`: `fpc` passes it into
  `lx0`/`d99` as the `movasDeviceId` header argument (`lx0.java` 31/45/59).
- **[S]** `deviceId` (Motics) is a separate header argument, plumbed the same way;
  **[U]** its generator was not traced — ETMO exposes no device-id API, so it is either
  the same value or owned by another module (not assumed equal).
- **[S]** Credential material sits in the Tink-backed store `credentials.pref`; no
  plaintext token file was observed (see 3.6).

### 3.5 Ticket materialization and barcode

- **[S]** Materialization request body `{auftragsnummer, kundenwunschId,
  leistungsbuendelId}` (`TicketMaterialisierungsAnfrageModel`), sent to
  `mob/auftrag/materialisieren/{erst|folge}materialisierung` with the two device headers
  and `X-AddAnonToken` = kundenwunschId.
- **[S]** `Materialisierungsart` enum `MOB` / `WEB` / `WEDER_NOCH`; device binding enums
  `MOVAS` / `MOTICS`.
- **[S]** Response `Ticket` carries `ticket` (Base64), `mediaType`, `ticketSicherheit`
  (show counter, logo, display window, overlay countdown), `ticketAnzeige`, `rawBarcode`.
- **[S]** `ticket` is Base64-decoded into an HTML/MIME display model in `cgf.java`
  (lines 389–507).
- **[S]** `RawBarcode.Typ.MOBILE_PLUS` is a local Aztec encode: payload processed by
  `uqi.f`/`cgf.g` and rendered to a bitmap by an Aztec encoder/bit-matrix state machine
  (`uqi.java` 15, 80–375).
- **[S]** Motics (`de.incloud.etmo`): AndroidKeyStore-backed EC/AES keys (`qph`, `sth`,
  `zgi`), SCE calls under `/v1sce/`; `NetworkClient` has certificate/pin configuration
  fields.
- **[I]** MOTICS-bound tickets are cryptographically bound to the installation's
  keystore key and can only be re-materialized on that installation; this is consistent
  with the `Motics` device-binding enum and the keystore usage.
- **[U]** Whether the configured pin is enforced in release builds was not proven; the
  code path exists but a release manifest/config assertion would be needed.

### 3.6 Storage and caching

- **[S]** Credentials: `credentials.pref` via AndroidX Security Crypto/Tink
  (AES256_SIV/GCM), key alias `android-keystore://kundeCredentials`.
- **[S]** Room databases: `app.db`, `reisen.db`, `aboLib.db`, `aroundme.db`.
- **[S]** DataStore credential caches `SeMoUsrCrSt`, `KianaCrSt`.
- **[S]** WorkManager workers refresh documents in background:
  `UpdateAbolibTicketsWorker`, `UpdateMovasAboWorker`.
- **[S]** No app-package `FLAG_SECURE` call; the numeric flag `8192` appears
  only in a dialog/window wrapper and is not a package-wide guard. No Play
  Integrity/root/signature gate found.

### 3.7 Open vs partner-only, unknowns

- **[I]** `app.services-bahn.de` and Motics `/v1sce/` are partner/whitelisted APIs:
  they require app-specific versioned media types, device headers and, for Motics,
  a provisioned installation. `accounts.bahn.de` is standard OIDC and browser-usable.
- **[U]** Server-side authorization rules for `mob/*` cannot be inferred from the client;
  a valid token plus device headers is necessary but not evidence of sufficiency.
- **[U]** Exact UI branch that decides HTML ticket vs raw barcode vs Motics rendering was
  not fully enumerated; the three paths above are all present.

## 4. BahnBonus 3.9.0b2713381

### 4.1 Package and architecture

- **[S]** `com.deutschebahn.bahnbonus`, versionCode `2713381`, versionName
  `3.9.0b2713381`, minSdk 32, targetSdk 37; Kotlin + Jetpack Compose, Koin DI,
  Retrofit + kotlinx.serialization, OkHttp, Room; no Flutter/KMP runtime.
- **[I]** Feature-modular single-activity app (`NavigationActivity` is the only exported
  UI entry point).

### 4.2 Manifest surface

- **[S]** Permissions: INTERNET, ACCESS_NETWORK_STATE, VIBRATE, POST_NOTIFICATIONS,
  WAKE_LOCK, RECEIVE_BOOT_COMPLETED, FCM, FOREGROUND_SERVICE.
- **[S]** Exported: `NavigationActivity` with scheme `bahnbonus`; HTTPS hosts
  `website.qa.g160.coloyal.pro` (`/product`, `/category`) and
  `bahnbonus-praemienwelt.de`; `bahnbonus.bahncard.de/bahnbonusapp`.
  AppAuth `RedirectUriReceiverActivity` for scheme `com.deutschebahn.bahnbonus`.
  FCM/diagnostics/profile receivers and services are exported where Android requires it.
- **[S]** `allowBackup=true` with `fullBackupContent=false` (no include/exclude rules
  file); `usesCleartextTraffic=false`.
- **[S]** Network security config trusts **system and user** certificates; no pin set.
- **[I]** Because backup is enabled and `AuthState.json` is written to app files
  (4.6), OIDC state may be included in Android auto-backup unless the data directory is
  excluded by the transport; this is a consequence of the two observations, not a tested
  behavior.

### 4.3 API bases and transport

- **[S]** Base namespace
  `https://apis.deutschebahn.com/db/apis/bahnbonus/{service}/` with services:
  `benefits-service`, `co2-service/v1`, `content-service/v1`, `loyalty-service`,
  `message-service/v1`, `modular-page-service`, `rewards-service/v1`, `self-service`.
- **[S]** OIDC discovery via `GET content-service/v1/.well-known/openid-configuration`.
  Logout via `POST /protocol/openid-connect/logout` with `client_id` + `refresh_token`.
- **[S]** Interceptors (`com.deutschebahn.bahnbonus.transfer`):
  - `AccessTokenInterceptor` → `Authorization: Bearer <access_token>`;
  - `AccessTokenRefreshInterceptor` → refresh-on-401;
  - `ApiKeyInterceptor` → adds `DB-Client-Id` and `DB-Api-Key` only for
    `*.apis.deutschebahn.com` hosts (line 20 host pattern, 38/40 header writes);
  - `UserAgentInterceptor` → `User-Agent: BahnBonus/3.9.0 Android/<release>`.
- **[S]** `DB-Client-Id` and `DB-Api-Key` are static build values in
  `AppBuildConfigValues.java`; the key is not reproduced here.
- **[I]** The gateway key is a client-identification value shared by the app build, not a
  user credential; it gates the API surface but does not authenticate a user.

### 4.4 Endpoint families

| Service | Representative endpoints |
|---|---|
| benefits | `GET v1/status-benefits?partner=Deutsche Bahn`, `GET v2/benefits/{id}`, `GET v1/status-benefits/{id}`, `PUT v1/pocResponse`, `GET v1/swap-offers`, `POST v1/swap-offers/{id}/redemptions`, `GET v1/digital-vouchers` |
| partners | `GET v1/categories`, `v1/partners`, `v2/partners/{id}/benefits`, `v1/partners/{id}/status-benefits`, `v1/partners/{id}` |
| loyalty | `GET v3/customer/transactions`, `v2/customer/cards`, `v3/customer/loyalty`, `v2/program-infos` |
| self-service | `GET v1/forms/app-feedback`, `v1/customerdata/customerStatus`, `v1/customerdata`; `POST v1/forms/app-feedback/submissions`, `v1/forms/{formId}/submissions`; `GET/PUT v2/customerdata/emailmarketing` |
| messages | `GET user-notifications/{page}`, `messages/{id}`, `messages`, `registrations`; `PUT registrations`, `DELETE registrations/{deviceToken}` |
| CO2 | `GET explanations/{topic}`, `statistics`, `co2-challenges`, `co2-challenges/{id}`, `trainrides`; `POST co2-challenges/{id}/claim-reward`, `.../{id}/registrations` |
| content | `GET texts`, `feature-toggles` |
| modular pages | `GET v2/pages/{pageName}`, `v1/public/pages/{pageName}` |
| rewards | `GET category-tree`, `category/list/{id}`, `cart/view`, `product/detail/{id}`; `POST cart/add`, `cart/update`, `cart/remove`, `order/place`, `product/order` |
| impersonation | `POST self-impersonation/create-session-link` |

### 4.5 Auth and session handling

- **[S]** AppAuth authorization-code + PKCE (`S256`), client `fe_bb_app`, redirect
  `bahnbonus://authentication/redirect`, scopes `openid`, `offline_access`,
  `self-impersonation`; metadata `kc_locale=de`; random state/nonce/code verifier.
- **[S]** Token refresh and revocation are handled in
  `controller/authorization` (`SessionProvider`, `TokenRevoker`,
  `PendingRevokeRefreshToken`); a pending revoke token is persisted as
  `PendingRevokeRefreshToken.jwt`.
- **[S]** No client secret in the app; user identity is carried only by the access token.

### 4.6 Storage

- **[S]** `AuthStateStorage` writes the AppAuth `AuthState` JSON with plain
  `openFileOutput` (file name `AuthState.json`, line 36) — not encrypted, not
  `noBackupFilesDir`.
- **[S]** SharedPreferences hold session/auth flags; Room `bahnbonus.db`
  (`DigitalVoucherEntity`, `StatusBenefitEntity`, loyalty/cards/customer/CO2 tables);
  OkHttp `http-cache`.
- **[S]** `ActivityExtensionsKt.a(Window)` adds `FLAG_SECURE` (`8192`) in
  production builds; the digital-card and digital-voucher routes call it. No
  root check, pinning or signature check found in the app package.

### 4.7 Vouchers and Aztec rendering

- **[S]** Models: `DigitalVoucher{id,title,teaserTitle,vouchers,iconIdentifier,text,
  partnerLogoUrl,additionalInformations}`,
  `Voucher{id,redeemed,expirationDate,invalidUntil,activeUntil,components}`,
  `VoucherComponent{type,alphanumericCode,aztecCode,information,action,bahncard100,
  iconIdentifier}`.
- **[S]** `AztecCode{payload (required), displayIdentifier, layers, errorCorrection}`;
  `AlphanumericCode{payload, displayIdentifier}`.
- **[S]** Rendering: `AztecCodeKt` calls ZXing `Encoder.encode(payload, AZTEC, size,
  hints)` with ISO-8859-1; default error correction 33 when the hint is absent; optional
  layer hint. Bitmap is put into an in-memory `BitmapHelper` cache.
- **[S]** Brightness button sets `screenBrightness=1.0` and restores after ~10 s
  (`BrightnessManager`).
- **[I]** Voucher codes are server-issued payloads; there is no local code generation and
  no offline issuance path.

### 4.8 Open vs partner-only, unknowns

- **[I]** The `apis.deutschebahn.com` gateway is partner-only in practice: it requires the
  app's `DB-Client-Id`/`DB-Api-Key` pair in addition to a user token. Public content
  endpoints (`v1/public/pages/...`) are the only ones that look intentionally
  unauthenticated.
- **[U]** Whether `DB-Api-Key` is rotated per release or shared across DB apps was not
  determined from this artifact.

## 5. Rail Planner 54.11.0

### 5.1 Package and architecture

- **[S]** `org.eurail.railplanner`, versionCode `568`, versionName `54.11.0`,
  minSdk 32, targetSdk 36; Java/Kotlin, Android Views + databinding with some Compose,
  Dagger, RxJava + Retrofit, Apollo GraphQL/AppSync, embedded modules
  `org.eurail.timetable` and `org.eurail.connect`.
- **[S]** Brand variants Eurail / DiscoverEU are selected at build time (`AppBrand`,
  `BuildConfig.appBrand`).

### 5.2 Manifest surface

- **[S]** Permissions: INTERNET, ACCESS_NETWORK_STATE, WAKE_LOCK, coarse/fine location,
  RECEIVE_BOOT_COMPLETED, CAMERA, SCHEDULE_EXACT_ALARM, NFC, POST_NOTIFICATIONS,
  READ_EXTERNAL_STORAGE (maxSdk 32), ACCESS_WIFI_STATE, VIBRATE, AD_ID,
  FCM, FOREGROUND_SERVICE, REORDER_TASKS.
- **[S]** Exported `StartupActivity` links:
  `https://eurailapp.com/redeempass`, `/share`, `/vintage/rpa-reservations`;
  AppAuth scheme `eurail`; boot receiver; FCM service; trip widget provider.
- **[S]** FileProviders `org.eurail.railplanner.fileprovider` and a Zendesk provider,
  both `exported=false`, `grantUriPermissions=true`.
- **[S]** `allowBackup=true`; `usesCleartextTraffic=true`; network security config only
  overrides debug builds (user CAs, `overridePins`).

### 5.3 API bases

| Base | Use |
|---|---|
| `https://api.mobilepass.eurail.com/v1/` | passes, devices, barcode/security images |
| `https://api.account.eurail.com/v1/` (+ `v1/together-social/v1/`) | account, SSO, social |
| `https://api.timetable.eurail.com/v2/` | locations, station boards |
| `https://config.mobilepass.eurail.com/` | remote config |
| `https://s3.eu-central-1.amazonaws.com/` | assets |
| `https://3uiwjsimnh.execute-api.eu-central-1.amazonaws.com/Prod/` | `devicekey`, `paperpass`, `paperpass-scanning`, `journey/share/image.png`, `journey-export`, `trip/share/image.png`, `trip-export`, `journey-import`, `trip-import` |
| `https://4vfk7ifzynbpxiscgo3srmlp7u.appsync-api.eu-central-1.amazonaws.com/graphql` | AppSync GraphQL |
| Cognito `eu-central-1_0FOtFAwkC`, `login.account.eurail.com` | user pool + hosted login |

### 5.4 REST endpoint families

**PassApi** (`mobile/...`, all take `Authorization` + `X-Device-ID`):

- Pass lifecycle: `PATCH passes/{passId}/inboundoutbound`, `POST/PATCH/DELETE
  passes/{passId}/activate`, `POST/DELETE passes/{passId}/travels/activate`,
  `DELETE .../inboundoutbound/{id}`, `PATCH .../travellers/{travellerId}`.
- Reads/registration: `GET passes/{passId}`, `mobile/config`, `mobile/devices/{deviceId}`,
  `POST mobile/devices`, `PATCH mobile/passes`; redemption `PUT passes/redeem`,
  `POST/DELETE passes/{passId}/redeem`; EYCA `GET/POST mobile/eyca/cards/batch`.
- Images: `GET .../travels/{travelId}/barcode` (`X-Barcode-Token`/`-Version`) and
  `.../securityImage` (`X-Security-Image-Token`/`-Version`); see `PassApi.java` 31–83.

**Other**: account `GET users/{userId}/sso`; timetable
`GET locations/recon/station-board/timetable`; Connect `GET/POST/DELETE
challenges…`, `destinations…`, `users/{userId}/consent`, `trips/busyness`.
**AppSync** (Cognito ID token, `app-version` header/query): queries/mutations for trips,
trip travels, trip pass refs, paper passes, reservations and attachments, FAQ/images/
configurations, my-account user/address, support uploads, DEU routes, GDPR log, feedback,
force update.

### 5.5 Auth and device identity

- **[S]** Cognito user pool `eu-central-1_0FOtFAwkC`; app clients
  `7eemvvrflo4qfkl8gnb36ekil4` (Eurail) and `1dq4pvaqm2ghkefb95b5pcthrd` (DiscoverEU);
  flow `USER_SRP_AUTH`; scopes `email openid profile`; redirect `eurail://`;
  identity pool `eu-central-1:873ab7a0-742e-4b97-a56e-496c47aa7a39`.
- **[S]** Device identity: `Settings.Secure.ANDROID_ID` → UUID → upper-case Cognito
  username/password (`UserNameIdClient`, `CredentialProvider`); `POST /Prod/devicekey?
  deviceId=…` returns a `deviceKey`; registration body
  `{id, name=Build.MODEL, os="Android"}`.
- **[S]** Guest vs signed-in state is chosen by `UserLoginPreference.LoginType`;
  `CognitoAuthenticator` switches between guest and my-account authenticators.
- **[S]** Connect interceptor adds `Authorization: Bearer <ID token>`;
  `ConnectLanguageInterceptor` adds `Accept-Language`; AppSync additionally accepts a
  `rpa-token` (guest ID token) during migration.
- **[S]** User-Agent (`AwsExtensions.java`): brand + `/54.11.0 (org.eurail.railplanner;
  build:568; Android <release>, SignD:<salted device>, SignM:<salted account>)`;
  salted IDs are 2+2+2-character slices of the identifier (`saltedUserId`, 9–18).
- **[I]** `SignD`/`SignM` are pseudonymous correlation tags for support/analytics, not
  credentials; they are derived from the Cognito identifiers, not reversible from the UA.

### 5.6 Ticket pipeline and storage

- **[S]** `Ticket` holds metadata plus `TravelVersion{barcodeToken, barcodeVersion,
  securityImageToken, securityImageVersion}`.
- **[S]** `ImageRequestBuilderUseCase` builds `ReqTicketImage` for active tickets whose
  stored versions are stale; WorkManager `DownloadTicketImagesWorker` (unique work
  `DOWNLOAD_TICKET_IMAGES`, network constraint, `DownloadImagesPolicy`) downloads the
  barcode and security images.
- **[S]** `TicketViewModel.showTicketWithImages` reads the two images from storage and
  displays them; on miss it triggers the download/error state. No barcode is generated
  locally (`TicketViewModel` ~802–850).
- **[S]** Images are encrypted in PaperDB books `barcode_image.db` and `security_image.db`;
  passes in `pass.db`; other books `device.db`, `device_config.db`, `device_info.db`,
  `dynamicpass.db`, `eyca_cards.db`.
- **[S]** Encryption: `AesPassCipher` with AndroidKeyStore alias `PASS_ALIAS` (AES/GCM) for
  new/migrated passes; `AlternateAesPassCipher` derives AES via PBKDF2WithHmacSHA1 from a
  random UUID in plain `SECURE_PREFERENCES` plus ANDROID_ID.
- **[S]** Reservations are PDFs (`BookingAttachmentFragment`, PDFium/PDFView), separate
  from the pass barcode.
- **[S]** Connect data is in a Room database (`ConnectDatabase`, challenges tables).

### 5.7 Protections

- **[S]** `TicketActivity` reads `TicketUIState.screenshotsBlocked` (default true) and
  adds/clears `FLAG_SECURE` (8192) accordingly (lines 123–126, 340); the menu toggles
  `screenshotsBlocked` (line 361) and sets brightness to max.
- **[S]** `KeyGuardManager` wrapper stores `session_date` in
  `authentication_preferences`; validity `< 300000 ms` (line 63). `TicketActivity.onResume`
  checks `isKeyguardSecure()` and calls `createConfirmDeviceCredentialIntent(null, null)`
  when re-authentication is needed; `onActivityResult` records the session time.
- **[S]** `EurailApplication` computes the signing-certificate digest and sends it only to
  Crashlytics (lines ~662–683); no Play Integrity/SafetyNet, no root block on the ticket
  path.
- **[S]** No pinning/TrustManager found; cleartext traffic allowed (release manifest).
  **[I]** Ticket confidentiality therefore rests on `FLAG_SECURE`, the device-credential
  gate and encrypted storage; no app-level anti-tamper check stops a modified client.

### 5.8 Open vs partner-only, unknowns

- **[I]** `api.mobilepass`, `api.account`, the API Gateway and AppSync are partner APIs
  requiring Cognito credentials and app-specific device registration.
- **[U]** Whether `deviceKey` is bound to the Cognito identity or only to the device UUID
  was not proven; the registration contract suggests device-scoped, but server behavior
  is not observable statically.

## 6. Comparison and unified-app assessment

### 6.1 Side-by-side

| Aspect | DB Navigator | BahnBonus | Rail Planner |
|---|---|---|---|
| Auth | OIDC auth-code + PKCE, Keycloak realm `db`, client `kf_mobile`; second EM flow | OIDC auth-code + PKCE, client `fe_bb_app`; refresh/revoke handling | Cognito `USER_SRP_AUTH` (guest + account), ID token to API and AppSync |
| Token storage | Tink/AndroidKeyStore (`credentials.pref`) | plaintext `AuthState.json` + prefs | AWSMobileClient/Cognito store; pass data encrypted |
| Device identity | `movas-DeviceId` = ANDROID_ID or stored installationId; Motics `deviceId` [U] | none app-level (FCM token for messages) | ANDROID_ID → Cognito device identity, `X-Device-ID`, `/Prod/devicekey` |
| Ticket source | server document + `MOBILE_PLUS` payload encoded locally | server Aztec payload rendered with ZXing | server-rendered barcode + security images |
| Ticket protection | conditional `8192` only in a dialog wrapper; `allowBackup=false` | `FLAG_SECURE` on voucher/digital-card screens; `allowBackup=true` | `FLAG_SECURE` default + device-credential gate; backup on |
| Transport hardening | system CAs, no pinning | system+user CAs, no pinning | debug-only config, cleartext allowed, no pinning |
| API gating | versioned media types, app headers, Motics provisioning | gateway `DB-Client-Id`/`DB-Api-Key` + user token | Cognito + device registration |

### 6.2 Assessment

- **[S]** There is no shared authentication broker, no shared ticket contract and no
  shared storage layer across the three artifacts. Each app has its own client
  registration and its own ticket representation.
- **[I]** A single "unified" app is feasible only as a *shell*: one navigation/design
  system, one secure-storage abstraction, one networking/telemetry baseline, with three
  feature modules that keep their existing backends and identity providers. Unifying the
  backends would require server-side work (a token-exchange/identity-linking service and
  a common ticket API), not just client changes.
- **[I]** Entitlements do not transfer: DB tickets are order/Motics-bound, BahnBonus
  vouchers are loyalty-account-bound, Rail Planner passes are Cognito/device-bound.
  A unified UI cannot make one app's ticket valid in another's inspection flow.
- **[I]** The most reusable pieces are mechanical: PKCE/AppAuth wiring, encrypted
  preference storage, screenshot policy, WorkManager download patterns, and the
  "server-issued payload, local render" split used by DB and BahnBonus.
- **Non-goal / caution:** nothing in this review should be read as a way to move ticket
  material between apps or devices. The device/account bindings above are deliberate
  controls, and any interoperability would have to be designed and authorized by the
  operators.

### 6.3 Residual unknowns

1. DB Motics `deviceId` generator; whether the configured certificate pin is enforced in release.
2. DB UI branch selecting HTML vs `MOBILE_PLUS` vs Motics display.
3. BB whether Android auto-backup actually captures `AuthState.json` on devices.
4. BB `DB-Api-Key` rotation/sharing policy across DB apps.
5. RP whether `deviceKey` is bound to the Cognito identity and how `rpa-token` migration ends.
6. Server-side authorization for every endpoint family (not statically observable).

## 7. Evidence index

Paths are relative to `x4c-re/`; manifests and `res/xml|raw` are from apktool output.

**DB Navigator**
- Manifest and network config: `db/apktool/AndroidManifest.xml`,
  `db/apktool/res/xml/network_security_config.xml`.
- Retrofit/transport: `defpackage/lx0.java` 31/45/59, `d99.java` 25/33, `fpc.java` 80–125,
  `n86.java` 43–95, `oy3.java` 583–593.
- Ticket/barcode: `defpackage/cgf.java` 389–507, `uqi.java` 15/80–375,
  `.../model/reise/` (`Ticket`, `RawBarcode`, `TicketSicherheit`).
- Device id: `defpackage/v02.java` 15405–15431, `sl4.java` 16–22.
- Motics: `de/incloud/etmo/` (`api/Motics.java`, `api/MoticsFactory.java`,
  `network/NetworkClient.java`, keystore helpers `qph`/`sth`/`zgi`).
- Storage: `db/vendo/android/vendigator/data/persistence/`.

**BahnBonus**
- Manifest and network config: `bb/apktool/AndroidManifest.xml`,
  `bb/apktool/res/xml/network_security_config.xml`.
- Static build values and gateway headers: `AppBuildConfigValues.java`,
  `transfer/ApiKeyInterceptor.java` 20/38/40 (value not reproduced).
- Token plumbing: `transfer/AccessTokenInterceptor.java`,
  `AccessTokenRefreshInterceptor.java`, `UserAgentInterceptor.java`,
  `controller/authorization/` (`SessionProvider`, `TokenRevoker`,
  `PendingRevokeRefreshToken`, `AuthStateStorage.java` 36).
- Vouchers: `ui/digitalVouchers/voucherComponents/` (`AztecCodeKt`,
  `AztecCodeKt$AztecCodeContentImage$3$1`, `BrightnessManager`), `api/` models.
- Room: `data/local/db/BahnBonusDb_Impl.java`.

**Rail Planner**
- Manifest and config: `rp/apktool/AndroidManifest.xml`,
  `res/raw/aws_myaccount_config.json`.
- API contracts: `.../remote/network/rest/PassApi.java` 31–83, `DeviceApi.java`;
  interceptors `ConnectAuthInterceptor`, `ConnectLanguageInterceptor`,
  `AppSyncHttpInterceptor`.
- Identity: `aws/extensions/AwsExtensions.java` 14,
  `aws/cognito/authenticators/CognitoAuthenticator.java`,
  `CognitoAuthenticatorKt.java` 9–18, `cognito/CognitoModule*`,
  `data/session/user/UserNameIdClient*.java`, `CredentialProvider*`.
- Ticket/protection: `ui/ticket/TicketActivity.java` 123–126/340/361,
  `TicketActivity$subscribe$1.java` 343–390, `TicketUIState.java` 132–138,
  `utils/KeyGuardManager.java` 51/63, `TicketViewModel.java` ~802–850,
  `ImageRequestBuilderUseCase.java`, `DownloadTicketImagesWorker.java`.
- Storage: `data/source/pass/storage/PaperPassStorage.java`, `AesPassCipher.java`,
  `AlternateAesPassCipher.java`, `PassStorageModule_*Factory`.
- `EurailApplication.java` ~662–683 (signing digest to Crashlytics only).

*Static artifacts only; no network requests made; no files outside this report written.*
