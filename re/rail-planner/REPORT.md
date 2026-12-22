# Interrail Rail Planner — static app report

**Artifact:** `org.eurail.railplanner`, versionName `54.11.0`, versionCode
`568`, minSdk 32 / targetSdk 36. base.apk SHA-256
`3933a33cdcb5cdaa0d3ed6f53df8a8052e640c7497a81dfb4644e3189925b98e`.
Split set includes arm64-v8a and xxhdpi.

**Method:** static inspection of the user's installed APK with JADX,
apktool and `apkanalyzer`. No login, pass, journey or ticket action was
performed. No personal values or ticket images are retained.

## 1. Architecture and service roots

- Native Android/Kotlin app (`nl.elastique.eurail`) with Compose/Android
  views, Retrofit/OkHttp, Room/WorkManager, Dagger and AWS Cognito.
- Account: `https://api.account.eurail.com/v1/`
- Mobile pass: `https://api.mobilepass.eurail.com/v1/`
- Timetable: `https://api.timetable.eurail.com/v2/`
- Config: `https://config.mobilepass.eurail.com/`
- Paper-pass/device/trip helpers:
  `https://3uiwjsimnh.execute-api.eu-central-1.amazonaws.com/Prod/`
  (`devicekey`, `paperpass`, `paperpass-scanning`, `trip-import`,
  `journey-export`, etc.).
- Authentication is AWS Cognito; `ConnectAuthInterceptor` reads
  `CognitoAuthenticator.getIdToken()` and sends `Authorization: Bearer …`.
  `AccountApi.getSsoToken` also exists. The app registers a device via
  `POST/GET mobile/devices` and sends `X-Device-ID`.

## 2. The ticket path

The app does **not** generate the inspection barcode from itinerary text. It
downloads issuer-rendered images:

`PassApi` (retrofit) includes:

```
GET mobile/passes/{passId}/travels/{travelId}/barcode
GET mobile/passes/{passId}/travels/{travelId}/securityImage
GET mobile/passes/{passId}
POST mobile/passes/{passId}/activate
POST mobile/passes/{passId}/travels/activate
POST mobile/passes/{passId}/activate
PATCH mobile/passes/{passId}/activate
DELETE mobile/passes/{passId}/travels/{travelId}/activate
PATCH mobile/passes/{passId}/inboundoutbound
DELETE mobile/passes/{passId}/inboundoutbound/{id}
PATCH mobile/passes/{passId}/travellers/{travellerId}
POST mobile/passes/redeem
POST mobile/passes/{passId}/redeem
DELETE mobile/passes/{passId}/redeem
GET mobile/config
GET mobile/devices/{deviceId}
POST mobile/devices
```

Barcode/security image headers:

```
Authorization: Bearer <Cognito token>
X-Barcode-Token / X-Barcode-Version
X-Security-Image-Token / X-Security-Image-Version
```

Other pass APIs also use `X-Device-ID`. `PassRemoteDataSource` builds
`ReqTicketImage(imageType, passId, travelId, token, version, isCheckedIn,
hasTravels, date)` and downloads through `ImageService` (`GET` with `@Url`).

Ticket UI data (`TicketData`) includes:

- `barcodeImageModel` and `securityImageModel` (`DataImageModel`:
  `passId`, `travelId`, `version`, `base64Image`);
- pass/traveller fields (name, pass number, DOB, residence, passport ID,
  validity/activation, class, flags);
- `lastOnlineDate`, `selectedDate`, linked `legs` and state
  (`READY`, `NO_JOURNEY`, `MISSING_IMAGE`, `NO_CONNECTION`).

This is a **server-issued ticket image**, not a local QR/Aztec encoder. The
app stores images in Room databases named `barcode_image.db` and
`security_image.db`.

## 3. Offline behavior and protection

- The app has explicit offline/refresh messages:
  “Go online so we can update your tickets and Passes”, “ticket has expired”,
  “Ticket Barcode”, “Loading your ticket”, and a `lastOnlineDate`.
- `TicketUIState.screenshotsBlocked` drives `WindowManager.LayoutParams.FLAG_SECURE`
  (`8192`) in `TicketActivity`; there is also a user-facing
  “Allow screenshot” ticket menu and a privacy overlay string
  “This screenshot can't be used for travel”.
- A `KeyGuardManager` flow can require device authentication/session storage
  before/around ticket display.
- Passes are device-bound through registration/redeem APIs; moving a pass
  between devices is a server operation, not a local copy.
- The ticket image is the authoritative object for display. Local regeneration
  from visible fields is not an equivalent credential.

## 4. Inspection/lifecycle rules visible in the app

- The UI has My Pass, Show ticket, travel-day activation, inbound/outbound
  activation, traveller edit, and redemption flows.
- Strings say the Pass must be kept valid online and the app must be opened
  periodically; the exact interval is governed by the current conditions
  (v19 says 24 hours), not by a local timer.
- A pass can be moved only through the app's QR/device flow; “you can move
  your Pass to another device only once” appears in the move-pass help.
- The app distinguishes journey planning/trip sharing from the issued ticket;
  the barcode endpoint is per `passId`/`travelId`, not a generic itinerary
  rendering API.

## 5. Integration implications

| Capability | Static feasibility | Recommended path |
| --- | --- | --- |
| Show own itinerary/leg/seat/reservation metadata | High | Local model or user import; official app for activation |
| Show the issued ticket image | Medium | Own Cognito session + device registration + image tokens; fragile, server-controlled |
| Activate/cancel travel days or inbound/outbound | Medium–high technically, high consequence | Official app first; a custom action must be idempotent and reconciled |
| Move/redeem pass | Low for a clone | Official app flow; server/device/QR handshake |
| Offline display | Medium | Only a previously downloaded image; app still needs periodic online refresh |
| e-ink persistent copy | **Not recommended** | Official conditions require the app/original; image is a bearer credential; short reveal only |

## 6. Evidence index

- `nl/elastique/eurail/data/source/remote/network/rest/PassApi.java`
- `.../AccountApi.java`, `.../DeviceApi.java`, `.../ImageService.java`
- `.../PassRemoteDataSource.java` (`getTicketImage`, `ImageNotReadyException`)
- `.../interceptor/ConnectAuthInterceptor.java` (Cognito bearer)
- `.../ui/ticket/TicketActivity.java` (`FLAG_SECURE` 8192)
- `.../ui/ticket/TicketData.java`, `TicketUIState.java`
- `.../ui/ticket/domain/ImageRequestBuilderUseCase.java`
- `.../ui/ticket/domain/NeedImageSyncUseCase.java`
- `.../data/source/pass/storage/BarcodeImageStorage.java`,
  `SecurityImageStorage.java`
- `.../data/source/models/ImageInfo.java`, `DataImageModel.java`
- `apktool/res/values/strings.xml` (ticket/offline/screenshot strings)

**Confidence:** paths, headers, models and local storage are observed static
facts. Token acquisition, device registration acceptance, image refresh,
screenshot enforcement and pass mutation idempotency are **untested** and need
a controlled test account/device. No live pass was used.
