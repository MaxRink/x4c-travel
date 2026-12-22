# X4C implementation kit

> **Read [`docs/REFINED_PLAN.md`](docs/REFINED_PLAN.md) first.** It supersedes the original schedule, release gates and several factual claims. The W01–W40 orders and the original plan remain as a historical work queue; use `work/REFINED_TASKS.psv` for the corrected decision-first order and `docs/PLAN_CORRECTIONS.md` for the evidence ledger. `spec/bundle-v1.md` and `spec/link-v1.md` are the current concrete contracts.

This is a work queue, test harness and specification for the phone-independent edition. It contains no runnable firmware, payment credentials, personal tickets or vendor binaries. Begin with the existing repositories. The full text is in docs/X4C-Travel-Camera-Plan.md. The 70-page plan and editable text are also available separately. The chapter numbers in each work order match that edition.

## First five minutes

From the extracted directory use Python 3.10 or later. These checks use only the standard library and local files.

~~~sh
python3 scripts/check.py
python3 scripts/queue.py
cat work/W01.md
~~~

Use the order in work/tasks.psv, not numerical order. Start with W01. W23 and W33 are early investigations. Read pages 55–58 and spec/radio.md for radio priorities, then docs/interrail.md for the app-code research. W31 and W32 qualify the main releases. W14 and W15 are optional stand-alone Wi-Fi comparisons. Open exactly one ready work order, read its plan chapters and linked sources, and follow docs/commands.md. An order defines implementation boundaries, not permission to flash production hardware, enroll wallets, change reservations, publish or spend funds. Record a named test and the result for every deliverable. Use a disposable working tree. Keep upstream history intact. Close an item only when its required tests and evidence are complete. A passing kit self-test does not complete a work item.

## Files

- work/tasks.psv is the canonical ordered task graph. Each work/Wxx.md has its own instructions. PSV files are UTF-8 tables separated by a vertical bar.
- records/status.psv is the local completion ledger. Use TODO, IN_PROGRESS, BLOCKED or PASS. Save a report under records/ and enter its filename in evidence. The queue checks prerequisites and the presence of the record. Technical review still verifies its contents.
- spec/contract.md defines transport, policy and schema decisions. spec/payments.psv provides individual ranks within spend, ride, discount and receive categories. Only class A is a reader-only display. B uses a separate passive instrument, C powered hardware, D external connectivity, E the phone or issuer app. Acceptance and merchant network requirements are independent.
- spec/upstream.json records inspected revisions. spec/sources.json maps source IDs to labels and URLs. Pin additional repositories and licenses in records/baseline.md before reuse.
- reference/policy.py and fixtures/ are synthetic behavioral examples. Port the expected behavior to production tests. Never ship this reference as a credential validator or camera controller.
- scripts/check_furble.sh compiles the three existing tests from a supplied checkout. No upstream code is bundled. records/furble-host.txt contains actual baseline run output from the reviewed files. The declarations in spec/furble-files.sha256 cover those files only.

## Bluetooth and app-issued code work

Read pages 55–58 first for this iteration. W33 investigates the Rail Planner app. W34 checks the code format and W38 tests the encrypted Android-to-reader display with the phone turned off. Use docs/interrail.md and records/rail-planner.csv. W35–37 implement transport and power controls. W39 separates app checks from BLE receipts. W40 measures energy using scripts/power.py. Values in fixtures/power-example.csv are synthetic.

## Delivery policy

Use page 5 as the master schedule. Pages 13 and 53 retain the earlier scoped estimates for comparison. W01 verifies recovery separately from host access. If the Chinese unit is locked, document the restriction, finish the source inventory and proceed on host and ordinary test targets. No automatic unlock, irreversible eFuse change, stock-sector erase, flashing or order placement belongs to this kit.

A feature whose issuer or device dependency is absent must have an explicit disabled state. To continue independent delivery, isolate the unavailable path behind a tested switch and record a scoped pass only for the implemented fallback. A field test that requires absent hardware remains untested and must be listed in the release report. No claim of physical verification is allowed from a host run.
