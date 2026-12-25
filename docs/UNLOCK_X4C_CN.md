# Unlocking / installing CrossPoint on a China-market Xteink X4 Classic (X4C)

Guide date: 2026-12-24
Unit on hand: Xteink X4 Classic (X4C), ESP32-S3, 16 MB flash, 800x480 B/W
button-only panel, 4-pin magnetic pogo connector. Stock firmware is XTOS
Licorice 20261218 (English UI except the Chinese power-off screen). USB data
and USB flashing are disabled/locked on this unit, consistent with
China-market / third-party units.

Read this whole page before doing anything. The steps below are based on
official CrossPoint documentation plus community reports on China-market
X4C units. They have NOT been run on this unit: nothing has been flashed,
opened, or unlocked yet. There is no unit-specific stock flash dump.

## What "unlock" means here

On a USB-locked X4C, installing CrossPoint does **not** re-enable USB
serial/JTAG or the browser web flasher. It installs community firmware
through the stock firmware's own update/bootloader path (normally an SD card
`update.bin` boot menu on recent Licorice). USB flashing stays locked after
CrossPoint is installed. Do not write eFuses or try to "unlock" USB.

Current progress with this unit (see `records/w01-hardware-2026-12-22.md`):
the pogo adapter charges, but no USB serial device, mass-storage volume or
bootloader serial interface has appeared. An earlier `Power + Up` probe did
nothing and used the generic `/unlock` download, which is for X3/X4
(ESP32-C3), not X4C.

## 1. Before you flash

1. **Charge and power:** charge the X4C to at least 50-80% (community
   reports used 100%); keep a USB power source connected to the pogo port
   during the flash. Do not flash on a nearly empty battery.
2. **Back up the SD card:** copy everything on the current microSD card to
   your computer first. Keep the original stock/Chinese files and fonts;
   community reports say fonts and Licorice may need them. Use a known-good
   card. Do not delete or format the original card until CrossPoint boots.
3. **Check stock firmware:** in stock Licorice, open
   `Settings > About device > System Update > Check updates` and install the
   latest Licorice if one is offered. Your `20261218` is newer than the
   community success reports (`20261027`, `20261124`, `20261203`,
   `20261209`), so the SD-card boot menu should be available. Early Licorice
   builds and pre-Licorice builds did not expose SD flashing; if your unit is
   ever downgraded/replaced with an older build, update to the latest
   Licorice over Wi-Fi first.
4. **Download the X4C image only:** from the official release page
   <https://github.com/crosspoint-reader/crosspoint-reader/releases/tag/2.1.0>
   download `crosspoint-2.1.0-x4c.bin` (5,338,160 bytes), or use the direct
   release URL
   <https://github.com/crosspoint-reader/crosspoint-reader/releases/download/2.1.0/crosspoint-2.1.0-x4c.bin>.
   Verify SHA-256:
   `ec3eeadc15388c5eaf456c2ec2ebdeea0f16116c0286db70e77b9aee8ceec461`.
   Only use the `x4c` asset. Do **not** use:
   - the generic `update.bin` from <https://crosspointreader.com/unlock>
     (it is documented as "the same firmware for X3 and X4", i.e. ESP32-C3,
     not X4C);
   - `crosspoint-2.1.0-x4pro.bin` or `crosspoint-2.1.0-x3-x4.bin`;
   - any of our simulator-only `crosspoint-x4c` feature-branch builds (they
     are not hardware-verified).
   Wrong-model firmware on a USB-locked X4C can brick the unit with no
   recovery path. If a newer stable release exists later, use its `x4c`
   asset and its own verified hash.
5. **Optional check:** if the official web flasher at
   <https://crosspointreader.com/install> sees the X4C over USB (select
   Xteink X4C, then stable), that is easier than SD. Given your unit has
   never enumerated over USB, expect it to stay invisible.

## 2. Recommended route: stock Licorice SD-card boot menu

Community reports for China-market X4C units on Licorice say this works
without the OTA Unlocker. The menu appears only when the device is fully off
and all three keys are held during power-on.

1. Copy `crosspoint-2.1.0-x4c.bin` to the **root** of the microSD card
   (outside every folder). Keep the filename; if the boot menu refuses to
   show it, rename it to `update.bin` and retry. Keep only one candidate
   image in the root.
2. Insert the card in the X4C.
3. Power the reader fully off (hold Power 5-6 seconds until the screen is
   off; if the first long press only locks/unlocks, press again).
4. Connect USB power to the pogo port. Keep it connected.
5. Press and hold **Power**, and while holding it press and hold **both side
   page-turn buttons** (left and right side keys). Keep all three held for
   about 5-7 seconds until the boot/flash menu appears. If that order is not
   recognized, power off and try holding both side buttons first, then Power
   (community reports vary; keep all three held during boot).
6. On the flash menu, confirm the listed file is `crosspoint-2.1.0-x4c.bin`
   (or `update.bin` renamed from it). Choose **flash now** / the left option
   as shown on the prompt, and confirm. Do not unplug power or press keys
   while the progress screen is active.
7. Wait for completion and automatic restart (about one minute). CrossPoint
   should boot to its Home screen. If the screen stays blank after the
   update completes, wait a minute, then hold Power 3-5 seconds to boot.

### If the SD menu does not appear or refuses the file

- Re-check that the file is the **X4C** image, at the SD root, not inside a
  folder; try renaming it `update.bin`.
- Try another quality microSD card (back up and restore your files).
- Make sure the device is fully off and USB power is connected; retry the
  three-button timing.
- Update stock Licorice over Wi-Fi again and retry.
- If the stock firmware shows an Error 9 / file-cannot-load style message,
  do not keep retrying random files; move to section 3.

## 3. Fallback: official OTA Xteink Unlocker

Use this only if the SD boot menu route above cannot work. The tool is
official but has known issues on recent China-market X4C/X4 Pro Licorice
builds.

1. Read <https://crosspointreader.com/unlocker> and download the official
   Xteink Unlocker for macOS from that page (source:
   <https://github.com/crosspoint-reader/crosspoint-tools>). It is a
   signed desktop app that runs a local hotspot and serves an OTA
   update; it does **not** unlock USB flashing.
2. In the Unlocker choose device **X4C**, Chinese region, and stable
   CrossPoint. Follow its hotspot instructions, then on the X4C open
   `Settings > ... > System Update` / `Check for updates`.
3. Known failure on recent CN Licorice (issues #56 and #78): the reader
   rejects the tool's TLS certificate (`BadCertificate`,
   `sni_available=false`), and Force HTTP mode gets no fallback. If this
   happens, stop; it has not changed the firmware. Do not try unsupported
   firmware in the Unlocker. The Unlocker officially supports only CrossPoint
   and CrossInk on locked units.
4. If the Unlocker fails, the remaining recovery/install route is hardware
   SPI access (CH341a/other programmer and SOIC-8 clip) described in
   <https://github.com/crosspoint-reader/crosspoint-reader/blob/develop/docs/fix-bricked-xteink.md>.
   That requires opening the unit, is not unit-verified, and needs a
   verified X4C-compatible stock image. Do not flash an X3/X4 or X4 Pro
   backup. Treat this as a last resort, not a step to attempt casually.

### Bootloader and full-flash note

SD-card installs are app-only: they keep the original stock bootloader,
partition table and NVS. The official Xteink X4C merged image
(`Licorice 20261124-X4CLA-PROD-1124_135235_full-29A80203.bin`, SHA-256
`8dba1f9ab695b394e1525ba9191a8e58c3f69e41574d6e9665305f357a2ab31d`) instead
contains the bootloader at `0x0`, partition table at `0x8000` and app at
`0x10000`; a full flash replaces all three and wipes NVS/otadata (including
`hw_calib/screenType`). Do not use a foreign unit dump. See
`records/bootloader-stock-image-20261225.md` for the parsed layout, hardware
reports and the open USB/download-mode question.

## 4. After CrossPoint boots

- Do not restore the stock firmware unless you have a verified X4C stock
  image and recovery route. USB flashing remains disabled.
- Future CrossPoint updates can use the normal update UI or, on X4C,
  `Settings > System > SD Card Firmware Update` with the correct `x4c`
  `.bin` file on the card. Keep the same model check and hash verification.
- Only after a stable CrossPoint install and a confirmed recovery path
  should you consider flashing our `crosspoint-x4c` Travel fork for the
  e-ink travel display; that fork is still simulator-only and not yet
  hardware-validated.

## Sources checked (2026-12-24)

- CrossPoint README, USB-locked warning:
  <https://github.com/crosspoint-reader/crosspoint-reader#usb-locked-devices-xteink-unlocker>
- Official SD install page:
  <https://crosspointreader.com/unlock>
- Official OTA Unlocker page:
  <https://crosspointreader.com/unlocker>
- Unlocker source and notes:
  <https://github.com/crosspoint-reader/crosspoint-tools>
- CrossPoint 2.1.0 release assets:
  <https://github.com/crosspoint-reader/crosspoint-reader/releases/tag/2.1.0>
- X4C China unit: upgrade to Licorice then SD flash with Power + both side
  buttons (comment):
  <https://github.com/crosspoint-reader/crosspoint-reader/issues/45>
- X4C China unit SD flash success and Unlocker TLS failure reports:
  <https://github.com/crosspoint-reader/crosspoint-tools/issues/56> and
  <https://github.com/crosspoint-reader/crosspoint-tools/issues/78>
- X4C hardware/board facts:
  <https://github.com/Free-Ink/freeink-sdk/blob/dae6a49a6fcfa1709a090c25ed4e691e8df4316d/docs/xteink-x4c-support.md>
- Recovery guide (external SPI programmer; for X3/X4, not a unit-specific
  X4C dump):
  <https://github.com/crosspoint-reader/crosspoint-reader/blob/develop/docs/fix-bricked-xteink.md>
- Unit inventory and current blocked state:
  `records/w01-hardware-2026-12-22.md`

## Boundaries

- No bot/protection bypass, account change, operator unlock code, or eFuse
  write is involved or permitted.
- This guide uses only your own hardware and official public firmware /
  community reports. It makes no guarantee: a wrong-model image or
  interrupted flash can permanently brick a USB-locked X4C.
- The X4C travel fork remains a synthetic/simulator deliverable until real
  hardware validation is performed.
