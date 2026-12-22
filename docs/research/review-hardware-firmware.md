# X4C hardware/firmware verification

Review of plan pages 13–18, 22, 24, 25, 38–41, 46, 49–53, 56–58 against sources C1–C10, H1–H3,
B1–B8, S1, X1–X14. Read-only: no repository was modified, nothing was flashed, no device touched.
The local checkout `/Users/A92615428/git/GitHub/MaxRink/furble` still has its untracked
`plans/555-review-feedback.md` untouched.

## Verdict

- The pinned CrossPoint commit **exists and is real**: `ba853763a557c9a7ab407ca3f4d18a3a00c47804`,
  committed 2026-12-21, and it is **one commit behind `develop`** with only font files changed since.
  The `x4c` / `x4c-gh_release` / `x4c-gh_release_rc` environments exist at the pin and on `develop`.
- The FreeInk X4C board facts the plan cites (MCU, flash/PSRAM, panel triple, pin map, I²C bus,
  gauge, SDMMC, USB-OTG pins, absent peripherals) are **accurate**, with two caveats: the panel
  orientation/bezel transform is still *unmeasured* in the SDK, and the plan pins a FreeInk commit
  that is **not** the one CrossPoint builds against (facts happen to be identical).
- The plan is strongest where it is most specific: partitions, the two Quick Resume conditions, the
  Power+Down chord doubling as recovery and screenshot, and "the tuned SDK settings and the x4c base
  environment differ". Those are all verifiable at the pin.
- The plan has **seven material gaps/errors**: a non-existent second USB port (the X4C has *no*
  USB-C, only magnetic pogo pins); the missing native SD-firmware recovery route; an unproven
  official install path for the Chinese X4C; a "do not write fuses" rule that conflicts with the only
  unlock route; a Confirm-hold gesture that is already bound; a "Until a chosen time" sleep promise
  that contradicts the plan's own no-timer-wake rule; and "Mbed TLS" where the firmware actually
  ships wolfSSL — with certificate verification **disabled** (`setInsecure()`) in the code the plan
  treats as TLS-tested.

## Method and access notes

- `raw.githubusercontent.com` and `github.com` are blocked from this environment (connect timeouts);
  `api.github.com` and `gh` work. All CrossPoint/FreeInk files were therefore read through
  `gh api .../contents/<path>?ref=<sha>` and are the exact pinned blobs.
- `eu.xteink.com` returned HTTP 429 on every attempt (product JSON and HTML), so B1 was confirmed
  only through the indexed official `xteink.com` listing and press coverage, not by direct fetch.
- `docs.espressif.com` (B5/B6/B7) timed out. Claims that depend only on documented ESP-IDF behaviour
  are marked "consistent, not page-verified".
- `crosspointreader.com/#unlock-tool` is client-rendered; the same warning is carried in the README,
  which was read at the pin.

---

## A. Pinned commit and upstream drift

| Item | Result |
|---|---|
| CrossPoint `ba853763` | Exists. `2026-12-21T10:38:45Z`, "docs: say when plugin event subscriptions refresh (#4904)" |
| Default branch | `develop`; head `36db31752a` (2026-12-21), **ahead_by=1**; only `docs/sd-card-fonts.md`, `src/FontInstaller.*`, `src/activities/settings/FontDownloadActivity.*` changed |
| X4C env at pin and at `develop` | Present, byte-identical (`[env:x4c]`, `[env:x4c-gh_release]`, `[env:x4c-gh_release_rc]`) |
| FreeInk submodule resolved by CrossPoint | `564922d1cf4d66f6df3829c3ffb94c171f7d143e` (2026-12-17) |
| FreeInk commit the plan cites (H1–H3) | `dae6a49a6fcfa1709a090c25ed4e691e8df4316d` (2026-12-20, current `main`) |
| Are the X4C facts identical at both FreeInk commits? | **Yes.** `docs/xteink-x4c-support.md` byte-identical; `libs/hardware/Imu/include/Imu.h` byte-identical; the `XTEINK_X4_CLASSIC` `BoardProfile` block byte-identical (3,762 B). Other diffs are LilyGo/PaperS3 profiles. |
| Simulator (S1) | Unpinned in `sources.json`; `main` = `841f1db957b4210a9807fb6f4d8fdaef4fd499e5` (2026-12-21) |

Links:
- https://github.com/crosspoint-reader/crosspoint-reader/commit/ba853763a557c9a7ab407ca3f4d18a3a00c47804
- https://github.com/crosspoint-reader/crosspoint-reader/compare/ba853763a557c9a7ab407ca3f4d18a3a00c47804...develop
- https://github.com/crosspoint-reader/crosspoint-reader/tree/ba853763a557c9a7ab407ca3f4d18a3a00c47804/freeink-sdk
- https://github.com/Free-Ink/freeink-sdk/blob/dae6a49a6fcfa1709a090c25ed4e691e8df4316d/docs/xteink-x4c-support.md

**Conclusion:** the pin is current for hardware/firmware purposes. Re-pin only if you want the font
fix; no X4C-relevant change has landed since.

---

## B. FreeInk board facts vs plan page 14

Authoritative file at the *resolved* commit:
https://github.com/Free-Ink/freeink-sdk/blob/564922d1cf4d66f6df3829c3ffb94c171f7d143e/libs/hardware/BoardConfig/include/BoardConfig.h#L2198-L2256
and the narrative doc:
https://github.com/Free-Ink/freeink-sdk/blob/dae6a49a6fcfa1709a090c25ed4e691e8df4316d/docs/xteink-x4c-support.md

The `XTEINK_X4_CLASSIC` profile literally is:

```
InputStyle::DigitalButtons, DisplayController::SSD1677 (boot default; NVS screenType selects UC8179/UC8279)
800x480
display {12, 11, 13, 14, 10, 18}          // SCLK, MOSI, CS, DC, RST, BUSY
sd      {41, 40, 42, 45, 6, true, 0, false}
buttons {back 9, confirm 8, left 5, right 2, up 0, down 7, power 3, activeLow}
batteryChargeStatus 21, active-HIGH ; batteryAdc PIN_UNASSIGNED (CW2017)
NO_TOUCH, NO_FRONTLIGHT, NO_AUDIO, NO_LEDS, NO_MIC
NO_FLIP   // "panel mount transform pending hardware"
sdmmc   {41, 42, 40, -1, -1, -1, 1}       // CLK, CMD, DAT0, slot 1
gauge   {39, 38, 400000, 0x63, 0, 0, Cw2017}
sensor  {39, 38, 400000, 0x51, 0, 0x6B, 0, Pcf8563, Qmi8658}   // no INT pin
rails   {1, PIN_UNASSIGNED}               // GPIO1 master peripheral/panel rail
bezel   {9, 7, 3, 7}                      // "carried from X4 Pro, pending measurement"
```

Every page-14 row checks out: **MCU/flash/PSRAM**, **800×480 with SSD1677/UC8179/UC8279**, **BUSY 18 /
reset 10 / rail 1**, **Power 3, side 0/7, bottom 5/2/8/9**, **GPIO4 not a button**, **SDA 39 / SCL 38 @
400 kHz, BM8563 0x51, QMI8658 0x6B**, **CW2017 0x63, STAT 21**, **1-bit SDMMC 41/42/40, active-low power
6**, **USB-OTG 19/20**, **no documented imager/GNSS/NFC/secure element/haptics**, **no audio**.
"Seven usable keys" is right; the FreeInk *doc heading* "eight discrete buttons" is the error, not the
plan.

Two corrections inside the same table:

1. **Orientation is not settled.** `NO_FLIP` plus "panel mount transform pending hardware" and
   "bezel insets carried from X4 Pro, pending measurement" mean 480×800 portrait is the *assumed*
   mount, not a measured one. The plan states portrait as fact on p.14 and builds p.24's 448 px
   geometry on it.
2. **920 mAh is a marketing input, not a board fact.** It is not in `BoardConfig.h`; it comes from
   the product listing (https://www.xteink.com/products/xteink-x4-classic-pocket-ereader: "Battery
   920 mAh", "Pogo Pin" port, no USB-C). The plan already says "recalculate from measured usable
   capacity", which is the right treatment.

---

## C. What the pinned code actually says

### C.1 Build environment (C2) — p.13, 16, 17, 40

`[env:x4c]` (https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/platformio.ini#L554-L571)
is **not** a release profile:

- `extends = base` (line 555) — it does **not** extend `firmware_tuned`, so it inherits the prebuilt
  `dio_opi` Arduino core and **no `custom_sdkconfig`**.
- `-DCROSSPOINT_WAIT_FOR_USB_SERIAL` → `delay(250)` early in `setup()`
  (https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/src/main.cpp#L703-L707).
- `-DCROSSPOINT_SERIAL_TEST_HOOKS`, `-DLOG_LEVEL=2` (debug), `-DENABLE_SERIAL_LOG`.
- `-DFREEINK_CAP_USB_MSC=1`, `-DUSE_BLOCK_DEVICE_INTERFACE=1`, `-DBOARD_HAS_PSRAM`.

`[env:x4c-gh_release]` (#L573-L588) is the release build. **p.18's p95 ≤1.5 s / ≤3 s targets and
p.49's latency work must be measured on `x4c-gh_release`, not `pio run -e x4c`**; the dev env adds a
quarter second before anything runs. p.17's "Add x4c-travel inheriting x4c" would inherit the test
hooks and the delay.

`base` pulls the BLE page-turner block (#L276-L299): NimBLE-Arduino 2.5.1, HID **host** (central),
`CONFIG_BT_NIMBLE_ROLE_PERIPHERAL_DISABLED=1`, `CONFIG_BT_NIMBLE_ROLE_BROADCASTER_DISABLED=1`,
preferred MTU 23, one connection. The tuned profiles add `custom_sdkconfig` with
`CONFIG_BT_NIMBLE_ROLE_PERIPHERAL=n` etc.

### C.2 Partitions (C3) — p.15

`partitions.csv` at the pin: `app0 0x10000 (0x640000)`, `app1 0x650000 (0x640000)`,
`spiffs 0xC90000 (0x360000)`, `coredump 0xFF0000`. The plan's two app offsets, sizes and the
`0xC90000` filesystem offset are **exactly right**.
https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/partitions.csv

The X4C **stock** table differs (H1:113-116): `app1 @0x7F0000`, `spiffs @0xFD0000`,
`coredump @0xFE4000`. That is not a plan error, but the consequence is: after the first install the
*live* table decides where OTA and SD updates go, and it may not be `partitions.csv`.

### C.3 Recovery, boot chords, input (C4/C7) — p.15, 18, 22

- Recovery mode is **Power + Down** on X4C/P4: `recoveryButton = Down` because `BTN_UP` is GPIO0, a
  boot strap
  (https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/src/main.cpp#L753-L759).
  p.18's "Keep Power + Down intact for boot recovery" and "Side Up is GPIO0. Do not repurpose boot
  straps" are **verified**.
- The same chord is the global screenshot: `BTN_POWER && BTN_DOWN` → `ScreenshotUtil::takeScreenshot`
  (#L1213-L1238). p.18 is right that recovery and screenshot share it, and right that a "private
  view" guard has to be added — **there is no such guard today**; the handler is unconditional.
- A third chord exists: held **Back + Power** goes to Home instead of resuming the book
  (#L962-L963, documented in `USER_GUIDE.md:837`). The plan does not mention it, and p.18's proposed
  **Power + Confirm fast wake** must be ordered after both this check and the recovery check.
- Recovery mode lands in `SdFirmwareUpdateActivity` (#L940-L943).

### C.4 Native SD firmware update — the missing recovery route — p.15, 52

`SdFirmwareUpdateActivity` + `FirmwareFlasher::flashFromSdPath` is a full, no-USB recovery path that
the plan never names:

- picks a `.bin` from SD, size-checks it against `esp_ota_get_next_update_partition()`;
- validates header, segment table, XOR checksum and SHA-256 trailer; rejects wrong chip and, when a
  board tag is **present and mismatched**, wrong board — untagged fork images pass
  (https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/src/network/FirmwareFlasher.cpp#L170-L216);
- writes the inactive OTA slot, then rewrites `otadata` itself via `ota_boot::switchTo()`
  (#L275-L354; https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/src/network/OtaBootSwitch.cpp).

`USER_GUIDE.md:377` states the user-facing version: "Firmware can also be updated without a USB
connection by placing a `firmware.bin` file on the SD card." That is the safe iteration loop for a
USB-locked X4C, and it is also the rollback runbook the plan's p.52 is missing. It requires
CrossPoint to be in at least one slot, and it is **not** a security control: an untagged rogue image
is accepted.

### C.5 Quick Resume and sleep frames (C10) — p.22, 53

There are exactly **two** Quick Resume conditions, and the plan's "guard both Quick Resume paths" is
literally correct:

```
sleepScreen == QUICK_RESUME || (fromTimeout && quickResumeSleepScreen == QUICK_RESUME_AFTER_TIMEOUT)
```
https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/src/main.cpp#L612-L629

and the same predicate is duplicated in `SleepActivity::onEnter`
(https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/src/activities/boot_sleep/SleepActivity.cpp#L738-L748).
`renderLastScreenSleepScreen()` draws a moon icon over the current frame and does a FAST refresh
(#L1176-L1195).

Three things the plan misses:

1. **`saveSleepFrameBuffer()` writes the framebuffer to SD.** 48,000 bytes to
   `/.crosspoint/sleep_frame.bin`, plaintext, on every Quick Resume sleep (#L355-L362, #L624-L625).
   It is read back and deleted at wake (#L913, #L364-L376), but a power loss or a pulled card while
   asleep leaves the ticket pixels on the card. p.22 says "avoid saveSleepFrameBuffer()"; SL01 and
   PR01 must test exactly this.
2. **Transparent modes retain the framebuffer without Quick Resume.**
   `TRANSPARENT_CUSTOM` / `COVER_TRANSPARENT` keep the current frame and only overlay a popup or
   cover (#L759-L781). A ticket on screen then sleeps through a path the plan's two guards do not
   cover.
3. `loadSleepFrameBuffer()`'s contents are only *used* on X3 (#L913-L919); on the S3/X4C it is a
   load-then-delete, i.e. a pointless 48 kB write per sleep unless the guard suppresses it.

### C.6 Activity lifecycle (C5/C6) — p.17

`Activity` exposes `onEnter`, `onExit`, `prepareForSleep`, `loop`, `render(RenderLock&&)`,
`requestUpdate(bool immediate)`, `requestUpdateAndWait()`, `preventAutoSleep()`,
`requiresExclusiveStorageLoop()`, `acceptsRemoteInput()` (default **false**), `getScreenshotInfo()`.
p.17's "Follow Activity lifecycle. Push and finish through ActivityManager. No blocking I/O inside
render" is consistent. Note `requestUpdateAndWait()` exists and *is* blocking, and
`acceptsRemoteInput()` defaulting to false is what makes p.18's "ignore remote page-turner events"
achievable.
https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/src/activities/Activity.h

### C.7 BLE roles and radio (C2/A5) — p.40, 57

- "CrossPoint uses a BLE central for page turners": **verified** (`BleKeyboardHost` HID host,
  `bleturner::begin(..., SETTINGS.ble)` at main.cpp#L825).
- "The reviewed build disables peripheral and broadcaster roles": **verified for the tuned profiles**.
  For `x4c`, the mechanism is the two `_DISABLED` defines; NimBLE-Arduino 2.5.1 maps them to
  `CONFIG_BT_NIMBLE_ROLE_PERIPHERAL 0` / `..._BROADCASTER 0`, but only under
  `#ifndef CONFIG_BT_NIMBLE_ROLE_PERIPHERAL` (nimconfig.h:196-209). Because `x4c` uses the prebuilt
  core with no `custom_sdkconfig`, the core's `sdkconfig.h` may define the role and win. The plan's
  own sentence "the tuned SDK settings and the x4c base environment differ" is the correct reading;
  the headline needs that caveat.
- "Furble companion behaviour cannot simply be turned on": **verified**. Furble's companion is a
  NimBLE **server** with a 60 s window, a 3.75 KiB task and an 8,320 B / 4,224 B internal-RAM
  admission check (`docs/companion.md:12-23,70`), plus LE **Just Works** + app-layer HMAC password
  (`docs/companion.md:100-110`). CrossPoint has no server role code.
- The page-turner radio *may start at Home on S3*: `kS3Profile.homeStartLargest ≈ 71,680` and
  `kIdleOffMs = 30 s`
  (https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/lib/BlePageTurner/src/RadioPolicy.h#L34-L40).
  So p.57's "both radios off" is only true when the page turner is off or idle.

### C.8 OPDS, TLS and KOReader sync (C11–C15) — p.39, 56

- OPDS delegates to `HttpDownloader` (`src/network/OpdsHttpTransport.cpp`), which calls
  `http.setInsecure()` for **every** fetch (`applyCommonClientSetup`),
  https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/src/network/HttpDownloader.cpp#L27-L34.
- KOReader sync does the same: `sync/SyncRequest.cpp` constructor calls `setInsecure()`
  (https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/src/sync/SyncRequest.cpp#L12-L20).
- The TLS stack is **wolfSSL** (`wolfssl/Arduino-wolfSSL @ 5.7.2`, `-DFREEINK_NET_WOLFSSL=1`,
  `-DWOLFSSL_TLS13`; comment "wolfSSL (the firmware's only TLS stack)" at HttpDownloader.cpp#L43).
  p.56's "the linked Mbed TLS library" is wrong. mbedTLS is present and used for SHA-256 in the
  flasher, not for HTTP.
- KOReader boundary is as p.39 describes: standard KOSync progress, plus clippings/bookmarks/sessions
  only on CrossPoint-Sync servers
  (https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/src/sync/SyncEngine.h).
  "Ask-before-overwrite" exists as **Sync Behavior = Ask every time** (`USER_GUIDE.md:583`).
- Sleep is not radio-silent today: `enterDeepSleep()` stops BLE (#L605-L608) and *then* runs
  `deliverSleepPluginEvents()` and `syncBookOnSleep()`, both of which can join Wi-Fi
  (#L421-L433, #L483-L550). `docs/sd-plugins.md:523-531` documents "bounded WiFi bring-up at sleep
  entry". Sync On Sleep is off by default (`USER_GUIDE.md:582`), which is why the plan's "zero
  unsolicited Wi-Fi" is achievable — but only if it is scoped and tested with those settings off.

### C.9 Serial screenshot leak (C2/C4) — p.16, 50

`CMD:SCREENSHOT` dumps the raw framebuffer over the serial log transport. It is **not** inside
`#ifdef CROSSPOINT_SERIAL_TEST_HOOKS` (only `CMD:KEY` is), so it survives into release builds:
https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/src/main.cpp#L1075-L1085
p.16's "Remove CROSSPOINT_SERIAL_TEST_HOOKS" is necessary but not sufficient.

### C.10 Simulator (S1) — p.49

- `SIMULATOR_DEVICE_X4_CLASSIC` exists; env names are `simulator_x4_classic` (SSD1677 default),
  `simulator_x4_classic_uc8179`, `simulator_x4_classic_uc8279` — there is **no** `..._ssd1677`.
- "The generic simulator default is the older X4": **verified** ("defaults to the original X4 panel
  shape and SSD1677 controller").
- Script surface: `<ms>:VERB`, `WAIT:<regex>`, `SHOT:<path>`, `QUIT`, key verbs
  `UP/DOWN/POWER/SLEEP/HOME/ENTER`, `TAP:x,y[,hold]`; after-wake via
  `CROSSPOINT_SIM_INPUT_SCRIPT_AFTER_WAKE`. p.49's description is accurate.
- Limits the plan should state: the simulator excludes `network/FirmwareFlasher.cpp`,
  `network/OtaBootSwitch.cpp`, `network/OtaUpdater.cpp` and `platform/S31NimbleMemory.cpp` from the
  build; it does not model controller timing, LUTs, ghosting or power. So recovery and BLE-heap
  claims are **not** testable there.
- https://github.com/crosspoint-reader/crosspoint-simulator/blob/841f1db957b4210a9807fb6f4d8fdaef4fd499e5/README.md

### C.11 Furble (F4/F13) — p.40, 49

Local checkout at `8feaf59` contains everything p.49 cites: `sim/build.sh` → `sim/build/furble-sim`,
`sim/BleSim.cpp`, `lib/testing/nimble`, `lib/testing/peer`, `tests/protocol/golden/*`. Advertising
intervals are exactly as p.40 says: 100 ms fast for 60 s, then 1022.5 ms (`docs/companion.md:12-16`).

---

## D. Evidence table

| # | Claim (plan page) | Status | Evidence |
|---|---|---|---|
| 1 | CrossPoint pin `ba853763` valid; X4C env exists (p.13/16) | **verified** | commit + `platformio.ini#L554-L588` |
| 2 | Pin is materially current (p.13) | **verified** | 1 commit behind `develop`, font files only |
| 3 | Apps `0x10000`/`0x650000`, each `0x640000`, fs `0xC90000` (p.15) | **verified** | `partitions.csv` |
| 4 | FreeInk stock: app1 `0x7F0000`, fs `0xFD0000` (p.15) | **verified** | `docs/xteink-x4c-support.md:113-116` |
| 5 | Furble offsets incl. `0x20000` (p.15) | **verified** | `partitions_two_ota_16m.csv:4-5`; `platformio.ini:15-22` |
| 6 | Unlock tool supports only CrossPoint/CrossInk; warns of permanent lockout (p.15) | **verified** | `README.md#L83-L87` |
| 7 | X4C official install path works (implied p.15/16) | **contradicted / unknown** | README web-installer list omits X4 Classic (`README.md:94`); crosspoint-tools #56, #78; discussion 3769 |
| 8 | SD backup alone cannot restore firmware (p.15) | **verified** | but see #9 — an SD *firmware* update can |
| 9 | Native SD firmware recovery exists and is the safe route (missing) | **verified (omitted by plan)** | `SdFirmwareUpdateActivity.cpp`, `FirmwareFlasher.cpp#L275-L354`, `OtaBootSwitch.cpp`, `USER_GUIDE.md:377` |
| 10 | MCU S3, 16 MB flash, 8 MB PSRAM, Wi-Fi+BLE (p.14) | **verified** | `BoardConfig.h` X4C profile; H1:3 |
| 11 | 800×480, SSD1677/UC8179/UC8279, BUSY 18, RST 10, rail 1 (p.14) | **verified** | `BoardConfig.h#L2202-L2209`, H1:42-58 |
| 12 | Portrait 480×800, full bitplane 48,000 B (p.14) | **arithmetic verified, mount unverified** | 480·800/8; `NO_FLIP`, bezel "pending measurement" (`#L2239,#L2255`) |
| 13 | Keys Power 3, side 0/7, bottom 5/2/8/9, GPIO4 unused, 7 keys (p.14) | **verified** | `BoardConfig.h#L2214-L2230`; H1:60-68 |
| 14 | SDA 39 / SCL 38 @400 kHz, BM8563 0x51, QMI8658 0x6B, no IMU INT (p.14) | **verified** | `BoardConfig.h#L2246-L2249` |
| 15 | CW2017 0x63, charge STAT 21, 920 mAh (p.14/46) | **verified / marketing** | `#L2231-L2232`; capacity from product page only |
| 16 | CW2017 shows trends, not a current meter (p.46) | **verified, stronger** | B8: no sense resistor, no coulomb counter → no current measurement |
| 17 | 1-bit SDMMC 41/42/40, active-low power 6; USB OTG 19/20 (p.14) | **verified (SoC level)** | `#L2240-L2242`; H1:98-108 |
| 18 | X4C has USB-C and "two ports" (p.14/15) | **contradicted** | product listing "Ports: Pogo Pin", press coverage of USB-C removal; only one 4-pin magnetic connector |
| 19 | No imager/GNSS/NFC/secure element/haptics; no audio (p.14) | **verified (as absence of documentation)** | `NO_AUDIO`, `NO_LEDS`, `NO_MIC`; nothing else in profile |
| 20 | Keys/straps: Up = GPIO0, recovery = Power+Down (p.18) | **verified** | `main.cpp#L753-L759` |
| 21 | Screenshot chord is Power+Down (p.18) | **verified** | `main.cpp#L1213-L1238` |
| 22 | 650 ms Confirm hold is free in the reader (p.18) | **contradicted** | `USER_GUIDE.md:710` (Menu long press on Confirm), `:344` (~1 s CrossPoint Sync), `ReaderUtils.h` 400/700 ms holds |
| 23 | Both Quick Resume paths guarded (p.22/53) | **verified path list, incomplete coverage** | `main.cpp#L612-L629`, `SleepActivity.cpp#L738-L748`; transparent modes `#L759-L781` unguarded |
| 24 | Screen holds image through deep sleep, BLE off (p.22) | **verified** | BLE stopped before sleep `main.cpp#L605-L608`; "complete retained frame" `#L616-L617` |
| 25 | "Until a chosen time" + zero periodic repaint (p.22) | **internally inconsistent** | p.22 vs p.57 "No periodic wake alarm", "Scheduled • experiment … Ship disabled" |
| 26 | Avoid `saveSleepFrameBuffer()` for tickets (p.22) | **verified requirement; leak not fully covered** | 48 kB plaintext `/.crosspoint/sleep_frame.bin` `#L355-L362,#L624-L625` |
| 27 | 95-module square → 4 px/module, 412 px (p.24) | **arithmetic verified; input size unverified** | 95+8=103; 103·4=412 ≤ 448; 448 is a hardcode, insets pending |
| 28 | Frame 480×800/800×480, 1 bpp, MSB first, 1=black, 48 kB (p.25) | **arithmetic verified** | 48,000 B; consistent with `EINK_DISPLAY_SINGLE_BUFFER_MODE` |
| 29 | "Protected device storage" exists for revocation/floors (p.25) | **unsupported** | settings/state live on SD (`USER_GUIDE.md:843`); no flash-encryption/secure-boot evidence |
| 30 | CrossPoint lists XTC/XTCH/TXT/BMP; PDF out of scope (p.38) | **verified** | `README.md:23`, `SCOPE.md:59` |
| 31 | KOReader-compatible progress; ask-before-overwrite (p.39) | **verified** | `SyncEngine.h`; `USER_GUIDE.md:367,583` |
| 32 | Test untrusted/expired certificate on OPDS/sync (p.39) | **contradicted by code** | `setInsecure()` in `HttpDownloader.cpp:29`, `SyncRequest.cpp:19` |
| 33 | CrossPoint BLE is central; peripheral/broadcaster disabled (p.40) | **verified with caveat** | `platformio.ini#L276-L299`; NimBLE 2.5.1 `nimconfig.h:196-209`; x4c has no `custom_sdkconfig` |
| 34 | Furble 100 ms / 1022.5 ms advertising (p.40) | **verified** | `docs/companion.md:12-16` |
| 35 | Furble companion can't just be enabled (p.40) | **verified** | `docs/companion.md:5-23,70,100-110`; no server code in CrossPoint |
| 36 | 48 kB update at MTU 23; report MTU 23 separately (p.41) | **plausible; MTU differs by env** | tuned `ATT_PREFERRED_MTU=23`, x4c inherits core default |
| 37 | 920·0.8/21 = 35.05 mAh/day = 1.46 mA (p.46) | **verified** | 736/21; /24 |
| 38 | 5% budget = 1.75 mAh/day (p.58) | **verified** | 0.05·35.05 |
| 39 | Simulator X4C profiles + script verbs + default X4 (p.49) | **verified with naming fix** | `sample-platformio-macos.ini:127-145`, `README.md:52-66,193-262` |
| 40 | Simulator validates recovery/BLE heap (implied p.49) | **contradicted** | `build_src_filter` excludes flasher/OTA/`S31NimbleMemory` |
| 41 | CrossInk has an X4C build (p.16) | **verified** | `uxjulia/CrossInk` README "Supported Devices: Xteink X4 Classic" |
| 42 | Mbed TLS is the linked TLS library (p.56) | **contradicted** | wolfSSL 5.7.2 + `-DFREEINK_NET_WOLFSSL=1` |
| 43 | Disable Just Works but reuse Furble lifecycle (p.56) | **internally inconsistent** | Furble = Just Works + app HMAC (`docs/companion.md:100-110`) |
| 44 | Zero unsolicited Wi-Fi / both radios off (p.57/58) | **achievable, not default-absolute** | sleep Wi-Fi `main.cpp#L421-L433,#L483-L550`; page-turner Home start `RadioPolicy.h:34-40`; Sync On Sleep default off |
| 45 | FreeInk pin matches the build (p.16 "compare") | **mismatch, harmless** | H1 `dae6a49` vs submodule `564922d`; X4C blocks identical |
| 46 | `CMD:SCREENSHOT` only in test builds (implied p.16) | **contradicted** | unguarded at `main.cpp#L1080-L1085` |

---

## E. Corrections, in priority order

**E1 — Remove the second USB port and the USB-C assumption (p.14, 15, 40, 49).**
The X4C has no USB-C. It has one 4-pin magnetic pogo connector for charge and data; the retail box
includes a magnetic USB-C adapter. Rewrite p.15's "confirm … on two ports" as "confirm the pogo
adapter seats and carries data on both orientations of the magnetic connector (the connector is
polarity-keyed, so test both magnet orientations, not two ports)". p.49's "known data cable" becomes
"known magnetic pogo adapter"; p.14's "Verify cable and contacts" becomes "verify pogo contact
resistance and that D−/D+ (19/20) actually reach the pads". Field evidence that data works:
crosspoint-tools #56 ("mass-storage USB mode works").

**E2 — Add the native SD firmware update as the recovery route (p.15, 52).**
Name `SdFirmwareUpdateActivity` (Power+Down at boot → pick firmware.bin → validate → write inactive
slot → `ota_boot::switchTo`). It needs no USB, no unlocker and no PC. It is the correct "verified
supported recovery path" for p.52's rollback runbook. Also state its precondition (CrossPoint already
in one slot) and its weakness (untagged images pass validation, so it is not an integrity control).

**E3 — Treat the Chinese-edition install as blocked until proven (p.15, 16).**
Evidence at review time: CrossPoint's web-installer device list omits X4 Classic (`README.md:94`, also
on `develop`); the unlocker's supported firmware list is only CrossPoint/CrossInk (`README.md:83-87`);
open reports show the unlocker failing on CN X4C with `BadCertificate` on 2026-11-01 (#56) and
2026-12-08 (#78, stock `XTOS Licorice 20261203`); earlier report that the unlocker did not support
X4C at all and that stock SD update (Power+**Up**) does nothing (#3769). Add a dated check to G0 and
make "unlock path fails" a hard block, not a footnote.

**E4 — Resolve "do not write fuses" vs the unlocker (p.15).**
An unlock that can "permanently brick" or "permanently re-lock" is a one-way provisioning step. As
written, p.15 tells the reader both to use the official unlocker and never to write fuses. Choose:
either the fuse write is an explicit, written, single-unit acceptance criterion for the spare, or the
CN unit stays on stock and all work stays on host + stock. Do not leave both instructions standing.

**E5 — Move the travel shortcut off Confirm in the reader (p.18).**
Confirm-hold is already the "Menu long press" action (`USER_GUIDE.md:710`) and CrossPoint Sync is
bound to ~1 s (`:344`); the reader also uses 700 ms (chapter skip) and 400 ms (bookmark) holds
(`src/activities/reader/ReaderUtils.h:21-22`). A 650 ms Confirm hold preempts the 1 s sync and is
indistinguishable from the existing gesture. Use Home-only Confirm hold plus a chord in the reader
(bottom Left+Right as the plan already offers), or define the travel hold as strictly longer than the
existing menu hold and only when the travel feature is armed.

**E6 — Fix the "Until a chosen time" promise (p.22 vs p.57).**
p.22 offers a timed end and expects "zero periodic repaint" plus "deadline wake"; p.57 forbids a
periodic alarm and ships scheduled wake disabled. Say "until the next wake at or after <time>", gate
the timed option behind the p.57 experiment, and keep the default "Off" (which the plan already does).

**E7 — Correct the TLS library and the security baseline (p.39, 56).**
Replace "linked Mbed TLS library" with wolfSSL 5.7.2 (TLS 1.3). State plainly that the current OPDS
and KOSync clients call `setInsecure()`, so the p.39 tests for untrusted/expired certificates describe
a capability that does not exist yet. Add a hard gate: certificate verification on, trust anchor
pinned (or bundled CA set), tested against wrong host, expired cert, self-signed cert, and a redirect
to another origin, before any private travel data uses the network.

**E8 — Pick one BLE security model (p.41, 56).**
"Reuse Furble's connection lifecycle" means LE Just Works plus the companion's HMAC password
(`docs/companion.md:100-110`); "disable Just Works, require numeric comparison" means a new pairing
path. Decide, and make p.56's "neither must share its keys" concrete by naming the two key stores.

**E9 — Measure orientation and insets before p.24's geometry (p.14, 18, 24).**
`NO_FLIP` + "panel mount transform pending hardware" and bezel insets "carried from X4 Pro, pending
measurement" mean the portrait mount and the 448 px usable width are assumptions. Replace the
hardcoded 448 with `renderer.getOrientedViewableTRBL()` and add a gate that records the measured
transform, insets and controller variant per unit.

**E10 — Split debug and release measurements (p.16, 17, 18, 49).**
`x4c` is a debug env (250 ms serial wait, test hooks, LOG_LEVEL=2). Time p.18's p95 targets on
`x4c-gh_release`. Make `x4c-travel` extend `x4c-gh_release`'s flag set, not `x4c`.

**E11 — Close the serial screenshot path (p.16, 50, 51).**
`CMD:SCREENSHOT` is unguarded and dumps the framebuffer over serial in release builds. Put it behind
a compile flag that the private release disables, or refuse it while a travel view is foreground.
Add it to PR01 as a leak test, alongside the sleep-frame file and `/.crosspoint/reading_sessions.jsonl`
(which stores book paths and titles, `USER_GUIDE.md:581`).

**E12 — Complete the sleep-frame guard (p.22, 51, 53).**
Guard `saveSleepFrameBuffer()`, the two Quick Resume conditions, **and** the
`TRANSPARENT_CUSTOM`/`COVER_TRANSPARENT` paths. Add a cold-boot-after-power-loss test that searches
the SD card for the 48 kB frame and for ticket pixels.

**E13 — State the live-partition-table risk (p.15).**
X4C stock (`app1 0x7F0000`, `spiffs 0xFD0000`) ≠ `partitions.csv` (`0x650000`, `0xC90000`). The SD
flasher uses the live table, so record it after every install (`esptool read_flash 0x8000 0x1000`)
and prove OTA/SD updates target the slot you expect.

**E14 — Record the resolved FreeInk commit (p.16).**
Add `564922d1cf4d66f6df3829c3ffb94c171f7d143e` to `docs/build.lock` as the submodule pin; keep H1–H3
as the narrative source but note that the facts were re-checked at the pin (they are identical).

**E15 — Qualify "zero Wi-Fi" and "both radios off" (p.56, 57, 58).**
Default state supports the claim (Sync On Sleep off, page turner user-enabled), but sleep-entry Wi-Fi
exists for Sync On Sleep and plugin events, and the S3 page-turner radio may start at Home. Write the
release criterion as "zero unsolicited starts with Sync On Sleep, plugins and page turner off", and
test the "Sync On Sleep on + private ticket displayed" case separately.

**E16 — Gauge wording (p.46).** Say the CW2017 provides **no current measurement** (no sense
resistor, no coulomb counter; ±3% SOC, B8), and that BATINFO must be uploaded before SoC is valid
(H1:88-89). Keep "trends only".

**E17 — Simulator naming and limits (p.49).** Envs are `simulator_x4_classic` (SSD1677),
`..._uc8179`, `..._uc8279`. State that the simulator excludes the flasher, OTA switch, OTA updater and
S3 NimBLE memory unit, so recovery/BLE-heap gates need hardware. Pin a simulator commit (currently
`841f1db`).

---

## F. Recommended verification gates

| Gate | Test | Pass evidence |
|---|---|---|
| **G0-a** | Read the live table after every install; compare labels, offsets, sizes to `partitions.csv` and to H1's stock table | Dump archived; slot targets predicted and observed |
| **G0-b** | Recovery rehearsal on a spare: install A, install B via SD picker, return to A via SD picker; power-cut mid-write once | Device boots A after each step; the untouched slot still boots after the interrupted write |
| **G0-c** | Unlocker status for the exact CN unit and stock build, checked on the day of the attempt | Written go/no-go; open-issue links cited; fuse write either accepted in writing or not attempted |
| **G0-d** | Panel identity: VER-register ID, NVS `hw_calib/screenType`, driver chosen, orientation transform, insets | Per-unit record; simulator render matched to a panel photo at 1:1 |
| **G0-e** | Pogo data: mount USB MSC through the magnetic adapter, eject, remount; both magnet orientations | Host mounts and cleanly ejects; no "second port" assumption in the runbook |
| **G1-a** | Build `x4c-gh_release`; diff `.pio/build/x4c-gh_release/config/sdkconfig.h` for `CONFIG_BT_NIMBLE_ROLE_*`, ATT MTU, SPIRAM | Roles actually 0 (or documented as not), MTU recorded, heap recorded |
| **G1-b** | Shortcut latency and wake-to-scan on `x4c-gh_release` only, 100 trials | p95 within target; dev build numbers reported separately |
| **G1-c** | Hold-binding audit: enumerate Menu long press, CrossPoint Sync (~1 s), bookmark 400 ms, skip 700 ms, remaps | No travel gesture fires before or after an existing hold |
| **G2-a** | Sleep matrix: {Quick Resume, Transparent, Cover, Blank, Custom} × {manual, timeout, USB-powered} with a synthetic ticket on screen | Only the approved frame or neutral fallback survives; no ticket pixels on panel or SD |
| **G2-b** | Power loss during sleep, then mount the card on a host and search for the 48 kB frame / ticket strings | Nothing recoverable |
| **G4-a** | TLS: verification enabled + pinned anchor; wrong host, expired, self-signed, cross-origin redirect | Correct failures, no credential forwarding |
| **G4-b** | BLE role experiment: enable a GATT server in a throwaway env; measure free internal heap and largest block (Furble needs 8,320/4,224) | Roles and heap reported for the actual binary; fallback to cable if it does not fit |
| **G5-a** | Serial leak: on the release build with a travel view open, send `CMD:SCREENSHOT` | Refused, or proven absent from the private release build |
| **G6-a** | Optical bench on the real panel per p.24; insets and orientation from measurement | First-read ratio and latency per panel, plus a masked reference image |

---

## G. Not verified / limits of this review

- B1 (eu.xteink.com) was rate-limited (HTTP 429). The 920 mAh figure and "no USB-C / pogo pin" were
  confirmed from the indexed official listing and press coverage, not a direct fetch of the cited
  variant URL. Re-check the variant page before quoting it.
- B5/B6/B7 (docs.espressif.com) timed out. Statements that rely only on documented ESP-IDF behaviour
  (deep sleep drops BLE/Wi-Fi; OTA rollback requires `CONFIG_BOOTLOADER_APP_ROLLBACK_ENABLE`) are
  consistent with the code but were not page-verified. Note that the pinned tree does **not** enable
  rollback in `platformio.ini` and instead writes `otadata` directly, which is why p.15's "verify
  rollback separately" is the right instruction — treat rollback as **not present** until the built
  `sdkconfig.h` proves otherwise.
- I did not verify every reader hold binding, every OPDS auth path, or the Moonfin/Jellyfin side
  (out of the hardware/firmware focus).
- I did not test BLE behaviour, power draw or the panel on hardware. Nothing was flashed.
