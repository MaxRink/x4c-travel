# X4C travel firmware readiness (25 Dec 2026)

Scope: host, simulator and ESP32-S3 firmware build evidence only. No physical
X4C was flashed, opened, measured or claimed as hardware-verified. Synthetic
fixtures and the public test key were used only in simulator builds.

## Source lock and public state

- CrossPoint base: `crosspoint-reader/crosspoint-reader`
  `ba853763a557c9a7ab407ca3f4d18a3a00c47804`; FreeInk submodule
  `564922d1cf4d66f6df3829c3ffb94c171f7d143e`.
- Fork: public `MaxRink/crosspoint-x4c`; working branch
  `feat/travel-store-privacy`.
- Firmware-readiness commit: `cd75cd7b` (`feat(travel): add device overlay
  build and durable file sync`), pushed to `fork/feat/travel-store-privacy`.
- `MaxRink/x4c-travel` is now public; its CI run on the 25 Dec docs commit
  passed all 4 jobs (Python 3.10/3.12/3.13 stdlib checks plus optical
  fixtures/frame round-trips; run `51811357971`).

## Firmware environments and builds

Build toolchain: PlatformIO Core 6.2.0 under Python 3.12.15 (private venv
outside the repositories), `pioarduino` `platform-espressif32` 55.3.311.
The original broken `~/.local/bin/pio` pipx interpreter was not used.

Added `[env:x4c-travel]` to `platformio.ini`:

```ini
[env:x4c-travel]
extends = env:x4c-gh_release
build_flags =
  ${env:x4c-gh_release.build_flags}
  -DCROSSPOINT_TRAVEL_VIEW=1
```

Default `x4c-gh_release` stays feature-off and unchanged in board/partition
offsets. Added `bool HalFile::sync()` to `lib/hal/HalStorage.{h,cpp}` (the
simulator HAL already exposed it) so `HalTravelStoreFs` performs the durable
flush required by `TravelStore` on device.

Build command:

```sh
pio run -e x4c-gh_release -e x4c-travel
```

Result: both environments `SUCCESS` (about 1m52s and 1m57s incremental).
No partition table or default board changes were made. The Travel device
build fails closed when no provisioned trust anchor exists and never falls
back to the public simulator key.

| Environment | Image | Size / hash |
| --- | --- | --- |
| `x4c-gh_release` (stock CrossPoint 2.1.0-era) | `firmware.bin` | 5,305,987 B flash used; SHA-256 `b6f8485db51c132a5b8c0e423a0d2bbd5e455ed55e19bfe04b31c23247619eb9` |
| `x4c-travel` (feature-gated Travel overlay) | `firmware.bin` | 5,309,987 B flash used, 113,500 B RAM (34.6%); SHA-256 `80a2ab81d035724f4b9946ebd428305015afa031d2edfe6886f6f0c14335407e` |

Artifact copy (outside git, session temp):
`/private/var/folders/m8/pc34gn012lb8d1g7cxd9m1p40000gq/T/opencode/x4c-firmware-ready-20261225/`
with `crosspoint-2.1.0-x4c-stock.bin`, `crosspoint-2.1.0-x4c-travel.bin` and
`SHA256SUMS.txt`. These are app-only `firmware.bin` artifacts; they are not
merged bootloader/partition images and were not flashed.

Feature gating check on ELF symbols: stock `x4c-gh_release` contains
0 `TravelCore`/`TravelActivity` symbols; `x4c-travel` contains 21.

## Host and simulator verification

- Host CTest after the HAL change: 1,444/1,444 tests passed (TravelStore
  14/14, TravelView 8/8, BundleV1 89/89 plus all existing suites).
  Evidence logs are in the session worktree under
  `.artifacts/final-host-build.log` and `.artifacts/final-host-ctest.log`.
- Simulator rebuilds after the HAL/overlay change: all five environments
  (`simulator_x4_classic`, `simulator_x4_classic_travel`,
  `simulator_x4_classic_uc8179_travel`,
  `simulator_x4_classic_uc8279_travel`, `simulator_x4_pro_travel`) `SUCCESS`
  under the pinned `crosspoint-simulator` `841f1db`. Simulator checks:
  **43 PASS, 0 FAIL** across all three X4C panel profiles plus cover/overlay
  and stock-gating programs (`.artifacts/final-travel-check.log`).
- `x4c-travel` host checks: `python3 scripts/check.py` 52 tests OK (1 optional
  optical skip in stdlib mode); with optical dependencies all 52 tests pass;
  `verify_offline.py` PASS; `tools/check_sources.py` 222 source IDs OK.
- TripDeck debug Android-emulator bundle -> simulator staging/render
  interoperability remains recorded in `records/emulator-interop-20261225.md`
  (synthetic fixture/ debug test key only).

## Still open / not claimed

- No real X4C display, optical scan, panel waveform/timing, battery/power
  soak, hardware button matrix, SD-card boot-menu install or SSP/OTA hardware
  run. W01 hardware record remains blocked for flashing.
- No production enrollment, trust anchor, secure key custody or encryption:
  `TravelActivity` device path refuses bundles until that exists.
- BLE `link-v1`, encrypted transport, FCC/region work, desktop/Android
  sender production path, camera bridge/direct driver and power measurements
  remain open in the refined queue; they are not claimed by this build.
- Everything above is source/host/simulator/build evidence only; no shortcuts
  across the hardware, issuer or crypto gates were taken.
