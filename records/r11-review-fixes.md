# Review fixes (R07/R08/W04/W06/W07/W08 follow-up — 24 Dec 2026)

- **Scope:** CrossPoint-only, feature-gated (`CROSSPOINT_TRAVEL_VIEW=1`) follow-up
  fixing review findings on `feat/travel-store-privacy`. Synthetic/simulator and
  host evidence only; no hardware, flash, panel, optical, battery, BLE, consent
  or production key-custody work was performed or claimed.
- **Base:** `fb3b80b2` (`docs(travel): add reproducible simulator config and commands`),
  which adds README reproduce commands and `test/travel_view/platformio.simulator.ini.example`
  (preserved).
- **Commits:**
  - `c56a752b` store/state/revocation/auth hardening and tests:
    missing `/state/revoked` fails closed; fresh protected state is initialized
    before any slot write and both state temp files are synced before replace;
    revocations merge stored state plus all valid slot manifests before
    load/publish; streaming HMAC verifies before manifest parsing; staging skips
    directory entries ending in `.x4ct`.
  - `fc169a6b` reader Confirm-hold gate shared by Epub/XTC (non-touch +
    `LP_MENU_DISABLED`) and host-testable fail-closed `ReaderTimePolicy`
    (unknown time/before start/after end/past refreshBy hides validity-sensitive
    items/symbols; explicit public synthetic fixture exempt).
  - `d6e1a0e6` privacy covers the activity stack and last painted private frame,
    clears/wipes Travel buffers on exit/sleep, routes sleep wake from foreground
    reader only, gates `SYNTHETIC_TEST_KEY` and fixture fallback to `SIMULATOR`
    (device Travel build refuses unprovisioned bundles), uses time policy.
  - `8de88833` simulator checks and README alignment (XTC restore, short-press
    stock menu, long-press/touch negatives, frontlight-over-Travel privacy,
    private sleep wake routing, staging directory, accurate mode/limits text,
    host `cmake --build` step).
- **Verification:**
  - `cmake --build .artifacts/host-build --parallel 4` exit 0.
  - `ctest --test-dir .artifacts/host-build --output-on-failure` → 1444/1444
    passed (TravelStore 14/14, TravelView 8/8, BundleV1 binary 89/89 unchanged).
    Evidence: `.artifacts/host-ctest-review-fixes.log`.
  - Simulator rebuilds (`simulator_x4_classic_travel`,
    `simulator_x4_classic_uc8179_travel`, `simulator_x4_classic_uc8279_travel`,
    `simulator_x4_pro_travel`, `simulator_x4_classic`) exit 0.
  - `check_simulator_travel.py` with three panel programs, cover-grid/overlay
    program and stock program → 43 PASS, 0 FAIL.
    Evidence: `.artifacts/travel-review-fixes-check.log` and
    `.artifacts/travel-review-fixes/`.
  - Stock `simulator_x4_classic` binary has 0 TravelCore/TravelActivity/
    SleepDisplayPolicy symbols and no Travel-only strings.
- **Not done / still blocked:** real X4C/X4 Pro flashing, panel optical/timing/
  waveform, power/battery/deep-sleep hardware readback, physical button bounce/
  remap/IRQ timing; approved persistent sleep card/personal-ID consent and
  issuer review; protected storage off SD/NVS, secure boot/encryption, device
  enrollment and production key custody; BLE/link-v1/authenticated transport,
  Android/desktop sender, cable transfer UI; verified RTC/timed wake and
  low-battery clear thresholds; headless simulator serial input injection
  (`CMD:SCREENSHOT` denial remains source-audited, not dynamically injected).
  Device `CROSSPOINT_TRAVEL_VIEW=1` build fails closed without a trust anchor;
  synchronous UI-task loading and memory/watchdog behavior remain host/simulator
  only until hardware validation.
- **Status:** simulator/host evidence only; hardware/consent/BLE/key-custody gates
  remain open.
