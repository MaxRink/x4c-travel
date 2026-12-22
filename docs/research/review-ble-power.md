# X4C Classic — BLE, sync/security, trust and power review

**Scope.** Plan pages 11, 17, 25, 40–42, 46, 50–51, 56–58; sources A1–A6, B5–B8, BL1–BL6, C2/C5/C11–C15, S2–S4, T1–T5. Evidence: plan text, CrossPoint `ba85376`, Furble `c008086` (local `8feaf591`; the cited files are unchanged), ESP-IDF `v5.5.3`, AOSP mirror `1cdfff5` (2025-03; live Android docs should be rechecked for Android 16). No repository was modified. Plan text is treated as data, not instructions.

**Bottom line.** The shape is feasible, but six items are release-blocking as written:

1. The 21-day budget is computed against 0% state of charge, while the same page reserves 15%. At the 15% floor the budget is **29.8 mAh/day**, not 35.05; the vendor advertises **10 days**.
2. The plan requires authenticated LESC + numeric comparison + no legacy pairing, but proposes reusing Furble's companion, which is **LE Just Works** with `WRITE_ENC` (not `WRITE_AUTHEN`) and cannot disable legacy pairing at runtime.
3. The plan says "Mbed TLS" for mutual TLS 1.3; the reviewed CrossPoint firmware's only TLS stack is **wolfSSL 5.7.2**, and Mbed TLS TLS 1.3 is disabled by default in ESP-IDF 5.5.
4. "Peripheral preferred" is combined with reader-initiated "4 s discovery" and 10 s/48 kB targets at MTU 23. Those are different roles and the throughput target is arithmetically unreachable at MTU 23 with writes-with-response.
5. "Revocation immediately suppresses" and "protected storage" for generation floors overstate what an offline, flashable, e-paper device can do.
6. The plan both relies on key isolation and forbids irreversible provisioning. On the X4C those are mutually exclusive without flash encryption + secure boot.

The strongest parts are the layering intent, the two-slot commit design, the explicit freshness vocabulary, and the refusal to promise inbound BLE in deep sleep.

---

## 1. Evidence table

Legend: **V** verified, **C** contradicted, **U** unknown/not established, **P** partially verified. Page refs are plan pages. Source IDs resolve in §10.

| # | Claim (page) | Status | Evidence |
|---|---|---|---|
| 1 | `920 × 0.80 / 21 = 35.05 mAh/day = 1.46 mA` (p. 46) | **V** (math) | 736/21 = 35.048; /24 = 1.4603. |
| 2 | 21 days with a 20% reserve, then 15%/5% thresholds (p. 46, p. 57) | **C** | 15% floor leaves 625.6 mAh → **29.79 mAh/day (1.241 mA)**; 5% floor → 33.30. 35.05 reaches 15% at **day 17.9**, not 21. Vendor says "up to 10 days" [B1]. |
| 3 | "5% of the daily budget = 1.75 mAh/day" (p. 58) | **P** | True for 35.05; for the 15%-floor budget it is **1.49 mAh/day**. The cap is reader-side only; see §3.1 on the phone-driven role. |
| 4 | 15% suppress unattended sync; 5% clear private content (p. 46, p. 57) | **C/U** | CW2017 total SOC error is **±3%** [B8], so 15% is 12–18% and 5% is 2–8%; no hysteresis or temperature guard in the plan. 5% clear can brown out mid-refresh. |
| 5 | Scheduled RTC wake on X4C (p. 57) | **C/U** | BM8563 at 0x51 is present but no INT line is documented [X4C L83–91]; the ESP32-S3 RTC_SLOW_CLK default is the **internal 136 kHz RC** [IDF-RTC L1–16], and no 32 kHz crystal **for the ESP32-S3 RTC** is documented; p. 14 itself says "No assumed external alarm wake". |
| 6 | Reviewed build disables peripheral/broadcaster roles (p. 40) | **V** app-level / **U** config | `-DCONFIG_BT_NIMBLE_ROLE_PERIPHERAL_DISABLED=1` and `..._BROADCASTER_DISABLED=1` [C2 L296–297]. But `env:x4c` extends `base`, not `firmware_tuned`, so the `[ble_page_turner]` Kconfig (`ROLE_PERIPHERAL=n`, `MAX_CONNECTIONS=1`, `ATT_PREFERRED_MTU=23`) [C2 L277–290] is **not** applied to X4C [C2 L554–560]. Actual X4C MTU/connection count is unknown until the built `sdkconfig.h` is dumped. |
| 7 | Furble uses 100 ms fast / 1022.5 ms slow advertising (p. 40) | **V** | `FAST_INTERVAL=160` (100 ms), `SLOW_INTERVAL=1636` (1022.5 ms) in 0.625 ms units [F-ADV L14–18]; 60 s fast window [F-ADV L18]. |
| 8 | NimBLE can keep page-turner central + new peripheral (p. 40) | **P** | NimBLE roles are independent and `MAX_CONNECTIONS` defaults to 3 [IDF-NIM L78–89, L274–286]; Furble runs a camera central and a companion peripheral in the same build, with the NimBLE server shared with Sony camera name discovery [F-DOC L32–36]. Concurrent *connected* central + peripheral is not proven; CrossPoint's `radioVerdict` heap profile and app-level role defines are central-only [C-RADIOPOLICY L91–120]. |
| 9 | Deep sleep drops BLE; no inbound BLE in deep sleep (p. 40, p. 57) | **V** | "Wi-Fi and Bluetooth connections are not maintained in Deep-sleep or Light-sleep" [IDF-SLEEP L37–42]. |
| 10 | Work at ATT MTU 23 / 20-byte values (p. 41) | **V** (constraint) / **C** (target) | 20 B is correct at MTU 23. `p95 ≤ 10 s` for 48 kB is not reachable with writes-with-response at 15–50 ms intervals (18–123 s; §3.4). |
| 11 | LESC + numeric comparison + bonding for the private service (p. 41, p. 56) | **V** capability / **C** reuse | NimBLE has SM_SC, SM_SC_ONLY and SM_LVL (level 4 = authenticated LESC) [IDF-NIM L131–171]; but Furble companion uses `setSecurityAuth(true, false, true)` + `BLE_HS_IO_NO_INPUT_OUTPUT` = **Just Works** [F-COMP L224–227], characteristics are `WRITE_ENC`/`READ_ENC`, not `*_AUTHEN` [F-COMP L388–421], and the doc states JW gives no link MITM [F-DOC L100–112]. |
| 12 | Disable legacy pairing (p. 56) | **P** | The requirement is right, but the plan gives no build-level path. `BT_NIMBLE_SM_LEGACY` defaults **y**, `BT_NIMBLE_SM_SC_ONLY` defaults **0** [IDF-NIM L131–136, L168–172]; runtime `setSecurityAuth` cannot disable legacy. Set the Kconfig symbols (and possibly rebuild the core). |
| 13 | Mutual TLS 1.3 using "the linked Mbed TLS" (p. 56) | **C** stack / **V** capability / **U** build | Firmware's only TLS stack is wolfSSL 5.7.2 (`FREEINK_NET_WOLFSSL=1`, `WOLFSSL_TLS13`) [C2 L83–124; C13 L43–45]. ESP-IDF 5.5's `MBEDTLS_SSL_PROTO_TLS1_3` defaults **n** [IDF-MB-KCONFIG L175–180]; Mbed TLS 3.6 does support TLS 1.3 client **and server** [MBED-TLS13 L15–27]. Mbed TLS is linked for NimBLE crypto, not for HTTP. |
| 14 | TLS over an ordered BLE byte stream (p. 56) | **V** in principle / **U** cost | TLS 1.3 requires a reliable, ordered stream [RFC8446 §2]. GATT writes-with-response/indications provide ordering; session resumption across a BLE disconnect, truncation, and 16 KB record buffering are unaddressed. |
| 15 | Existing CrossPoint `setInsecure()` on OPDS and sync (p. 11) | **V** | `HttpDownloader.cpp:29` `http.setInsecure()`; `SyncRequest.cpp:19` `http->setInsecure()`; OPDS delegates to HttpDownloader [C12 L6–20]. The exact wolfSSL verify mode lives in FreeInk's `SecureHttpClient`, not the pinned CrossPoint tree. |
| 16 | "Revocation immediately suppresses" (p. 25) | **C** | A sleeping/offline reader cannot receive it; e-paper retains the last frame [p. 12, p. 50]; enforcement is at the next wake/sync. "Immediately" is only true while awake and connected. |
| 17 | Revocation/generation floors in "protected device storage" (p. 25) | **C/U** | NVS is in SPI flash and is reflashable; ESP-IDF anti-rollback covers **application images only** via eFuse security version [IDF-OTA L147–156]. There is no hardware monotonic counter for data generations. |
| 18 | Avoid irreversible changes to a retail unit (p. 50) vs key isolation | **C** | At-rest protection needs flash encryption + secure boot [IDF-SEC L64–75], which are eFuse-provisioned and irreversible. Without them, NVS keys and the SD key are extractable by a physical attacker. |
| 19 | SD authenticated encryption, keys off card (p. 50) | **V/P** | Keys off the card is right; the card is removable, but the key is in flash. Protects against card removal, not whole-device theft. Filename/metadata leakage and secure erase are unaddressed. |
| 20 | Re-enrollment starts empty (p. 50) | **P** | Intent is right; the plan does not require rotating the content key, deleting the old bond, or carrying forward tombstones/generation floor. |
| 21 | No stable reader name; private address (p. 56) | **P/C** | CDM exposes a device/MAC for non-self-managed associations (`getDeviceMacAddressAsString()`, [AOSP-CDS L259–276]); a rotating RPA must be tested. `BluetoothLeDeviceFilter` can filter by service UUID [AOSP-BLEFILTER L54–100], but that is a filter, not an identity. |
| 22 | 60 s total session / 5 s no progress (p. 41, p. 57) | **C** (with TLS + writes-with-response) | At MTU 23, TLS handshake (3–10 s) + 48 kB (37–123 s with writes-with-response) exceeds 60 s. A 5 s no-progress timeout can kill a valid handshake while the reader computes or waits for confirmation. |
| 23 | p95 ≤ 10 s for one 48 kB update (p. 41) | **C** at MTU 23 / **P** at MTU ≥247 | See §3.4. At MTU 247 and notifications/indications, 1.5–3 s is calculated; at MTU 23 it is not reachable with writes-with-response. |
| 24 | 4 MiB transfer cap (p. 25) | **P/C** | A 4 MiB cap is sensible for cable/SD, but the plan defines no per-transport cap and pairs it with a BLE-only "Sync now" [p. 11]. 4 MiB at 0.4–2.7 kB/s (MTU 23) = 26–175 min; even at 10 kB/s it is 7 min. The best-case 60 s session at 10 kB/s carries ≤0.6 MB. Define a BLE cap (e.g. 256 KiB) separately. |
| 25 | One writer/takeover with full snapshot (p. 11, p. 25, p. 56) | **P** | Missing: a signed takeover carrying the old writer's generation floor and tombstones. A new writer starting at generation 0 can otherwise resurrect deleted/revoked items. |
| 26 | "Compile a single BLE host stack" (p. 42) | **P/C** | CrossPoint pins `NimBLE-Arduino@2.5.1` [C2 L293]; Furble pins `esp-nimble-cpp` **2.5.0** with IDF 5.5.3 [F-DEPS]. Version/API alignment must be pinned and compiled, not assumed. |
| 27 | `RadioLease` as the one radio owner (p. 17, p. 40) | **C** | CrossPoint already has a single-source `radioVerdict`/`RadioPolicy` with heap thresholds and a restart-to-defragment path [C-RADIOPOLICY L91–120]. A parallel lease creates two sources of truth and will fight the page-turner heap policy. |
| 28 | "Keep radio buffers internal" (p. 14) | **C** (wording) | CrossPoint deliberately moves NimBLE **host** pools to PSRAM: measured **46,508 B** internal vs 68,152 B; controller and task stacks stay internal [NIM-PSRAM L1–6]. The right rule is "controller, task stacks and TLS control internal; host pools/payload may be PSRAM". |
| 29 | Android background via CDM/PendingIntent; permissions; no exact alarms (p. 41) | **P** | `BLUETOOTH_SCAN/CONNECT/ADVERTISE` are dangerous; `REQUEST_COMPANION_*` and `FOREGROUND_SERVICE_CONNECTED_DEVICE` are normal [AOSP-MANIFEST L2462–2482, L4499–4518, L7718–7723]. `SCHEDULE_EXACT_ALARM` is `signature`/`privileged`/`appop`; `USE_EXACT_ALARM` is normal but policy-restricted [AOSP-MANIFEST L5992–6020]. Background scan throttle and CDM behavior on the actual Pixel are **U**. |
| 30 | OTA rollback protects firmware (p. 15, p. 50) | **V** but narrow | Rollback is per-application, off by default, and requires `CONFIG_BOOTLOADER_APP_ROLLBACK_ENABLE` [IDF-OTA L36–47]; anti-rollback is app security-version only [IDF-OTA L147–156]. It does not protect the travel catalog. |
| 31 | Zügli/FossWallet establish refresh/encoding behavior (p. 20) | **P** | They provide encoding/update patterns, not BC100 renewal or acceptance; the plan itself says so (p. 20). No new evidence here changes the security/power conclusions. |

---

## 2. BLE roles, coexistence and memory

### 2.1 Coexistence is feasible, but the plan's two role statements conflict

- **V:** NimBLE exposes central and peripheral as independent roles; `MAX_CONNECTIONS` defaults to 3 and can be raised [IDF-NIM L78–89, L274–286]. Furble already runs a NimBLE server (companion peripheral) and a camera central in the same firmware, and its doc notes the server is shared with Sony camera name discovery [F-DOC L32–36], so both roles exist in one build. Concurrent *connected* central + peripheral is not proven.
- **C:** Page 40 prefers X4C **peripheral** ("Android or a laptop scans and connects"), but page 57's Travel mode says "**up to 4 seconds discovery each**". A peripheral does not discover; it advertises. The 4 s budget only makes sense in Direction B (reader central, phone advertises), which the same page calls a fallback. Pick one:
  - **A (recommended):** reader advertises; phone scans/connects. Reader-side "attempts" are **advertising windows**, not scans; the phone owns discovery and its background limits apply.
  - **B:** reader scans for a phone advertiser. Then page 57's 4 s scan is meaningful, but the phone must advertise in the background, which is the harder Android case.
- **C:** `RadioLease` duplicates the existing `radioVerdict`/`RadioPolicy` [C-RADIOPOLICY L91–120]. That policy already decides when the page-turner radio may run, includes heap thresholds (`startFreeBytes`, `minimumLargest`, `homeStartLargest`), and restarts the device to defragment. A second lease will either bypass those heap rules or fight them. Extend `RadioPolicy` with `SYNC`/`CAMERA` phases and keep one decision function. Page 17's `ClockService` is the right owner for the `last_trusted`/monotonic anchor; `SleepGuard` is the right owner for "clear before sleep / never restore an armed state". Do not let `TravelCore` keep a second clock or a second radio policy.
- **P:** The page-turner is only up while reading/Home and with a bond [C-RADIOPOLICY L94–120], so a paired-but-idle page turner does not block sync. A **connected** page turner does. With `MAX_CONNECTIONS=1` (if that is the actual X4C config) sync cannot coexist; with 2–3 it can, at a throughput/latency cost. The plan should require **sequential for v1**, concurrent only after measurement.
- **U:** The actual X4C `sdkconfig.h` is not the `[ble_page_turner]` config. `env:x4c` extends `base` [C2 L554–560], and `base` only takes `${ble_page_turner.build_flags}` [C2 L38–39], not `${ble_page_turner.custom_sdkconfig}`. G1 must dump `CONFIG_BT_NIMBLE_ROLE_PERIPHERAL`, `ROLE_BROADCASTER`, `MAX_CONNECTIONS`, `ATT_PREFERRED_MTU`, `SM_LEGACY`, `SM_SC_ONLY`, `SM_LVL`, `HOST_TASK_STACK_SIZE`, `MSYS_*` from the **actual** `env:x4c` build before designing around any number.

### 2.2 Memory: the plan's "internal" rule is wrong in one direction and optimistic in another

Measured anchors:

- CrossPoint `s3_nimble_psram.h`: NimBLE host pools in PSRAM → **46,508 B internal** instead of **68,152 B**; controller (`libbtdm`) and task stacks remain internal [NIM-PSRAM L1–6]. This is a measured X4 Pro result (13/10/2026), not an X4C result.
- Furble companion: first enable needs **8,320 B free internal** and a **4,224 B** largest block; task stack **3,840 B** release; GATT objects **4,096 B** internal even with PSRAM pools, because the C++ objects/arrays/timers are below `SPIRAM_MALLOC_ALWAYSINTERNAL` [F-MEM L15–56].
- ESP-IDF Mbed TLS HTTPS client with server validation: **~42,196 B** heap default; **~22,013 B** with dynamic buffers [IDF-MB L100–120]. TLS 1.3 is at the high end, and ESP-IDF's TLS 1.3 option is off by default [IDF-MB-KCONFIG L175–180].
- CrossPoint's wolfSSL path is tuned for a **~50 KB free heap** reading session; without SP ECC, P-256 keygen/ECDHE OOMs at `MP_MEM` [C2 L105–118]. The 2 KB max-fragment request keeps the record buffer near 2 KB; otherwise it is **~16.7 KB** [C2 L120–124].

Budget equation for a travel sync (proposed, to be measured):

`BLE controller + host structures 46.5 KB + GATT/service 4–8 KB + NimBLE task 4 KB + TLS control 22–42 KB + record buffer 2–16 KB + manifest 16 KB + worker stack 8–12 KB ≈ 103–145 KB internal.`

A book render leaves ~50 KB. Therefore:

- **P0:** Sync must run from a **dedicated sync screen** that releases font/cache buffers; require `free_internal ≥ 100 KB` and `largest_block ≥ 32 KB` before opening the radio; otherwise show "close the book / use cable". This is a gate, not an optimization.
- **P0:** Do not run TLS in the NimBLE host callback/task. `CONFIG_BT_NIMBLE_HOST_TASK_STACK_SIZE=4096` is sized for GATT, not a handshake.
- **P1:** Tune `MSYS_1/2_BLOCK_COUNT` and `ACL_FROM_LL_COUNT` for throughput; the current 12/12 and 8 are discovery-sized, not stream-sized [C2 L288–290]. Measure 12 vs 24.
- **C:** "Keep radio buffers internal" [p. 14] is not what the firmware does. Correct it to: controller, task stacks, TLS control and crypto temporaries internal; NimBLE host pools and payload buffers may be PSRAM, with a measured throughput penalty.

### 2.3 Advertising

- **V:** 100 ms fast and 1022.5 ms slow are exactly Furble's constants [F-ADV L14–18]. The "Apple recommended" rationale is Furble's comment, not independently re-verified here.
- **C (power policy):** Furble boosts the fast window on **any button press** [F-DOC L13–14], and the window is 60 s. On a reader, page turns are frequent; copying that policy would keep the radio at 100 ms through much of a reading session. Do **not** boost on page turns. Boost only on explicit Sync/Pairing, boot, or a deliberate "find my phone" action; cap the fast window to 60 s.
- **P:** No stable name [p. 56] conflicts with identification for CDM/desktop. Use an ephemeral, per-enrollment label only during the pairing window (e.g. `X4C-<4 hex>`), and no name in reconnect advertising. Test that Android's chooser can still show something selectable.
- **U:** A 4 s scan/window is not a measured discovery probability. Instrument `P(discover within 4 s)` vs phone advertising interval (30/100/1022.5 ms) and scan mode. Use a 20 s first-attempt window, 4 s only for retries.

---

## 3. Throughput, timeouts and the MTU-23 trap

### 3.1 The arithmetic

At ATT MTU 23 the usable ATT value is 20 B. 48 KiB = 49,152 B.

| Link behavior | 7.5 ms | 15 ms | 30 ms | 50 ms |
|---|---:|---:|---:|---:|
| Write-with-response / indication, 1 per event | 18.4 s | 36.9 s | 73.7 s | 122.9 s |
| Notification, 4 per event | 4.6 s | 9.2 s | 18.4 s | 30.7 s |
| Notification, 6 per event | 3.1 s | 6.1 s | 12.3 s | 20.5 s |

At MTU 247 (244 B) and 4–6 notifications per 30 ms event, 48 kB is ~1.0–3 s; at 2M PHY, better. That is the regime in which "p95 ≤ 10 s" is a reasonable target.

**C:** The plan's "Start with writes with response and indications" plus "p95 ≤ 10 s for one 48 kB update" is impossible at MTU 23. At 30 ms and writes-with-response it is 74 s; even at 7.5 ms it is 18 s. The plan hedges "report actual results for MTU 23 separately", but the release gate should be split explicitly:

- **G-TP-1:** MTU ≥ 247, 2M PHY, notifications/indications: 48 kB ≤ 10 s p95.
- **G-TP-2:** MTU 23: 48 kB ≤ 60 s p95 **or** declare BLE sync unsupported at MTU 23 and fall back to cable. Do not set a 10 s gate that cannot pass.

### 3.2 TLS handshake makes the 60 s cap worse

A TLS 1.3 handshake with one P-256 server cert and a client cert is roughly 2–5 KB of flight data plus crypto time. At 667 B/s (MTU 23, 30 ms, one write/event) that is 3–7.5 s before payload; at 400 B/s it is 5–12.5 s. The 60 s "total from opening" cap then leaves ~48–55 s, i.e. 19–33 kB at MTU 23. A 48 kB object does not fit. **C:** derive the session cap from the measured rate and object size, not a fixed 60 s:

`cap = pairing/handshake budget + object_bytes / measured_rate + 2 × RTT + margin`

Use phase-specific timeouts: pairing 60 s; security/handshake 20 s; first data 10 s; data progress 10 s; total `max(60 s, computed)`. The 5 s no-progress timeout will kill a handshake while the reader computes ECDH or waits for a user confirmation.

### 3.3 4 MiB is not a BLE cap

**P/C:** The 4 MiB bundle cap [p. 25] is a sensible cable/SD ceiling, but the plan defines no per-transport cap and pairs the bundle contract with a BLE-only "Sync now" [p. 11]. 4 MiB at 0.4–2.7 kB/s is 26–175 min; even at 10 kB/s it is 7 min. Define per transport:

- BLE: ≤ **256 KiB** per session (≤ 600 kB only at MTU 247 + 2M + measured 10 kB/s), ≤ 60–120 s.
- Cable/SD: ≤ 4 MiB.
- The 16 KiB manifest is fine on BLE (8 s at 2 kB/s; 27 s at 0.6 kB/s), but it should be sent first and only if the generation differs.

---

## 4. Pairing, bonding and key storage

### 4.1 What is supported

**V:** NimBLE supports LE Secure Connections, numeric comparison, bonding and SC-only mode:

- `BT_NIMBLE_SM_SC` default y, `BT_NIMBLE_SM_LEGACY` default y, `BT_NIMBLE_SM_SC_ONLY` default 0, `BT_NIMBLE_SM_LVL` default 0 [IDF-NIM L131–171].
- `NimBLEDevice::setSecurityAuth(bonding, mitm, sc)` + `setSecurityIOCap(BLE_HS_IO_DISPLAY_YESNO)` is the runtime path; `SM_LVL=4` / `SM_SC_ONLY=1` are the build-level enforcement.

### 4.2 What the plan gets wrong

- **C:** "Disable legacy pairing and Just Works for this service" cannot be achieved by the runtime calls the plan describes. Legacy pairing is compiled in by default; `SM_SC_ONLY` is a Kconfig `int` default 0 [IDF-NIM L168–172]. Set `CONFIG_BT_NIMBLE_SM_LEGACY=n`, `CONFIG_BT_NIMBLE_SM_SC_ONLY=1`, `CONFIG_BT_NIMBLE_SM_LVL=4`, and verify the built `sdkconfig.h`. If the prebuilt Arduino core cannot be rebuilt, this is a **blocker**, not a test.
- **C:** Reusing Furble's companion auth contradicts the requirement. The companion uses `setSecurityAuth(true, false, true)` + `BLE_HS_IO_NO_INPUT_OUTPUT` = **Just Works** [F-COMP L224–227]; its characteristics are `WRITE_ENC`/`READ_ENC`, not `WRITE_AUTHEN`/`READ_AUTHEN` [F-COMP L388–421]; its doc states JW gives no link MITM and relies on an app-level HMAC password [F-DOC L100–112]. That is a legitimate design for a camera remote, but it is **not** the plan's "authenticated LESC + numeric comparison + MITM".
  - Decide: (a) build a **separate travel GATT service** with `*_AUTHEN`, `SM_LVL=4`, NC; or (b) accept JW + HMAC for travel and rewrite the claim. Do not claim (a) while reusing (b).
- **C (concurrency):** NimBLE's security config is **global**, not per-connection. `Camera::connect()` writes `setSecurityAuth(true, true, true)` and `setSecurityIOCap(...)` [F-CAM L619–622]; the companion re-asserts JW before starting security [F-COMP L795–798]. The code comments acknowledge the race. `RadioLease` serializes camera vs sync (good), but the plan must state **no concurrent camera + travel security changes**, and add a mutex/ownership check around `setSecurity*`.
- **P (bond store):** Furble's companion has `MAX_BONDS=15` and evicts the companion slot when full; camera bonds are never evicted [F-COMP L478–486; F-H L46]. CrossPoint's rebuilt profiles set `CONFIG_BT_NIMBLE_MAX_BONDS=4` [C2 L282], which may not apply to X4C. Define a bond budget: camera + phone + desktop + spare, and a per-purpose namespace. Test a camera bond and a phone bond that both claim the same peer address type.
- **C (unknown link DoS):** Furble's companion deliberately does **not** tear down an unknown inbound link because the NimBLE server is shared with Sony camera name discovery [F-DOC L32–36]. For travel, an unknown central could hold the link and suppress advertising. The travel service must use a separate server or tear down unknown links in ≤ 2 s; test a flood of connection requests.
- **U (RPA/CDM):** "Private address in a short window" [p. 56] + CDM association [AOSP-CDS L259–276] is unproven. CDM's non-self-managed association exposes a MAC; `BluetoothLeDeviceFilter` can filter by service UUID [AOSP-BLEFILTER L54–100], but the system's presence tracking may still key on the address. Gate: associate with a service-UUID filter and a rotating RPA, then verify `onDeviceAppeared` after rotation. If it fails, use a stable random static address for association and rotate only the advertising payload, or accept a manual "Sync now" release path.

### 4.3 Key storage without a secure element

**V:** No secure element is documented in the reviewed X4C profile; the board lists no audio codec, buzzer, LED, PMIC or GPIO expander [X4C L106–111], and the plan itself says "no ... secure element" [p. 14]. ESP32-S3 security is eFuse-based: secure boot, flash encryption (also covers PSRAM via the MMU), NVS encryption tied to flash encryption, Digital Signature (RSA) and ECDSA peripherals with read-protected eFuse keys [IDF-SEC L38–92, L284–311].

Consequences the plan should state explicitly:

- **C:** "Keys off removable storage" is necessary but not sufficient. Without flash encryption, the NVS key is readable through USB download mode or by desoldering flash; the SD encryption then protects only against card removal. With flash encryption + secure boot, the unit is irreversibly provisioned and the recovery path changes. The plan cannot simultaneously "avoid irreversible changes" [p. 50] and claim at-rest key isolation.
- **P:** The phone key is the stronger anchor: Android Keystore non-exportable keys [A4] mean a stolen phone does not yield the publisher key; a stolen reader does. Prioritize phone-key protection and reader **revocation**, and treat the reader's private key as low-value (it decrypts content the thief already has on the SD). Do not over-invest in reader key isolation for a personal pilot; do document the clone case.
- **C:** A "PIN-gated reveal" [p. 50] on a flashable 7-key device is a UX deterrent, not a cryptographic control. A 4-digit PIN has 10,000 combinations and no hardware rate limit if the attacker reflashes. Do not list it as a lost-device security control; list it as a shoulder-surfing/privacy control.

---

## 5. App-layer TLS and content security

### 5.1 The stack is wolfSSL, not Mbed TLS

**C:** The reviewed firmware uses **wolfSSL 5.7.2** as its only HTTP TLS stack: `FREEINK_NET_WOLFSSL=1`, `FREEINK_CONTENT_WOLFSSL=1`, `WOLFSSL_TLS13`, `WOLFSSL_SMALL_STACK`, SP ECC [C2 L83–124]; `HttpDownloader` says "wolfSSL (the firmware's only TLS stack: it speaks TLS 1.3…)" [C13 L43–45]. Mbed TLS is present as the NimBLE crypto backend (`BT_NIMBLE_CRYPTO_STACK_MBEDTLS` default y [IDF-NIM L297–300]) but its TLS module is not the application stack and TLS 1.3 is **off by default** in ESP-IDF 5.5 [IDF-MB-KCONFIG L175–180]. The plan's "linked Mbed TLS" is the wrong library.

Implications:

- If you want mTLS, use **wolfSSL** (already linked, already tuned for ~50 KB heap) or add a dedicated Mbed TLS TLS build. Do not assume the NimBLE crypto backend is a TLS stack.
- Enabling TLS 1.3 in Mbed TLS requires `MBEDTLS_SSL_PROTO_TLS1_3` + `MBEDTLS_SSL_KEEP_PEER_CERTIFICATE` + HKDF (and client session tickets when dynamic buffers are on) [IDF-MB-KCONFIG L175–180]; the ESP-IDF default heap table is ~42 KB, or ~22 KB with dynamic buffers [IDF-MB L100–120]. That is a second TLS stack in flash and RAM. Avoid it.

### 5.2 Is TLS over BLE the right requirement?

**P:** TLS 1.3 requires a reliable, ordered byte stream [RFC8446 §2]. GATT writes-with-response and indications give ordering **within one connection**; a disconnect aborts the session. TLS 1.3 resumption needs a ticket and a new handshake; "resume durable objects after fresh authentication" [p. 56] is compatible only if resume happens at **object boundaries**, not mid-record. The plan should say that.

**Recommendation:** Make the baseline **signed manifest + per-object AEAD**, not mTLS:

- The publisher signs the manifest (Ed25519 or ECDSA P-256) with a key pinned at enrollment; the reader verifies sender, recipient, generation, item and digest before exposing anything.
- Each private asset is AEAD-encrypted with a key derived from the pairing/enrollment; the reader stores the key in NVS (with the caveats in §4.3).
- The link is LESC + bond + `*_AUTHEN`; the app layer adds end-to-end integrity and publisher authorization independent of the link.
- mTLS is an **optional experiment** only if it passes the memory/throughput gates. It adds mutual authentication and a standard protocol, but it duplicates LESC and costs 20–40 KB. The plan's own "If the stack cannot meet this profile, block private BLE" [p. 56] gives the right escape hatch; make the signed-manifest path the default so the escape hatch is not a release blocker.

### 5.3 Certificate validation vs `setInsecure()`

**V:** The existing code does call `setInsecure()` on both OPDS and KOReader sync [C13 L29; C14 L19]; the transport delegates to HttpDownloader [C12 L6–20]. The plan's page 11 finding is correct.

Corrections:

- The fix belongs in FreeInk's `SecureHttpClient` (wolfSSL), not in Mbed TLS or the travel code. Require hostname verification **and** a trust anchor (CA bundle or SPKI pin); a pin avoids the reader's clock-validity dependency but loses revocation.
- Test: wrong host, expired cert, self-signed cert, missing intermediate, redirect to HTTP, redirect to another host, clock set before/after validity, and a pinned-key rotation. The plan lists most of these [p. 11]; add the clock cases and the pin rotation.
- Do not let the travel BLE path reuse the OPDS `SecureHttpClient`; it needs its own trust anchors and its own session policy. Keep the travel sync out of `SyncEngine`/`KOReaderSyncClient`/`SyncRequest` as well: the existing engine is KOReader progress only [C15] and `SyncRequest` calls `setInsecure()`, so reusing it would inherit both the insecure TLS and the Wi-Fi path.

### 5.4 Revocation, tombstones and rollback

- **C:** "Immediately suppresses" [p. 25] is only true while awake and connected. Define **revocation latency = next wake/sync**. A revoked item that is the current sleep frame remains visible until the next repaint; the sleep-display policy must refuse to select a revoked item and must clear it before any other UI on the next wake. A 21-day offline reader cannot learn about a day-1 revocation.
- **P:** Tombstones and the high-water mark are good, but the plan does not define the **takeover** record. Add: a signed takeover contains the old writer ID, the reader's current generation floor, the old writer's tombstone epoch, and the new writer's starting generation > floor. Without it, a new writer at generation 0 either gets rejected or resurrects deleted items.
- **C:** "Protected device storage" [p. 25] is not hardware-protected against a physical attacker. NVS can be reflashed; ESP-IDF anti-rollback covers app images only [IDF-OTA L147–156]. State the threat model: **accidental corruption and naive rollback are protected; a physical attacker with flash access is not**, unless secure boot + flash encryption are added and a practical monotonic counter exists. E.fuse bits are one-way and limited, so they are not a daily data-generation counter.
- **P:** The two-slot publication and commit marker are sound [p. 25]; add a read-back verification of the commit marker and a boot-time "newest complete authorized generation" test with a deliberately corrupted newest slot. The plan's FS01 suite covers much of this [p. 51]; add "revoked item in the newest slot" and "tombstone-only update".

### 5.5 SD, loss and re-enrollment

- **P:** SD encryption with keys off the card is the right shape, but add: opaque filenames (no `boarding-pass-2026-12-22.png`), no private paths in thumbnails/search/covers [p. 50], full-file encryption from creation (not in-place encryption of existing plaintext), and a secure-erase/overwrite for revoked assets. FAT metadata leaks otherwise.
- **P:** Re-enrollment "starts empty" [p. 50] needs: delete the old bond, rotate the content key, clear the old catalog, and reject the old phone and old SD snapshot. Test all four.
- **C:** "Never promise remote erase offline" [p. 50] is correct; the plan should also say a **static** boarding pass or BC100 copy cannot be revoked at all. The only mitigations are not storing it, a short validity, or a PIN/cover. A lost reader with a static code is a disclosure, not a recoverable event.
- **Missing threat cases:** malicious bonded peer pushing a validly signed but unauthorized item (pin the publisher key, not "any bonded phone"); replay to a different reader (bind recipient); downgrade to legacy/JW (build-time SC-only); camera/travel bond confusion (separate service UUIDs and namespaces); time rollback to resurrect an expired pass (last-trusted anchor); flash clone of the reader identity (document or fuse); unknown-central DoS (teardown); battery-exhaustion via repeated connections (admission control); TLS truncation/`close_notify`; Android permission revocation/force-stop.

---

## 6. Android background and trusted time

### 6.1 What is verified

- **V:** `BLUETOOTH_SCAN`, `BLUETOOTH_CONNECT`, `BLUETOOTH_ADVERTISE` are `dangerous` [AOSP-MANIFEST L2462–2482].
- **V:** `REQUEST_COMPANION_RUN_IN_BACKGROUND`, `..._START_FOREGROUND_SERVICES_FROM_BACKGROUND`, `..._USE_DATA_IN_BACKGROUND` are `normal` [AOSP-MANIFEST L4499–4518]; `FOREGROUND_SERVICE_CONNECTED_DEVICE` is `normal|instant` [AOSP-MANIFEST L7718–7723].
- **V:** `SCHEDULE_EXACT_ALARM` is `signature|privileged|appop`; `USE_EXACT_ALARM` is `normal` but store-policy-restricted [AOSP-MANIFEST L5992–6020]. The plan's "never promise a precise BLE delivery time" [p. 41] is correct and should stay.
- **V:** `CompanionDeviceService` must be declared with `BIND_COMPANION_DEVICE_SERVICE` and the `android.companion.CompanionDeviceService` intent filter; the system binds it for associated devices [AOSP-CDS L44–80]. `onDeviceAppeared` is the hook.
- **V:** `BluetoothLeDeviceFilter` wraps a `ScanFilter`, so a service-UUID filter is possible [AOSP-BLEFILTER L54–100] — but the association identity question in §4.2 remains.

### 6.2 What the plan must add

- **Manifest:** `BLUETOOTH_SCAN` with `android:usesPermissionFlags="neverForLocation"` (and no `ACCESS_FINE_LOCATION` unless location is genuinely derived); `BLUETOOTH_CONNECT`; `BLUETOOTH_ADVERTISE` only if Direction B; `POST_NOTIFICATIONS`; `FOREGROUND_SERVICE_CONNECTED_DEVICE`; the three `REQUEST_COMPANION_*` normal permissions.
- **Foreground service:** A `PendingIntent` scan is a **trigger**, not a session. The broadcast receiver must start a `connectedDevice` foreground service to hold the GATT connection; a broadcast receiver cannot do the transfer. Test this on the Pixel with the app force-stopped, battery saver on, and screen off.
- **Release path:** Make **manual foreground sync + cable** the release path. CDM/PendingIntent is an experiment, not a release blocker. Otherwise the 72-hour/21-day autonomy claim depends on Android behavior you do not control. The page 11 "Android off for 72 hours, enrolled computer over BLE" acceptance is a good autonomy test, but it proves the *computer* path, not Android background sync; keep the two results separate.
- **Test matrix:** permission denied, permission revoked after enrollment, force-stop, battery saver, Doze, app standby, Bluetooth off/on, bond removed on the phone, reader bond removed, reader address rotated, second phone, wrong phone, and a phone that connects but has no new data.

### 6.3 "Trusted time on authenticated sync" vs offline wake

**C (as a guarantee):** A sync can supply time only when a peer is present. The reader's default is 21 days offline. Therefore the reader cannot have a "trusted time" at the moment it wakes from a physical key. The plan's fallback — show "Check time", hide validity-sensitive symbols, suspend time-triggered actions [p. 26] — is the right behavior, but the plan should define it numerically:

- Store `last_trusted_utc` and a monotonic anchor at every authenticated sync; on boot, `now_est = rtc + monotonic_since_sync`.
- If `rtc` moves backwards, or `now_est − last_trusted_utc > 24 h`, mark **time uncertain**.
- In uncertain time: hide codes whose validity is shorter than 24 h; show static items with a "time unverified" banner; never show a green "valid" claim; never advance the source-observation timestamp from a BLE receipt [p. 58 is right].
- The 5-minute freshness limit [p. 26] applies only to data received from a **live source in the same session**, not to an offline display.
- A phone-supplied time is only as trustworthy as the phone. For a personal pilot, sign it and record "phone time"; do not call it a trusted time source. If the phone's clock is wrong, the reader should show the discrepancy, not silently adopt it.

---

## 7. Power math and policy

### 7.1 Corrected budget

| Basis | mAh available | mAh/day for 21 days | mA average |
|---|---:|---:|---:|
| Nominal | 920 | 43.81 | 1.825 |
| 80% usable (plan) | 736 | 35.05 | 1.460 |
| 80% usable, stop at 15% | 625.6 | **29.79** | **1.241** |
| 80% usable, stop at 5% | 699.2 | 33.30 | 1.387 |
| Vendor "up to 10 days" | 736 | 73.6 | 3.07 |

**C:** The plan mixes bases. A 21-day target **with a 15% reserve** requires ≤ **29.79 mAh/day**, and the BLE cap becomes **1.49 mAh/day**, not 1.75. At 35.05 mAh/day the 15% threshold is reached on **day 17.9**; the last 3.1 days are below the plan's own reserve. Fix the arithmetic and label 21 days a **stretch goal**; use the vendor 10-day claim as the floor and publish the measured baseline.

### 7.2 Failure modes

| Mode | Plan rule | Failure mode | Detection | Correction |
|---|---|---|---|---|
| Reserve (default) | radios off; manual Sync opens 20 s | 20 s advertising at 100 ms with no phone wastes ~0.2 mAh and shows "no peer"; a 16% battery sync can brown out on a TLS burst | manual attempt log; voltage sag | 20 s is fine; require ≥20% for a manual sync unless the user confirms; show "no peer" early (after 8 s) |
| Travel | 4 attempts/day, 4 s discovery, 30 min spacing, 2 misses pause | In Direction A the reader does not discover; the phone must scan. If the phone app is not scanning, all 4 windows are wasted. A phone-initiated connection bypasses the 4/day cap. | per-attempt outcome; connection count | add a **reader-side admission controller**: max 4 sessions/day, ≥30 min spacing, ≤60 s/session, reject excess with a signed "busy" reason; count both reader- and phone-initiated sessions |
| Scheduled | RTC wake before departure, trusted deadlines, cancel on 2 misses | BM8563 INT not documented; S3 RTC default 136 kHz RC; no 32k crystal documented; a 24 h wake can drift by minutes to tens of minutes; phone absent | 72 h drift measurement; wake cause | keep ship-disabled; require ≤2 min/day drift. If the BM8563 INT is proven wired, use it as the wake source; otherwise the ESP32-S3 RC timer cannot hold a departure deadline. Cancel on 2 misses. |
| Critical (<5%) | no sync/exposure; complete shutter; clear private pixels | CW2017 ±3% means 5% could be 2%; a full clear can brown out and leave a partial/ghost image; the user loses the pass they need; "complete shutter release" contradicts "no new exposure" | SOC + voltage; refresh completion | clear at **8–10%**, not 5%, with a verified full refresh and a "hide now" gesture; keep itinerary/non-sensitive items; never auto-clear a currently displayed static ID without a 10 s warning; treat "battery unknown" as no unattended action |
| Pairing | 60 s window, NC both screens | NC requires the user at the reader; a pocketed reader fails; a stale bond/address rotation drops the bond; unknown central holds the link | pairing log; bond state | allow a 60 s pairing window only on explicit action; show the code large; extend on "pairing in progress"; tear down unknown links in 2 s |
| Android background | CDM/PendingIntent "subject to limits" | force-stop, battery saver, Doze, permission revoke, RPA rotation; PendingIntent is a trigger, not a session | field log | manual foreground + cable is the release path; CDM is an experiment; test the matrix in §6.2 |

### 7.3 Measured-budget shape

A plausible itemized budget (assumptions, to be replaced by PPK2 traces [S4]):

| Item | Assumption | mAh/day |
|---|---|---:|
| Deep sleep | 30 µA × 24 h | 0.72 |
| Reading | 30 min × 18 mA | 9.0 |
| Page turns | 50 × 0.01–0.02 mAh | 0.5–1.0 |
| Shortcut visits | 12 × 30 s × 18 mA + refresh | 1.8–2.2 |
| BLE (2 changes + 1 unchanged + 1 miss) | 0.05–0.2 mAh/session | 0.2–0.8 |
| **Total** | | **12.2–13.7** |

That is well under 29.8 mAh/day **if** the assumptions hold; the vendor's 10-day claim implies ~73.6 mAh/day on the same 80% basis, so the real baseline is the only thing that matters. Measure stock, clean CrossPoint, and feature-off on the same board before trusting any of these numbers. The CW2017 is a ±3% SOC gauge, not a current meter [B8]; use a PPK2 or equivalent on a battery-side fixture [S4], and keep the CW2017 for trends only.

### 7.4 Misleading guarantees to remove

- "21 days" without the 15% reserve basis and without a measured baseline; the vendor says 10 days [B1].
- "Revocation immediately" on an offline/sleeping device.
- "Trusted time" from an unauthenticated phone clock; call it "phone time" unless signed and verified.
- "p95 ≤10 s at 48 kB" at MTU 23; split the gate.
- "4 MiB over BLE"; it is a cable/SD cap.
- "Encrypted SD" as a theft control without flash encryption; it protects the card, not the device.
- "PIN-gated reveal" as a lost-device security control; it is a privacy/shoulder-surfing control.
- "No stable name" while CDM/desktop needs to identify the device; use an ephemeral pairing label and test the chooser.

---

## 8. Corrected requirements (prioritized)

### P0 — before any private data

1. **Budget basis.** Recompute at the 15% floor: 29.79 mAh/day, 1.49 mAh/day BLE cap. Label 21 days a stretch goal; use 10 days (vendor) as the floor. Gate: measured radio-off day ≤ 28.3 mAh/day before enabling automation.
2. **Build-config truth.** Dump the `env:x4c` `sdkconfig.h`; record roles, `MAX_CONNECTIONS`, `ATT_PREFERRED_MTU`, `SM_LEGACY`, `SM_SC_ONLY`, `SM_LVL`, `HOST_TASK_STACK_SIZE`, `MSYS_*`. Gate: peripheral + broadcaster enabled; `MAX_CONNECTIONS ≥ 2`; MTU ≥ 247; `SM_LEGACY=n`; `SM_SC_ONLY=1`; `SM_LVL=4`. If the prebuilt core cannot be rebuilt, record the fallback and block private BLE.
3. **Security policy.** Separate travel GATT service with `*_AUTHEN`; LESC + NC; no JW; separate bond namespace from camera; unknown links torn down in ≤2 s. Gate: NC on both displays; legacy peer rejected; JW peer rejected; camera bond cannot read travel; travel bond cannot trigger camera; stale bond after address rotation handled.
4. **TLS stack decision.** Use wolfSSL or the signed-manifest baseline; do not add a second Mbed TLS TLS stack. Gate: if TLS, handshake ≤8 s at MTU 247; ≤30 s at MTU 23; ≤60 KB internal at the sync screen; no TLS with a book open; truncation/`close_notify` and pin-mismatch tests.
5. **Reader-side power admission.** Token bucket: 4 sessions/day, ≥30 min spacing, ≤60 s/session, reject excess; no sync below 20% unless explicit; 15% auto-sync off; clear at 8–10%, not 5%; "battery unknown" = no unattended action. Gate: a hostile phone cannot exceed the budget; a low battery cannot brown out mid-commit.
6. **Time and trust.** `last_trusted_utc` + monotonic anchor; time uncertain if RTC jumps or age >24 h; hide short-validity codes; never advance source observation from BLE receipt. Gate: RTC drift ≤2 min/day over 72 h at 25°C and 5°C; scheduled mode off until measured.
7. **Integrity and rollback scope.** Signed takeover with old floor + tombstones; key rotation + old bond deletion on re-enrollment; explicit statement that data rollback is not protected against physical flash access. Gate: takeover, re-enrollment, old snapshot, revoked-in-newest-slot, tombstone-only update all pass.
8. **Key-isolation decision.** Choose: (a) low-sensitivity pilot, no flash encryption, document clone/theft; or (b) dedicated unit with secure boot + flash encryption + a recovery plan. Do not claim both. Gate: a written threat-model sign-off; a loss drill.

### P1 — before field pilot

9. **Throughput/timeout matrix.** MTU 23/247/517 × 1M/2M × 15/30/50 ms × write-with-response/indication/notification; derive session caps. Use Bumble [S2] for the virtual-peer matrix before hardware. Gate: 48 kB ≤10 s at MTU 247; ≤60 s at MTU 23 or cable-only.
10. **Android release path.** Manual foreground + cable; CDM/PendingIntent experiment only. Gate: permission denial/revoke, force-stop, battery saver, Doze, RPA rotation, wrong phone, no-new-data all pass.
11. **Advertising policy.** No button-press boost; 60 s fast window only on explicit Sync/Pairing; 1022.5 ms reconnect; ephemeral pairing label. Gate: a day of page turns does not keep the radio at 100 ms.
12. **Revocation latency and sleep display.** Revocation enforced at next wake/sync; revoked item never selected for sleep; clear before other UI. Gate: revoked-while-asleep test shows the item suppressed on next wake; no partial symbol.
13. **Bond budget/namespace.** Camera + phone + desktop + spare; per-purpose service UUIDs; bond eviction policy. Gate: camera and phone coexist; eviction never drops the active travel bond silently.
14. **SD hygiene.** Opaque filenames; no private paths in thumbnails/search/covers; full-file encryption from creation; secure erase. Gate: card image search for synthetic markers finds no plaintext.
15. **Power bench.** PPK2 (or equivalent) on a battery-side fixture; 3 traces per mode; 7-day soak; publish daily mAh, p95 latency, heap, battery trend. Gate: a 21-day claim only after a full run; otherwise publish the measured days.

### P2 — experiments only

16. Concurrent page-turner + sync (only if `MAX_CONNECTIONS ≥ 2` and measured latency/energy are acceptable).
17. Camera modem sleep + automatic light sleep (separate budget; not travel).
18. Scheduled RTC wake (only after drift/INT verification).
19. Wi-Fi/BLE coexistence (separate; ticket path must never start Wi-Fi).

**Page 51 test gaps.** The existing FS01/BT01/CA01/PW01 skeleton is good; add explicit cases for: 48 kB at MTU 23 (not only "large MTU"), RTC drift over 72 h, revocation while asleep, takeover with the old floor, re-enrollment with the old phone and old SD, CDM association with a rotating RPA, and a hostile phone that opens more sessions than the budget. Page 51's "a missing bench is untested, never a pass" is the right rule; apply it to the throughput and RTC gates too.

---

## 9. Unknowns that need a bench, not an argument

- Actual X4C `sdkconfig.h` (roles, MTU, max connections, SM settings) — the `[ble_page_turner]` values are not inherited by `env:x4c`.
- BM8563 INT routing; presence/absence of a 32.768 kHz crystal for the ESP32-S3 RTC.
- Real RTC drift at 5°C/25°C over 72 h.
- Internal-heap floor with 2 connections + travel GATT + TLS on the X4C.
- 48 kB throughput and TLS handshake time on the actual Pixel and desktop at MTU 23/247/517.
- Android CDM `onDeviceAppeared` with a rotating RPA; PendingIntent trigger with the app force-stopped.
- CW2017 accuracy under load and at low temperature; the 15%/5% thresholds.
- Vendor capacity/10-day claim vs clean CrossPoint baseline; the 21-day target.
- Furble companion app compatibility if the travel service requires NC instead of JW.
- Camera + phone concurrent security-config behavior (global NimBLE settings).
- Whether the X4C's prebuilt Arduino core can be rebuilt with `SM_LEGACY=n`/`SM_SC_ONLY=1` without losing the USB-MSC/recovery path.

---

## 10. Source coverage and limits

### 10.1 Coverage by source group

- **A1–A3, BL1 (Android):** the live `developer.android.com` pages were not reachable from this network. Permission protection levels, `CompanionDeviceService` binding and the scan-filter type were verified against AOSP `platform_frameworks_base@1cdfff5` [AOSP-*]. Background scan throttling / OEM process killing (A1) and Android GATT-server behavior (A3) remain **U** and need the Pixel bench. Direction A avoids A3.
- **A5/A6:** `NimBLE-Arduino@2.5.1` [C2 L293] and `esp-nimble-cpp 2.5.0` [F-DEPS] are different wrapper pins; compile one, do not assume API parity (row 26).
- **BL2 (NimBLE security):** verified from ESP-IDF NimBLE Kconfig/source [IDF-NIM]; the runtime/build split is the key finding.
- **BL3 (Bleak):** desktop reconnect by cached address with a rotating RPA is **U**; test a Bleak scan-by-service-UUID and reconnect on each sync. Do not cache the reader address.
- **BL4:** RFC 8446 §2 reliable stream is verified; §4.2.10 early data is disabled by the plan (good).
- **BL5/BL6:** Mbed TLS capability/memory and ESP32-S3 clock source verified from ESP-IDF `v5.5.3` [IDF-MB, IDF-MB-KCONFIG, IDF-RTC, IDF-SLEEP].
- **C5/C11/C15:** C5 (Activity lifecycle), C11 (OPDS/Calibre) and C15 (KOReader progress) do not change the BLE/power findings. C15 confirms the existing engine is KOReader progress only; keep travel sync out of `SyncEngine`/`KOReaderSyncClient`/`SyncRequest` [C15].
- **S2/S3/S4:** Bumble [S2] is suitable for virtual-peer protocol/throughput tests; the ESP emulator (S3) cannot validate RF or energy and should not be a power gate; PPK2 [S4] is the power instrument.
- **T1–T5:** Zügli/FossWallet inform pass encoding/refresh patterns only; they do not establish BC100 rotation, acceptance, or BLE/power behavior (row 31).
- **B1/B8:** the vendor capacity/"up to 10 days" claim and CW2017 ±3% SOC are product pages, not measured on this unit; they are the two external anchors that most affect the power claims.

### 10.2 Exact links

Plan pages (local `plan-text.txt`): p. 11 L489–522; p. 17 L774–820; p. 25 L1185–1222; p. 40 L1901–1947; p. 41 L1949–1988; p. 42 L1990–2030; p. 46 L2147–2185; p. 50 L2363–2421; p. 51 L2423–2486; p. 56 L2694–2754; p. 57 L2756–2817; p. 58 L2819–2856.

- **C2** CrossPoint `platformio.ini` @ `ba85376`: https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/platformio.ini#L83-L124 (wolfSSL), `#L277-L290` (NimBLE config), `#L293` (NimBLE-Arduino 2.5.1), `#L296-L299` (role defines/PSRAM), `#L554-L560` (X4C env extends base).
- **C12** `OpdsHttpTransport.cpp`: https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/src/network/OpdsHttpTransport.cpp#L6-L20
- **C13** `HttpDownloader.cpp`: https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/src/network/HttpDownloader.cpp#L29 and `#L43-L45` (wolfSSL). SP ECC/record-buffer notes are in `platformio.ini` (C2 L105–124).
- **C14** `SyncRequest.cpp`: https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/src/sync/SyncRequest.cpp#L19
- **C15** `SyncEngine.h`: https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/src/sync/SyncEngine.h#L1-L28 (KOReader progress; C5 `Activity.h` and C11 `USER_GUIDE.md` are not BLE/power sources).
- **C-RADIOPOLICY** `lib/BlePageTurner/src/RadioPolicy.h`: https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/lib/BlePageTurner/src/RadioPolicy.h#L91-L120
- **NIM-PSRAM** `scripts/s3_nimble_psram.h`: https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/scripts/s3_nimble_psram.h#L1-L6
- **X4C** FreeInk X4C hardware doc @ `dae6a49`: https://github.com/Free-Ink/freeink-sdk/blob/dae6a49a6fcfa1709a090c25ed4e691e8df4316d/docs/xteink-x4c-support.md#L83-L91 (I2C/RTC/IMU), `#L93-L96` (charge), `#L106-L111` (no PMIC/SE), `#L113-L116` (partitions).
- **IDF-SLEEP** ESP-IDF v5.5.3 sleep modes: https://github.com/espressif/esp-idf/blob/v5.5.3/docs/en/api-reference/system/sleep_modes.rst#L37-L42
- **IDF-RTC** ESP32-S3 RTC clock Kconfig: https://github.com/espressif/esp-idf/blob/v5.5.3/components/esp_hw_support/port/esp32s3/Kconfig.rtc#L1-L16
- **IDF-NIM** ESP-IDF v5.5.3 NimBLE Kconfig: https://github.com/espressif/esp-idf/blob/v5.5.3/components/bt/host/nimble/Kconfig.in#L131-L171 (SM legacy/SC/SC_ONLY/SM_LVL), `#L274-L286` (max connections), `#L354-L358` (MTU), `#L479-L493` (MSYS), `#L517-L521` (ACL).
- **IDF-MB** ESP-IDF v5.5.3 Mbed TLS doc: https://github.com/espressif/esp-idf/blob/v5.5.3/docs/en/api-reference/protocols/mbedtls.rst#L10-L24 and `#L100-L120` (heap 42,196/22,013 B).
- **IDF-MB-KCONFIG** ESP-IDF v5.5.3 Mbed TLS Kconfig: https://github.com/espressif/esp-idf/blob/v5.5.3/components/mbedtls/Kconfig#L175-L180 (TLS1.3 default n).
- **IDF-SEC** ESP-IDF v5.5.3 security: https://github.com/espressif/esp-idf/blob/v5.5.3/docs/en/security/security.rst#L38-L92 (secure boot/flash encryption/DS/ECDSA), `#L284-L311` (anti-rollback/NVS).
- **IDF-OTA** ESP-IDF v5.5.3 OTA: https://github.com/espressif/esp-idf/blob/v5.5.3/docs/en/api-reference/system/ota.rst#L36-L47 (rollback), `#L147-L156` (anti-rollback, app only).
- **MBED-TLS13** Mbed TLS 3.6.5 TLS 1.3 support: https://github.com/Mbed-TLS/mbedtls/blob/mbedtls-3.6.5/docs/architecture/tls13-support.md#L10-L27 (client and server).
- **RFC8446** TLS 1.3: https://www.rfc-editor.org/rfc/rfc8446.html#section-2 (reliable stream), `#section-4.2.10` (early data).
- **AOSP-MANIFEST** AOSP `AndroidManifest.xml` @ `1cdfff5`: https://github.com/aosp-mirror/platform_frameworks_base/blob/1cdfff555f4a21f71ccc978290e2e212e2f8b168/core/res/AndroidManifest.xml#L2462-L2482 (BT permissions), `#L4499-L4518` (companion), `#L5992-L6020` (exact alarms), `#L7718-L7723` (FGS connected device).
- **AOSP-CDS** `CompanionDeviceService.java` @ `1cdfff5`: https://github.com/aosp-mirror/platform_frameworks_base/blob/1cdfff555f4a21f71ccc978290e2e212e2f8b168/core/java/android/companion/CompanionDeviceService.java#L44-L80
- **AOSP-BLEFILTER** `BluetoothLeDeviceFilter.java` @ `1cdfff5`: https://github.com/aosp-mirror/platform_frameworks_base/blob/1cdfff555f4a21f71ccc978290e2e212e2f8b168/core/java/android/companion/BluetoothLeDeviceFilter.java#L54-L100
- **F-ADV** Furble `include/FurbleCompanionAdvertising.h` @ `c008086`: https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/include/FurbleCompanionAdvertising.h#L14-L18
- **F-COMP** Furble `src/FurbleCompanion.cpp` @ `c008086`: https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/src/FurbleCompanion.cpp#L224-L227 (JW), `#L388-L421` (`*_ENC` flags), `#L478-L486` (bond eviction), `#L795-L798` (global security re-assert).
- **F-H** Furble `include/FurbleCompanion.h` @ `c008086`: https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/include/FurbleCompanion.h#L46 (`MAX_BONDS=15`).
- **F-DOC** Furble `docs/companion.md` @ `c008086`: https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/docs/companion.md#L100-L112 (pairing/JW), `#L32-L36` (NimBLE server shared with Sony camera name discovery), `#L13-L14` (button-press fast window).
- **F-CAM** Furble `lib/furble/Camera.cpp` @ `c008086`: https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/lib/furble/Camera.cpp#L619-L622
- **F-MEM** Furble `include/FurbleCompanionMemory.h` @ `c008086`: https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/include/FurbleCompanionMemory.h#L15-L56
- **F-DEPS** Furble `components/esp-nimble-cpp/idf_component.yml` @ `c008086`: https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/components/esp-nimble-cpp/idf_component.yml (version 2.5.0, commit e26b502); `platformio.ini` pins `framework-espidf@3.50503.0` (IDF 5.5.3).
- **B1** Xteink X4 Classic product page: https://eu.xteink.com/products/xteink-x4-classic-pocket-ereader?variant=50809801212002 ("920mAh", "up to 10 days").
- **B8** Cellwise CW2017: https://en.cellwise-semi.com/Home/Index/prod_view?id=26 (±3% SOC, 14-bit ADC, no sense resistor, 17 µA active/0.5 µA sleep).
- **S2** Bumble: https://github.com/google/bumble (virtual peers; suitable for the fake-peer tests).
- **S4** Nordic PPK2: https://www.nordicsemi.com/Products/Development-hardware/Power-Profiler-Kit-2 (battery-side current measurement).
- **A4** Android Keystore: https://developer.android.com/privacy-and-security/keystore (non-exportable keys; live doc, not mirrored).
