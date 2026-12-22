# Plan corrections and evidence ledger

Companion to [`REFINED_PLAN.md`](REFINED_PLAN.md). This is the edit log for the
original 70-page plan, not a claim that the original was without merit. The
architecture (one publisher, immutable frames, two-slot commit, fail-closed
policies, capability tables) is retained. Full independent reviews are in
`research/`; source-link status is in [`SOURCE_AUDIT.md`](SOURCE_AUDIT.md).

## 1. Schedule, scope and logic

| Original | Correction | Where applied |
| --- | --- | --- |
| Three totals: 20 weeks (p.5), 8-week core (p.13), ~10 weeks (p.53); heading 15–20 | One plan: ~13–16 engineer-weeks + 4-week elapsed measurement tail for reduced scope; 5–7 week reader MVP; 20+ weeks for full breadth. | Refined §0, §3 |
| 8-week critical path puts BC100 source and radio fit late | Move both to week 1 as decision gates; stop coding if they fail closed. | Refined §0, §6, §7 |
| Bound BC100 is E (p.4) yet called “pinnable” elsewhere (p.19) | Always class E; reader copy is a convenience display labelled “Copy • Navigator backup”, original available. | Refined §0, §2, §4.5 |
| Sleep display rule (“name-only, non-spendable”) excludes the BC100 Aztec | Persist only a specifically reviewed ID after written issuer confirmation; default Off; sender cannot grant consent. | Refined §4.2 |
| Timed sleep expiry, 18h/24h reminders, 3-week claim with no slot | No timed expiry/autonomous wake in v1; reminders evaluate at wake. Add elapsed tail. | Refined §3, §4.2, §4.7 |
| 5% battery wipes the very backup the user needs; ±3% gauge ignored | Suppress auto sync at 15%; manual ≥20% unless explicit; clear transients at 8–10% with warning; keep approved persistent ID. | Refined §2, §4.2 |
| 5-minute live freshness vs 4 attempts/day | 5-minute rule only for live observation in same session; snapshot is “last checked”. | Refined §1, §2, §4.7 |
| 45 s reveal | 15 s default + one explicit extension; bench-verify. | Refined §4.2 |
| Camera G6 can pass with no physical capture (“if available”) | No body/capture = no G6; camera deferred. | Refined §3, §4.6 |
| Distribution/fork intent unstated | Explicit decision D-07 before push/fork; local baseline only. | Refined §6, `crosspoint-x4c/LOCAL-FORK.md` |

## 2. Hardware and firmware

| Original claim | Checked result | Correction |
| --- | --- | --- |
| X4C has “two ports” / USB-C cable | No USB-C; one 4-pin magnetic pogo connector/adapter. | Test both magnet orientations; no two-port assumption. |
| Recovery described as web/unlocker + SD backup | Native SD firmware updater exists (Power+Down at boot → firmware picker → validates → inactive slot → `otadata` switch). | Add as recovery route after CrossPoint is in one slot; untagged images pass, so not an integrity control. |
| CN install treated as workable | Web installer omits X4 Classic on pin and develop; open CN unlock failures (`BadCertificate`). | Flash blocked until dated unit check; host/stock only. |
| “Do not write fuses” alongside use unlocker | Unlocker is a one-way provisioning step. | Written user decision required; no default fuse write. |
| `x4c` treated as release/timing build | `x4c` adds 250 ms serial wait, test hooks, debug log, no tuned sdkconfig. | Measure latency/power on `x4c-gh_release`; travel overlay extends release flags. |
| Remove serial test hooks solves leak | `CMD:SCREENSHOT` dumps framebuffer unguarded by that macro. | Block/compile out for private views; add to PR01 leak tests. |
| Guard two Quick Resume predicates | `saveSleepFrameBuffer()` writes 48 kB plaintext; transparent/cover modes also retain. | Guard function + all modes; power-loss SD search test. |
| 650 ms Confirm hold is free | Confirm hold used by menu/sync/holds (400/700 ms, ~1 s). | Home-only Confirm gesture plus audited in-reader chord. |
| FreeInk pin `dae6a49` | CrossPoint submodule is `564922d`; X4C facts byte-identical. | Build pin `564922d`; H1 is narrative source; bump separately if desired. |
| Mbed TLS is linked HTTP TLS | wolfSSL 5.7.2 is HTTP stack; OPDS/KO Sync call `setInsecure()`. | Add cert trust gate; avoid second TLS stack; see BLE corrections. |
| 448 px usable width / portrait as fact | Insets/orientation pending measurement (`NO_FLIP`). | Use runtime inset/orientation; bench record per unit. |
| Simulator names / default | `simulator_x4_classic` (SSD1677), `_uc8179`, `_uc8279`; no `_ssd1677` target. | Pin simulator `841f1db`; simulator excludes OTA/flasher/NimBLE memory. |

## 3. BLE, security and power

| Original claim | Checked result | Correction |
| --- | --- | --- |
| 21 days = 35.05 mAh/day with 15% threshold | Reaches 15% around day 17.9; vendor says up to 10 days; CW2017 error ±3%. | 80%-usable with 15% of usable held back = **29.79 mAh/day**; auto cap **1.49 mAh/day**; 21 days stretch. Measure first. |
| Reuse Furble companion for LESC numeric comparison | Furble = LE Just Works + optional HMAC plaintext NVS; `*_ENC`, legacy pairing compiled in; security config global. | Separate travel service: LESC, `*_AUTHEN`, build flags `SM_LEGACY=n`, `SM_SC_ONLY=1`, `SM_LVL=4`; mandatory profile per service; serialize with camera. |
| Mbed TLS mTLS 1.3 required | wolfSSL 5.7.2; Mbed TLS TLS1.3 off by default; second stack too costly. | Baseline: signed manifest + per-object AEAD; mTLS optional experiment only. |
| X4C peripheral preferred, but 4 s “discovery” at reader and 4 attempts/day | Peripheral advertises, phone scans. Reader-side cap can be bypassed by phone-initiated connects. | Advertising windows; reader admission ≤4 sessions/day, ≥30 min apart, ≤60 s; phone owns scan. |
| `RadioLease` new owner | Existing `radioVerdict`/`RadioPolicy` already manages heap/roles. | Extend existing policy with SYNC/CAMERA; one source of truth. |
| p95 ≤10 s for 48 kB at MTU 23; 4 MiB over BLE; 60 s session | At MTU 23/writes-with-response 48 kB is tens to ~120 s; TLS handshake doesn't fit 60 s; 4 MiB impractical. | ≤10 s at MTU ≥247/2M; MTU 23 measured ≤60 s with notifications or cable-only. BLE cap 256 KiB; cable/SD 4 MiB; derive timeouts. |
| Keep radio buffers internal | NimBLE host pools deliberately in PSRAM (46.5 KB internal vs 68.2 KB); controller/stacks internal. | Dedicated sync screen: free internal ≥100 KB, largest block ≥32 KB; no TLS in NimBLE host task. |
| Revocation “immediately suppresses”; “protected storage” | Offline/sleep reader can't receive; NVS flashable; anti-rollback app-only. | Revocation latency = next wake/sync; revoked item never selected for sleep; add signed takeover floor/tombstones; state physical-attacker limit. |
| Key isolation + “avoid irreversible provisioning” | Flash encryption + secure boot use eFuse, irreversible; without them keys extractable. | Choose T1 risk acceptance or dedicated provisioned unit with recovery plan; PIN is not theft control. |
| Build fast-advertise on any button like Furble | Page turns would keep 100 ms advertising all day. | Only explicit Sync/Pairing, ≤60 s, then 1022.5 ms; ephemeral label; no stable name in reconnect. |
| Timed RTC wake / scheduled mode | BM8563 INT undocumented; S3 RTC defaults 136 kHz RC; no 32 kHz crystal documented. | Keep scheduled mode disabled; test drift/INT over 72 h; no timed expiry in v1. |
| Trusted time from phone sync | Offline reader has no trusted time; phone clock is only “phone time”. | last_trusted_utc + monotonic anchor; >24 h/rollback = uncertain; hide <24 h symbols; no ACK advances source check. |
| CDM/PendingIntent background update | PendingIntent is a trigger; needs foreground service; OEM/Doze/RPA behavior unproven. | Manual foreground sync + cable is release path; CDM is experiment. |

## 4. Camera / Furble

| Original claim | Checked result | Correction |
| --- | --- | --- |
| Three-TU portable export sufficient | `CompanionAuth` and pure time headers also portable; all vendor headers include NimBLE; CMake target not consumable by PlatformIO. | Export auth + time headers; vendor via symlink/pinned copy; CMake for host suite only. |
| Bridge uses configured companion password | Password optional; unset => any JW-bonded central can shutter. | Mandatory password both ends; test unset rejects trigger; plaintext NVS treated as auth gate, not secret. |
| Direct driver is a port-style refactor | Every vendor driver uses NimBLE; ~4k lines; Sony/Scan need GATT server/peripheral. | 2–3 day NimBLE-Arduino vs esp-nimble-cpp compile spike before port/rewrite; peripheral role may conflict with central-only design. |
| Intervalometer reuse with no auto-resume | Furble persists and auto-resumes; self-timer is new; sleep-between-shots needs timed wake not on X4C. | Implement removal/behavior change deliberately; stay awake between shots unless wake proven. |
| Broad camera profiles | DJI has no still-capture (video toggle only); LUMIX session registration not SMP; Fujifilm Basic superseded; Sony needs peripheral; PENTAX limited. | Name one owned body; exclude DJI for stills; do not promise LUMIX/Sony; bridge first if Furble board exists. |
| Simulator build straightforward | Needs SDL2, clang, make, PlatformIO libdeps and LVGL 9.4 tree; local managed_components LVGL empty. | Pin prerequisites; use `FURBLE_SIM_BUILD_DIR`; `tests/camera` + `tests/protocol` exist; 3 TUs pass. |

## 5. Travel, payments, events, library

| Original claim | Checked result | Correction |
| --- | --- | --- |
| BC100 PDF/print fallback for bound card | PDF only **before binding**, via DB customer service/email; issuing it disables Navigator Handy-Ticket use; after binding prints/digital copies invalid. | Pre-binding irreversible alternative only; never request casually; bound = E. |
| Deutschlandticket “included” from 14 Jun 2026 | Voluntary benefit, no legal entitlement, separate contract, only Handy-Ticket in DB Navigator; earlier deliveries emailed. | Wording and expectation corrected. |
| Platinum: two companion return-trip benefits | Two **single** companion journeys (outbound + return) for one person, first class. | One round trip for one companion. |
| EVENTIM.Pass: load offline early | QR normally visible only 24 h before event. | Open online within 24 h, then offline; app-only/no screenshots remains. |
| Ticketmaster: do not snapshot or cache | App auto-caches viewed tickets offline; wallet works offline; moving barcode ~15 s. | No manual screenshot/extraction to X4C; use official app/wallet cache. |
| Interrail inspection requires Rail Planner | Mobile Pass requires app; paper Pass uses original + My Trip/Pass Cover; paper has setup/start-date rules. | Separate mobile E vs paper B routes. |
| Huawei watch pages: overseas account blocker | Pages say mainland China version devices, offline/binding/limits; overseas account attribution unsupported. | Mark account/region/funding eligibility untested. |
| Beijing Visa/Mastercard; Shanghai list | Beijing all gates accept five networks (UnionPay, MC/Visa/JCB/Amex); Shanghai needs eligible ODA + small-amount password-free. | Update fallback notes; Pagopace/Revolut unverified. |
| Jellyfin OPDS plugin generic | v7 targets 10.11/net9; v8 targets 12.0/net10. | Match server/plugin versions; Calibre Basic over TLS; Moonfin pin. |
| BookOrbit neutral successor; Chaptarr normal | BookOrbit AGPL additional terms + trust concern; Chaptarr beta Docker-only; Shelfmark best-effort. | Treat as explicit trust/licence decision; Grimmory/Calibre/Jellyfin simple path preferred. |

## 6. Reverse engineering / APKs

The user's Pixel was attached on 22 Dec 2026 and the DB Navigator 26.23.2,
Rail Planner 54.11.0 and BahnBonus 3.9.0b2713381 split sets were statically
analyzed outside git; reports are in `re/*/REPORT.md` plus
`docs/research/review-api-surface.md` and `review-deep-apk-integration.md`.
Lufthansa, Miles & More, Accor and the payment apps are surveyed but not
deeply decompiled; no login, network call or live ticket/voucher action was
performed. Dynamic OAuth redirect ownership and Motics enrollment remain
Phase-0 tests. The workstream still forbids auth bypass, token extraction,
live redemptions and committing binaries/secrets.

## 7. Test/evidence language

- Every result is graded **V** (verified in artifact/test), **D** (issuer/vendor
  document), **R** (third-party report), **A** (assumption). The DB staff
  conversation is R/informal, not V; it does not establish acceptance.
- “If available” is removed from release gates. Missing bench/body/account =
  **untested/blocked**, never pass.
- Gate vocabularies G0–G5 and test IDs are crosswalked in Refined §3.
- Host tests cannot prove radio, bond, optical read rate, hardware capture,
  issuer acceptance or battery life.
