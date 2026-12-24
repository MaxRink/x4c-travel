# X4C CN unlock guide follow-up (2026-12-24)

- **Scope:** documentation-only guide prepared for the user's own
  China-market Xteink X4 Classic (X4C), stock XTOS Licorice 20261218,
  USB-locked. No hardware was flashed, opened, unlocked or modified; W01
  remains BLOCKED.
- **Deliverable:** `docs/UNLOCK_X4C_CN.md` with pre-flight backup/charge
  steps, verified official `crosspoint-2.1.0-x4c.bin` asset and SHA-256
  `ec3eeadc15388c5eaf456c2ec2ebdeea0f16116c0286db70e77b9aee8ceec461`,
  the Licorice SD-card boot-menu route (Power + both side buttons, 5-7 s,
  USB power connected), refusal/fallback cases, known OTA Unlocker TLS
  failures on recent CN Licorice (#56/#78), and hardware-SPI recovery
  boundaries.
- **Why not the generic `/unlock` download:** the official page's
  `update.bin` is documented as the same firmware for X3/X4 (ESP32-C3), not
  X4C; the X4C asset must be the model-specific build.
- **Verification:** downloaded and hashed the 2.1.0 x4c asset locally
  (5,338,160 bytes; SHA-256 matched GitHub asset digest). Cross-checked
  official CrossPoint/Unlocker pages and community reports (#45, #56, #78)
  and local unit inventory `records/w01-hardware-2026-12-22.md`.
- **Not claimed:** not tested on the physical unit; no guarantee the stock
  20261218 boot menu accepts a custom X4C image on this exact revision; no
  stock restore image exists.
