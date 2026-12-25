# X4C travel kit

Shared planning, specification, reference-code and fixture repository for the
Xteink X4 Classic travel display and camera experiment.

**Start with [`docs/REFINED_PLAN.md`](docs/REFINED_PLAN.md).** It supersedes the
schedule, release gates and several claims in the original plan while keeping
its best architecture decisions. The original 70-page plan is preserved in
`docs/X4C-Travel-Camera-Plan.md` as a historical research record.

## Status

- Synthetic data and host-side checks only.
- No X4C was flashed, opened, measured or physically tested.
- No issuer, payment, admission or camera account action was taken.
- The encrypted BLE path is conditional. Cable/microSD is the baseline.
- A bound BC100, an Interrail mobile Pass and app-only benefits remain
  phone-required class E; the reader is a convenience display, not a substitute
  for the original.

## Read in this order

1. `docs/REFINED_PLAN.md` — corrected scope, single schedule, gates, decisions.
2. `docs/PLAN_CORRECTIONS.md` — what was checked and changed from the v1 plan.
3. `START.md` — how to use the work queue.
4. `spec/bundle-v1.md` and `spec/link-v1.md` — frozen synthetic bundle and the
   provisional link contract.
5. `docs/SOURCE_AUDIT.md` — source-register status and corrected links.
6. `docs/FIRMWARE_COMPARISON.md` — X4C stock, Chinese/Global and alternative
   firmware comparison for this purpose (checked 25 Dec 2026).

## Quick checks

```sh
python3 scripts/check.py
python3 scripts/queue.py
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

The standard-library checks need Python 3.10+. Optical generation and
independent ZXing decoding use optional packages:

```sh
python3 -m pip install -r requirements-optical.txt
python3 tools/make_fixtures.py
PYTHONPATH=src python3 -m unittest tests.test_frame -v
```

`scripts/check.py` runs the full test directory. Tests that need Pillow or
`zxing-cpp` skip cleanly when those optional packages are absent; a skipped test
is not optical evidence.

## Layout

| Path | Purpose |
| --- | --- |
| `docs/REFINED_PLAN.md` | Authoritative refined engineering plan. |
| `docs/research/` | Independent review reports used to refine the plan. |
| `docs/X4C-Travel-Camera-Plan.md` | Original plan, kept for history. |
| `spec/bundle-v1.md` | Canonical CBOR manifest, 1-bit frames, two-slot commit. |
| `spec/link-v1.md` | Provisional BLE transport, security gates and bounds. |
| `src/x4c_travel/` | Reference CBOR, bundle, frame and fake-link code. |
| `fixtures/` | Synthetic bundles, keys, optical PBMs and golden cases. |
| `tests/` | Host tests, including optional optical round trips. |
| `work/tasks.psv` | Original ordered work queue (W01–W40). |
| `work/REFINED_TASKS.psv` | Decision-first ordering layered over the queue. |
| `records/` | Completion ledger; unrun hardware/release gates stay TODO. |
| `reference/` | Original synthetic policy examples from the kit. |

## Hard boundaries

- Never put real tickets, account secrets, PNRs, payment codes or personal
  identifiers in fixtures, logs, commits or issues.
- Do not mark a hardware, optical, issuer or payment gate passed from a host
  test. Every release report names what was not run.
- The reference HMAC key is public. It is an integrity/format fixture, not a
  security design.
- No live payment, purchase, booking, reservation change or flashing is part of
  this repository's checks.
