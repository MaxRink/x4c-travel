# X4C software comparison for the travel display purpose

Checked 25 December 2026 against project releases, READMEs and hardware reports.
No alternative firmware was flashed for this review and no private data was
used.

## Purpose and constraints

Our target is a phone-independent travel display on the X4 Classic (X4C):
open a book where left off, show a reviewed local travel card/symbol, return
to the same book, survive sleep and power loss without leaking transient
frames, and keep camera/BLE work optional. The baseline is cable/SD import;
BLE sync and direct camera control are later, conditional work. This requires:

- an X4C-specific build that runs on ESP32-S3 with the 7-button, no-touch,
  no-frontlight, 1-bit SDMMC board profile;
- public source we can fork and modify (custom activity, sleep/privacy guards,
  bounded store, encrypted bundle, time policy, optional BLE/camera hooks);
- a recovery route that works without USB on our Chinese-market unit (stock
  Licorice SD boot menu or CrossPoint SD updater once installed);
- an honest security boundary: no secure element or proven secure boot/flash
  encryption, so private content is Tier 0/1 only and bearer/payment codes are
  out of scope.

An alternative firmware is only useful to us if it is either (a) our primary
fork base, (b) a reference implementation for a missing feature, or (c) a
stock/control image. Reader-only features (stats, fonts, translated menus) are
not sufficient reasons to move our fork base.

## Decision

1. **Primary: CrossPoint Reader 2.1.0-era, our `MaxRink/crosspoint-x4c` fork.**
   It is MIT-licensed upstream code (combined image carries GPLv3 notice due to
   wolfSSL), has a dedicated `x4c` environment and active upstream development,
   and is the base the travel overlay is already built on.
2. **Recovery/control: stock XTOS Licorice (Chinese build on this unit) or
   XT Licorice Global** - keep the untouched stock image and SD recovery route
   as the way back. Stock is closed source and cannot provide the custom
   travel/privacy integration.
3. **Closest reference alternatives: CrossInk and Xerif.** Both are
   CrossPoint-derived, MIT-licensed, publish X4C assets and are useful for
   reviewing X4C display/ghosting fixes, reader UX, plugins, BLE page-turner
   code and update/recovery behavior. We do not maintain a parallel fork.
4. **Do not use for this purpose:** Papyrix (non-OSI NO CLAUDE license blocks
   this AI-assisted workflow and adds no travel hooks), CrossPink (source not
   published, X4C hardware support unconfirmed), CrossMux (no stable X4C
   build), XType (writer/typing firmware, X4C beta not hardware tested, changes
   bootloader/layout), Draftling (writerdeck, X4C untested), and the
   X4 Pro-only/C3-only forks below.

## X4C-capable software

| Software (latest checked) | X4C status and install | Source/license | Features relevant to us | Fit and risks |
| --- | --- | --- | --- | --- |
| **XTOS Licorice CN** (build 20261218 on our unit; CN channel `CH-PROD`) | Stock OTA/SD boot menu; X4C asset | Closed source; Xteink regional image and `.cn` services | Reader, TTF fonts, OPDS/KOReader/Calibre (Global notes; CN feature list differs), toolbox/InkApp, Bluetooth HID/page turner | Best untouched control/recovery anchor; region/app/cloud coupling; no fork, no custom privacy/time/camera integration; InkApp Passes is touch/swipe-oriented on X4 Pro and not a transport |
| **XT Licorice Global** (X4 Pro builds through 26120701; X4C builds through 20261218; EN channel `EN-PROD`) | Stock OTA; separate image/language data from CN | Closed source; Xteink `.cc`/global services | Same Licorice base plus EN/extra language data; OPDS/KOReader/Calibre and SD firmware update listed in Global notes; Bluetooth HID | Same limitations as CN. A region flag is not an image swap; CN/Global builds are separate. Useful only as stock reference or if a global-only reader feature is needed, not as our firmware |
| **CrossPoint Reader 2.1.0** (15 Dec 2026; upstream development active) | `crosspoint-2.1.0-x4c.bin`; web flasher, SD update; X4C supported since 1.6.5 | MIT original code; combined binary GPLv3 due wolfSSL; public source | EPUB/TXT/XTC/XTCH, SD plugins/Plugin Hub, OPDS/Calibre/WebDAV/KOReader sync, Bluetooth page turner (central), sleep screens, X4C profile | Primary fork base. No native travel bundle/store/camera/serial privacy flow yet; OTA issue #4829 reports 2.0.0 -> 2.1.0 Wi-Fi update stalls (use SD/app install carefully); debug `x4c` env enables serial test hooks and must not ship |
| **MaxRink/crosspoint-x4c fork** (our work; branch `feat/travel-store-privacy`, plus new `x4c-travel` build) | Fork of CrossPoint `ba853763` + FreeInk `564922d`; app-only build; public repo | MIT original code; GPLv3 combined-binary notice; public fork | Adds bundle-v1 C++ decoder, feature-gated Travel activity, two-slot staging store/import, generation floor/tombstones, time/eligibility policy, neutral sleep/screenshot guards, exact reader restore; host and simulator tests | Only firmware with our travel integration; hardware/panel/optical/BLE/key-custody validation remains open. Feature defaults off; simulator uses public test key; device build refuses unprovisioned bundles (fail-closed) until production key custody exists; BLE link-v1 and camera are not implemented |
| **CrossInk 2.1.0** (23 Dec 2026) | `firmware-x4-classic-v2.1.0.bin`; X4C hardware tested by an owner (CrossInk RC2 on X4C); SD/OTA | MIT (CrossPoint fork); public source | Reading stats, pre-indexing, book cover/layout controls, plugin compatibility, Sync on Sleep, X4C build; no PRs from maintainer | Useful reference for X4C stability/ghosting and reading UX; personal fork that does not take pull requests; no travel native hooks/encrypted store; maintaining a second fork would duplicate work |
| **Xerif 2.20.0** (16 Dec 2026; formerly XPoint) | `xerif-2.20.0-x4c.bin`; X4C listed supported/tested in community device tables | MIT original CrossPoint code; GPLv3 combined notice; public source | FreeType/TTF, reading stats, OPDS 2.0, WebDAV, JavaScript SD plugins/Plugin Hub, Bluetooth page-turner/radio code inherited from CrossPoint, signed OTA/dev slots | Strongest non-Primary reference for reading/TTF/plugins/BLE policies; fast-moving downstream fork with smaller community and its own release/signing channel; inherits reader scope, no travel bundle/store; license/notice same as CrossPoint but extra complexity |
| **CrossInk BookOrbit 2.0.0+bookorbit.2** (1 Dec 2026) | `firmware-x4-classic-v2.0.0-bookorbit.2.bin` | MIT fork plus BookOrbit integration | Adds BookOrbit catalog/sync server features | Requires BookOrbit server; BookOrbit AGPL additional terms and trust/licence concerns already recorded in the plan; no travel value; avoid |
| **CrossMux 2.0.0** (13 Nov 2026) | No X4C package in 2.0.0 or latest nightly assets (X4C is development-only) | Open source, CJK-focused CrossPoint fork | Plugins/Plugin Hub, EPUB layout, Bluetooth page turner, CJK | Not installable/released for X4C today; watch as reference only |
| **CrossLingua 1.7.0+crosspoint.2.0.0** (25 Oct 2026) | `crosslingua-1.7.0-x4c.bin` | MIT, CrossPoint fork | Bilingual reading/word lens | Based on older CrossPoint 2.0.0, no update since October; no travel hooks; not a base |
| **CrossPink 9.12.33** (25 Dec 2026) | `crosspink-x4c.bin` and `crosspink-light-x4c.bin` assets now exist | Release repo publishes binaries/checksums only; firmware source not public; personal-use disclaimer | Theme/reader changes derived from CrossPoint | X4C support explicitly not confirmed on real hardware; cannot audit/fork source; do not install on our unit |
| **Papyrix 1.40.1** (21 Dec 2026) | `papyrix-x4c.bin`; USB/SD; preserves NVS warning | MIT + NO CLAUDE License (MITNC-1.0); explicitly excludes Anthropic/Claude automated systems and derivatives | EPUB/FB2/MD/TXT, themes/fonts, printer | License blocks our agent-assisted workflow and redistribution/use by this tooling; limited travel/BLE integration; not eligible for reuse |
| **XType** (source checked 13 Dec 2026; X4C beta) | `XType-x4c.bin` and `CrossPoint-XType-x4c.bin`; web flasher; not device tested; replaces bootloader with dual layout | MIT | Distraction-free Markdown writing, dual-boot with CrossPoint, BLE keyboard | Writer tool, not a travel reader; beta X4C and rewritten bootloader/partition table are an unnecessary recovery risk |
| **Draftling 1.0.36** (active 25 Dec 2026) | X4C CMake preset exists; display backend says X4C not tested on hardware; no release assets | MIT | Writerdeck/notes on ESP32/Linux | No X4C hardware validation, no reader/travel stack, no prebuilt firmware; not suitable |
| **FreeInk SDK** (active 24 Dec 2026) | X4C board profile (`XTEINK_X4_CLASSIC`); library/SDK | MIT | Board drivers/HAL used by CrossPoint and other firmwares | Foundation/diagnostic fallback for a minimal custom app; rebuilding EPUB reader, recovery and UI is costly; we already consume it through CrossPoint |
| **Stock InkApp / Passes** (`inkapp.xteink.com/129-passes`, MIT app) | Runs inside stock Licorice toolbox on supported units; third-party pages are mostly X4 Pro/touch-centric | App-level Lua/InkApp; device firmware closed | QR, Aztec, Code128, ITF, PDF417 static pass display, notes, lock screen, brightness/frontlight on X4 Pro | Useful only as an optical/UI proof if it works with X4C buttons; swipe/frontlight design and lock-screen privilege are X4 Pro-oriented; not a general pass transport or encryption boundary; no custom time/revocation/consent store |

## Tools, simulators and excluded firmwares

- **CrossPoint Simulator** (`crosspoint-simulator`, pinned `841f1db`):
  host-only SDL simulator used for X4C layout checks; it excludes flasher/OTA/
  NimBLE memory paths and cannot prove panel optical contrast, power, recovery
  or BLE radio behavior.
- **Inkemu** (`ermakov-oleg/inkemu`): alternative Lua/UI emulator; useful for
  stock InkApp design reference only.
- **Xteink Unlocker 0.2.42** (8 Oct 2026): OTA hotspot tool, not USB unlock;
  supports only CrossPoint/CrossInk and fails on recent CN X4C Licorice with
  `BadCertificate` / no SNI (issues #56, #78, #4783). Not a recovery dependency.
- **my-xteink desktop app** (`jellydn/my-xteink`): open-source desktop flasher/
  backup/restore; tested on an X4C (full backup, app-slot install, full stock
  flash from `0x0`, stock update to 20261218). Tooling, not firmware.
- **Xteink official merged stock image** (Licorice 20261124, hash
  `8dba1f9a...`): contains bootloader at `0x0`, table at `0x8000`, app at
  `0x10000`; not a firmware we fork, but our stock recovery baseline. See
  `records/bootloader-stock-image-20261225.md`.
- **No X4C build currently / not applicable:** InkPointX 2.3.6 (X3/X4 C3),
  CrossNext 2.1.0 (X4 Pro only), Vellum 0.1.164 (X4 Pro only), Ink-boy 2.0.1
  (X4 Pro only), Microreader 2.0-dev.378 (original X4 C3, USB-unlocked only),
  INX 1.0.19/1.0.20 (X3/X4 C3), CPR-vCodex 1.6.5.7 (X4 C3 only), CrossPet/
  CrossPlant/inkboard (X3/X4 C3), Pocket Daily v1.7.0-beta.1 (no X4C asset;
  X3/X4 and X4 Pro builds), Glance V1.0.1 (original X4 C3 only). X4 Pro/C3
  images are never interchangeable with X4C.
- **Experimental multi-boot/launchers** (Inkwell, XType dual-boot, MicroSlate/
  eenk): not part of our delivery; they add partition/bootloader complexity
  and lack an X4C-owned recovery test.

## Our firmware readiness status

- CrossPoint fork branches: `feat/bundle-v1-decoder`, `feat/travel-sim-view`,
  `feat/travel-store-privacy` (pushed to `MaxRink/crosspoint-x4c`, which is
  public). Firmware commit `cd75cd7b` adds the `x4c-travel` PlatformIO
  environment and durable `HalFile::sync()`.
- The `x4c-travel` PlatformIO environment is a feature-gated overlay
  (`CROSSPOINT_TRAVEL_VIEW=1`) extending `x4c-gh_release`; default builds stay
  feature-off and contain no `TravelCore`/`TravelActivity` symbols. See
  `records/firmware-ready-20261225.md` for exact build/test results and
  checksums.
- Hardware/panel/optical/power/BLE/camera gates in `docs/REFINED_PLAN.md`
  remain open. No physical flash was performed; no claim of hardware/optical
  verification is made.
- `MaxRink/x4c-travel` is public and contains only synthetic fixtures,
  planning/research, specs and public test keys; its CI run `51811357971`
  passed all stdlib matrix and optical jobs on 25 Dec 2026.

## Sources checked (25 Dec 2026)

- Xteink official update API and firmwares page; Reddit X4C Licorice release
  notes; `einktools.com/xteink-firmware`; `einktools.com/guides/xteink-licorice`;
  `readwithpro.com` Licorice CN/Global comparison.
- CrossPoint releases 2.1.0/2.0.0 and issue #4829; `crosspointreader.com`
  install/debug/unlock pages; `crosspoint-tools` issues #44/#56/#78/#4783.
- CrossInk v2.1.0 release notes; Xerif v2.20.0 and README; CrossMux 2.0.0
  assets; CrossLingua v1.7.0 assets; CrossInk BookOrbit v2.0.0+bookorbit.2.
- CrossPink releases 9.12.33 and README; Papyrix README/LICENSE; XType README
  and flasher; Draftling repository/HARDWARE; FreeInk SDK; Passes InkApp page.
- `jellydn/my-xteink` `docs/flashing-and-recovery.md`, `docs/desktop-app.md`,
  `experiments/x4c-stock-fullflash.md`, `experiments/x4c-stock-roundtrip.md`.
- Local evidence: `records/bootloader-stock-image-20261225.md`,
  `records/w01-hardware-2026-12-22.md`, `docs/REFINED_PLAN.md`.
