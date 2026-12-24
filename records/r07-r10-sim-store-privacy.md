# Simulator store/import + privacy/restore slices (R07/R08/R10 — 24 Dec 2026)

- **Scope:** CrossPoint-only, feature-gated (`CROSSPOINT_TRAVEL_VIEW=1`) simulator/host
  work on the pinned X4C fork. No real X4C hardware, flash, panel, optical,
  battery, BLE or production key custody was touched or claimed.
- **Code:** CrossPoint worktree `crosspoint-sim-view`, branch
  `feat/travel-store-privacy`, commits
  - `ee57d4b` streaming two-slot bundle store and staged import (`/travel/import/*.x4ct`,
    `/travel-data/{a,b}`, floor/tombstones under `/state`), bounded streaming
    validation/asset reads; corrupt/stale/interrupted candidates fail closed.
  - `403b0f6` private-view guards: neutral sleep screen in all sleep modes,
    Quick Resume/transparent/cover bypass, `sleep_frame.bin` deletion, direct and
    `ScreenshotUtil` screenshot denial, feature-gated serial `CMD:SCREENSHOT`
    denial; 650 ms Confirm hold in readers pushes Travel over the live activity
    and Back restores the same reader state (page/chapter/font/rotation).
  - `6f0780e` host/simulator regression coverage and documentation.
- **Verification:** host `ctest` 1438/1438 passed (TravelStore 9/9,
  TravelView 7/7, BundleV1 89/89). Host fault tests cover revocation
  tombstones, generation-floor rollback, corrupt slot/state fail-closed and
  power-loss cuts; those tombstone/fault cases are host evidence, not
  simulator cases. Headless simulator checks pass on
  `simulator_x4_classic_travel`, `..._uc8179_travel`, `..._uc8279_travel`,
  cover-grid `simulator_x4_pro_travel`, and stock `simulator_x4_classic`
  for staged import/floor advance, corrupt/stale staging rejection and cleanup,
  corrupt active-slot fail-closed, sleep privacy in the exercised Quick Resume,
  transparent and cover-transparent modes, screenshot chord denial, exact
  reader restore, and feature-off stock gating (no Travel strings/symbols/Home
  tile).
- **Evidence:** ignored local artifacts under
  `crosspoint-sim-view/.artifacts/travel-store-privacy/` and
  `.artifacts/travel-store-privacy-check.log`; host log `.artifacts/host-ctest.log`.
  Commands and limitations are in `test/travel_view/README.md` (reproduce
  config added with `fb3b80b`; review fixes in `c56a752b`, `fc169a6b`,
  `d6e1a0e6`, `8de88833` correct the build command, harden state/auth/privacy
  and expand tests/guards; see `r11-review-fixes.md`).
- **Not done / still open:** serial input injection in the headless simulator
  (guard source-audited + host policy tested), real panel/optical/power soak,
  approved persistent sleep card/consent and low-power/revoked/time-uncertain
  selection, protected storage off SD/NVS, BLE/link-v1, device enrollment and
  production key custody, cable transfer UI. Protected floor/tombstones on the
  same SD card are not a physical-tamper control.
- **Status:** simulator evidence only; W04/W06/W07/W08 remain IN_PROGRESS in the
  formal queue (hardware/panel/consent gates open).
