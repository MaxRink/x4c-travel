# BahnBonus — static app report

**Artifact:** `com.deutschebahn.bahnbonus`, versionName
`3.9.0b2713381`, versionCode `2713381`, minSdk 32 / targetSdk 37. base.apk
SHA-256 `60b8af66464feb345b0bfa358a90f6c8621c79267131b163ea2d117ea2e45a35`.
Split set includes arm64-v8a, `de`, `en`, xxhdpi.

**Method:** static inspection of the user's installed APK with JADX,
apktool and `apkanalyzer`. No login, network call, voucher, reward or account
action was performed. Class/field names and string resources are quoted; no
payloads, tokens or personal data are retained.

## 1. Architecture and auth surface

- Kotlin/Compose app with Koin, Retrofit/OkHttp, kotlinx.serialization,
  Room/WorkManager and OpenID AppAuth.
- OpenID redirect: `bahnbonus://authentication/redirect`; client `fe_bb_app`;
  AppAuth authorization-code + PKCE (`S256`).
- Scopes observed: `openid`, `offline_access`, `self-impersonation`.
- API gateway interceptors add `DB-Client-Id` and `DB-Api-Key` only for
  `*.apis.deutschebahn.com`; this is a build/client gate in addition to the
  user bearer token. A custom client cannot assume the gateway accepts it just
  because it copies the user token.
- Build-config service roots:
  - `https://apis.deutschebahn.com/db/apis/bahnbonus/loyalty-service/`
  - `https://apis.deutschebahn.com/db/apis/bahnbonus/benefits-service/`
  - `https://apis.deutschebahn.com/db/apis/bahnbonus/rewards-service/v1/`
  - `https://apis.deutschebahn.com/db/apis/bahnbonus/self-service/`
  - `https://apis.deutschebahn.com/db/apis/bahnbonus/message-service/v1/`
  - `https://apis.deutschebahn.com/db/apis/bahnbonus/content-service/v1/`
  - `https://apis.deutschebahn.com/db/apis/bahnbonus/modular-page-service/`
  - `https://apis.deutschebahn.com/db/apis/bahnbonus/co2-service/v1/`
- Web/portal handoffs include `https://bahnbonus-praemienwelt.de/customer/orders`
  and `https://www.bahn.de/bb-app-anmeldung-business`.
- The app is **not** a thin WebView; it has local API repositories for loyalty,
  benefits, rewards/cart, self-service, content and messaging. No public
  developer API is documented; these look like app/partner endpoints.

## 2. Status, points and benefits

Data models include:

- `BahnBonusStatus`: `bahnCardNumber`, `activeBonusPoints`,
  `activeStatusPoints`, `bbLock`, `bbSubscription`, `statusLevel`,
  `statusValidUntil`.
- `BahnbonusStatusDetailsModel`: same active points/status fields, lock and
  subscription flags, status level enum 0–3, validity date, loyalty number.
- Repositories: `repos/loyalty`, `repos/benefitsService`, `repos/selfService`.
- `api/benefitsService/benefits`, `partners`; reward products/categories/cart
  are separate service areas.
- Points/status transactions have their own `api/loyalty/transactions` model.

This supports a read-only unified view of points/status/period if the user
authorizes the app's own OAuth session. It does not establish a public API or
permission to automate redemption.

## 3. Digital vouchers and Aztec codes

The voucher path is concrete:

- `api/benefitsService/vouchers/AztecCode`:
  `payload`, optional `displayIdentifier`, optional `layers`, optional
  `errorCorrection`.
- `VoucherComponent` and `VoucherComponentDataObject` support types:
  `accountNumber`, `alphanumericCode`, `aztecCode`, `information`, `action`,
  `bahncard100`, `unknown`.
- `DigitalVoucherDataObject`/`VoucherDataObject` expose voucher state,
  cancellation/redemption reasons and a list of components.
- `ui/digitalVouchers/voucherComponents/AztecCodeKt` renders the code with
  ZXing (`EncodeHintType`, `BitMatrix`, `Bitmap`) and offers a max-brightness
  toggle; `BrightnessManager` raises screen brightness for a bounded period
  (the manager has a 10-second duration field) and restores it on exit.
- String resources include `bb_aztec_code_image_description` (“scannable
  voucher code”), redeemed/cancelled/valid-until descriptions,
  `Gutscheincode`, clipboard copy, and a “Scan & collect points” path with a
  scannable QR/Aztec description.
- There is no evidence of a wallet/pkpass export; static search found no
  `Wallet` or `pkpass` path.

**Important:** a voucher payload is a bearer/redemption asset. The app's UI
shows state (`available`, `redeemed`, `storno`) and a code; a custom client
must not infer redemption from a screenshot or a successful API response. Keep
codes off the e-ink sleep screen and out of shared logs.

## 4. Screenshot and privacy controls

- `kotlinExtensions/ActivityExtensionsKt.a(Window)` adds
  `WindowManager.LayoutParams.FLAG_SECURE` (`8192`) when
  `BahnBonusApp.Companion.c()` reports a production build; non-production
  builds log “Screen capture enabled for test purpose build”. The digital-card
  and digital-voucher route code calls this helper. So the relevant screens do
  have a production screenshot guard, even though a package-wide `FLAG_SECURE`
  string search is misleading.
- No root/integrity check, certificate pinning or signature check was found in
  the app package; the network config trusts system and user CAs.
- The app explicitly raises brightness for Aztec display rather than relying
  on a frontlight. This matters for the X4C: **no frontlight**, so a physical
  optical test is mandatory.
- `allowBackup=true`; `AuthStateStorage` writes the AppAuth `AuthState.json`
  with plain `openFileOutput`, not `noBackupFilesDir`. A private TripDeck build
  must not repeat this: disable auto-backup or exclude the token store.
- Voucher code strings are user-visible; whether a code is static or rotating
  is **not established** from static code. Treat the voucher as a live secret
  until tested.

## 5. Integration implications

| Capability | Feasibility for private unified app | Notes |
| --- | --- | --- |
| Read points/status/period | Medium | Own OAuth session; parse loyalty models; cache/refresh rules; no public API guarantee |
| Read voucher list/status | Medium | Benefits service models; preserve source state and timestamps |
| Render Aztec voucher | Medium–high | Payload + ZXing Aztec encoder; test display/scan; brightness irrelevant on e-ink but optical contrast matters |
| Copy/redeem voucher | Low / keep official | Redemption is a state-changing bearer action; official app handoff is safer |
| Browse/reward catalogue/cart | Low | Rewards/cart APIs and business rules are larger; do not reimplement purchases without a test account |
| Lounge/dining/companion benefits | Medium for snapshot, low for entitlement logic | App-only proofs/status; official app remains source; no automatic deduction |
| e-ink snapshot | High for status/points/expiry text; **not** for a redeemable voucher unless explicitly reviewed | Same bundle policy: short reveal only, no sleep persistence |

## 6. Evidence index

- `BuildConfig.java` (service roots, redirect, scopes)
- `api/benefitsService/vouchers/AztecCode.java`
- `api/benefitsService/vouchers/VoucherComponent.java`
- `api/benefitsService/vouchers/VoucherComponentType.java`
- `dataObjects/benefitsService/digitalVouchers/DigitalVoucherDataObject.java`
- `dataObjects/benefitsService/digitalVouchers/VoucherComponentDataObject.java`
- `ui/digitalVouchers/voucherComponents/AztecCodeKt.java`
- `ui/digitalVouchers/voucherComponents/AztecCodeKt$AztecCodeContentImage$3$1.java`
- `ui/digitalVouchers/BrightnessManager.java`
- `ui/digitalVouchers/DigitalVoucherDetailsViewModel.java`
- `repos/loyalty/*`, `repos/benefitsService/*`, `api/benefitsService/*`
- `apktool/res/values/strings.xml` (AR strings quoted above)

**Confidence:** static structure and API paths are observed; endpoint
acceptance, token longevity, voucher rotation/lifetime, screenshot policy and
whether a code is reusable are **untested/unknown**. No live account was used.
