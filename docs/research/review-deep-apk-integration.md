# TripDeck — deep APK integration review (DB Navigator / Rail Planner / BahnBonus)

**Scope:** static analysis of the user's installed APKs for a private, sideloaded
Android app. No account was logged in, no network request was made, and no live
ticket/voucher/personal record was opened. Class, method, path and field names
are reported; tokens, certificates, payloads and personal values are not.

**Confidence:** `[O]` observed statically in the pinned APK; `[I]` inferred from
code/platform behaviour; `[U]` untested, needs a controlled account/device.

**Artifacts:** DB Navigator `de.hafas.android.db` 26.23.2; Rail Planner
`org.eurail.railplanner` 54.11.0; BahnBonus `com.deutschebahn.bahnbonus`
3.9.0b2713381. Surveyed but not deeply decompiled: Lufthansa 9.650.2,
Miles&More 7.1.2, Accor 10.101.4. Alipay/WeChat were not present in
`x4c-apks/`, so they are not assessed.
## 1. Verdict

1. **DB Navigator is the hardest and least cloneable.** Ticket materialisation
   is a server-issued, device-bound Motics/ETIcore credential. A fresh custom
   enrollment is plausible `[I]`; copying `movas-DeviceId`, `deviceId` or a
   bearer token is insufficient because the server also challenges a
   non-exportable Android Keystore key and checks the certificate/attestation
   state `[O]`.
2. **Rail Planner is easier to read but its ticket images are bearer assets.**
   It creates a Cognito guest user whose username and password are a device ID
   derived from `Settings.Secure.ANDROID_ID`, exchanges that for a server
   `deviceKey`, registers it via `POST mobile/devices`, and sends the server key
   as `X-Device-ID` `[O]`. A differently signed TripDeck gets a different
   Android ID, so it can enroll a new device but cannot silently inherit a pass
   still bound to the official app `[I]`.
3. **BahnBonus is the best first native adapter.** Loyalty/benefits/voucher APIs
   are conventional HTTPS+JSON, OIDC is AppAuth/PKCE, and the Aztec voucher is
   a provider payload rendered locally with ZXing `[O]`. Caveats: app-specific
   OAuth client/redirect, plaintext `AuthState.json` in the official app `[O]`,
   and voucher codes are bearer redemption secrets.
4. **TripDeck should be a source/handoff and X4C publisher, not a
   reimplementation of issuer materialisation.** Use official deep links for DB
   tickets/booking/claims, Rail Planner activation/move, and BahnBonus
   redemption; use native reads only where a test account proves stability.
## 2. DB Navigator (`de.hafas.android.db` 26.23.2)

### 2.1 Roots and auth
| Root | Use |
|---|---|
| `https://app.services-bahn.de/` | main `db.vendo` mobile API (`dp0`, `oy3`) `[O]` |
| `https://cms.services-bahn.de/` | CMS teasers/traffic notifications (`oy3`, `qi2`, `x72`) `[O]` |
| `https://kiana.services-bahn.de/api/v2` | Kiana assistant/SSE (`oy3`, `fr7`) `[O]` |
| `https://accounts.bahn.de/` | Keycloak/OIDC (`dp0.k`, `dp0.p`) `[O]` |
| `https://api.motics.eticket-deutschland.de/v1sce/` | Motics production `[O]` |
| `https://api.etmo-test.incloud.de/v1sce/` | Motics test `[O]` |

Media types are `application/x.db.vendo.mob.<domain>.vN+json`.
`X-Client-Id: next-db-navigator` appears on the CMS traffic call `[O]`.
Anonymous order flows use `X-AddAnonToken` plus a short-lived access token
swapped by `n86` `[O]`.

`xx0.a()` builds the authorization URL `[O]`:

```
base https://accounts.bahn.de/auth/realms/db/protocol/openid-connect/
GET .../auth
 response_type=code; client_id=kf_mobile; code_challenge_method=S256
 prompt=login; scope=offline_access; corid=<id>; display=dark (optional)
 redirect_uri=dbnav://dbnavigator.bahn.de/login/success
 cancel_uri=dbnav://dbnavigator.bahn.de/login/back
```

`vof` has `POST .../token` (authorization_code, refresh_token) and
`POST .../logout`; `tx0` refreshes with `kf_mobile` `[O]`. `TokenResponseModel`
fields: `access_token`, `token_type`, `expires_in`, `refresh_token`,
`refresh_expires_in`, `scope` `[O]`.

Tokens: `k15` wraps `credentials.pref` in Jetpack Security
`EncryptedSharedPreferences`; keyset alias `android-keystore://kundeCredentials`;
AES256_SIV for keys and AES256_GCM for values (`aki.h`) `[O]`. `k36` is the
bearer interceptor and refreshes on 401; `n86` retries order-token 403s via
`manuellLaden` `[O]`.

### 2.2 Device identity
`movas-DeviceId` source is `defpackage.v02` case 28, called by `sl4.a()` `[O]`:
`Settings.Secure.ANDROID_ID` if non-blank; else `installationId` in
`SharedPreferences("com.deutschebahn.abolib.device_info")`; else a persisted
random UUID. `fpc.c/d` passes this opaque value as `movas-DeviceId` `[O for the
call, I for exact wiring]`; `s3` logs it as AboLib `deviceId` (AboLib 26.1.1,
apiVersion 12). Android ID is scoped to the signing key on modern Android, so a
separately signed TripDeck gets a different value `[I]`. A hard-coded copy is
obtainable only from official-app storage/root/instrumentation and does not
provide the official Keystore key `[O/I]`.

The `deviceId` header is the Motics/ETMO identity, passed to `lx0` as
`moticsDeviceId`; `fpc.c/d` treats it as opaque. Motics registration returns a
server `sceId`, stored as `<orgId>_id`; this is the likely value, but exact
argument wiring was not traced `[I]`.

### 2.3 Motics/ETMO attestation and certificate lifecycle
Classes: `de.incloud.etmo.api.Motics`, `MoticsFactory` (library `1.8.0.371190`),
`de.incloud.etmo.network.NetworkClient`, `RequestService`, `SceRequestBody`,
`qph`, `sth`, `k8h` `[O]`.

- Key: `qph` creates an EC P-256 key in AndroidKeyStore (`secp256r1`, purposes
  12, SHA-256). Alias is a random UUID (`sx4.i()`); a separate AES-256-GCM key
  alias `moticsAlias` encrypts stored state.
- Attestation: `qph.b(alias, challenge)` creates the key with
  `KeyGenParameterSpec.setAttestationChallenge`, reads the chain, parses
  Android key-attestation extension `1.3.6.1.4.1.11129.2.1.17`, and records
  `KeyInfo.getSecurityLevel()`.
- Challenge: `POST generateChallenge` with `{"scope":"ATTESTATION"}` returns
  `{"nonce":...}`.
- `POST deviceAttestationAndroid` body `SceRequestBody{payload,signature}`.
  Payload: `ownerId` (org `6260` in call sites), `attestationChain`,
  `alreadyRejected`, `sceAttestationData` (`osVersion`, `deviceModel`,
  `buildDisplay`), `timestamp`, optional `sceId`. Response: `httpStatusCode`,
  `sceId`. 403 = `DeviceRejected`; 406 = software-only Keystore security level.
- `POST requestCertificate` body: `ownerId`, optional `lifespan`
  (`SMALL`/`MEDIUM`/`HIGH`), `timestamp`, `sceId`; response `cert`, `notAfter`.
- `rotateKeysAsync` = challenge → new key → attest → swap alias → delete old;
  `resetAsync` = `revoke` `"all"` → clear state.
- Storage: `etmo_storage`; keys `last_used_env`, `<orgId>_id`,
  `<orgId>_certificate`, `<orgId>_certificate_expiration`,
  `<orgId>_currentKeyAlias`, `<orgId>_newKeyAlias`,
  `<orgId>_last_attestation_rejected`; values encrypted AES-GCM with
  `moticsAlias` (`sth`) `[O]`.
- Transport: production host has an OkHttp certificate pin; `User-Agent:
  SCE/<version>`; `Accept: application/json` `[O]`.
- Errors: `DeviceRejected`, `KeyStore`, `NotRegistered`,
  `CertificateNotAvailable`, `Busy`, `MigrationException`;
  `MobilePlusError` adds bridge/SDK/rendering/unsupported states `[O]`.

**Feasibility:** a private app can attempt a fresh enrollment (own package,
signing key, Keystore key, attestation challenge) `[I]`. Backend acceptance is
`[U]`; app/device policy may exist outside the visible payload. Even then, the
existing ticket is bound to the official device ID; materialisation reports
`ABWEICHENDE_DEVICEID` or `ANZAHL_UEBERSCHRITTEN` until a supported transfer is
done `[O/I]`. Copying the official `deviceId` does not copy the non-exportable
key; root/process extraction is not recommended.

### 2.4 Ticket materialisation and rendering
`lx0` `[O]`:

```
POST mob/auftrag/materialisieren/erstmaterialisierung
POST mob/auftrag/materialisieren/folgematerialisierung
POST mob/auftrag/token
POST mob/auftrag/upgradeAngebot
GET  mob/auftrag/{auftragsnummer}/kundenwunsch/{kundenwunschId}
PUT  mob/auftrag/{auftragsnummer}/ersatzueberweisung
GET  mob/aboVertragsstatus/{vertragsnummer}
POST mob/aboVertragsstatusAnonym
```

Headers `movas-DeviceId`, `deviceId`, `X-AddAnonToken`; type
`application/x.db.vendo.mob.auftraege.v11+json` `[O]`. Body
`TicketMaterialisierungsAnfrageModel{auftragsnummer,kundenwunschId,
leistungsbuendelId}`; response `AuftragsbezogeneReiseModel{katalog,
streckenzeitkarte,vertrag,reise,reisekette,autonomeReservierung}` `[O]`.

`ReiseInfosModel` carries `ticket` (`TicketModel`), `ticketStatus`,
`materialisierungsart`, `geraetebindungStatus`, `istVerknuepft`, `fgrInfo`,
`reisendenInformation`, `reservierungen`, `reiseDetails`, `verbindung`,
`verbundInformationen`, `kciTicketRefId` `[O]`. `Ticket` fields: `ticket`,
`mediaType`, `ticketSicherheit`, `ticketAnzeige`, `rawBarcode`;
`RawBarcode.Typ` is only `MobilePlus` `[O]`.

`GeraetebindungStatus` `[O]`: `KEINE_MATERIALISIERUNG_MOEGLICH`,
`KEIN_GERAETEBINDUNG`, `GLEICHE_DEVICEID`, `ERSTMATERIALISIERUNG_NOTWENDIG`,
`ABWEICHENDE_DEVICEID`, `ANZAHL_UEBERSCHRITTEN`.

Rendering path `[O]`: base64 `ticket` → signed ETIcore container →
`Motics.getEticoreCopyProtectionContainer(data, null, timeOffset)` (`et9`,
`fa1`) → parser `f70.a` → ARGB bitmap with PNG fallback (`i5`). Error text:
“The signed ETIcore container could not be rendered as an Aztec image.” ZXing
Aztec classes exist, but this is not evidence of local regeneration from
visible fields. `TicketSicherheit` has `showCounter`, `logo`, `anzeigeAb`,
`anzeigeBis`, `overlayDaten` (duration/text/counter type/format);
`TicketHeaderUiModel` has `targetBoottimeInMilliseconds` `[O]`. A timed
display/countdown is modeled; do not call it a TOTP rotating barcode without
runtime measurement.

**Consequence:** faithful display requires Motics/ETIcore materialisation and
device binding. Importing a user-selected PDF/static image is valid; re-encoding
fields into Aztec is not an issued credential `[O/I]`.

### 2.5 API map beyond materialisation
All relative to `app.services-bahn.de/` unless noted `[O]`:

```
GET  mob/reisenuebersicht                         GET  mob/kundenkonten/nutzungsbedingungen/status
GET  mob/auftrag/{nr}/kundenwunsch/{id}           POST mob/kundenkonten/{id}
POST mob/auftrag/{nr}/manuellLaden                POST mob/kundenkonten/nutzungsbedingungen/akzeptieren
POST mob/auftrag/{nr}/manuellLaden/nvs            POST mob/kundenkonten/{id}/newsletter/anmelden
POST mob/auftraege/manuellLaden/vertrag/{aboNr}   DELETE mob/kundenkonten/{id}/newsletter/abmelden
GET  mob/storno/auftrag/{nr}/kundenwunsch/{id}/optionen
POST mob/buchungen | abschliessen | abbrechen | umtausch | storno | anonym
GET/POST/PATCH/PUT mob/warenkorb...              POST/GET/PUT/DELETE mob/zahlungsmittel...
GET  mob/rechnungen/auftrag/{nr}                 GET  mob/rechnungen/auftrag/{nr}/buchungskundendaten
GET  mob/rechnungen/kundenprofil/{pid}/auftrag/{nr}/buchungskundendaten
PUT  mob/rechnungen/auftrag/{nr}/adresse
GET  mob/kundenkonten/{id}/bbStatus              GET  mob/kundenkonten/{id}/bbStatusMini
PUT/DELETE mob/kundenkonten/{id}/bbVerknuepfen   POST/DELETE mob/kundenkonten/{id}/bbTeilnahme
GET  mob/location/details/{haltId}               POST mob/location/search|nearby/bytypes|calculateroute
POST mob/bahnhofstafel/abfahrt|ankunft           GET  mob/zuglauf/{id}|echtzeitpositionen/{fahrtId}
POST mob/angebote/{fahrplan,recon,tagesbestpreis,umtausch,upgrade}
POST mob/trip/{recon,weitereabfahrten,rtdisruption/details}
POST mob/ueberwachung/reisedetails/{id}|auftrag/{nr}
POST mob/kci/...                                 GET  mob/kcistatus/...
GET  mob/konfiguration|stammdaten                POST mob/appversion/check
POST mob/devicetoken | PUT mob/devicetoken/delete
GET/PUT mob/streckenfavoriten                    GET/POST/DELETE mob/kundendatensatz/{id}/favoriten
GET  mob/emobilebahncards                        GET  mob/mehrfahrtenkarten
POST mob/errorreport | mob/datalake              POST self-impersonation/create-session-link (accounts host)
```

Account/profile is mostly `POST mob/kundenkonten/{id}` plus address, phone,
newsletter, payment-preference and permission subpaths in `w68`, `w9b`,
`yfh`, `d2c`, `o86` `[O]`. Booking, cart, payment, PayPal/3DS, KCI check-in and
seat change are state-changing/money flows and out of TripDeck scope.

### 2.6 Passenger rights, invoices, BahnBonus inside DB
- **FGR:** no passenger-rights API found. `FgrFormularActivity` is a
  form/WebView shell. Extras: `EXTRA_KUNDENWUNSCHID`, `EXTRA_AUFTRAGSNUMMER`,
  `EXTRA_MEHRFACHEINREICHUNG`, `EXTRA_POSITIONS_IDS`,
  `EXTRA_IS_MANUELL_GELADEN`, `EXTRA_NACHNAME`, `EXTRA_IS_BAHNCARD100` `[O]`.
  Deep link `dbnav://dbnavigator.bahn.de/fahrgastrechte`; web
  `www.bahn.de/link_fahrgastrechte` and
  `www.bahn.de/service/fahrplaene/fahrgastrechte` `[O]`. Bahnautomation stays
  the claim system of record.
- **Invoices:** `z9c` endpoints above. `RechnungModel.pdfDocument` is a string;
  `Rechnung` holds `byte[] pdf` and names it `DB Rechnung <nr>.pdf` `[O]`.
  Useful as claim evidence, but phone-only and encrypted.
- **BahnBonus:** `d81` status/link/participation endpoints above.
  `BahnBonusStatus` fields: `bahnCardNumber`, `activeBonusPoints`,
  `activeStatusPoints`, `bbLock`, `bbSubscription`, `statusLevel`
  (BAHNBONUS/SILBER/GOLD/PLATIN), `statusValidUntil` `[O]`.
- **PDF:** product-specific (`sendTicketViaMail`, `choosePdf`,
  `reiseketteTicketDetailsTicketsOnlyAsPdf`, “only be used as a PDF”); not a
  proven fallback for a bound BC100 `[O]`.

### 2.7 Storage, backup, export, deep links
- `allowBackup=false`; `fullBackupContent` and `dataExtractionRules` exclude all
  domains `[O]`. Observed DB names: `DBWallet.db`, `aboLib.db`, `RKStorage`;
  `DBWallet.db` is checked in `VendigatorApplication.e()`. Ticket entity/DAO
  names are obfuscated; no stable schema assumed `[O]`.
- `FileProvider` authorities `de.hafas.android.db.fileprovider` and
  `de.hafas.android.db.abolib.fileprovider` are `exported=false` with URI
  grants `[O]`. `AboLibFileProvider` handles Abo/PDF files. No generic
  `ACTION_SEND`/chooser path for an issued ticket was found `[O]`.
- Deep links/exported components `[O]`: `MainActivity` handles
  `dbnav://dbnavigator.bahn.de/start`, `/katalog/bahncard`,
  `/katalog/deutschlandticket`, `/profil/zahlungsmittel`,
  `/profil/zahlungsmittel/lastschriftaendern`, `/profil/persoenlichedaten`,
  `/profil/abos/verwaltung`, `/profil/bahnCard`, `/reisen/details`, plus scheme
  `dbnavigator`; `LoginOverlayActivity` handles
  `dbnav://dbnavigator.bahn.de/login` and action `de.hafas.android.db.START_LOGIN`;
  `FgrFormularActivity` handles `.../fahrgastrechte`; `AboDeeplinkActivity`
  handles `https://www.bahn.de/app/ticket` and `https://abo.bahn.de/app/ticket`;
  `DeepLinkActivity` handles `.../buchung/start`; `UniversalLinkBridgeActivity`
  handles `/link_auftragdetails`, `/buchung/kundenkonto/vorteile`,
  `/buchung/upgrade`, `/link_umgebung`; `QrCodeActivity` action
  `de.hafas.android.db.REISE_TEILEN_QR_CODE` (itinerary, not ticket) and
  `AddReiseToCalendarOverlayActivity` action
  `de.hafas.android.db.ADD_REISE_TO_CALENDAR`; return/OIDC/3DS/MSP links are
  `dbnav://dbnavigator.bahn.de/{login/success,login/back,emlogin/success,
  emlogin/back,msp/success|error|back,eos/success,threedsflow,
  payPalBillingAgreement/...}`.

### 2.8 Security/protection (DB)

- `FLAG_SECURE` (`8192`) is applied conditionally by `nn4.e(...)` depending on
  screen/security mode. `suppressScreenshots` (“Prevent screenshots”) exists;
  `SCREENSHOTS_ENABLED` defaults to `true` and is toggled by `w3e`/`p4e` `[O]`.
  Do not assume every ticket screen is protected; runtime is `[U]`.
- `com.riskident.device.models.Modified` exposes `isRootedTag`,
  `isRootedPackage`, `isRootedPath`, `isRootedExec`, `isUsingXposed`,
  `isEmulated` `[O]`; exact enforcement likely payment/3DS risk `[I]`.
- Motics uses Android Key Attestation + `KeyInfo` security level; no Play
  Integrity API use found `[O]`. Server-side rejection remains possible.
- TLS: system CAs only, no cleartext; Motics host has a pin; other hosts use
  normal validation `[O]`. Backup off; tokens and Motics state encrypted `[O]`.
- No DB ticket-code clipboard flow found `[O]`.
## 3. Rail Planner (`org.eurail.railplanner` 54.11.0)

### 3.1 Roots and endpoint map

Roots `[O]`: account `https://api.account.eurail.com/v1/`, pass
`https://api.mobilepass.eurail.com/v1/`, timetable
`https://api.timetable.eurail.com/v2/`, config
`https://config.mobilepass.eurail.com/`, Lambda
`https://3uiwjsimnh.execute-api.eu-central-1.amazonaws.com/Prod/`. AppSync/
GraphQL is also configured from `res/raw/aws_myaccount_config.json` `[O]`.

`PassApi` `[O]`:

```
GET    mobile/config
GET    mobile/passes/{passId}
GET    mobile/passes/{passId}/travels/{travelId}/barcode
GET    mobile/passes/{passId}/travels/{travelId}/securityImage
POST   mobile/passes/{passId}/activate
PATCH  mobile/passes/{passId}/activate
DELETE mobile/passes/{passId}/activate
POST   mobile/passes/{passId}/travels/activate
DELETE mobile/passes/{passId}/travels/{travelId}/activate
PATCH  mobile/passes/{passId}/inboundoutbound
DELETE mobile/passes/{passId}/inboundoutbound/{inboundOutboundId}
PATCH  mobile/passes/{passId}/travellers/{travellerId}
POST   mobile/passes/{passId}/redeem
PUT    mobile/passes/redeem
DELETE mobile/passes/{passId}/redeem
PATCH  mobile/passes
GET    mobile/devices/{deviceId}
POST   mobile/devices
```

Headers `[O]`: `Authorization: Bearer <Cognito ID token>` (the interceptor uses
`getIdToken()`, not access token); `X-Device-ID` on pass/config/device/EYCA;
barcode `X-Barcode-Token`/`X-Barcode-Version`; security image
`X-Security-Image-Token`/`X-Security-Image-Version`. Pass/activation calls also
carry `version` (optimistic concurrency) and `changePass`/`inboundoutbound`
flags where applicable `[O]`.

Other endpoints `[O]`: `AccountApi GET users/{userId}/sso`; `DeviceApi GET
https://3uiwjsimnh.../Prod/devicekey?deviceId=...`; `EycaApi POST/GET
mobile/eyca/cards/batch`; `PaperpassApi GET /Prod/paperpass`; `UploadApi POST
/Prod/paperpass-scanning`; `SharingApi` `/Prod/trip-import`, `/trip-export`,
`/journey-import`, `/journey-export`, `/trip/share/image.png`,
`/journey/share/image.png`; `ImageService GET @Url`.

### 3.2 Auth/device identity deep dive

`res/raw/aws_myaccount_config.json` `[O]`: hosted UI web domain
`login.account.eurail.com`; OAuth clients for `RailPlannerApp`/`DiscoverEU`
(`AppClientId` values withheld); redirect/sign-out `eurail://`; scopes `email`,
`openid`, `profile`; auth flow `USER_SRP_AUTH`; Cognito user/identity pools and
AppSync per brand.

`CredentialProvider`/`UserNameIdClientBase` `[O]`:
`UserNameIdClient` reads `Settings.Secure.ANDROID_ID`;
`UserNameIdClientBase.getName()` converts it to an uppercase UUID
(`UUID(long,long)` for hex, else `UUID.nameUUIDFromBytes`), falling back to the
Firebase user ID on zeros/errors. `CredentialProvider.getPassword()` returns
the same value as `getUsername()`, so the computed device ID is both the
Cognito guest username and password; `CognitoAuthenticator.currentUserDeviceId`
is set from it.

Registration chain `[O]`:
1. computed ID → `GET /Prod/devicekey?deviceId=<computed>` with bearer token →
   `GenerateDeviceResult.data.deviceKey`.
2. `DeviceModel(deviceKey, registered=false)` stored encrypted in `device.db`
   key `device_id_key` (`PaperDeviceStorage`).
3. `PassRemoteDataSource.getAuthMetadataOrError()` gets token + device, and if
   not registered does `POST mobile/devices` with
   `RegisterDeviceRequest{id=deviceKey, name=Build.MODEL, os="Android"}`.
4. `setDeviceRegistered(deviceKey)` sets `registered=true`.
5. Pass APIs receive `(token, deviceKey)` as `Authorization` + `X-Device-ID`.

`GET mobile/devices/{id}` returns
`DeviceInfo{cognitoId,deviceLink,id,lastOnline,name,os,registrationDate}` `[O]`.
`DeviceModel` is encrypted in PaperDB `device.db` using `PASS_ALIAS` `[O]`.

Token storage `[O]`: `AWSKeyValueStore` stores Cognito data in
`CognitoIdentityProviderCache`, AES-GCM-encrypted with an AndroidKeyStore key
(alias derived from prefs name + `.aesKeyStoreAlias`) and a separate
`.encryptionkey` preference. `SecurePreferencesManager` (`SECURE_PREFERENCES`)
stores a random AES key and encrypted credentials; `SecureCredentialSaverUsecase`
stores credential JSON encrypted with `AlternateAesPassCipher`. `KeyGuardManager`
stores `session_date`; a session is valid 5 minutes and can require device auth
before ticket display.

**Feasibility:** a differently signed app gets a different Android ID →
different computed guest identity → fresh server `deviceKey` `[I]`. It can
register its own device and read passes moved/redeemed to it; it cannot read a
pass still bound to the official app. Copying the computed ID is insufficient:
the server key is stored encrypted and the pass is bound to it `[O/I]`. Moving a
pass is the official QR/GraphQL flow (`MovePassRepository`,
`MoveTripToDeviceMutation`), limited and state-changing; deep-link rather than
automate in Phase 1 `[I]`.

### 3.3 Ticket image pipeline, storage, protection

The app does not encode the inspection barcode from itinerary text `[O]`.
`ImageRequestBuilderUseCase` builds `ReqTicketImage(imageType,passId,travelId,
token,version,isCheckedIn,hasTravels,date)` for barcode and security image;
downloads via `PassApi`/`ImageService`; stores `DataImageModel{passId,travelId,
version,base64Image}` in encrypted PaperDB `barcode_image.db` and
`security_image.db`; keys are `<passId>#<travelId>#<version>`, encrypted with
`PASS_ALIAS` `[O]`.

`TicketData` fields `[O]`: `pass`, `trip`, `ticket`, `passName`, `passNumber`,
`travellerName`, `dateOfBirth`, `residence`, `passportId`, `activatedOn`,
`validOn`, `passClass`, `isPassModified`, `tourPass`, `ad75`,
`inboundOutboundChoice`, `isTicketExpiredAnd48HoursPassed`, `selectedDate`,
`lastOnlineDate`, `securityImageModel`, `barcodeImageModel`, `legs`, `state`
(`READY`, `NO_JOURNEY`, `MISSING_IMAGE`, `NO_CONNECTION`). These are PII; never
log/publish them.

`PassState`: `REDEEMED`, `ACTIVATED`, `EXPIRED`, `BLOCKED`, `NOT_ACTIVATED`,
`DELETED`, `ACTIVATION_NOT_POSSIBLE`, `INACTIVE` `[O]`. `Ticket`/`Travel`
include `id`, `type`, `date`, `travellingClass`, `activatedOn`,
`travelVersion` (`barcodeToken`, `barcodeVersion`, `securityImageToken`,
`securityImageVersion`), `countries`, `inboundOutboundId` `[O]`.
`ConfigParams` exposes `maximumHoursOfflineFlexiPass`,
`maximumHoursOfflineContinuousPass`, notification variants,
`daysShowingExpiredPassBarcode`, `androidOnlineTimetableEnabled` `[O]`.

`TicketActivity` toggles `FLAG_SECURE` (`8192`) from
`TicketUIState.screenshotsBlocked`; there is an “Allow screenshot” menu and the
overlay string “This screenshot can't be used for travel” `[O]`. `KeyGuardManager`
can require device auth (5-minute session) `[O]`. Offline refresh/validity is
server-config-driven; the UI shows `lastOnlineDate` `[O]`.

`allowBackup=true`, but backup rules include only `connect.db` (+WAL/SHM) and
`datastore/connect_prefs.preferences_pb`; `pass.db`, `device.db`,
`barcode_image.db`, `security_image.db`, `device_info.db`, `dynamicpass.db`,
`eyca_cards.db` are excluded `[O]`. `FileProvider`
`org.eurail.railplanner.fileprovider` is `exported=false`; paths include
`cache/export`, `cache/ticket`, `files/logger` `[O]`. Deep links `[O]`:
`https://eurailapp.com/redeempass`, `/share`,
`/vintage/rpa-reservations`; hosted-UI callback scheme `eurail`; exported
`BootReceiver` and trip widget.

`usesCleartextTraffic=true` and the network config only has debug user-CA
overrides; production URLs are HTTPS, but the global cleartext allowance is a
weakness `[O]`. No custom `CertificatePinner` was found `[O]`. Root check is used
in device-ID diagnostics/Crashlytics, not a hard block `[O]`; no Play Integrity
`[O]`. No ticket-code clipboard flow found `[O]`.
## 4. BahnBonus (`com.deutschebahn.bahnbonus` 3.9.0b2713381)

### 4.1 Roots and API map

BuildConfig roots `[O]`:

```
https://apis.deutschebahn.com/db/apis/bahnbonus/loyalty-service/
https://apis.deutschebahn.com/db/apis/bahnbonus/benefits-service/
https://apis.deutschebahn.com/db/apis/bahnbonus/rewards-service/v1/
https://apis.deutschebahn.com/db/apis/bahnbonus/self-service/
https://apis.deutschebahn.com/db/apis/bahnbonus/message-service/v1/
https://apis.deutschebahn.com/db/apis/bahnbonus/content-service/v1/
https://apis.deutschebahn.com/db/apis/bahnbonus/modular-page-service/
https://apis.deutschebahn.com/db/apis/bahnbonus/co2-service/v1/
```

Endpoints `[O]`:

```
Loyalty:   GET v3/customer/loyalty; GET v3/customer/transactions?type&after&before;
           GET v2/customer/cards?type; GET v2/program-infos
Benefits:  GET v1/status-benefits?partner=Deutsche Bahn;
           GET v1/status-benefits/{id}; GET v1/digital-vouchers;
           GET v2/benefits/{id}; PUT v1/pocResponse;
           GET v1/swap-offers; POST v1/swap-offers/{offerId}/redemptions
Partner:   GET v1/categories; GET v1/partners; GET v1/partners/{id};
           GET v1/partners/{id}/status-benefits; GET v2/partners/{id}/benefits
Rewards:   GET category-tree; GET category/list/{id}; GET product/detail/{id};
           GET cart/view; POST cart/add|cart/update|cart/remove|product/order|order/place
SelfSvc:   GET v1/customerdata; GET v1/customerdata/customerStatus;
           GET/PUT v2/customerdata/emailmarketing; GET v1/forms/app-feedback;
           POST v1/forms/app-feedback/submissions; POST v1/forms/{formId}/submissions
Content:   GET texts; GET feature-toggles
Message:   GET messages; GET messages/{id}; GET user-notifications/{page};
           GET/PUT registrations; DELETE registrations/{deviceToken}
Pages:     GET v2/pages/{pageName}; GET v1/public/pages/{pageName}
CO2:       GET statistics|explanations/{topic}|trainrides|co2-challenges;
           GET co2-challenges/{id}; POST co2-challenges/{id}/registrations;
           POST co2-challenges/{id}/claim-reward
Auth:      GET .well-known/openid-configuration; POST protocol/openid-connect/logout
Imperson.: POST self-impersonation/create-session-link
```

### 4.2 OIDC/auth and token storage

BuildConfig `[O]`: redirect `bahnbonus://authentication/redirect`; scopes
`openid`, `offline_access`, `self-impersonation`; client ID `fe_bb_app` (public
OAuth client identifier, not a secret). `defpackage.fw` builds the request:
`code`, PKCE S256 (64-byte verifier, SHA-256 challenge), 16-byte state, 16-byte
nonce, optional login hint, custom tabs `[O]`. `SessionProvider` fetches
discovery through `OpenIdConfiguration`; the Retrofit base is `BuildConfig.b`
(`content-service/v1/`), so the observed request is that base +
`.well-known/openid-configuration`. Whether it proxies the IdP is `[U]`; the
returned `issuer` is stored/used `[O]`.

Token storage is the weak point `[O]`: `AuthStateStorage` extends
`BaseSecureFileWriter<AuthState>` and writes `AuthState.json` with
`context.openFileOutput(name, 0)`. The writer does no encryption; AppAuth
`AuthState` contains access/refresh/ID tokens. `PendingRevokeStorage` writes
`PendingRevokeRefreshToken.jwt` the same way. No `EncryptedSharedPreferences`/
`MasterKey` use was found. `AccessTokenRefreshInterceptor` refreshes via AppAuth
and attaches the bearer; logout uses `OpenIdEndSessionInterface` and revokes the
refresh token. `self-impersonation/create-session-link` is web/partner handoff,
not device attestation.

**Feasibility:** a read-only adapter can use the same provider/client/redirect.
IdP acceptance of a different package/signing certificate is `[U]`; a custom
client is preferable but may not exist. Copying the official client/redirect is
fragile and can look like impersonation; test with a controlled account. Store
tokens encrypted and exclude them from backup.

### 4.3 Loyalty/status and voucher models

`LoyaltyStatus` `[O]`: `level`, `expirationDate`, `points`, `advisedPoints`,
`expiringPoints`. `Loyalty`: `accountNumber`, `status`, `bonus`, `pvNumber`.
`Cards.items`; card details `type`, `ownerName`, `cardNumber`,
`validityStartDate`, `validityEndDate` `[O]`. DB Navigator’s copy uses
`bahnCardNumber`, `activeBonusPoints`, `activeStatusPoints`, `bbLock`,
`bbSubscription`, `statusLevel`, `statusValidUntil` `[O]`.

Room cache `[O]`: `BahnBonusDb` tables include `LoyaltyStatusEntity`,
`LoyaltyBonusEntity`, `CustomerDataObject`, `CardDetailsDataObject`,
`StatusBenefitEntity`, `DigitalVoucherEntity`, CO2 entities. Voucher entity
stores the full serialized `DigitalVoucherDataObject` in a `vouchers` TEXT
column `[O]`.

`DigitalVoucher` fields `[O]`: `id`, `title`, `teaserTitle`, `vouchers`,
`iconIdentifier`, `text`, `partnerLogoUrl`, `additionalInformations`.
`Voucher`: `id`, `redeemed`, `expirationDate`, `invalidUntil`, `activeUntil`,
`components`. `VoucherComponent`: `type`, `alphanumericCode`, `aztecCode`,
`information`, `action`, `bahncard100`, `iconIdentifier`. `AztecCode`:
`payload`, `displayIdentifier`, `layers`, `errorCorrection`.
`VoucherComponentType`: `accountNumber`, `alphanumericCode`, `aztecCode`,
`information`, `action`, `bahncard100`, `unknown` `[O]`.

### 4.4 Aztec rendering, brightness, screenshots, clipboard

`AztecCodeKt` renders `payload` with ZXing `Encoder.encode` `[O]`: charset
`ISO-8859-1` (`EncodeHintType.CHARACTER_SET`), error correction default `33`
(`ERROR_CORRECTION`), layers default `0` (`AZTEC_LAYERS`), then scales the
`BitMatrix` to a bitmap. `AztecCodeViewState` variants: `Content(payload,
layers, errorCorrection, activeUntil, displayIdentifier, contentDescription)`,
`Redemption`, `Cancellation`, `InvalidUntil` `[O]`.

`BrightnessManager` sets `screenBrightness=1.0f` for 10 seconds and restores the
previous value `[O]`. On X4C (no frontlight) this is unusable; optical contrast
must be physically tested `[U]`.

`ActivityExtensionsKt.a(window)` adds `FLAG_SECURE` (`8192`) when
`BahnBonusApp.Companion.c()` is true; `c()` is effectively always true for
`prod` (`"prod".startsWith("prod")`) `[O]`. It is called by voucher details and
digital card routes `[O]`. Clipboard copy exists for voucher/card codes
(`DigitalVoucherPagerKt`, `BenefitDetailsScreenKt`, `DigitalCardScreenKt`,
`UriOpener`) `[O]`. Treat any shown/copied code as a live secret.

`allowBackup=true` but `fullBackupContent="false"` and no
`dataExtractionRules`; effectively no full auto-backup, but verify on API 31+
`[O/U]`. Token files are plaintext in app-private storage `[O]`. Deep links
`[O]`: scheme `bahnbonus` (any host); `https://bahnbonus-praemienwelt.de/
product|category`; `https://website.qa.g160.coloyal.pro/product|category`;
`https://bahnbonus.bahncard.de/bahnbonusapp`. The manifest OIDC receiver uses
scheme `com.deutschebahn.bahnbonus`, while BuildConfig uses
`bahnbonus://authentication/redirect`; both are observed and must be tested
together `[O/U]`. No FileProvider, wallet/pkpass export or generic voucher share
found `[O]`. Network config trusts system+user CAs and disallows cleartext; no
pinning/Play Integrity/root check found `[O]`.
## 5. Additional travel APKs (survey)

| App | Version | Backup | Observed integration note |
|---|---|---|---|
| Lufthansa `com.lufthansa.android.lufthansa` | 9.650.2 | false | TravelID OIDC base `api.travelid.lufthansa.com/oauth2/`; callback `com.lufthansa.groupapp://loginreturn`, scheme `groupapplh`; hosts `api.oip.lh.com`, `api.shop.lufthansa.com`, `pay.lufthansa.com`, `www.lufthansa.com`; boarding/lounge content. Official handoff `[O/survey]`. |
| Miles&More `com.plannet.milesandmoreapp` | 7.1.2 | false | Flutter; AppAuth; deep links `milesandmore://x-callback-url`, `com.milesandmore.app`; `app.milesandmore.com/milesPay`; loyalty/card/payment integrations. Official handoff `[O/survey]`. |
| Accor `com.accor.appli.hybrid` | 10.101.4 | false | Hybrid; `authentication.accorhotels.com`, `api.accor.com`, `s-api.accor.com`; schemes `accor`/`accorhotels` with hosts `benefits`, `home`, `search`, `account`, `bookings`, `basket`, `rewardhub`, `wishlists`. Official handoff `[O/survey]`. |

Alipay/WeChat artifacts were absent from the supplied directory; no assessment.
## 6. Security comparison

| Control | DB | Rail Planner | BahnBonus |
|---|---|---|---|
| Backup | off + all excluded `[O]` | include-only `connect.db`/prefs `[O]` | `allowBackup=true`, `fullBackupContent=false` `[O]` |
| Screenshot | conditional `FLAG_SECURE` + setting `[O]` | `FLAG_SECURE` on TicketActivity + allow menu `[O]` | `FLAG_SECURE` on voucher/digital card, always in prod `[O]` |
| Keyguard | not found `[O]` | 5-minute session `[O]` | not found `[O]` |
| Root/emulator | RiskIdent model `[O]` | root in ID diagnostics only `[O]` | none found `[O]` |
| Play Integrity | none `[O]` | none `[O]` | none `[O]` |
| Key attestation | Motics Android Key Attestation `[O]` | none `[O]` | none `[O]` |
| Pinning | Motics host only `[O]` | none found `[O]` | none found `[O]` |
| Token storage | encrypted `credentials.pref` `[O]` | Keystore-encrypted AWS/Cognito cache + creds `[O]` | plaintext `AuthState.json`/JWT `[O]` |
| Cleartext | disallowed `[O]` | allowed globally; URLs HTTPS `[O]` | disallowed; user CAs trusted `[O]` |
## 7. TripDeck integration matrix

Legend: RO native read-only; RW native write candidate; DL official deep link;
BLK unknown/blocked. Effort/risk are private-build estimates.

| Capability | Class | Path | Effort | Risk/gate |
|---|---|---|---|---|
| Local trips/docs/claims | RW | TripDeck Room + Bahnautomation API | M | Low |
| BahnBonus status/points/transactions | RO | OIDC + loyalty read | M | Medium: client/redirect `[U]` |
| BahnBonus voucher list + Aztec | RO | benefits + ZXing, short reveal | M | High: bearer asset, no persistence |
| BahnBonus redeem/cart/rewards | DL | official app/web | L | High: state/money/points |
| Rail Planner pass/ticket metadata | RO | Cognito + devicekey/devices + pass read | M–H | High: device registration/PII |
| Rail Planner barcode/security image | RO | token endpoints, encrypted cache | M–H | High: bearer image, online rule |
| Rail Planner activation/traveller edits | DL | official app; RW only on test pass | M | Very high: validity/law |
| Rail Planner move/redeem pass | DL | official QR/GraphQL | L | Very high: one-move limit |
| DB profile/BahnBonus status | RO | Keycloak + account/BahnBonus | M | Medium |
| DB journey/order status | RO | `reisenuebersicht` + `lx0.g` | M | Medium: device headers `[U]` |
| DB invoice PDF | RO | `mob/rechnungen/auftrag/{nr}` | M | Medium: personal data |
| DB PDF/static ticket import | RW | file picker/local asset | S | Low–medium |
| DB ticket materialisation/ETIcore | BLK | official fallback; Motics spike | H | Blocked until enrollment/transfer proven `[U]` |
| DB booking/payment/cancel/seat | DL | official app/web | L | Very high |
| DB FGR claim | DL | FGR deep link/Bahnautomation | S | High: do not duplicate logic |
| LH/Miles&More/Accor | DL | official app/import | L | High/unknown |
| X4C itinerary/status/deadline | RW | bundle-v1 publisher | M | Medium: no secrets |
| X4C live ticket/voucher | BLK | never | — | Unacceptable exposure |
| Device/attestation cloning | BLK | not recommended | — | Key non-exportability/server checks |

Priority: (1) TripDeck core + Bahnautomation + deep-link router; (2) BahnBonus
read/voucher display; (3) DB profile/journey/invoice read; (4) Rail Planner read
on a test pass; (5) DB Motics spike only as a separate transfer experiment;
(6) writes last, one family at a time.
## 8. Bahnautomation implications

- **DB claims:** form shell, not API. Deep-link
  `dbnav://dbnavigator.bahn.de/fahrgastrechte` with order/customer-wish extras,
  or use the official web form. Do not automate FGR submission from TripDeck.
- **DB invoices/receipts:** `mob/rechnungen/auftrag/{nr}` returns a PDF; useful
  evidence, but personal data. Phone-only and encrypted; never X4C.
- **DB order metadata:** `reisenuebersicht` and `lx0.g` can seed a
  Bahnautomation journey; let Bahnautomation compute eligibility/deadlines.
- **DB payments:** cart/payment/3DS/PayPal are out of scope.
- **Rail Planner:** pass activation/move is a travel-document mutation, not a
  claim; keep official until idempotency is proven.
- **BahnBonus:** status/expiry can be shown; voucher redemption is a bearer
  state change, not a claim. Never mark redeemed from a screenshot/success alone.
## 9. Evidence index

**DB Navigator (observed unless marked):**
`defpackage/lx0.java`, `d99.java`, `j6d.java`, `w68.java`, `z9c.java`,
`d81.java`; `d99` manual load; `v02` case 28 + `sl4` (movas ID); `fpc`
(materialisation calls); `s3` (AboLib banner); `xx0`/`vof`/`tx0`/`dp0` (OIDC);
`aki`/`k15` (`credentials.pref`/`kundeCredentials`); `k36`/`n86` (bearer/anonymous
retry); `de/incloud/etmo/api/Motics.java`, `MoticsFactory.java`,
`network/NetworkClient.java`, `RequestService.java`, `SceRequestBody.java`;
`qph` (EC key/attestation), `sth` (`etmo_storage`), `k8h`
(`getEticoreCopyProtectionContainer`), `i5`/`f70`/`fa1`/`et9` (ETIcore→Aztec);
`Ticket.java`, `TicketSicherheit.java`, `TicketAnzeige.java`, `RawBarcode.java`,
`GeraetebindungStatus.java`; `ReiseInfosModel.java`,
`TicketMaterialisierungsAnfrageModel.java`, `AuftragsbezogeneReiseModel.java`;
`FgrFormularActivity.java`; `Rechnung.java`, `RechnungModel.java`;
`VendigatorApplication.java`; `nn4.java` (FLAG_SECURE); `hvd`/`w3e`/`p4e`/`q4e`
(screenshot setting); `com/riskident/device/models/Modified.java`;
`apktool/AndroidManifest.xml`, `res/xml/network_security_config.xml`,
`res/values/strings.xml`.
Inferred/untested: Motics `deviceId`=`sceId` `[I]`; fresh enrollment accepted
`[I/U]`; screenshot coverage and transfer limits `[U]`.

**Rail Planner:** `PassApi`, `AccountApi`, `DeviceApi`, `EycaApi`,
`ImageService`; `PassRemoteDataSource` (`getAuthMetadataOrError`,
`getTicketImage`), `DeviceRemoteDataSource`; `DeviceRepository`,
`PaperDeviceStorage`, `BaseImageStorage`, `PaperPassStorage`;
`security/AesPassCipher`, `AesEncryptor`, `AesDecryptor`,
`AlternateAesPassCipher` (`PASS_ALIAS`); `CredentialProvider`,
`UserNameIdClientBase`, `UserNameIdClient`, `CognitoAuthenticator`,
`MyAccountCognitoAuthenticator`, `GuestCognitoAuthenticator`;
`AWSKeyValueStore`, `KeyProvider23`; `SecurePreferencesManager`,
`SecureCredentialSaverUsecase`; `ConnectAuthInterceptor`;
`RegisterDeviceRequest`, `GenerateDeviceResult`, `DeviceInfo`; `Pass`, `Ticket`,
`Travel`, `TravelVersion`, `ImageInfo`, `PassState`; `TicketData`,
`TicketUIState`, `TicketActivity`, `ImageRequestBuilderUseCase`,
`ReqTicketImage`; `KeyGuardManager`; `MovePassRepository`;
`res/raw/aws_myaccount_config.json`; manifest/backup/network XML; strings.
Inferred/untested: different signing key ⇒ new identity `[I]`; custom
registration/pass move acceptance `[U]`; offline timing `[U]`.

**BahnBonus:** `BuildConfig`; `SessionStateMachine`,
`UserStartsBrowserForLoginState`, `defpackage/fw`; `SessionProvider`,
`AuthStateStorage`, `BaseSecureFileWriter`, `PendingRevokeStorage`;
`AccessTokenRefreshInterceptor`; `LoyaltyService`, `BenefitsService`,
`PartnerService`, `RewardsService`, `SelfService`, `MessageService`,
`ModularPageService`, `Co2Service`, `OpenIdConfiguration`,
`OpenIdEndSessionInterface`, `ImpersonationService`; `LoyaltyStatus`, `Loyalty`,
`Cards`; `DigitalVoucher`, `Voucher`, `VoucherComponent`, `AztecCode`,
`VoucherComponentType`, `DigitalVoucherDataObject`,
`VoucherComponentDataObject`; `AztecCodeKt`, `AztecCodeViewState`,
`BrightnessManager`, `DigitalVoucherDetailsViewModel`; `ActivityExtensionsKt`;
`BahnBonusDb_Impl`, `DigitalVoucherEntity`; `DigitalVoucherPagerKt`,
`BenefitDetailsScreenKt`, `DigitalCardScreenKt`; manifest/network XML; strings.
Inferred/untested: discovery proxy path `[I/U]`; custom client acceptance `[U]`;
voucher lifetime/rotation `[U]`.

**Additional:** Lufthansa manifest/strings (TravelID OAuth, callback, hosts);
Miles&More manifest/strings (Flutter, AppAuth, deep links, milesPay); Accor
manifest/strings (hybrid, auth/api hosts, deep-link hosts). Survey only.
## 10. Test gates before writes

1. DB: does `deviceAttestationAndroid` accept a fresh private-app P-256 key, and
   does `requestCertificate`/materialisation accept the new `sceId`? Use a
   throwaway ticket, never live travel `[U]`.
2. DB: exact transfer semantics for `ERSTMATERIALISIERUNG_NOTWENDIG` /
   `ABWEICHENDE_DEVICEID` / monthly limit; do not assume header copying `[U]`.
3. Rail Planner: does `devicekey`/`mobile/devices` accept a custom app, and can
   a test pass be moved once? Verify `X-Device-ID`, image tokens, offline refresh
   `[U]`.
4. BahnBonus: does the IdP accept the official client/redirect from a different
   signing cert, or is a separate client available? Verify refresh/revoke/logout
   and voucher state `[U]`.
5. Verify actual `FLAG_SECURE`/keyguard/clipboard behavior on the target ROM and
   scan the Aztec from the X4C panel in real light `[U]`.

**Bottom line:** build TripDeck around local trips, Bahnautomation claims,
official-app deep links and read-only BahnBonus/DB metadata. Treat DB ticket
materialisation and Rail Planner pass mutation as gated experiments, not core
features. Never publish live tickets, voucher codes, tokens, device
certificates or personal data to the X4C.
