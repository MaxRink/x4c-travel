# Camera / Furble verification — plan pages 12–13, 17, 40, 42–45, 49–54

**Reviewed:** plan text dated 22 Dec 2026; Furble at `c008086862b9f56941b0cce6ac6544a0d4983a3b` (`c0080868`, origin/master, 2026-12-02). Local HEAD `8feaf591` was left detached and untouched. No repository was modified; every build ran from a `git archive` snapshot in the session temp dir.

## 0. Verdict

The Furble half of the plan is **largely accurate and unusually well hedged**. The protocol facts, UUIDs, trigger payloads, simulator, golden corpus and portable-TU claim all check out. The problems are of *scope* and *missing safety detail*, not invented evidence:

1. **The three-TU export is real but too small.** It is a correct characterization subset, not what either the bridge or the direct driver needs. `CompanionAuth` (the challenge flow the plan relies on) and the pure time encoders are portable too and are omitted.
2. **The direct-driver effort is understated.** Every vendor class is a `NimBLEClient`; `Scan` also creates a local GATT server, and Sony discovery needs the peripheral role. The plan's preferred "central only" radio direction (p40) conflicts with that.
3. **Per-profile claims are accurate where stated, but three constraints are missing:** DJI has *no still capture* (its "shutter" toggles video), LUMIX pairing is session registration rather than SMP bonding, and Fujifilm Basic is superseded on current bodies.
4. **Bridge safety has a hole the plan does not name:** the companion password is *optional*. With no password, a bonded peer is treated as authenticated and can fire the shutter (`FurbleCompanionAuth.cpp:40-45`). The plan says "use a configured password"; it should say "mandatory".
5. **The intervalometer policy is a removal, not a reuse.** Furble already persists resume state and auto-resumes across a timed wake (`src/FurbleUIIntervalometer.cpp:96-157`). The plan's "no automatic reboot resume" must be implemented by deleting that behavior.
6. **Branch state is benign.** `c0080868` is exactly origin/master. Detached HEAD `8feaf591` is an ancestor, 3 commits behind; only CI flags, docs and debug-env build flags differ, so camera code and tests are identical. The pin is suitable.

## 1. Repository and source state

| Question | Evidence | Answer |
| --- | --- | --- |
| Is `c0080868` on origin/master? | `git rev-parse origin/master` → `c0080868…`; `git log -1 origin/master` → *"ci: trim the reproducible and debug firmware matrices on pull requests (#567)"* | Yes, it is the tip |
| Is `8feaf591` descendant or divergent? | `git merge-base --is-ancestor 8feaf591 c0080868` → true; `git rev-list --left-right --count HEAD...origin/master` → `0 3` | Ancestor, 3 behind, **no divergence** |
| What differs across the 3 commits? | `git diff --stat 8feaf591 c0080868` | `README.md`, `platformio.ini`, `docs/supported-hardware.md`, `docs/*`, `tools/*`, added `tests/test_remap_doc_citations.py`. **No `lib/`, `src/`, `include/` or `tests/host` change** |
| Is the pin stable/tagged? | `git tag --contains c0080868` → empty | Not tagged; pin by SHA + checksums (as the plan says) |
| Is X14 upstream a useful comparison? | local `upstream/master` = `0cac22a`; `--left-right --count upstream/master...c0080868` → `1 1550`; `gh api repos/gkoh/furble` → `pushed_at 2026-09-14` | Upstream is **3 months stale and ~1,550 commits behind**. "Compare X14 for fixes" is low yield; the fork is now the reference |
| License | `LICENSE` at pin | MIT (Copyright 2020 Guo-Rong Koh); attribution is simple |

**Drift risk:** anyone who builds/tests at the local detached HEAD is 3 commits behind the pin. Harmless for camera claims, wrong for a "pinned build" claim. Record the SHA, not "master".

## 2. Claim-by-claim evidence (all paths at `c0080868`)

| # | Plan claim (page) | Evidence | Verdict |
| --- | --- | --- | --- |
| 1 | RF01: three C++17 programs built and run against pinned files (p42) | `lib/furble/protocol/{CameraListProtocol,FujifilmProtocol,AdvertisementProtocol}.{h,cpp}` include only `<algorithm> <array> <cctype> <cstddef> <cstdint> <cstdio> <cstring> <limits> <string> <string_view> <vector>` | **Confirmed by reproduction** (see §3) |
| 2 | Those runs establish a portable subset, not camera support (p42) | 3 TUs = 131 + 206 + 138 = **475 lines**; `lib/furble/Camera.h` and every vendor header include NimBLE | **Correct and correctly hedged** |
| 3 | The saved-camera index is not the companion packet format (p42 RF03) | `CameraListProtocol.h:12-25` = 4-byte header + 16-byte name + `u32` type + `u8` id; `docs/companion.md:49-64` = 8-byte status header + `name_len` + name | **Correct; keep this warning** |
| 4 | Cameras characteristic `b57f4f63…` (p43) | `include/FurbleCompanion.h:33`; `docs/companion.md:40` | **Exact** |
| 5 | Trigger characteristic `b57f4f62…` (p43) | `include/FurbleCompanion.h:32`; `docs/companion.md:76`; created `WRITE \| WRITE_ENC`, max length 4 at `src/FurbleCompanion.cpp:409` | **Exact** |
| 6 | 2-byte ops; 4-byte timed shutter with LE hold (p43) | `docs/companion.md:84-95`; `tests/protocol/golden/trigger/`: press `0101`, release `0100`, focus `0102/0103`, timed `01042c01` (300 ms), `0104ffff`; validation at `src/FurbleCompanionService.cpp:1279-1283` | **Exact** |
| 7 | List ends at camera id `0xff` (p43) | `docs/companion.md:64` | **Exact** |
| 8 | State re-published every 30 s; not proof of an image (p43) | `docs/companion.md:66`; the plan's caveat is the right reading | **Exact** |
| 9 | Just Works lacks MITM; use companion password + challenge (p43) | `docs/companion.md:104-113`; `src/FurbleCompanionAuth.cpp` (pure C++, injected HMAC/nonce); golden vector `tests/protocol/golden/companion_auth.json` | **Correct; but password is optional — see §6** |
| 10 | Enrolling the reader may displace the prior companion (p43) | One companion bond; stale bond dropped on address change (`docs/companion.md:114`); `releaseHeldCommands()` on disable (`src/FurbleCompanion.cpp:326`) | **Correct; one companion link at a time** |
| 11 | Advertising 100 ms fast / 1022.5 ms slow (p40) | `include/FurbleCompanionAdvertising.h:10,15`; `docs/companion.md:12-18` | **Exact** |
| 12 | CrossPoint build disables peripheral+broadcaster; tuned SDK ≠ x4c base (p40) | `crosspoint-reader@ba85376 platformio.ini`: base build_flags include `${ble_page_turner.build_flags}` (line 39) and `${ble_page_turner.lib_deps}` (161); roles `n` and MTU 23 at 279-283; `NimBLE-Arduino@2.5.1` at 293; `[env:x4c] extends = base` at 554. `custom_sdkconfig` is only inherited via `firmware_tuned` (226), which x4c does not extend | **Confirmed, including the plan's own hedge** |
| 13 | Furble uses ESP-IDF + esp-nimble-cpp (p44) | `platformio.ini:25` `framework = espidf`; `src/idf_component.yml:2-3` `h2zero/esp-nimble-cpp 2.5.0` (vendored, patched) | **Exact** |
| 14 | "Never link both BLE host stacks" (p44) | A5 = NimBLE-Arduino 2.5.1; A6 = esp-nimble-cpp 2.5.0. Both are C++ wrappers over Apache NimBLE and export the *same* class names | **Imprecise wording**: it is a duplicate-symbol/API collision, not two host stacks |
| 15 | Fujifilm Secure X100VI has command-level evidence, capture pending (p44) | `README.md:116` "secure connection and shutter command verified, physical capture pending" | **Exact** |
| 16 | Canon Remote for shutter; Smart adds location complexity (p44) | `README.md:166-168` feature table; `camera-remotes.md:15-16` | **Accurate** |
| 17 | Nikon Remote is shutter-only; do not promise Smart pairing (p44) | `README.md:170-171`; `camera-remotes.md:13,60-72` "shutter only"; table: Nikon Smart scanning only, pairing/shutter/focus/GPS ✗ | **Accurate and important** |
| 18 | Ricoh GR IV HDF / PENTAX: verify capture mode, numeric comparison, standby, bounded wake (p44) | `README.md:122-140`; `camera-remotes.md:118` (`{0x01,0x01}` = capture with AF, no focus-only op); `lib/furble/Ricoh.cpp:172-205` numeric comparison | **Accurate** |
| 19 | Sony: discovery needs a GATT server; payload size for location (p44) | `lib/furble/Scan.cpp:75-83` unconditionally `NimBLEDevice::createServer()`; `src/FurbleCompanion.cpp:771` "server is shared with Sony camera name discovery"; geo handshake and ~100 B packet (`camera-remotes.md:51-58`) | **Confirmed — and it contradicts central-only** |
| 20 | LUMIX/DJI last; never replay a video toggle (p44) | `README.md:150-161`; `camera-remotes.md:119-120` | **Understated** (see §5) |
| 21 | Timers: monotonic exposure scheduling, one worker (p45) | `esp_timer_start_once` for timed shutter (`FurbleCompanionService.cpp:1328`); release-first queue rule (`FurbleControl.cpp:170-222`); sim `bulb-timer.txt` asserts 1 press / 1 release | **Sound** |
| 22 | Intervalometer: absolute deadlines, no catch-up, no auto-resume (p45) | `src/FurbleUIIntervalometer.cpp:96-157` restores a persisted resume record, consumes a timed wake, and resumes; `include/FurbleUI.h:560` `RESUME_WAKE_MARGIN_S = 15` | **Plan is a policy change, not reuse** |
| 23 | Furble simulator builds and runs peer scenarios (p49) | `docs/sim.md:94,107`; `sim/build.sh:540` emits `furble-sim`; I built and ran it (§3) | **Confirmed, with unlisted prerequisites** |
| 24 | Golden trigger packets are the conformance oracle (p43, p49) | `tests/protocol/README.md:3` (no ESP-IDF/NimBLE/Android deps); `make -C tests/protocol test` passed | **Confirmed; separate from the simulator** |
| 25 | Keys/credentials need a documented boundary (p50) | `src/FurbleSettings.cpp:343` stores the companion password with `prefs.putString(...)`; `lib/furble/CameraList.cpp:2,34` saved cameras in NVS | **Caution warranted: plaintext NVS, no flash-encryption claim** |
| 26 | CA01: exact packet sizes, no replay, release outranks render/sync (p51) | Goldens 2 vs 4 bytes; `companion_auth_test.cpp` asserts replay refusal; `FurbleControl.cpp` release-first queue | **Sound** |
| 27 | Keep the existing targets green before bumping the pin (p42) | `.github/workflows/main.yml:101-108` (host CMake/ctest), `protocol-tests.yml`, `camera-tests.yml`, `android.yml`, `apple.yml` | **Exists** |
| 28 | Reuse Furble Android Gradle/Kotlin/BLE lifecycle (p17) | `companion/android/app/build.gradle.kts:16-21` (single `app`, `com.furble.companion`, minSdk 26); `AndroidManifest.xml` has one `CompanionDeviceService`; `CompanionPresenceService.kt:8-10` "never becomes a foreground service"; `docs/companion-test-coverage.md:10,54` | **Partly reusable**: codecs, GATT session pattern, Robolectric/JVM tests. No background service, no `androidTest`, no end-to-end test |

## 3. What I actually ran (pinned snapshot, no repo writes)

| Check | Command | Result |
| --- | --- | --- |
| Portable TUs, standalone | `clang++ -std=c++17 -Wall -Wextra -Werror` on the 3 tests + pinned sources | All 3 build; all 3 **pass** (53 + 48 + 9 checks) |
| Existing host harness | `cmake -S tests/host -B <tmp>` then build the 3 targets | All 3 build and **pass**; configure exposes **238 tests** |
| Existing standalone camera project | `cmake -S tests/camera -B <tmp>`, `ctest` | `camera_protocol_tests` **passed** (155 `CHECK` sites; 3 TUs + Blowfish) |
| Companion protocol corpus | `make -C tests/protocol CXX=clang++ test` on the snapshot | `protocol conformance passed: 42-byte location, 20-byte status, settings TLVs, triggers, and UUIDs` |
| Portability gate | `python3 tools/check_portability_inventory.py` | `portable contract: clean`; 24 contract files, 33 manifest files; **camera library direct coupling: Arduino, ESP-IDF, FreeRTOS, NimBLE** (67 files) |
| Simulator | `FURBLE_SIM_BUILD_DIR=<tmp> FURBLE_DEP_ROOT=…/.pio/libdeps/m5stick-s3 FURBLE_LVGL_DIR=<tmp>/lvgl sh sim/build.sh` | Built `furble-sim` (62 MB) in ~5 min |
| Sim scenarios | `furble-sim --script sim/scenarios/e2e/{connect-flow,button-hold-repeat,bulb-timer,peer-fuji-secure-write}.txt` | All exit 0, assertions pass |
| Wire bytes | `peer-fuji-secure-write.txt:5-7,23-33` | press = `0100` then `0200`; release = `0100` then `0000`; 3→7→9 GATT writes asserted |

**Not run:** the other 235 host tests, the Android Gradle suite, the Apple suite, any PlatformIO firmware build, and anything on physical hardware. The kit named on p42/p49 was not provided, so "the kit contains a repeatable compiler script and source checksums" is unverified.

**Simulator prerequisites the plan omits:** SDL2, clang, `make`, PlatformIO libdeps (M5GFX, M5Unified, TinyGPSPlus), and an **LVGL 9.4.0 source tree**. In the read-only checkout `managed_components/lvgl__lvgl` is empty, so `sh sim/build.sh` fails immediately at `sim/build.sh:98-101` until LVGL is fetched. The default output dir is `<repo>/sim/build`; set `FURBLE_SIM_BUILD_DIR` to keep the repo clean.

## 4. "Refactor Furble once and keep both targets" — does the export make sense?

**Yes as far as it goes; no as the whole plan.**

*What is genuinely portable today*
- `lib/furble/protocol` (24 files) passes a repo-enforced gate: `tools/check_portability_inventory.py:24-30` forbids Arduino, ESP-IDF, FreeRTOS, M5Unified/LVGL, NimBLE in that directory and in `lib/hal`, and `tools/portable_core_manifest.txt:3-26` lists the same files.
- A standalone consumer already exists: `tests/camera/CMakeLists.txt:5,11-27` compiles the 3 TUs at C++17 with `-Werror`.
- The plan's "create a CMake interface" is therefore *mostly already done*; the missing piece is a reusable target, not a new list.

*What is not portable, and is what the milestones need*
- **Every vendor header includes NimBLE** (`Fujifilm.h`, `FujifilmSecure.h`, `Ricoh.h`, `Sony.h`, `NikonBase.h`, `NikonRemote.h`, `NikonSmart.h`, `CanonEOS.h`, `Lumix.h`, `DJIOsmo.h`, `Camera.h`, `Device.h`). `Camera.cpp` is 1,686 lines; the vendor `.cpp` set is ~4,000 lines, and all of it is written against `NimBLEClient`/`NimBLERemoteCharacteristic` plus FreeRTOS/`esp_timer`.
- **`Scan` creates a GATT server** even for camera discovery (`Scan.cpp:75-83`), and Sony needs the camera to read the remote's name (`FurbleCompanion.cpp:771`). The CrossPoint X4C build compiles peripheral/broadcaster out, so a Sony direct driver requires a **radio-role change**, not just a new class.
- **31 camera host test files** (the host suite defines 238 tests) exercise device-level behavior through `lib/testing/nimble` + `lib/testing/peer`: registration gate, stale bond, missing shutter characteristic, RPA/saved identity, Ricoh wake/sleep gate, LUMIX session, Sony geo. None of that is in the 3 TUs.
- **Battery and power are board backends**, not portable: `include/FurblePower.h` and `include/FurblePowerBackend.h` are per-PMIC/per-gauge. Nothing battery-related transfers to the X4C's CW2017; only the policy shape does, and p14 already owns that work.

*Concrete corrections*
1. **Add `src/FurbleCompanionAuth.cpp` + `include/FurbleCompanionAuth.h` to the export.** It compiles standalone in C++17 with no NimBLE/ESP symbol (verified), has an injected HMAC/nonce seam, and a golden vector (`tests/protocol/golden/companion_auth.json`). Plan p43's "existing challenge flow" is otherwise not exported at all.
2. **Add the clock encoders** `UtcTime.h`, `CanonTime.h`, `RicohTime.h` (pure, header-only, already tested by `canon_time_test`/`ricoh_time_test`). They are needed for the p45 geotag/clock feature.
3. **A CMake interface cannot be consumed by CrossPoint.** CrossPoint is `framework = arduino` (SCons/LDF), not ESP-IDF CMake. Vendor the files via `lib_extra_dirs`/`symlink://` (the repo already symlinks `freeink-sdk` libs, `platformio.ini:160-174`) or a pinned copy with checksums; use the CMake target only for the Furble host suite.
4. **Timebox a compile spike before assuming a rewrite.** I compared the two wrappers: `NimBLE-Arduino@2.5.1` and the vendored `esp-nimble-cpp 2.5.0` have **identical** `NimBLEClientCallbacks` signatures (`onPassKeyEntry`, `onPassKeyDisplay`, `onAuthenticationComplete`, `onConfirmPasskey(NimBLEConnInfo&, uint32_t)`) and identical `NimBLEConnInfo::isBonded`, plus the same `NimBLEDevice` methods Furble uses (`injectConfirmPasskey`, `getSecurityPasskey`, `deleteBond`, `setOwnAddrType`, `setSecurityIOCap`, `deleteClient`). A 2–3 day spike compiling `Camera.cpp` + one vendor driver against NimBLE-Arduino could replace a 4-week reimplementation with a port. This is the single highest-leverage unknown in the camera plan and it is not mentioned.
5. **The intervalometer extraction is smaller than claimed.** `FurbleUIIntervalometer.cpp` includes `<Preferences.h>`, `<lvgl.h>`, `FurblePlatform.h`, `FurbleTimeKeeper.h`; the reusable parts are `validResume()` and the wake-margin arithmetic, not a clock-injected scheduler. Write the new scheduler; reuse `TimeKeeperPolicy` (`src/FurbleTimeKeeperPolicy.cpp`) and `tests/host/time_keeper_policy_test`.
6. **The 3-TU test evidence is already in two places.** Point the plan at `tests/camera` and the three `tests/host` targets (`tests/host/CMakeLists.txt:860-886`) instead of promising a new kit script.

## 5. Per-profile verification and corrections

| Profile | Plan says (p44) | Verified reality | Correction |
| --- | --- | --- | --- |
| Fujifilm Basic | "Fujifilm Basic / Secure" | `camera-remotes.md:10`: Basic pairing service is **absent on current bodies**, "superseded" | Plan by exact body + firmware; do not treat Basic as a fallback for a modern body |
| Fujifilm Secure | "X100VI Secure has command-level evidence… confirm stored image, reconnect and explicit focus" | Correct. Two bodies of one model collide on the name fallback (`CameraListProtocol.h:56-80`); RPA rotates; `camera-remotes.md:11` records X100T/X100VI/X-S20/X-E5 | Add: saved-identity collision, stale bond, and the CHR_NOT1 registration gate (`fujifilm_registration_gate_test`, `fujifilm_stale_bond_test`) |
| Canon Remote | "Use Remote for shutter tests" | Correct: one byte `0x8c` press / `0x0c` release; GPS ✗ | Accurate |
| Canon EOS Smart | "Smart adds complexity for location" | Also adds a **60 s accept/reject wait** and an identity write sequence (`camera-remotes.md:94-99`) | Add the pairing wait to the UI/state machine and the 30 s prompt budget |
| Nikon Remote | "treat as shutter only" | Correct: `{0x02,0x02}` / `{0x02,0x00}`, four-stage pairing, no focus/GPS | Accurate |
| Nikon Smart | "Do not promise Smart pairing" | Correct: appears in scan, does not pair | Accurate; consider hiding it entirely |
| Ricoh GR IV HDF | "verify capture mode fresh… numeric comparison, standby, bounded wake" | Correct, plus: `TIMER_2S` enum exists but is **unused**; a standby body gets one reconnect attempt with a 5 s timeout and 2 s poll, and a stalled handshake can hold the press longer than those budgets (`README.md:122-140`) | Add the "stalled handshake holds the press" case to the cancellation test |
| PENTAX | "validate every variant separately" | Only K-3 Mark III / Monochrome share the Ricoh path; K-1/K-1 II/KP/KF/K-70 are **Wi-Fi only and unsupported** (`README.md:154-160`) | State that explicitly; "every variant" implies broader support than exists |
| Sony ZV / ILCE | "separate generations; check discovery that needs a GATT server; negotiated payload" | Correct. ILCE 2019 clears tag 0x22 bit 1 and has no DD30/DD31; location is a ~100 B packet needing a larger MTU | Add: **peripheral role required**; ZV-1F is the only tested ZV |
| Panasonic LUMIX | "host-only/experimental, last" | Untested; **pairing is LUMIX session registration, not SMP bonding**, and a fresh S5II may need a Lumix Sync first pair (`README.md:150-156`; `lumix_session_test`) | Add the non-SMP pairing constraint and the "no focus opcode" fact |
| DJI Osmo | "video toggle must never be replayed" | Correct, but **there is no still-capture command at all**: each press toggles video start/stop (`camera-remotes.md:120`) | Say so. A DJI body cannot satisfy G6 "one photograph" and CA02 file counting would still "pass" while producing video |

## 6. Trigger and state-machine safety — what Furble does, what the plan misses

Verified behavior at the pin:
- Trigger ops are exactly 2 bytes (0–3) or 4 bytes (op 4); anything else is dropped (`FurbleCompanionService.cpp:1279-1283`).
- Press is de-duplicated by `m_ShutterHeld`; a second press before release is ignored. Timed shutter sends press then an `esp_timer` release (`:1318-1330`, `:1349`).
- **No vendor driver times a hold out.** `FurbleControl.cpp:98-102`: "the camera holds whatever that press asserted until the matching release arrives… a dropped release is the shutter held." Release commands are protected from a full queue (`:170-222`).
- Held commands are released on companion disable (`FurbleCompanion.cpp:326`); the companion trigger is rate-limited to 10 commands per 1 s window (`:1263`).
- There is **no armed state** in Furble. Any authenticated peer can fire while `Control` is ACTIVE.
- With **no companion password set**, `onConnected()` sets the state to `AUTHENTICATED` (`FurbleCompanionAuth.cpp:40-45`), so `allowsProtected()` passes and a merely bonded (Just Works) central can shutter. The password is stored as a plain NVS string (`FurbleSettings.cpp:343`).

Missing from the plan:
1. **Make the companion password mandatory on both ends** for any camera-capable bridge; "use a configured password" is too soft. Add a test: unset password ⇒ trigger refused (today it is accepted by design).
2. **One companion link at a time.** The X4C bridge displaces the phone; the plan asks to document reconnect but not that concurrent phone monitoring is impossible.
3. **Do not reuse the companion password as a strong secret.** It is plaintext in NVS; treat it as an authorization gate, not a key.
4. **No vendor hold timeout.** A dropped release can leave the shutter latched. The plan's "independent failsafe" is right; add "never use sustained hold on a body that can latch open on link loss" and keep Bulb behind the camera's own limit.
5. **Intervalometer auto-resume must be removed, not ported** (`FurbleUIIntervalometer.cpp:96-157`). Also: Furble's sleep-between-shots path requires `Platform::canTimedWake()` (`:114`); the X4C has no verified timed-wake source, so an X4C intervalometer must stay awake between shots or prove a timer wake first.
6. **Self-timer is new code.** Furble has no remote self-timer (parity matrix rows C24/C25: missing). Do not list it under "reuse".
7. **Cross-page conflict:** p40 prefers central-only; p44's Sony path needs the peripheral role and advertising. Resolve it in the role experiment (p40 step 1.3), before the first body is chosen.
8. **Nikon/Canon/Ricoh prompt budget:** Furble's `PAIRING_WINDOW_MS` is 30 s (`lib/furble/Camera.h:111`), matched to the NimBLE SMP timeout. An e-paper modal must refresh and stay answerable within that window, or pairing fails.

## 7. Page-level corrections

- **p12:** fine. Add that the "least disruptive" bridge needs a Furble board the reader may not own; without one the direct path is the only path.
- **p13:** stage 5 (bridge) in "week 5" is realistic; stage 6 (one direct driver) in weeks 6–7 is optimistic for a from-scratch rewrite. Insert the compile-spike decision at the start of stage 6.
- **p17:** "Reuse Furble Gradle, Kotlin test patterns and BLE lifecycle" — only the codecs and the event-driven GATT session are reusable; background sync needs a new foreground service that Furble does not have (`CompanionPresenceService` is system-bound and never foreground).
- **p40:** correct on roles/MTU. Add that the x4c env inherits the role-disable **build flags** but not the tuned `custom_sdkconfig`; measure MTU/bonds on the real x4c binary as the plan already says.
- **p42:** keep RF01/RF03; correct RF02 to (a) add `CompanionAuth` and the time headers, (b) reuse `tests/camera` + the three host targets, (c) note a CMake interface is not consumable by PlatformIO/Arduino.
- **p43:** all UUIDs and payloads correct. Add: password mandatory, one companion link, HMAC gate, rate limit, release-on-disable, no armed state on the Furble side.
- **p44:** add the DJI still-capture fact, LUMIX non-SMP pairing, Fujifilm Basic supersession, Ricoh stalled-handshake hold, and the Sony peripheral-role requirement.
- **p45:** "no automatic reboot resume" is a **behavior removal**; "self-timer" is new; bulb needs the no-vendor-timeout fact.
- **p49:** simulator track is feasible but list SDL2, clang, `make`, PlatformIO libdeps and LVGL 9.4.0; use `FURBLE_SIM_BUILD_DIR`; keep the golden corpus as a separate `make -C tests/protocol test`, not a simulator step.
- **p50:** right to distrust key storage. Corroborate with NVS plaintext. Also note Furble's shared NimBLE server retains unknown inbound links (`docs/companion.md:32-37`), so "deny a second phone" is a deliberate new policy, not inherited behavior.
- **p51:** CA01 is well specified; add "unset password must reject trigger" and "stalled SME handshake must not extend a hold".
- **p52:** change 08/09 ordering is right; put the NimBLE compatibility spike in change 08 and gate change 09 on it.
- **p54:** F17–F23 are cited on p42/43/49 but the register entry says "F1–F16". Fix the range. X14 is stale; describe it as architecture/licence provenance, not a fix source.

## 8. Realistic minimal path to a first on-body capture

**Stage A — portable subset in CrossPoint (0.5–1 day, no radio)**
Vendor the 3 TUs + `CompanionAuth` + `UtcTime/CanonTime/RicohTime`; build them in CrossPoint's Arduino toolchain with `-Werror`; run the existing 110 checks and `tests/camera`. Gate: zero platform includes; both host targets green.

**Stage B — bridge capture (2–4 days after a Furble board exists)**
X4C as central → unmodified Furble (`m5stick-s3` release image) with companion mode, a **mandatory** password and the HMAC challenge; implement `b57f4f63` list/connect and `b57f4f62` trigger. Assert the exact bytes from `peer-fuji-secure-write.txt` (Fujifilm) or the selected body's peer. Gate G5: 20 armed presses ⇒ 20 new files, zero on connect/disconnect/Back/lock, zero duplicates, one controlled disconnect with no stuck shutter.

**Stage C — direct body (weeks, not days)**
1. Spend 2–3 days on the NimBLE-Arduino compile spike (§4.4). Decide reuse vs rewrite with a build log, not opinion.
2. Implement one body: advertisement match (portable) → GATT discovery (vendor headers) → security prompt (30 s) → registration/state gate → shutter/geotag/time frames (portable). Choose by body: Fujifilm Secure if a modern Fujifilm is owned; Canon Remote for the simplest pairing; **not** DJI (no stills), **not** LUMIX (non-SMP, untested), **not** Sony unless the peripheral role is enabled.
3. Run the body's existing host/peer tests as the oracle; add the real-body capture log.

**Evidence needed before claiming G6**
- Camera-side file count delta **and** EXIF timestamp for every shot (not just a link ACK).
- Wire journal: `0100`+`0200` press, `0100`+`0000` release for Fujifilm; the body's equivalent otherwise.
- 100 armed shots + 10 power cycles: zero duplicates, zero uncommanded files, every ambiguous outcome surfaced as "Check camera".
- Trigger conformance: exact 2/4-byte lengths; malformed dropped; replay refused; unset password refused.
- Negative paths: page-turner event, pocket motion, reboot while armed, reconnect, Back, critical battery ⇒ zero shutter presses.

## 9. Limits of this review

No hardware, no camera, no Android SDK/Gradle run, no PlatformIO firmware build, no full 238-test host run, and no access to the implementation kit or its compiler script. Simulator and corpus results are from the pinned snapshot; the three host targets were configured from the working tree (files identical to the pin across the 3-commit gap, verified by `git diff`). The plan's own scoping statements ("no personal camera was tested", "host success is not camera support") remain accurate.
