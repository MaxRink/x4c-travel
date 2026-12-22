# DB Navigator — static app report

**Artifact:** `de.hafas.android.db`, versionName `26.23.2`,
versionCode `240000920`, minSdk 32 / targetSdk 36. base.apk SHA-256
`286ccee8d6d7273173c5bc9b443dea703b2b8189a0415fefd41e1256fa2d8030`.
Split set includes arm64-v8a, `de`, and xxhdpi.

**Method:** static inspection only of the user's installed APK: JADX
decompilation, apktool resources/manifest, `apkanalyzer` summary/manifest.
No account login, no network request, no live ticket, no personal data was
opened. This report names classes/fields and user-visible strings; it does not
reproduce payloads, keys, tokens or decompiled code.

## 1. What the app contains

DB Navigator is a large Android/Kotlin app built around the `db.vendo` HAFAS
navigation codebase. Relevant components:

- `db.vendo.android.vendigator.domain.app.model.reise.Ticket` and
  `TicketModel`: ticket data model.
- `db.vendo.android.vendigator.domain.app.model.reise.TicketSicherheit` and
  `TicketAnzeige`: display/security window and validity/order metadata.
- `db.vendo.android.vendigator.domain.app.model.reise.RawBarcode`:
  `Typ.MobilePlus`.
- `db.vendo.android.vendigator.domain.app.model.reise.GeraetebindungStatus`:
  device-binding states.
- `com.deutschebahn.abolib.*`: ABO/ticket library, including
  `model.mobileplus.MobilePlusError`.
- `de.incloud.etmo.api.Motics`: Motics/ETIcore certificate and signature
  interface (`register`, `requestCertificate`, `signData`,
  `getEticoreCopyProtectionContainer`).
- `com.google.zxing` + `com.google.mlkit.vision.barcode`: barcode
  generation/scanning dependencies (ZXing `AztecWriter`/encoder is present).
- Keycloak/OIDC entry point `https://accounts.bahn.de/auth/realms/db/`.
- Tracked URLs including `https://app.services-bahn.de/`,
  `https://cms.services-bahn.de/`, `https://kiana.services-bahn.de/api/v2`,
  `https://www.bahn.de/app/ticket`, `https://www.bahn.de/app/cancel`,
  `https://www.bahn.de/link_fahrgastrechte`, and
  `https://api.motics.eticket-deutschland.de/v1sce/` (production Motics
  service; a test host is also present).

## 2. Ticket model and display

`Ticket` has five fields:

| Field | Static observation |
| --- | --- |
| `ticket` | Base64-encoded payload decoded by the app before display. |
| `mediaType` | Delivery/media type; not a simple “always PDF” flag. |
| `ticketSicherheit` | Optional display-security metadata. |
| `ticketAnzeige` | Validity start, order number, validity text, association. |
| `rawBarcode` | Optional raw barcode with `Typ.MobilePlus`. |

`TicketSicherheit` exposes `showCounter`, `logo`, `anzeigeAb`, `anzeigeBis`
and `overlayDaten`. `OverlayDaten` has `anzeigeDauer`, `text`,
`zaehlerArt` (`up`/`down`) and `zaehlerFormat` (`sss`). `TicketHeaderUiModel`
also carries `targetBoottimeInMilliseconds`, an animated logo/type and the
overlay. The decompiled presentation code computes a countdown/target time
from the booking/activation time and the window. **Observed:** a timed
display/countdown and optional animated logo are modeled. **Not observed:** a
fixed rotating-barcode interval, or proof that every BC100 uses that path.
Do not describe this as a TOTP-style rotating barcode without runtime
measurement.

## 3. Ticket rendering paths (do not conflate them)

Static inspection found more than one presentation path, and the branch that
chooses one is not fully traced:

1. **Ticket document/HTML path:** `ticket` is a base64 string decoded into an
   HTML/MIME display model (`cgf`), suitable for a document preview.
2. **MobilePlus local Aztec path:** `rawBarcode` is typed `MobilePlus`;
   code in `uqi`/`cgf` processes the payload and builds an Aztec bitmatrix
   locally, then converts it to a bitmap. This is not necessarily the same
   object as the signed ETIcore path.
3. **Motics/ETIcore path:** `de.incloud.etmo.api.Motics` exposes certificate
   lifecycle, `signData` and `getEticoreCopyProtectionContainer`;
   `MobilePlusError` distinguishes missing bridge, certificate/registration
   failure, SDK/operation failure and rendering failure. One decompiled path
   reports “The signed ETIcore container could not be rendered as an Aztec
   image.” A PNG fallback is present.

The exact UI branch selecting HTML vs MobilePlus vs Motics for a given DB
product is **unknown** without runtime observation. Do not assume every
ticket is a signed container, or that a `MobilePlus` payload can be copied
and re-encoded as an equivalent credential. A custom app would need to
reproduce the correct branch, the server materialization and the relevant
binding checks.

### 3.1 Concrete materialization/API surface

The following classes/paths were observed statically:

- Base host used by the Retrofit builder: `https://app.services-bahn.de/`.
- `defpackage.lx0` (Retrofit interface) has:
  - `POST mob/auftrag/materialisieren/erstmaterialisierung`
  - `POST mob/auftrag/materialisieren/folgematerialisierung`
  - `GET mob/auftrag/{auftragsnummer}/kundenwunsch/{kundenwunschId}`
  - `POST mob/auftrag/token`
  - `POST mob/auftrag/{auftragsnummer}/manuellLaden`
  - `POST mob/auftraege/manuellLaden/vertrag/{aboVertragsnummer}`
- Content/accept type: `application/x.db.vendo.mob.auftraege.v11+json`.
- Headers on materialization: `movas-DeviceId`, `deviceId` (Motics device
  identity), `X-AddAnonToken` (customer-wish identifier).
- `de.incloud.etmo.network.ApiEndpoints`:
  `generateChallenge`, `deviceAttestationAndroid`, `requestCertificate`,
  `revoke`. `movas-DeviceId` is `Settings.Secure.ANDROID_ID` or a random UUID
  persisted as `installationId`; the separate Motics `deviceId` generator is
  **not traced** and must not be assumed equal.
- OIDC: issuer `https://accounts.bahn.de/auth/realms/db/`, client `kf_mobile`,
  PKCE S256, redirect `dbnav://dbnavigator.bahn.de/login/success`, scope
  `offline_access`. A second Everyday Mobility PKCE flow exists.
- `movas-DeviceId` is `Settings.Secure.ANDROID_ID` (or a random UUID stored as
  `installationId` in `com.deutschebahn.abolib.device_info`). The separate
  Motics `deviceId` generator is **not statically traced**; do not assume it
  is the same value.
- Request headers include `X-Correlation-ID`, `X-Device-Os-Name`,
  `X-Device-Os-Version`, `X-Device-Model`, `X-App-Version`,
  `Accept-Language` and `X-Instana-Android`.
- `NetworkClient.performAttestationAsync` posts `attestationChain` and
  `sceAttestationData`; `MoticsFactory` stores encrypted state in
  `etmo_storage` SharedPreferences using Android Keystore-backed AES-GCM, and
  references `AndroidKeyStoreException`.
- `Motics`/`MoticsFactory` reports library version `1.8.0.371190` and uses
  `MoticsEnvironment.PROD/TEST`; `MoticsError` includes `DeviceRejected`.

**Implication for “copy/spoof”:** copying `movas-DeviceId`, `deviceId` or an
Authorization token is insufficient if the server challenges the Motics key
and checks attestation. A private custom app can attempt a *fresh* Motics
enrollment by integrating the SDK and performing challenge/attestation on its
own Android Keystore key; whether the backend accepts the new app/package/
device is a test-account experiment, not an assumption. Extracting the existing
official app's non-exportable Keystore key is generally not possible without
root/process instrumentation. Cloning the official app identity may work only
with a compatible package/signature and is more fragile than a legitimate
enrollment.

## 4. Device binding

`GeraetebindungStatus` enumerates:

```
KEINE_MATERIALISIERUNG_MOEGLICH
KEIN_GERAETEBINDUNG
GLEICHE_DEVICEID
ERSTMATERIALISIERUNG_NOTWENDIG
ABWEICHENDE_DEVICEID
ANZAHL_UEBERSCHRITTEN
```

`GeraetebindungStatusKt` classifies first materialization, already-linked,
linked-to-another-device and transfer-count-exceeded states. The app sends
`movas-DeviceId` and `deviceId` headers on some requests. User-visible strings
include:

- “Link ticket to device?” / “Ticket not linked”
- “Ticket linked to another device”
- “The ticket has been transferred too often and can no longer be linked”
- “Linking is only possible with one device at a time. Switching between
  devices is limited each month.”
- The same flow exists for BahnCard: “Link BahnCard to device?”, “BahnCard
  linked to another device”, “BahnCard not available on this device”.

This is independent static confirmation of the published BC100/Navigator
device-binding rule. It also means a custom app cannot simply read a ticket
from one app sandbox and display it on the X4C as a current official ticket;
the official app's device identity and materialization state are part of the
credential path.

## 5. PDF, sharing and screenshots

- PDF is a real ticket delivery option for some products:
  `sendTicketViaMail` (“Receive PDF ticket by e-mail”), `choosePdf`,
  `reiseketteTicketDetailsTicketsOnlyAsPdf`,
  `ticketMobileTicketUnavailableWeb` (“This ticket can only be used as a
  PDF”), and `AboLibFileProvider`.
- This does **not** establish a PDF fallback for a bound BC100. The official
  BC100 conditions and the device-binding model point the other way. Treat
  PDF as product-specific and pre-binding where applicable.
- `RechnungModel`/`PdfDocument` also cover invoices, not necessarily tickets.
- A user-visible setting `suppressScreenshots` exists (“Prevent screenshots”,
  “Stops your phone taking screenshots when in the DB Navigator app”). A
  broad tree search found `FLAG_SECURE` only in a dialog/window wrapper
  (`nn4`); the app package itself has no direct `FLAG_SECURE` call. The exact
  enforcement and default are **unproven**; do not assume ticket screens are
  protected. The setting may protect selected flows only.
- No `ACTION_SEND` / generic share/export path for the issued ticket was found
  in the static search. `createChooser`/`FileProvider` exist for other flows.
  A custom app cannot assume a supported ticket share intent.
- The API report found **no `FLAG_SECURE` usage in the DB Navigator package**.
  The `nn4`/8192 code observed in the broad tree is a dialog/window wrapper,
  not proof that ticket screens are protected. Treat screenshot protection as
  absent/unproven for DB Navigator.

## 6. BahnBonus inside DB Navigator

DB Navigator contains its own BahnBonus status surface:

- `BahnBonusStatus`: `bahnCardNumber`, `activeBonusPoints`,
  `activeStatusPoints`, `bbLock`, `bbSubscription`, `statusLevel`
  (0–3), `statusValidUntil`.
- `BahnBonusActivity` and `BahnbonusStatusDetailsModel` support status/points
  display and linking/preferences.
- Deep-link/URL strings include `bahnbonus://…`, BahnBonus registration and
  DB customer-account links.

It does not follow that DB Navigator can redeem all BahnBonus benefits. The
official BahnBonus app is the app-only status/benefit channel; the separate
BahnBonus APK must be inspected for rewards/vouchers/lounge flows.

## 7. Claims, invoices and handoffs

The app contains links to `www.bahn.de/link_fahrgastrechte`,
`www.bahn.de/service/informationen-buchung/fahrgastrechte`,
`www.bahn.de/link_auftragdetails`, `www.bahn.de/app/cancel`,
`www.bahn.de/app/ticket` and `abo.bahn.de`. It has invoice/PDF models, but no
public passenger-rights API was found. **Bahnautomation should remain the
claim system of record;** a unified client should deep-link to it/official
forms rather than reimplement claim submission from the app.

## 8. Integration implications for the unified app

| Capability | Static feasibility | Recommended path |
| --- | --- | --- |
| Own itinerary/timeline, notes, documents, claims | High | Native local model + Bahnautomation API; no DB credentials |
| Show a user-supplied PDF/static original | High | Import selected file; display with clear “original/issuer” marks |
| Read DB account profile/status/points | Medium | OAuth/OIDC with user's own account; no scraping; handle token expiry |
| Retrieve/display a bound DB ticket faithfully | Low–medium | Motics/ETIcore + device registration + certificate; fragile; keep official app as source/fallback |
| Book/pay/reserve/change DB travel | Very low for a private clone | Official app/web handoff; payments and liability remain official |
| BC100 PDF fallback | Product/pre-binding only | Official DB customer-service route; not an app hack |
| DB claim submission | Low via app | Bahnautomation or official passenger-rights form |

**For the X4C:** integrate DB Navigator as a **source/handoff**, not as a
reimplemented issuer. Publish only user-approved static snapshots; keep bound
tickets class E and retain the original. Never put a live DB ticket image or
Motics container on the sleep screen.

## 9. Evidence index

Static names (read from the pinned user APK; no personal values retained):

- `db/vendo/android/vendigator/domain/app/model/reise/Ticket.java`
- `.../TicketModel.java`, `TicketSicherheit.java`, `TicketAnzeige.java`
- `.../RawBarcode.java`, `GeraetebindungStatus.java`,
  `GeraetebindungStatusKt.java`
- `com/deutschebahn/abolib/model/mobileplus/MobilePlusError.java`
- `de/incloud/etmo/api/Motics.java`
- `defpackage/i5.java` (ETIcore/Aztec rendering error path)
- `defpackage/cgf.java` (device binding/ticket presentation window)
- `defpackage/nn4.java` (`FLAG_SECURE` 8192 conditional)
- `.../BahnBonusStatus.java`, `BahnbonusStatusDetailsModel.java`
- `apktool/res/values/strings.xml` strings quoted above
- `androidmanifest.xml` deep links/FileProvider authorities

**Confidence:** observed static facts are marked above; runtime ticket
materialization, screenshot behavior, API replay and acceptance are **unknown**
and require a controlled test account/device. No such test was run.
