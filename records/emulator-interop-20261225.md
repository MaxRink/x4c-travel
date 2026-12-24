# Android emulator <-> X4C simulator interoperability (25 Dec 2026)

- **Scope:** local emulator/simulator evidence only on synthetic fixture data;
  no physical X4C, BLE/link-v1, hardware SD commit, panel/optical/power claim
  or private credential/ticket data was involved.
- **Path:** TripDeck Android debug APK (AVD `tripdeck-ui`, Android 15, synthetic
  `mock_bahnautomation.py` on `127.0.0.1:18080`) -> Reader -> Build & share
  `.x4ct` preview -> pull from debug app cache via `adb exec-out run-as` ->
  stage as `/travel/import/tripdeck-preview.x4ct` on the CrossPoint simulator
  virtual SD card (`CROSSPOINT_SIM_SD`) -> headless
  `simulator_x4_classic_travel` Home -> Travel staging import and details
  render.
- **Code:** TripDeck main `d264a6e` adds
  `BundlePreviewBuilder.buildForReferenceSimulator` plus a DEBUG-only Android
  Reader export path using the public reference-kit test key
  (`x4c-travel/fixtures/keys/synthetic.json`); release builds keep the
  ephemeral random HMAC key. UI text labels the debug-only key behavior.
  `docs/X4C-INTEROP.md` in TripDeck records the recipe and limits. CrossPoint
  simulator code needed no change; the existing TravelStore staging import
  path accepted the file.
- **Verification:** TripDeck `:shared:jvmTest` and `:app:testDebugUnitTest`
  passed; `:app:lintDebug` passed; `scripts/check-forbidden.sh` passed;
  debug APK built (39 MB). Emulator export produced 2,944-byte bundle magic
  `X4CT1`, generation `1798156096613`, SHA-256
  `a207c684621499735ffacd16cd5f78d098f910648ca7922743016ecfa18ee0f3`.
  Simulator log: `Imported 1 staged bundle(s)`, `Using active slot a
  generation 1798156096613`; headless screen text showed the Android
  itinerary (`Berlin Hbf -> München Hbf`, both leg lines) and saved a 480x800
  BMP screenshot.
- **Artifacts (ignored session temp):**
  `tripdeck-x4c-interop/{tripdeck-preview.x4ct,android-reader-preview.png,x4c-travel-details.bmp,x4c-run.log,x4c-sdk-...}`.
- **Not done / gates:** no release-key enrollment, BLE `link-v1` transport,
  physical SD transfer/commit, verified trusted time on device, symbol/frame
  assets or live issuer data. The debug public test key must never be used for
  private content.
