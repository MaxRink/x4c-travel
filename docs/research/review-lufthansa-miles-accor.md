# TripDeck — Lufthansa / Miles&More / Accor static review

**Scope:** static inspection of the user's private APKs for a private, sideloaded
TripDeck build. No login, no credentialed request, no live pass/QR/token/cert or
personal record was opened. Only class/method/path/field names are reported;
secret values are redacted.
**Confidence:** `[S]` observed statically; `[I]` inferred; `[U]` untested, needs a
sacrificial account/device.
**Artifacts:** Lufthansa `com.lufthansa.android.lufthansa` 9.650.2; Miles&More
`com.plannet.milesandmoreapp` 7.1.2; Accor `com.accor.appli.hybrid` 10.101.4.
Decompiled with JADX/apktool into `x4c-re/{lh,mm,accor}`.
**Alipay/WeChat:** absent. `x4c-apks/` has only Accor, BahnBonus, Lufthansa,
Miles&More, DB Navigator and Rail Planner; no `*alipay*`, `*wechat*` or
`*tencent*` artifact exists, so neither is assessed.

## 1. Verdict

1. **Lufthansa is the only one exposing both M&M status/mileage and boarding-pass artifacts to one native session.** The pass is server-issued HTML/PKPass/PDF, not a locally generated Aztec; OneID is AppAuth with PKCE, DPoP, an anti-redirect-injection receiver and Approov `[S]`.
2. **Miles&More is the most locked down:** Flutter + AppAuth PKCE + Approov + DPoP + `flutter_secure_storage`, with an injected DB banking SDK. Loyalty status/points/statements are readable in principle `[S]`, but attestation/client registration is the gate `[I/U]`. Its 2-hour barcode expiry and 24-hour history belong to the **banking** module, not the loyalty service card.
3. **Accor has the weakest OAuth surface and the richest GraphQL loyalty/booking surface.** DaVinci/OIDC uses authorization code **without observed PKCE**, and an exported `accor://login` handler forwards any delivered code/state; PairIP and ThreatMetrix raise risk `[S/I]`. Its "wallet" is payment cards; its Google Wallet pass is the ALL loyalty card.
4. **TripDeck should import metadata and hand off live artifacts.** Keep local summaries encrypted; use the official app for live passes, service QR, Accor digital key and any booking/write action. Never publish a live pass, QR, token or attestation result to X4C.

## 2. Side-by-side

| Property | Lufthansa 9.650.2 | Miles&More 7.1.2 | Accor 10.101.4 |
|---|---|---|---|
| UI stack | Native Android + Compose | Flutter + native plugins | Native/Compose hybrid, PairIP |
| Primary auth | OneID/TravelID OIDC, AppAuth | M&M OAuth2, AppAuth-style | DaVinci + Ping OIDC |
| PKCE | Enforced when feature flag on `[S]` | S256, present `[S]` | Not observed in `com/accor` `[S]` |
| Proof/attestation | DPoP + Approov `[S]` | DPoP + Approov `[S]` | PairIP + ThreatMetrix `[S]` |
| Token storage | DataStore, keystore-encrypted values | flutter_secure_storage | access token in memory; refresh token Tink-encrypted in DataStore |
| TLS pinning | NSC debug user CA only; Approov `[S]` | TrustKit pins Gini/Postbank only `[S]` | pins login/api/secure to one root pin `[S]` |
| Backup | `allowBackup=false`, empty rules | `allowBackup=false`, no rules | `allowBackup=false`, empty rules |
| Screenshot protection | Login screen only `[S]` | Recents mask only when logged in `[S]` | Payment screen only `[S]` |
| Live travel artifact | HTML/PKPass/PDF boarding pass | Service-card QR + Google Wallet pass | Loyalty-card QR/Google Wallet; Duve room key |

## 3. Lufthansa (`com.lufthansa.android.lufthansa` 9.650.2)

### 3.1 Roots and API hosts

| Root | Use |
|---|---|
| `https://api.travelid.lufthansa.com/oauth2/` | OneID/TravelID OIDC discovery, authorize, token, refresh `[S]` |
| `https://lh.groupapp.lufthansagroup.com` | Group-app backend `[S]` |
| `https://api.miles-and-more.com` | M&M API base used by the LH app `[S]` |
| `https://lufthansa.miles-and-more.com/groupapp` | M&M group-app web/API base `[S]` |
| `https://api.oip.lh.com/` | OIP host `[S]` |
| `https://shop.lufthansa.com`, `https://api.shop.lufthansa.com` | Shop/booking `[S]` |
| `https://pay.lufthansa.com/adc/phub/web/pay` | Payment web `[S]` |
| `https://www.lufthansa.com`, `https://ofc.sduis.dcp.dh.lufthansa-group.com/` | Content/ancillaries `[S]` |

`AppApplication` also embeds two API-key constants (`dd2.g`, `vcl.l`) and a `k24`
client identifier; values redacted. Dex strings show
`MILES_AND_MORE_CLIENT_ID`, `ONEID_BASIC`, `ONEID_FFP`, `ONEID` and
`udhSsoToken`, but exact header wiring is obfuscated `[S/I]`.

### 3.2 OneID authentication

- `OneIdLoginViewModel` uses `net.openid.appauth.AuthorizationService` with
  redirect `com.lufthansa.groupapp://loginreturn` `[S]`.
- `OneIdRedirectUriReceiverActivity` is exported but rejects an intent delivered
  by another app: non-null `getCallingPackage()` logs
  `OAuthDirectInjectionAttemptError` and finishes `[S]`. Stronger than Accor.
- When the `OAuthPkceMissingError` feature flag is on, the view model checks the
  authorization response's `code_verifier` and fails if absent `[S]`.
  Redirect-URI mismatch/hijack error classes also exist.
- Token exchange adds a `dpop` proof from `fwo`/`sy7` over `POST` to the token
  endpoint `[S]`. `RefreshTokenResponse`: `access_token`, `expires_in`, `scope`,
  `token_type`, `refresh_token`, `refresh_token_expires_in`, `UCID`,
  `UdhSsoToken` `[S]`.
- Tokens live in DataStore keys `UDH_SSO_TOKEN`, `UCID_TOKEN`, `ACCESS_TOKEN`,
  `REFRESH_TOKEN` plus `*_EXPIRES_ON` `[S]`. `d5r.d()` encrypts values through
  `KeyStoreEncryptor` before writing `[S]`.
- `KeyStoreEncryptor` generates AES-128 + HMAC-SHA256 material, wraps it with a
  non-exportable AndroidKeyStore **RSA-1024** key under `KEYSTORE_KEY_ALIAS`, and
  stores `iv:ciphertext:mac` `[S]`. RSA-1024 is weak, but the key is non-exportable.
- **Room:** `AppDatabase` opens `lhgroupapp.db` with SQLCipher and a
  keystore-decrypted passphrase `[S]`. On keystore failure it logs "Proceeding
  with run-time db, no encryption" and opens an unencrypted database `[S]`; treat
  that fallback as a data-exposure path `[I]`.

### 3.3 Profile, status and points

`ProfileDataResponse`/`ProfileData` carry `membershipStatus`, `loyaltyCardNumber`,
`profileLoyaltyDetails` and `profilePermissions` `[S]`. `LoyaltyDetailsData`/
`LoyaltyDetails` carry `mileageBalance` and `remainingEVoucher` `[S]`. LH thus
performs a **native read** of M&M status, card number and mileage balance, not
only a WebView handoff. The exact profile path was not recovered (R8 merged the
repository into `defpackage`), but both M&M hosts are configured in the app `[S/I]`;
treat endpoint and M&M-link consent as `[U]`.

`AddBookingRequest` sends `bookingCode`, `lastName`, `firstName`, `addFqtv` and
returns `pnrAdded`, `fqtvAdded`, `errors[]` `[S]`. This is a **state change**
(links a PNR and FQTV), not an import-only call.

### 3.4 Boarding-pass pipeline

`BoardingPassData` maps to `bookingReference`, `flightNumber`, `passenger`,
`lastChanged`, `documentId`, `html`, `pkpass`, `flightDate` `[S]`. `html`/`pkpass`
are server-issued content blobs, not URLs despite the Kotlin names
`htmlUrl`/`pkpassUrl` `[S]`. `BoardingPassMetadata` persists those blobs plus PNR,
flight, passenger, ticket, `dcsCustomerId` and `lastChanged` `[S]`.

- Dex strings expose table `BoardingPass` with `id,pnr,flightNumber,
  flightAirlineIataCode,lastChanged,firstName,lastName,htmlUri,pkpassUri,
  htmlFile,pkpassFile` `[S]`.
- `BoardingPassPdfRepositoryImpl` has `getByPNR`, `insertOrReplace`,
  `readFromPreferences`; `BoardingPassPdfMetadata.pdfFile` is a String `[S]`. The
  PDF may live outside SQLCipher; exact encryption is `[U]`.
- `SynchronizeAllBoardingPasses` deletes stale pass items not in the current
  server set `[S]`. Wear code and the string "Failed to decrypt pkpass for wear"
  indicate an encrypted pkpass path `[S/I]`.
- No LH path was found that generates Aztec/PDF417 locally. Passes display from
  server HTML, PKPass or PDF `[S/I]`.
- **Service card:** `ServiceCardViewModel` takes a `MembershipStatus`, a Coil
  `ImageRequest` (server QR image) and optional `jsonWebToken`;
  `GoogleWalletResponse` maps `jwt` to `jsonWebToken`, and
  `GoogleWalletHelper`/`PayClient` saves the pass `[S]`. Blank JWT raises
  `BlankGoogleWalletJsonWebToken` `[S]`.

### 3.5 Protection, storage and export

- `FLAG_SECURE` (8192) is set only in `OneIdLoginFragment` `[S]`. No
  `FLAG_SECURE` was found in the boarding-pass grid/PDF fragments, so pass
  screenshots are not blocked `[S]`.
- `allowBackup=false`, `usesCleartextTraffic=false`, empty
  `<full-backup-content/>` `[S]`. Network config trusts user CAs only under
  `debug-overrides`; no base cleartext exception `[S]`. Approov (`libapproov.so`,
  `attest.approoval.com/token`) is the runtime attestation layer `[S]`.
- `FileProvider` `com.lufthansa.android.lufthansa.fileprovider` is
  `exported=false`, `grantUriPermissions=true`, with `<cache-path path="/">` `[S]`.
  A share grant can expose cached HTML/PDF/pkpass `[I]`.

### 3.6 Deep links

Registered schemes: `https`, `com.lufthansa.groupapp`, `groupapplh` `[S]`.
Verified https paths:

```
https://www.lufthansa.com/deeplink/partner/{app,myflights/{cki,mmb,pas},cart}
.../book-and-manage/{offers-and-destination,destination}
.../<lang>/<country>/profile/best-price-alert
```

Internal templates use a different scheme: `groupapp:/navigate_to_boarding_pass`
(`boundId,flightId,titleId,wayOfEntry`), `..._boarding_pass_pdf?tripPnr=`,
`navigate_to_sfad?boundId=`, `add_booking_to_profile?pnr=&firstName=&lastName=
&destination=`, `navigate_to_check_in_deadlines`, `navigate_to_trip_services`,
`navigate_to_voucher`, `navigate_to_soft_logout` `[S]`. `groupapp:` is **not**
registered in the manifest; only `groupapplh` is. These may be internal
`Uri.parse` values. Do not assume `groupapp://navigate_to_boarding_pass` resolves
until tested `[U]`. Prefer the verified https partner links and official handoff.

## 4. Miles&More (`com.plannet.milesandmoreapp` 7.1.2)

### 4.1 Roots and auth

Main host `https://api.miles-and-more.com`; content/account hosts include
`https://app.milesandmore.com`, `https://www.miles-and-more.com` and
`https://account.miles-and-more.com` `[S]`. OAuth endpoints from `libapp.so`:
`/oauth2/authorize`, `/oauth2/ac/token`, `/oauth2/userAuthorize`,
`/oauth2/tokeninfo`, `/oauth2/mfa/token`, `/oauth2/mfa/authenticators`,
`/oauth2/logout`, `/oauth2/otlc`, `/oauth2/otlctoken` `[S]`. Redirect is
`com.milesandmore.app://auth-callback`; PKCE uses `code_verifier`,
`code_challenge`, `code_challenge_method=S256` `[S]`.

Scopes include `AUTHENTICATED`, `IDENTIFIED`,
`urn:milesandmore:user:profile:v1:read`, `user:id:v1`,
`user:emails:primary:v1:read`, `user:addresses:primary:v1:read`,
`member:profile:v1:read`, `member:awardmiles:v1:read`, `flights:v1:read`,
`tech:background:v1:active`, `oauth:multifactorregistration` and
`oauth:multifactorauthentication` `[S]`. `androidClientId`/`iosClientId` are
present; values redacted `[S]`.

**Attestation/proof:** `libapproov.so`, `Approov-Token`, `ApproovService`,
`dpop+jwt`, `dpop-nonce`, `use_dpop_nonce`, `dpopPublicKey`, `dpopPrivateKey`
and "DPoP key pair creation failed" are in `libapp.so` `[S]`. TrustKit pins only
`api.gini.net`, `user.gini.net` and `api.olb.postbank.de`; M&M hosts rely on
Approov/DPoP `[S]`.

**Token storage:** `flutter_secure_storage` is included; strings
`encryptedSharedPreferences`, `SecureStorage`, "Error storing keys in secure
storage" are present `[S]`. Whether Dart enables
`AndroidOptions(encryptedSharedPreferences: true)` and which alias it uses is
`[U]`. `allowBackup=false`; `useCleartextTraffic=false` `[S]`.

### 4.2 Loyalty read surface

| Endpoint | Data |
|---|---|
| `/user/v3/me`, `/user/v3/me/all` | profile, addresses, status wrapper |
| `/user/v3/me/statuswrapper`, `/user/v3/me/statuswrapper/graphql` | status/qualification |
| `/mileagepool/v3/me`, `/mileagepool/v3/me/invitation` | mileage pool |
| `/v1/member/me/dscqrcodeimage` | digital service-card QR image |
| `/member/v3/me/googlewallet`, `/member/v3/me/googlewalletstatus` | Wallet pass JWT/status |
| `/ui-services/v1/me/statement-ui-printer/balance-information?renderVersion=v2|v3` | balance tiles |
| `/ui-services/v1/me/statement-ui-printer/transactions-initial?renderVersion=v2` | initial transactions |
| `/ui-services/v1/me/statement-ui-printer/transactions-widget` | widget transactions |
| `/account/v3/me/statementprinter?excludeRetroRecords=` | statement |
| `/account/v3/me/statementprinter/retros` | retro-credit statement |

The Dart snapshot contains GraphQL `getStatusInfoForCustomer(customerNumber:
ID!)` and telemetry keys `balanceQualifyingPoints`, `balanceAwardMiles`,
`balancePoints`, `balanceHonCirclePoints`, `expiryDateOfCurrentStatus`,
`tierLevel`, `qualificationYear`, `statusLevel`, `milesBalance` `[S]`. These are
model/analytics keys; exact response names may differ `[I]`.

**Service QR vs banking barcode:** `/v1/member/me/dscqrcodeimage` returns a server
image for the loyalty card `[S]`. `dart_barcode` and ML Kit are bundled, so some
codes may be drawn locally `[S]`, but no local DSC payload generation was proven
`[U]`. The 2-hour auto-expiry, one-active-barcode-per-product and 24-hour history
(`bar_code_delete_alert_body`, `bar_code_history_body`) are **banking
cash-withdrawal barcodes** in `com.db.dbmobile`, not M&M loyalty QR `[S]`.

### 4.3 Banking module is separate

`MyFlutterApplication` calls `DBMobileSdk.initialize(this,
BuildConfig.DB_CONNECTION_TOKEN)` before any loyalty flow `[S]`. `com.db.dbmobile`
adds Postbank/Gini, `WalletCardValidationActivity` (`exported=true`), Gini capture,
PDF providers (`pdfFileProvider`, `flutter.printing`, `flutter.share_provider`,
`logsfileprovider`) and TrustKit pins `[S]`. This is a banking/credit-card product
embedded in the loyalty app; do not import balances, card validation, Gini scans
or cash barcodes as M&M loyalty data `[I]`.

### 4.4 Screenshot/recents behavior

`SecurityMaskManager.mask()` sets `FLAG_SECURE` only when `isProdFlavor()` and
`isUserLoggedIn()` are true `[S]`. `MyFlutterApplication` masks all activities on
`onActivityPrePaused`, background and `onUserLeaveHint`; `MainActivity.
onWindowFocusChanged(true)` unmasks all `[S]`. Net effect: it protects the
recents/background snapshot while logged in, but allows screenshots while the app
is active `[I]`. It is not screenshot prevention.

### 4.5 Deep links and offline

`milesandmore://x-callback-url/...` (`status`, `status/status`,
`status/benefitDetail`, `accountStatement`, contentstream callbacks) `[S]`;
`https://app.milesandmore.com` is `autoVerify` `[S]`; the exported AppAuth
`RedirectUriReceiverActivity` consumes `com.milesandmore.app://auth-callback`,
with AppAuth state validation as protection `[S]`. Flutter has no boarding pass;
offline data is profile/status/statement cache plus the secure token store.
Exact cache TTL and persisted GraphQL responses are `[U]`.

## 5. Accor (`com.accor.appli.hybrid` 10.101.4)

### 5.1 Roots and transport

| Root | Use |
|---|---|
| `https://api.accor.com` | API/BFF `[S]` |
| `https://s-api.accor.com` | secondary API/BFF `[S]` |
| `https://authentication.accorhotels.com` | Ping/DaVinci auth `[S]` |
| `https://login.accor.com`, `https://secure.accor.com` | login/secure account `[S]` |
| `https://accor.onelink.me`, `https://ctxw2a.accor.com` | verified app links `[S]` |

`api.accor.com`, `login.accor.com` and `secure.accor.com` trust `@raw/root_cert`
and pin SHA-256 `cGuxAXyFXFkWm61cF4HPWX8S0srS9j0aSqN0k4AP+4A=`, expiry 2029-03-18
`[S]`. `authentication.accorhotels.com` trusts `@raw/inter_accor` and
`@raw/inter_imperva` without a pin `[S]`. `debug-overrides` allows user CAs;
release cleartext is false `[S]`.

### 5.2 DaVinci/Ping OIDC

`DavinciConfig` `[S]`: `REDIRECT_URI = "accor://login?appId=app.android.accor"`,
`X-Requested-With: ping-sdk`, headers `apiKey`, `origin`, `redirect_uri`.
`DavinciAuthorizeDataProxy` sends `response_type=code`, `client_id`,
`ui_locales`, `redirect_uri` plus those headers `[S]`. `DavinciTokenDataProxy`
sends `grant_type=authorization_code`, `code`, `redirect_uri`, `client_id`,
optional `state` `[S]`. Refresh uses `grant_type=refresh_token`; token exchange
uses `urn:ietf:params:oauth:grant-type:token-exchange` `[S]`.
`OidcLoginTokenDataProxy` uses `appId`, `code`, `state`,
`access_token_manager_id` and cookie `PF` `[S]`.

**No `code_challenge`, `code_verifier` or `S256` was found in `com/accor`**
under targeted search `[S]`. `state` is round-tripped into the token request, but
client-side comparison was not observed; the server may bind it `[U]`.
`OidcRedirectUriHandlerActivity` is `exported=true` with `accor://login` and
blindly forwards intent data to `SocialOidcLoginActivity` `[S]`. That activity
only requires non-empty `code`/`state`; it does not check `getCallingPackage()`
`[S]`. This is an OAuth-code injection surface if a valid code/state pair can be
obtained `[I]`.

**Tokens `[S]`:** access token in an in-memory map with expiry
(`AccessTokenLocalDataSourceImpl`), not persisted. Refresh token stored as
`LoggedUserStoredData.AuthSession.encryptedRefreshToken` in DataStore;
`RefreshTokenRepositoryImpl` encrypts with `EncryptorDecryptor` (Tink AEAD,
keyset `master_keyset` in `master_keyset_pref_file`, master key URI
`android-keystore://accor_master_key`). Cookies use `SecureCookieStore` backed by
SharedPreferences. Refresh is proactive at `expires_in - 30 s` (configurable),
serialized by a mutex.

### 5.3 GraphQL BFF and loyalty

Apollo GraphQL (`com.accor.network.ApolloClientWrapper`) uses a remote-configured
endpoint `[S]`. Headers `[S]`: `Accept-Language`, `lang`, `app-id`,
`x-bff-client-id`, `app-version`, `country`, `apikey` (if configured),
`X-Target-Env` (only when env is not prod/mock), `Authorization: Bearer <token>`.

Recovered operations `[S]`: `getUserLoyaltyDetails` — `user.loyalty.balances.
rewardPoints.total`, `pointsExpiration`, `pointsConversion`, subscription cards,
loyalty card; `getUserLoyaltyCard` — `number`, `label`, `productTier`,
`expirationDate`, `type`, `isMeetingPlanner`, `backgroundImageUrl`, `qrCode`,
`qrCodeColor`; `CreateGoogleWalletPass` — `{ status jwt }`. Booking/stay requests
expose booking id/number, check-in date, hotel code, nights, loyalty program,
payment and profile blocks `[S]`.

Accor **does** expose ALL reward points, tier, card number and loyalty QR to the
client `[S]`; whether a non-official client can obtain a usable token is `[U]`.
`features/user/wallet` is payment-card storage (`add_wallet_card_*`);
`features/core/googlewallet` saves the loyalty card via
`createGoogleWalletPass` `[S]`. No Accor wallet room-key pass was found.

### 5.4 Stay export, digital key and protection

- Stay details export locally: `StayViewKt` uses `composeToPdfConverter`, then
  `StayViewModel.saveToDownloads` calls `DownloadsDataSourceImpl.
  savePdfToDownloads` `[S]`. The PDF contains stay details/PII; exact fields `[U]`.
- `accor://digitalkey/addReservation` is excluded from the generic parser and
  resolved through `DuveLinkRepositoryImpl` / `resolveDuveNavigationOrNull` `[S]`.
  Duve is an external hotel-guest/room-key partner; Accor puts no room key in its
  wallet `[S/I]`.
- `FLAG_SECURE` is set only in `PaymentActivity` `[S]`. Booking, stay and loyalty
  screens are not screenshot-protected `[S]`.
- `allowBackup=false`, empty data-extraction/full-backup rules, cleartext false
  `[S]`. `FileProvider` `com.accor.appli.hybrid.provider` is `exported=false` and
  exposes only `<cache-path name="shared_images" path="images/">` `[S]`.
- Application class is `com.pairip.application.Application`; PairIP license
  classes are present `[S]`. ThreatMetrix is remote-configured via
  `ThreatMetrixRepositoryImpl` `[S]`. No RootBeer/SafetyNet/Play Integrity check
  was found in `com/accor`; PairIP/ThreatMetrix are the integrity/risk layer `[S/I]`.

### 5.5 Deep links

Registered: `accor://`/`accorhotels://` hosts `benefits`, `home`, `search`,
`account`, `experiences`, `searchresults`, `partner`, `bookings`, `basket`,
`notificationcenter`, `rewardhub`, `wishlists`, plus
`accor://digitalkey/addReservation`; verified `https://accor.onelink.me` and
`https://ctxw2a.accor.com` `[S]`. `all.accor.com` hotel/booking/account URLs are
rewritten into `accor://...` routes `[S]`.

`accor://debugconnect?login=<urlencoded>&password=<urlencoded>` is parsed into
`QuickAuthentication(login, password)` in the release parser `[S]`. Whether the
dispatcher gates it to debug or only prefills a repair flow was not proven; do
not use it and treat it as a credential-in-URI risk `[I/U]`.
`accor://search/webview?url=` is host-checked against configured Batch/cookie
URLs before loading `[S]`.

## 6. Lufthansa ↔ Miles&More relationship

| Question | Finding |
|---|---|
| Is LH status/points a separate loyalty account? | No. LH reads M&M `membershipStatus`, `loyaltyCardNumber`, `mileageBalance`, `remainingEVoucher` `[S]`. |
| Does LH share tokens with the M&M app? | No evidence. LH uses OneID/TravelID; M&M uses its own OAuth client/redirect and Approov/DPoP `[S/I]`. |
| Which app is authoritative? | M&M. LH is a group-app consumer/display and can link a PNR/FQTV via `addFqtv` `[S/I]`. |
| Can TripDeck read both with one login? | No. Two distinct auth domains, clients and attestation postures `[S/I]`. |
| Are values identical at the same time? | Unknown; caching/refresh intervals differ and LH may show a group-app snapshot `[U]`. |

Model M&M status/points as a **Miles&More-sourced** read-only record and LH's copy
as a **display cache**. Never let an LH refresh overwrite a newer M&M balance, and
never present LH's `membershipStatus` as a second account `[I]`.

## 7. TripDeck integration matrix

Legend: RO read-only native; RW local write/import; DL official deep link/app
handoff; BLK blocked/do not attempt. Effort/risk are private-build estimates.

| Capability | Class | Path | Effort | Risk/gate |
|---|---|---|---|---|
| LH trip list / PNR metadata | RO | OneID + group-app/booking API | M | High: PKCE/DPoP/Approov, client+redirect `[U]` |
| LH boarding-pass HTML/PKPass/PDF | RO/DL | `BoardingPass` sync; official app for live use | M | High: server-issued bearer pass; no X4C; encrypt at rest |
| LH M&M status + mileage | RO | profile `membershipStatus`, `mileageBalance` | M | Medium-high: endpoint/consent `[U]` |
| LH add booking / link FQTV | DL/RW test | `AddBookingRequest(addFqtv)` | M | Very high: writes PNR/FQTV |
| LH check-in / seat / payment | DL | official app/web | L | Very high |
| MM status / points / statements | RO | `/user/v3`, `/mileagepool/v3`, statements | M-H | High: Approov+DPoP, client registration `[U]` |
| MM service-card QR | RO short-lived | `/v1/member/me/dscqrcodeimage` | M | High: bearer QR; never persist/publish |
| MM Google Wallet pass | DL | `/member/v3/me/googlewallet` JWT | S | Medium: bearer JWT |
| MM milesPay / DB banking | BLK/DL | `com.db.dbmobile` | — | Do not integrate balances/cards/Gini/cash barcodes |
| Accor ALL points/status/card | RO | GraphQL `getUserLoyaltyDetails`/`getUserLoyaltyCard` | M | Medium-high: no PKCE, exported redirect, PairIP/ThreatMetrix |
| Accor bookings / stay metadata | RO | GraphQL/REST booking+stay | M | Medium: PII |
| Accor stay PDF export | RW local | Compose-to-PDF + Downloads | S | Medium: PII, user-initiated only |
| Accor booking/cancel/payment | DL | official app/web | L | Very high |
| Accor digital key / Duve | DL | `accor://digitalkey/addReservation` | S | High: external partner, booking-bound |
| Cross-app deep-link router | RW | verified https links + custom schemes | S | Low-medium: validate allowlist |
| X4C itinerary/status/deadline | RW | bundle-v1 publisher | M | Medium: no secrets |
| X4C live pass/QR/token | BLK | never | — | Unacceptable exposure |
| Credential/attestation cloning | BLK | never | — | Non-exportable keys/server checks |

Priority: (1) deep-link router + local trip/stay metadata; (2) LH boarding-pass
metadata and encrypted offline cache; (3) Accor loyalty/booking read;
(4) M&M status/statement read only after an attestation spike; (5) writes last.

## 8. Unknowns requiring a sacrificial account

1. **LH OneID:** does the token endpoint accept a non-official redirect/client
   with DPoP from a differently signed app, or is the official client mandatory?
   Does `groupapplh` external routing work, and does `groupapp:` work at all?
2. **LH passes:** for a test PNR, what do `html`/`pkpass` contain, and is the PDF
   encrypted or plaintext in preferences? Are stale passes removed before/after
   the next sync?
3. **LH status:** exact profile endpoint, required M&M-link consent/scopes, and
   whether `mileageBalance` is live or a cached group-app snapshot.
4. **M&M attestation:** does Approov accept a private re-signed build, and are
   DPoP keys registered per app/device? Which `flutter_secure_storage` backend
   and alias are active on the target ROM?
5. **M&M loyalty:** does a test account expose `statuswrapper`, `/user/v3/me/all`
   and statements with the documented scopes, or is extra consent/step-up needed?
   Is the DSC QR static or rotating, and what is its lifetime?
6. **M&M banking boundary:** does loyalty-only login work without initializing the
   DB banking SDK/token, and does the SDK phone-home on launch?
7. **Accor OAuth:** does DaVinci accept a custom app with no PKCE, and is `state`
   validated client-side or only server-side? Can a delivered `accor://login`
   code be injected into a logged-out session?
8. **Accor API:** does the GraphQL BFF accept a custom `app-id`/
   `x-bff-client-id`/`apikey` with a test token, and are points/status/bookings
   returned? Does `accor://debugconnect` authenticate in the release build?
9. **Accor export/Duve:** which fields are in the stay PDF, and does
   `digitalkey/addReservation` leak booking identifiers to Duve/logs?
10. **Cross-app consistency:** compare LH `membershipStatus`/`mileageBalance` with
    M&M at the same timestamp on one account, including offline and after refresh.

## 9. Evidence index

**Lufthansa:** `AppApplication.java`; `login/profile/g.java`, `OneIdRedirectUriReceiverActivity.java`, `OAuthPkceMissingError.java`; `RefreshTokenResponse.java`; `defpackage/irm.java` (token keys), `d5r.java`, `KeyStoreEncryptor.java`, `KeyStoreHelper.java`; `core/database/AppDatabase.java`, `core/database/a.java`; `BoardingPassData.java`, `BoardingPassMetadata.java`, `BoardingPassPdfMetadata.java`, `defpackage/gwt.java`; `ProfileData.java`, `LoyaltyDetails.java`, `ProfileDataResponse.java`; `profile/serviceCard/*`, `GoogleWalletResponse.java`; `res/xml/{network_security_config,backup_descriptor,filepaths}.xml`, `res/values/strings.xml`.

**Miles&More:** `libapp.so` strings (`/oauth2/*`, scopes, `dpop+jwt`, `Approov-Token`, `flutter_secure_storage`, `/user/v3/*`, `/member/v3/*`, `/mileagepool/v3/*`, `/ui-services/*`, `getStatusInfoForCustomer`); `MainActivity.java`, `MyFlutterApplication.java`, `securitymask/*`, `DbMethodCallHandler.java`; `BuildConfig.java`; `res/xml/network_security_config.xml`, `res/values/strings.xml` (`bar_code_*`), `AndroidManifest.xml`.

**Accor:** `DavinciConfig.java`, `DavinciAuthorizeDataProxy.java`, `DavinciTokenDataProxy.java`, `DavinciRefreshTokenDataProxy.java`, `DavinciTokenExchangeDataProxy.java`, `OidcLoginTokenDataProxy.java`; `OidcRedirectUriHandlerActivity.java`, `SocialOidcLoginActivity.java`; `EncryptorDecryptorImpl.java`, `RefreshTokenRepositoryImpl.java`, `AccessTokenLocalDataSourceImpl` (as `a.java`), `LoggedUserStoredData.java`; `defpackage/{kg9,rf9,vc5}.java` (GraphQL); `com/accor/network/a.java` (BFF headers); `StayViewKt$StayView$5$1.java`, `DownloadsDataSourceImpl.java`; `domain/core/internal/deeplink/interactor/a.java`; `res/xml/network_security_config.xml`, `AndroidManifest.xml`.

**Bottom line:** use these apps as read-only metadata sources and official handoff targets. The only near-term native candidates are Accor loyalty/booking reads and LH trip/pass metadata; M&M needs an attestation spike first. Do not copy a pass, QR, wallet JWT, OAuth code, DPoP key or keystore-wrapped secret into TripDeck, and never publish any of them to X4C.
