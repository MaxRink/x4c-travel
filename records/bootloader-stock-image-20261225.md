# X4C bootloader and official stock image (25 Dec 2026)

Scope: static/host analysis only. No physical X4C was flashed, opened or
modified. The downloaded stock image and extracted files are session-temporary
and are not committed to this repository.

## Official merged X4C image

- Xteink public API:
  `https://api-prod.xteink.cc/api/v2/public/firmware/full-packages/latest?model_code=ESP32S3_X4_CLA`
- File: `Licorice 20261124-X4CLA-PROD-1124_135235_full-29A80203.bin`
- Size: `6,608,864` bytes (`0x64d7e0`)
- SHA-256: `8dba1f9ab695b394e1525ba9191a8e58c3f69e41574d6e9665305f357a2ab31d`
- Media type: merged full-flash image (bootloader, partition table and app),
  not an app-only OTA `.bin`.
- On 2026-12-20 this API returned Licorice 20261124 for `ESP32S3_X4_CLA`; the
  stock Wi-Fi update on the tested X4C then offered and installed
  `XT Licorice 20261218` (6.7 MB).

## Parsed content

| Region | Offset | Observed |
| --- | --- | --- |
| Bootloader | `0x0` | ESP32-S3, 16 MB DIO flash at 80 MHz, ESP-IDF `v6.1-dirty`, built 22 Nov 2026 15:14:17 |
| Partition table | `0x8000` | `nvs 0x9000/0x5000`, `otadata 0xE000/0x2000`, `app0 0x10000/0x7E0000`, `app1 0x7F0000/0x7E0000`, `littlefs 0xFD0000/0x14000`, `coredump 0xFE4000/0x1C000` |
| App | `0x10000` | project `dragon_example`, version `6c038dd0e-dirty`, ESP-IDF `v6.1-dirty`, built 24 Nov 2026, Secure version `0` |

Notes:

- The image bytes at `0x9000` (NVS) and `0xE000` (otadata) are `0xFF`; the
  merged image does not carry factory NVS. A full-chip erase/full flash
  clears `hw_calib/screenType`, Wi-Fi/settings and `otadata`. Preserve your own
  full 16 MiB dump first; NVS at `0x9000` is the only panel-controller source
  of truth on the X4C (no MISO probe).
- Older/factory X4C tables reported `spiffs` at `0xFD0000`; Xteink's current
  image expects `littlefs` there. A table-only replacement without Xteink's
  bootloader hung in a hardware test; flashing Xteink's merged image from `0x0`
  booted stock.
- The app image does not contain `emSign`/`eMudhra` root names. Trust strings
  present are from DigiCert, ISRG, GlobalSign, GTS/Google, Amazon, Sectigo,
  USERTrust, GoDaddy, Starfield and IdenTrust roots, plus custom
  `/lfs/tls_trust.bin` (`XTTR`) logic. The compromised eMudhra intermediates
  are therefore not a certificate workaround for the Unlocker TLS failures on
  this build.

## Hardware evidence from another X4C owner

Source: `jellydn/my-xteink` `docs/flashing-and-recovery.md`, `docs/desktop-app.md`,
`experiments/x4c-stock-roundtrip.md`, `experiments/x4c-stock-fullflash.md`
(checked 25 Dec 2026).

- Verified 16 MiB full-flash backup over USB on a USB-responsive X4C, then
  CrossInk app-slot install, then full flash of Xteink's merged image from
  `0x0`: Licorice 20261124 booted after one manual restart and its own Wi-Fi
  update installed Licorice 20261218.
- With a replaced table but the factory bootloader retained, stock hung and
  the bootloader rolled back to `app1`; restore of the prior full backup
  worked.
- On 2026-12-21 their X4C on Licorice 20261218 enumerated as `303A:1001`
  (Espressif USB Serial/JTAG) and `Read chip info` reached the ROM loader.
  Licorice 20261124 showed no serial port. Our W01 unit on 20261218 has not
  enumerated; re-test the pogo/data path and host before treating USB ROM
  download mode as unavailable.
- How to enter ROM download mode while a non-responsive stock build runs is
  still unresolved. If no port appears, external SPI flash access
  (CH341a/SOIC-8 or equivalent, 3.3 V, unit unpowered, two matching reads) is
  the remaining way to dump or restore the bootloader and NVS.

## Boundaries

- No X4C-compatible full image is unit-specific. Never restore another unit's
  NVS or an X3/X4/X4 Pro image.
- SD-card installs of CrossPoint/CrossInk are app-only and leave the stock
  bootloader/table in place; full-image flashing replaces bootloader, table
  and app.
- Do not write eFuses or use the generic X3/X4 Unlocker `update.bin`.

## Local references

- `docs/UNLOCK_X4C_CN.md`
- `records/w01-hardware-2026-12-22.md`
- `docs/FIRMWARE_COMPARISON.md`
