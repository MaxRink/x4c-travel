# Coherence review — X4C "Without the phone" (70 pp, 22 Dec 2026)

Reviewed: `plan-text.txt` (all 70 pages), `sources.json` (222 IDs; 49 pinned to a commit, 173 live URLs). Local `furble` checkout not needed; no repo modified.
Page numbers are the `===== PAGE N =====` markers. Printed footers match p.2–70; p.1 is the cover.

---

## 0. Bottom line

1. **The architecture is better than the schedule.** One publisher, immutable frames, two-slot atomic commit, authenticated tombstones, single-owner `RadioLease`, session generations, capability tables, feature flags, "release outranks render", "boot never restores an armed state" (p.17, p.25, p.40, p.45). That is senior-level design and should be kept almost verbatim.
2. **There are three incompatible schedules**, not one plan with subsets: p.5 is a 20-week serial table, p.13 is an 8-week "core", p.53 is "~10 weeks". p.5's own header says 15–20. Only p.5 is defensible as *engineer-weeks*; p.13's 8 weeks and p.53's 10 weeks are not achievable for the content they list.
3. **The flagship feature may be self-cancelling.** A Navigator-bound BC100 is class **E** ("phone required", p.4) and the original is formally required (p.19). So the correct claim is "a convenience display for a trip that still needs the original", not "without the phone" (p.1). The plan says this in four places and contradicts it in four others.
4. **The security premise is unresolved and probably unachievable on a recoverable retail unit.** p.50 asks whether application keys survive physical flash access; p.56 wants mTLS with "secret keys off SD"; p.15 forbids the usual mechanism (eFuse-based secure boot, and flash encryption writes fuses too: "Do not write fuses"). That triangle needs a decision in week 1, because it gates whether personal ticket data is allowed at all.
5. **Roughly 40% of the document is travel-policy research, not engineering.** Pages 4–10, 19–36, 47–48 are a competent issuer/payment memo. Mixing them into an implementation plan inflates perceived scope and hides that the engineering core is about 30 pages.

---

## 1. What the plan actually is (reconstructed)

Three products bundled:

| Product | Pages | Owner | Verified? |
|---|---|---|---|
| A. Offline travel display on CrossPoint (shortcut, journey deck, sleep frame, cached ticket, BLE sync, library) | 11–41, 56–58 | CrossPoint fork + Android + desktop | No; code-level facts only |
| B. Camera remote on the same device (Furble export → bridge → one direct body → timers/IMU) | 42–46, 49 | Furble fork + CrossPoint `CameraCore` | Partial: 3 translation units pass host tests (p.42) |
| C. Travel/payment/issuer policy research (BC100, Interrail, BahnBonus, events, Lufthansa, Alipay) | 4–10, 19–36, 47–48, 55 | Human, not code | Literature only; "no transaction" (p.9) |

**Workstreams as written:** baseline/recovery (§0–1), input+shortcut (§2), store+ingestion (§2.4–3), BLE+security (§1.3/4/56), camera (§5–7, 42–45), power (§7/46/57–58), travel content (27–36), verification (49–51), delivery (52–54).

**Gates exist in three vocabularies with no mapping between them:**
- `G0`–`G7` (p.13) — the only set that reads like release gates.
- Prose exit conditions (p.5) — "Known safe route or host-only", "From a powered-off phone, cold-boot into book and local wallet".
- `HW01/UI01/TR01/TR02/FS01/BT01/BT02/CA01/CA02/PW01/PR01/PA01` (p.51) — described as "the gates" but never referenced by p.13 or p.5.

**Task-ID families (none defined in this document):** `W23/W33–W40`, `IR01–IR08`, `BC01–BC05`, `BB01–BB07`, `EV01–EV04`, `LH01–LH03`, `BK01–BK05`, `RF01–RF03`, `PM01–PM05`, `SL01`, `G0–G7`. The operative queue is external: `X4C-Implementation-Kit.zip`, `work/tasks.psv`, `START.md` (p.5). **The reviewed document is not executable without artifacts that were not in the reviewed set.** That alone blocks sign-off.

**Dependency chain that actually matters:** device unlock/recovery → input/wake → store contract → sync crypto → measurement tail. Camera and travel content are parallel and deferrable. As drawn, the two project-killing unknowns (BC100 source, BLE/mTLS feasibility) sit *after* 2–3 weeks of firmware work.

---

## 2. Contradictions

### 2.1 Hard — these change what gets built or claimed

| # | Pages | What it says | Why it breaks | Fix |
|---|---|---|---|---|
| H1 | 5, 13, 53 | p.5 "Allow **15–20 engineer-weeks**"; p.5 stage rows sum to **20 weeks**; p.13 "Core schedule … week 8"; p.53 "eight to twelve extra engineering days … roughly **ten weeks**" | Three totals for the same scope: 8.0 wks (p.13's rows sum to 40 working days) / 9.6–10.4 wks / 20 wks. p.13 puts Android importer, paired sync *and* a direct camera driver inside 8 weeks. Not credible. | Publish one schedule. Adopt ~15–20 engineer-weeks for full scope, ~5–7 for MVP, and delete the 8-week and 10-week claims. |
| H2 | 13, 47, 48 | p.13 Stage 8 = "later … Receive-only QR experiment … **No payment dependency on G7**"; p.48 "Step 8.2 / **Implement** ReceiveCard as its own type" | "Later/experiment" in the milestone table is "implement" on the page. Stage 8 has two meanings. | Rename payment pages "Appendix P"; Stage 8 stays post-pilot research only. |
| H3 | 1, 40, 56 | Cover: "**Encrypted Bluetooth ticket updates**"; p.40 "The reviewed build **disables peripheral and broadcaster roles**"; p.56 "If the stack cannot meet this profile, **block private BLE**" | The headline deliverable depends on a role that is off in the reviewed code and a crypto profile that may not fit. | Cover must say "cable-first, BLE if the Stage-1 probe passes". |
| H4 | 11 | Item 2: "Until that is reviewed, **keep only synthetic and public content on this path**"; ACCEPTANCE: "With Android off for 72 hours … use an enrolled computer over BLE to **replace, recheck and revoke an eligible item**" | The desktop path is forbidden to carry real data and is then the acceptance test for real data. | Desktop is synthetic-only in v1; acceptance uses Android over BLE and desktop over cable. |
| H5 | 4, 10, 19 | p.4: "**Bound Navigator BC100** as official proof" = class **E**; p.10 rank 3: "**A conditional** … For a Navigator-bound card the copy remains an experiment"; p.19: "Personal pilot **can pin a faithful copy**" | Same object is A-conditional, E, and pinnable. The trip is E even when the reader can display a copy. | State globally: display ≠ validity. Trip class = E; reader = convenience. Put that sentence on p.1. |
| H6 | 22 | "Offer 'Show while asleep' for the selected **personal BC100**"; eligibility: "**A name-only, non-spendable ID** is the intended case" | A BC100 Aztec is an inspection credential a conductor scans (p.19); it is not name-only. By its own rule the flagship item is ineligible. | Replace with a real criterion: "disclosure grants no separable right beyond holder travel, per issuer terms", plus a written issuer check. |
| H7 | 22, 14, 57, 58 | p.22 offers "**Until a chosen time**"; p.14 "**No assumed external alarm wake**"; p.57 scheduled wake "**Ship disabled until … measured**"; p.58 "**zero periodic wakes** in Reserve and Travel" | The only mechanism that can honour a timed expiry is explicitly unproven and banned from shipping. | v1 = Off / Until I change it only. All time promises become "clears at next wake after T". Add BM8563 INT probe to G0. |
| H8 | 27, 32, 58 vs 57 | "**Remind after 18 hours**" (p.27); "reminders **30, 7 and 1 day** before expiry" (p.32); "At **24 h** … show 'Open Rail Planner online'" (p.58); p.57 "**No periodic wake alarm**" | Reminders are specified as alarms but the device cannot wake. | One global rule: reminders are evaluated at wake and shown as "due". Add a test ID. |
| H9 | 26, 36 vs 57 | "**five-minute** freshness limit for live platform or gate claims" (p.26); "stale after **five minutes**" (p.36); "At most **four automatic attempts per rolling 24 hours**" (p.57) | 4 polls/day cannot support a 5-minute window; the field is stale 99.7% of the time. | Redefine "live" as "last phone sync at the station". Drop live feeds from v1. |
| H10 | 4, 46, 57 | p.4 "**Only a previously retained frame** can survive a flat X4C"; p.46/p.57 "**Below 5% clear private content**" / "Clear private pixels" | At the exact moment the backup matters (reader dying, phone dead) the policy erases the backup. | Exempt the single approved sleep ID from the 5% wipe; wipe everything else. Say so explicitly. |
| H11 | 53 vs 19 | "The only persistent symbol is the **specific reviewed personal ID**" (singular); p.19 wants a separate Deutschlandticket pin "if supplied and permitted" | Two persistent personal IDs contradict "the only persistent symbol". | Allow N approved IDs with one visible at a time; or forbid the second. Pick one. |
| H12 | 13, 43, 51 | G6 "requires **observed captures** on a named body"; p.43 "**Without hardware** … label physical capture pending"; CA02 "20 bridge shots **if available**" | The camera gate can pass with zero photographs, while the cover claims "verify one direct camera profile". | G6 fails closed. No captures = no gate. Remove "if available". |
| H13 | 15, 50, 56 | p.15 "**Do not write fuses**"; p.50 "document whether application keys **survive physical flash access**"; p.56 "**Keep secret keys off SD**" | On ESP32-S3, key isolation needs eFuse-backed secure boot, and flash encryption also writes fuses. The recovery rule forbids exactly that. | Phase-0 decision: Tier 0/1/2 data classes; if no key isolation, Tier 2 (bearer codes) is out of scope. |

### 2.2 Soft — clean-up, but they mislead reviewers

| # | Pages | Issue | Fix |
|---|---|---|---|
| S1 | 14 vs 18 | p.14 lists "side 0 / 7 … **Seven usable keys**"; p.18 "**Side Up is GPIO0. Do not repurpose boot straps**" | Reconcile the matrix; label GPIO0 unusable. |
| S2 | 18 | Fallback binding "bottom **Left + Right**" vs G2 "**simultaneous keys** … zero unintended page changes" | Chord conflicts with the test. Choose a different fallback. |
| S3 | 22 vs 34 | "**brief reveal**" vs "reveal … for **45 seconds**" + "explicit extension for a slow queue" | 15 s default, one extension, auto-clear on motion/Back. |
| S4 | 5 vs 53 | W33 in "**Weeks 1–2**"; p.53 "**Week 3** … Run W33–34 early" | One date. Put W33 in Phase 0. |
| S5 | 11 | Heading "**three** ingestion paths"; four numbered items (desktop importer, desktop identity, nearby desktop, "Sync now") | Rename: Android, cable/SD, optional LAN experiment. |
| S6 | 5, 13, 51 | Three gate vocabularies, no crosswalk | One table: gate → features → test IDs → artifact → fallback. |
| S7 | 12 vs 19 vs 21 | "No personal device, account, camera or inspection terminal was **tested**"; p.19 calls a DB conversation "**useful field evidence**"; p.21 "**No verified report**" | Call it an informal statement, dated, with who/when. Never "evidence". |
| S8 | 45 vs 10 | Geotag design (p.45) vs "**No live phone location**" (p.10) | Mark geotag "phone-present only"; exclude from the phone-free promise. |
| S9 | 58 vs 5/13/53 | "Verify a **three-week** claim with a full run" — no 21-day window in any schedule | Add a 3-week elapsed tail; it cannot be compressed. |
| S10 | 18 vs 24 | "**≤3 s** from wake to a clean scan frame" vs "**one full clean refresh** on entry" for codes | Full refresh alone is ~1.5–2.5 s plus boot. Decide: partial+cached, or raise the target. |
| S11 | 12, 18, 22, 34, 48 | "**two shortcuts**" (title); p.18 "single physical key"; p.22 sleep; p.34 event reveal; p.48 receive screen | Publish one key map: context × key × short/long × action. |
| S12 | throughout | "scan" = barcode and BLE; "wallet" = ticket store, Apple/Google Wallet, payment wallet; "pass" = BC100/Interrail/pkpass | Add a 10-term glossary. |

---

## 3. Feasibility

### 3.1 Effort, honestly costed

Plan budget in days vs a realistic range for one senior engineer with the hardware on the desk. This is an estimate, not a measurement — but it is calibrated against the plan's own step lists.

| Work | Plan | Realistic | Why |
|---|---|---|---|
| Recovery, inventory, build lock | 2–4 d | 3–4 d | Unlock route risk; duplicated if not. |
| Two simulators + fixtures + reference decoder | 3 d (p.13 S1) | 8–10 d | Two build systems, 3 panel profiles, golden corpus. |
| BLE role feasibility A/B/C | inside 3 d | 3–5 d | Heap, MTU, bond, page-turner coexistence. |
| Shortcut, wake, privacy clear | 5 d | 5–8 d | 100-press matrix, EPUB pagination, Quick Resume. |
| Store: two-slot, AEAD, tombstones | inside S2/S3 | 5–7 d | Strong design, real work. |
| Android importer | 5 d (p.13 S3) | 10–15 d | Picker/share, pkpass signatures, sandboxed rasterize, policy, revisions. |
| Encrypted sync (Android) | 5 d (p.13 S4) | 10–15 d | LE SC + bond + AEAD/mTLS + resumable + status + tests. |
| Desktop BLE publisher | in wks 6–8 | 5–8 d | Python client + enrollment + keys. **Cut.** |
| Sleep display + SL01 | 1–2 d | 2–3 d | Only if Quick Resume is already isolated. |
| Interrail (IR01–05) | 1–2 d | 4–7 d | W33 alone 2–5 d; coverage model 2–3 d. |
| BahnBonus BB01–05 | 2–3 d | 4–6 d | Allowances, lounge rules, dining math, tests. |
| BB06–07 vouchers | 1 d | 2–3 d | Type system, dedup, reminders. |
| Events EV01–04 | 2–3 d | 3–5 d | Reveal flow + 10 release tests. |
| Lufthansa static | in wks 6–8 | 2–4 d | KItinerary worker + classification. |
| Furble export + characterization | S5 | 4–6 d | CMake, pinned consumption, host tests. |
| Bridge | 5 d (S5) | 5–7 d | Companion auth, disarm races. |
| One direct driver | 10 d (S6) | 10–15 d | Arduino/NimBLE port, pairing conflicts. |
| Power instrumentation | 4–6 d + tail | 4–6 d + **21 d elapsed** | PPK2 or matched discharges. |
| **Not budgeted:** threat model/security review | 0 | 3–5 d | p.50 is material, not a review. |
| **Not budgeted:** legal/ToS decisions | 0 | 1–2 d | §7.8.2, Navigator terms, distribution. |
| **Not budgeted:** CJK fonts/localization | 0 | 2–3 d | p.24/p.26 hand-wave "pre-generated". |
| **Not budgeted:** PIN-gated reveal | 0 | 2–3 d | p.50 asks for it; no task. |
| **Not budgeted:** phone-prompt transport | 0 | 2–4 d | Used on p.19/27/30/36/47; no lease state. |

**Totals:** same scope ≈ **20–23 engineer-weeks** + 3–4 weeks elapsed tail. With the cuts in §3.3 ≈ **14–16 engineer-weeks**. An honest MVP (Phase 1 below) ≈ **5–7 weeks**.

So: p.5's "15–20 engineer-weeks" is *closer to right* than p.13/p.53, but it omits the measurement tail and the five unbudgeted items. The 8-week core is the least credible number in the document.

### 3.2 Critical path

```
R1 BC100 source (1 d, phone only) ─┐
R2 wake/security inventory (2 d) ──┼→ G0 device route ─→ input/wake ─→ store ─→ sync crypto ─→ [tail: 7 d soak + 21 d run]
R3 BLE peripheral/MTU/mTLS (3 d) ──┘                                   ↑
R4 camera body named (1 d) ─────────────────────────────→ camera (parallel, deferrable)
R5 Interrail legality (1 d) ─────────────────────────────→ travel content (parallel, deferrable)
```

The critical path contains **two unknowns that can invalidate the product** (R1, R3) and neither is scheduled as a day-1 spike. That is the single biggest planning error.

### 3.3 What should be cut or deferred

1. **Desktop BLE publisher** (p.11 item 2/3, p.56 "two independent senders"). Cable is the desktop path. −6 d, −1 security review.
2. **mTLS 1.3 as a requirement** (p.56). LE SC + bonded AEAD with per-message counters is proportionate; keep mTLS as an experiment. −5 d, −memory risk. Also specify *who terminates TLS* — currently unstated.
3. **Payer-side payments** (p.47–48). Keep "receive request display" only if it survives Phase 4; never "Paid".
4. **Live flight/DB feeds** (p.26, p.36). Contradict the 4-attempts/day model. Snapshot only.
5. **Timed sleep expiry and timed reminders** (p.22, p.27, p.32, p.58) until a wake source is proven.
6. **Interrail code reproduction** (p.27–28, p.55). Itinerary + document checklist only; add a legal gate before W33.
7. **BahnBonus/voucher automation** (p.29–32). Static snapshot cards, no allowance state machine.
8. **All but one camera profile; no geotag/IMU/bulb** in v1 (p.44–45).
9. **Multi-panel × multi-format optical matrix** (p.24). One panel × Aztec + QR; PDF417/Code 128 only if an item needs them.
10. **`*arr`/BookOrbit/Grimmory evaluation** (p.38). Keep Calibre/Jellyfin fallback.

---

## 4. Gaps

### 4.1 Threat model and key custody (highest severity)
- No threat-model section: assets, actors, in/out of scope, coercion, distribution model. p.50 is a good control catalogue but not a decision.
- **Key custody triangle** (H13). Without eFuse-backed secure boot, NVS-stored keys are extractable via USB download mode; p.50 admits "Encrypted SD storage alone offers limited protection". Consequence: the reader is a *display of data the phone already has*, protecting against casual SD theft but not device theft. The plan should say that in one sentence on p.1 and choose data tiers:
  - **Tier 0** public/synthetic — always allowed.
  - **Tier 1** personal ID (name, validity, photo) — allowed on encrypted SD with an explicit "device theft" caveat.
  - **Tier 2** bearer credentials (single-use entry, payment request, any rotating code) — **only** with proven key isolation, else excluded.
- No retention rule: a stored ticket remains on SD after the trip. Add auto-purge N days after `valid-until` and a test.
- Second-traveller data (p.26, p.28) has no consent model. Initials-only is good; say why.

### 4.2 UX contradictions
- Entry-surface count is never fixed (S11). The key map *is* the product; it must be a one-page artifact before Stage 2.
- No copy for the realistic failure: "your approved sleep frame is now stale because the payload changed" (p.22 requires re-review; p.20 says refresh behaviour is unknown). Define the user-visible states once: `Copy • checked HH:MM`, `Original required`, `Check time`, `Not verified`, `Source unavailable`.
- Phone handoff is under-designed. `OPEN_PROVIDER` (p.30), "phone prompt" (p.19), "request a Rail Planner notification" (p.27) all need a BLE wake to a possibly-dead phone. There is no `RadioLease` state, no test, no power budget for it. Either design it (2–4 d) or remove it from the first release.
- 45 s reveal (S3) is too long for a single-use credential.
- 5% wipe (H10) defeats the dead-phone use case.

### 4.3 Evidence that is not evidence
- R1–R7 (forums) are correctly caveated on p.21 — keep that discipline.
- "DB staff told you" (p.19) and "your conversation with DB" (p.12) are informal inputs with no date/ID; p.12 simultaneously says nothing was tested. Downgrade to "an informal statement, unverified".
- Vendor pages (Y14–Y16, P1–P9) support *capability* claims, not *eligibility* for this user.
- The strongest verified claim (p.42: three C++17 programs pass) points to a kit that is not in the reviewed set. Attach the artifact or downgrade the claim.
- Add a grade per claim: **V** verified in code/test, **D** issuer-documented, **R** third-party report, **A** assumption. Tag each page's claims. This would have caught S7 automatically.

### 4.4 Testability
- The ID set (p.51) is the best part of the delivery story, but:
  - No mapping to G0–G7.
  - Ungraded criteria: "a readable card" (G1), "known safe route" (p.5), "reliable page-turner recovery" (p.40), "bounded retries" (BT01 — bound not stated), "clean teardown", "actionable errors".
  - "if available" (CA02) turns a gate into an option.
- Threshold conflicts: p.18 (≤3 s) vs p.24 (full clean refresh); p.24 (≥29/30 in 2 s) vs p.18 (different latency metric). One latency budget table.
- Missing tests: both-generations-corrupt; cross-version schema (app v2 / firmware v1); purge-after-expiry; pocket activation of the shutter; no-Wi-Fi static check; reminder-at-wake.
- `PW01`/`PR01` are "release" cadence but there is no 21-day slot (S9). A gate that cannot be reached in the schedule is not a gate.

### 4.5 Legal / privacy
- **Interrail §7.8.2** is recorded and explicitly not decided (p.55), yet W33 is the reverse-engineering task and it is scheduled. Split W33: (a) user-visible export/share inventory — allowed; (b) symbol identification from a user-supplied image — gray, needs advice; (c) app instrumentation — not allowed.
- **DB Navigator terms** are never cited. p.19's "legitimately available Aztec" is doing all the work. Same three-way split as Interrail: obtain / render / accepted.
- **Distribution decision missing**: a personal build vs a published firmware that reproduces a bound credential are very different artifacts. p.42 says no upstream repos were changed, p.52 says "keep upstream merges small" — but no statement on whether this ships.
- No data-minimisation schedule (4.1). No statement on storing a companion's travel data.
- p.9 "This research made no transaction" is exactly the right sentence; keep it.

### 4.6 Ownership / interfaces
- p.17 has CrossPoint, Android, "new shared project", Furble — **no desktop project**, yet p.11 and p.56 require one. Unowned work.
- Who terminates TLS (phone or reader)? Unstated, and it decides the memory/CPU budget.
- `OPEN_PROVIDER` / phone-prompt has no owner, no transport, no lease state.
- `PIN-gated reveal` (p.50) has no owner, screen, or task ID.
- The DB relationship ("your conversation with DB") is an implicit dependency with no tracking.

### 4.7 Prerequisites not tracked
Hardware: 2× X4C (one recoverable), spare S3, M5StickS3-or-listed, Pixel, **camera body + lens (unnamed)**, tripod, 2D imager, PPK2, BLE sniffer, nRF52, SD cards, server. p.54 says "Do not buy an extra board before checking existing hardware" — but the schedule assumes availability ("if available" appears four times). No procurement list, no lead times, and p.5 excludes "hardware waits" from the estimate.
Accounts/status: DB BC100 issue type (bound? PDF? purchase cohort), BahnBonus tier (p.29 says never assume it), Interrail purchase date (v18 vs v19, p.27), Alipay/Weixin verification and region (p.47), Lufthansa booking, 40C3 ticket, Jellyfin/Calibre server, low-privilege library user, OPDS hostname/TLS.
**No departure date.** A travel plan without T-0 cannot schedule "before camera", "week 3", or "pilot". Add T-0, feature freeze T-14, content freeze T-3, fallback rehearsal T-7.

### 4.8 Practical pitfalls
- No phone vs phone handoff (4.2). Decide per feature, not per page.
- No proven RTC wake (H7). BM8563 is listed at 0x51 (p.14) but its INT pin and alarm wake are never tested — and that one experiment unlocks timed expiry, reminders and pre-departure refresh. Put it in G0.
- No secure element (p.14) → see 4.1.
- Camera body unnamed → Stage 6 cannot be scheduled (H12).
- Clock without phone: BM8563 drift and manual set are unaddressed. Add "time confidence ≤7 days since sync, else `Check time`".
- Dark train / gloves / no frontlight (p.14) — no accessibility pass.
- CJK glyphs are hand-waved ("pre-generated Chinese text", p.24) with no font, licence, or test.
- Upgrade path from *travel build* to *next travel build* is absent; p.15 covers stock↔CrossPoint only.

---

## 5. Refined structure

### 5.1 Principles
1. **One gate table.** `G0…G5`, each with prerequisite, evidence artifact, pass/fail, fallback. Test IDs hang off gates.
2. **Risk first.** The two cheapest experiments that can kill the project run on day 1–2.
3. **Cable is the baseline.** BLE is an optimisation that must earn its place.
4. **No autonomous wake in v1.** All time promises are "at next wake".
5. **Display never implies validity.** One sentence, on every surface.
6. **Ship the reader even if the ticket and camera fail.** It is still a good travel display.

### 5.2 Phases

| Phase | Duration | MVP of the phase | Gate (fail → fallback) |
|---|---|---|---|
| **0 — Decide** | 5 d | Decision memo: BC100 source, wake source, crypto profile, camera body, Interrail legality, data tiers | **G0**: each item has a written GO/NO-GO and a named owner. Any NO-GO reshapes scope before code. |
| **1 — Display** | 5–6 wk | Cold boot → book; one hold → one pinned item with source stamp; journey deck; sleep frame default off; encrypted two-slot SD store; cable import; privacy clear | **G1**: phone off, server off, stale clock; show reviewed item; survive interrupted write; zero leaks; optical ≥29/30 on the actual panel. Fail → details card only. |
| **2 — Sync** | 2–3 wk | Android publisher: LE SC + numeric comparison + bond, AEAD or mTLS-if-proven, resumable, status, revoke | **G2**: 72 h phone-off; replace/recheck/revoke; p95 measured; no partial display; zero unsolicited Wi-Fi. Fail → cable-only, label it. |
| **3 — Camera** | 3–4 wk | Bridge + **one** named body; arm/release/disarm; no replay; boot never armed | **G3**: 20 bridge + 100 direct shots on a named body/firmware; zero uncommanded; ambiguous outcomes surfaced. Fail → bridge only, or park camera. |
| **4 — Travel content** | 2 wk | Snapshot cards: Interrail itinerary + checklist, BahnBonus static benefits, event reveal, Lufthansa static pass. Every card labelled with source + independence class | **G4**: each capability labelled; no "valid" claim from a local timer; no bearer code persisted. Fail → drop the card. |
| **5 — Prove** | 1 wk eng + 4 wk elapsed | 3 power traces, 7-day soak, 21-day run, field log | **G5**: publish measured numbers or withdraw the claim. No 21-day run → no 21-day claim. |

**Calendar:** ~13–16 weeks engineering + 4 weeks elapsed tail if Phase 5 overlaps Phase 4. That is the number to put on the cover.

### 5.3 Explicit non-goals (v1)
- No payment credential, payer code, NFC, or "Paid" state. Reader may display a request, never an authorization.
- No live flight/DB status on the reader (power model cannot support it).
- No autonomous/timed wake; no alarm-based reminder.
- No desktop BLE publisher.
- No Interrail pass reproduction; no Rail Planner code generation.
- No claim that a bound BC100 copy is valid; original always required.
- No third-party account access, scraping, or scraping-adjacent "export".
- No distribution of a build that reproduces a bound credential until the legal/distribution decision is written.
- No multi-profile camera support; no geotag, IMU gestures, or bulb in v1.
- No second server; Calibre or Jellyfin, not both plus BookOrbit.

### 5.4 Recommended first 10 changes (replaces p.52)
1. **Decision memo + legal/distribution decision** (R0, 1 d). Gate: signed one-pager.
2. **BC100 source spike** BC01 + BC03 (1 d, phone only). Gate: GO (fresh symbol obtainable and refresh behaviour known) / NO-GO (details card + phone prompt; cut pp.19–22 to one page).
3. **Hardware/wake/security inventory**: BM8563 INT + alarm-wake test, flash-encryption/eFuse state, NimBLE peripheral heap, MTU, mTLS memory cost, panel ID, recovery route, data-tier decision. Gate G0.
4. **Camera body identified** + manufacturer-remote baseline capture + Furble-on-M5 baseline. Gate: body named or camera work deferred.
5. **Simulator + fixture + decoder + build lock** (CrossPoint sim, Furble sim, golden corpus, reference decoder). Gate UI01/TR01.
6. **Shortcut, wake policy, privacy clear, exact return to book** (no store yet). Gate UI01/PR01.
7. **Two-slot store + cable importer + fake clock + schema v1** (no BLE). Gate FS01.
8. **Optical bench**: one panel × Aztec + QR, ≥29/30, dark-train and oblique. Gate TR02.
9. **Android importer + policy preview + one authorised test pass round trip.** Gate TR01/TR02.
10. **Manual sleep-display consent + SL01 on device** (default Off; timed option withheld). Gate PR01/SL01.

Then: BLE sync → camera → travel content → prove. This puts the two project-killing experiments in week 1 instead of week 4–6.

### 5.5 What remains research (label it, don't schedule it as build)
- Can a fresh BC100 Aztec be obtained by a permitted route, and does DB accept a copy? (R1)
- Does the X4C sustain a BLE peripheral + bond + AEAD/mTLS inside the heap budget? (R3)
- Does any wake source exist? (BM8563 INT)
- Interrail symbology, lifetime, and the §7.8.2 boundary. (R5)
- One camera body's command set on Arduino/NimBLE. (R6)
- Any issuer/payment partner path. (R7)
- Actual first-read rate on the real panel. (bench)

---

## 6. Section ratings

| Pages | Section | Verdict | Reason |
|---|---|---|---|
| 1 | Cover/claims | **Revise** | "Rail Planner interoperability" and "low-power reading" overclaim; "no phone" is false for a bound BC100. |
| 2–3 | Contents | **Keep** | Accurate; the only fully coherent cross-reference set. |
| 4 | Independence classes A–E | **Keep, revise** | Best idea in the document. Fix class C example (Furble controller is not a payment), the A-vs-persistence contradiction, bound BC100 = E. |
| 5 | Delivery/stage table | **Revise** | 20-week table under a 15–20 header; external kit; undefined W-IDs. |
| 6–10 | Payment/independence ranking | **Defer to appendix** | Competent research, not implementation; it competes with the engineering gates. |
| 11 | Three ingestion paths | **Revise** | Three vs four; desktop synthetic-only vs desktop acceptance; unowned desktop client. |
| 12 | Direction / first release | **Revise** | "Two shortcuts" undefined; "conversation with DB" used as design evidence. |
| 13 | Milestones G0–G7 | **Revise heavily** | 8-week core not credible; G3's revocation evidence needs a defined cable-revocation fixture or G4; camera gates can pass without hardware. |
| 14–15 | Stage 0 hardware/recovery | **Keep** | Strong. Add BM8563 INT, eFuse/secure-boot state, data tiers, and "stop condition" as a numeric gate. |
| 16 | Stage 1 platform choice | **Keep, revise** | Good option analysis; 3-day budget for two simulators is wrong. |
| 17 | Module ownership | **Keep, revise** | Excellent boundaries; add desktop, phone-prompt, PIN UI, TLS terminator. |
| 18 | Shortcut/wake/keys | **Revise** | GPIO0 conflict, chord vs simultaneous-keys, 3 s vs full refresh, no final key map. |
| 19–21 | BC100 pilot + evidence | **Revise, promote** | Right discipline; wrong sequence. Move to day 1; split obtain/render/accept; stop calling a conversation "evidence". |
| 22 | Sleep display | **Revise** | Self-contradictory eligibility; timed expiry unimplementable; 5% wipe conflict. |
| 23–24 | Phone source / optical | **Keep** | Best engineering pages: byte preservation, no dithering, integer scale, two decoders, three-level bench. Trim formats. |
| 25 | Store contract | **Keep** | Two-slot publish, authenticated tombstones, high-water mark. Add both-corrupt test and retention purge. |
| 26 | Journey deck / time | **Keep, revise** | Good model; 5-minute freshness vs 4 polls/day; specify clock-confidence rule. |
| 27–28 | Interrail | **Revise, defer code** | Good conditions reading; legal gate missing; Share Trip is a snapshot (correctly noted). |
| 29–32 | BahnBonus/lounge/vouchers | **Defer** | Static snapshot cards in v1; automation is low value, medium effort. |
| 33–34 | Events | **Keep, revise** | Strong event/admission model; 45 s reveal too long; multi-traveller consent. |
| 35–36 | Lufthansa | **Keep static, defer live** | Printable/static pass is right; live API contradicts power model. |
| 37–39 | Books/library | **Keep, revise** | Sensible fallbacks; add TLS-hardening gate (p.11 `setInsecure`), drop `*arr` from v1, no bidirectional progress write. |
| 40–41 | Radio / sync | **Keep, revise** | Best architecture pages. Add "who terminates TLS", MTU gate, G3/G4 ordering fix. |
| 42 | Furble export | **Keep** | Tightest scope in the document; characterization-first is correct. |
| 43–45 | Camera bridge/direct/safety | **Keep, defer breadth** | Safety invariants are excellent. One body, no geotag/IMU/bulb in v1. |
| 46 | Power budget | **Keep, revise** | Arithmetic checks (736/21=35.05, 1.46 mA). Fix 5% wipe; add 21-day tail. |
| 47–48 | Stage 8 payments | **Drop from build** | Research only. "ReceiveCard" is a 4th entry surface with no key binding. |
| 49 | Simulators/bench | **Keep, revise** | Right inventory; effort understated; name the scanner. |
| 50 | Defensive testing | **Keep, promote** | Becomes the threat-model section; needs a gate, not a paragraph. |
| 51 | Acceptance IDs | **Keep, revise** | Good discipline; map to gates, remove "if available", add missing tests. |
| 52 | First ten changes | **Revise** | Decent, but starts with lock/inventory and reaches the riskiest assumption at #6. Reorder per §5.4. |
| 53 | Expanded scope | **Revise** | Merge with p.5/p.13 into one schedule; 1–2 days for Interrail is optimistic. |
| 54 | Appendix register | **Keep** | Useful; note 173 of 222 IDs are unpinned live URLs. |
| 55 | Rail Planner research | **Keep research, gate legally** | Correct three-way split (obtain/render/accept) — apply it to BC100 too. |
| 56 | BLE architecture | **Revise, conditional** | Drop mTLS requirement; one sender; specify TLS terminator; keep the "smallest transfer wins" rule. |
| 57–58 | Power/tests | **Keep, revise** | Coherent mode model; remove autonomous-wake promises; add wake-coalesced reminders; add 21-day slot. |
| 59–70 | Source register | **Keep, prune** | 222 IDs for a ~30-page engineering plan; prune to ~25 core with V/D/R/A grades. |

---

## 7. Changes to the document itself

1. Put **one schedule and one gate table** in the first 3 pages; move p.5/p.13/p.53 into it and delete the others.
2. Add a **glossary** (scan, wallet, pass, reveal, pin, sleep frame, publisher).
3. Add a **one-page key map** and treat it as a required artifact before Stage 2.
4. Add a **data-tier page** (Tier 0/1/2) next to the threat model; it decides what the reader may store.
5. Add **T-0** and the four freeze dates.
6. Replace every "if available" with a fail-closed gate.
7. Add **retention/purge** and **both-generations-corrupt** tests.
8. Split the document: engineering plan (~25–30 pp), travel-policy memo (~15 pp), evidence register (appendix). Same content, honest weight.
9. Label every claim **V/D/R/A**, and downgrade p.19's "useful field evidence" accordingly.
10. Put this sentence on p.1: *"This is a convenience display. For a bound BC100 the original remains required; the reader does not make the trip phone-free."*

**What to do Monday:** run §5.4 items 1–4 (5 days total). If BC100 source or key isolation comes back NO-GO, rewrite pp.19–22 and the cover before writing any firmware. Everything else in the plan is good enough to survive that decision; those two are not.
