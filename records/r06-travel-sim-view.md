# Travel simulator view (ink work, 22/23 Dec 2026)

- **Scope:** CrossPoint-only, feature-gated travel card viewer built on the
  `bundle-v1` decoder. No panel, SD commit, sleep or radio integration.
- **Code:** CrossPoint worktree `crosspoint-sim-view`, branch
  `feat/travel-sim-view`, commit `79ea42c1bc259857b17ac7748d5c0e2f8b1cd74f`
  (parent `6178e4c` decoder; pinned baseline `ba85376`).
- **Files:** `lib/TravelCore/DisplayPolicy.*`,
  `src/activities/travel/TravelActivity.*`, feature-gated Home/ActivityManager
  wiring, `src/FeatureFlags.h`, i18n generator/build-flag handling,
  `test/travel_view/*`, `test/CMakeLists.txt`.
- **Simulator:** pinned `841f1db`; built five envs in one invocation:
  stock `simulator_x4_classic`, `simulator_x4_classic[_uc8179|_uc8279]_travel`,
  and a PSRAM `simulator_x4_pro_travel` for the cover-grid case (feature envs
  live in ignored local PlatformIO config).
- **Result:** headless simulator checks pass for all three X4C panel profiles
  with `synthetic-g1.x4ct` and `g2.x4ct`; details text verified; symbol frames
  match the fixture pixel-for-pixel; Back returns Home; corrupt bundle rejected;
  cover-grid Home does not expose a phantom Travel item. Stock feature-off Home
  is unchanged and contains neither Travel strings nor TravelCore symbols.
- **Tests:** `TravelViewTest` 5/5, `BundleV1Test` 87/87, full host CTest
  1425/1425, i18n unit tests 11/11, firmware size/stack checks.
- **Review:** independent reviewer found no blockers; two should-fix items were
  fixed (feature-off i18n cost; cover-grid phantom Travel) plus item selection,
  buffer release, label wrapping and corrupt-bundle/Back script coverage.
- **Not done / limits:** simulator is layout evidence only; no real panel,
  optical acceptance, two-slot commit/floor, sleep privacy, serial/screenshot
  blocking, BLE/link-v1, hardware enrollment or power claims. The decoder still
  needs a contiguous envelope; details over 4096 bytes are omitted in this
  slice.
- **Current status:** simulator travel view PASS for layout/decoder integration;
  R07/R08/R10 hardware and store work remain open.
