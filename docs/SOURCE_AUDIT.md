# Source audit — 22 December 2026

This is an evidence-quality note, not a claim that every issuer page was read.
The original 70-page PDF has 701 link annotations and 222 source-register rows
(221 unique URLs). The extracted register was compared field-for-field with
`spec/sources.json`; IDs and URLs matched, so later findings are about link
quality and interpretation, not a missing source row.

## What was checked

| Check | Result |
| --- | --- |
| PDF source register extraction | 222/222 IDs, all URLs matched the kit register |
| Exact commit-pinned GitHub sources | 51/51 resolved at the recorded SHA via authenticated `gh api` |
| Branch-pinned GitHub sources | 3 (Readarr `develop`, BookOrbit `main`, KDE `master`); all exist but can move |
| CrossPoint pin `ba853763` | Exists; `x4c` build environment present; one font/docs commit behind `develop` |
| CrossPoint FreeInk submodule | `564922d1`; the plan's H1 source URL is `dae6a49` (later). X4C board facts are byte-identical at both. |
| Furble pin `c0080868` | Exists and is origin/master. Local detached `8feaf591` is an ancestor (3 commits behind, no divergence). |
| Furble portable source checksums | All nine files in `spec/furble-files.sha256` match at `c0080868` |
| Furble standalone checks | `CameraListProtocol`, `FujifilmProtocol`, `AdvertisementProtocol` compile and pass (53+48+9 checks) |

The three host checks were run from a clean `git archive` of the pin, not from
the working tree, and changed no repository. The kit's `scripts/check_furble.sh`
and `scripts/verify_sources.py` reproduce them.

## Corrected or weak sources

| ID | Finding | Action |
| --- | --- | --- |
| D4 | The DB API Marketplace `/apis/node/288481` URL returns 404. | Replaced in this repo with the current OpenBoards product page `https://developers.deutschebahn.com/db-api-marketplace/apis/product/open-boards`. |
| P12 | It duplicated Y9's watch-payment page, which does not support an NFC-requirements claim. | Replaced with the Google Wallet tap-to-pay requirements page `https://support.google.com/wallet/answer/12060043`. |
| D5 / AER1 | Same Lufthansa page through different locales; one returned 403 to the checker. | Treat as one live page; recheck at release. |
| B1 | The product page returned 429; 920 mAh and "pogo only" came from indexed official listings/press, not a direct fetch. | Keep the capacity as a marketing input; measure usable capacity. Do not call it a board fact. |
| B5/B6/B7 | Espressif docs timed out during the audit. | Code-level evidence was used for sleep/OTA/security claims; page-verify before release. |
| S1 | Simulator is unpinned in the register; current `main` was `841f1db`. | Pin the simulator commit before relying on screenshots. |
| X14 | Furble upstream is stale (~1,550 commits behind the fork; last push Sep 2026). | Use as licence/architecture provenance, not as a live fix source. |
| R1–R8 | Forum/social reports are anecdotal and one source was only an indexed excerpt. | Keep the plan's "sample with no denominator" caveat; never call a report acceptance evidence. |
| P1–P9, Y1–Y16 | Vendor pages establish capabilities, not this user's eligibility, funding or region. | Mark eligibility and field acceptance separately; no live enrollment in the kit. |

Several other external URLs returned 403/429/timeouts to the automated checker.
Those are classified as **blocked/unverified**, not broken. A single timeout is
not evidence of a dead source; the source is rechecked manually at release.

## Pins that need a decision

1. **FreeInk**: keep CrossPoint's build submodule `564922d`, or deliberately
   bump to `dae6a49`? The X4C facts re-checked identically, but the build should
   use one recorded pin. Do not claim H1's URL is the effective SDK revision.
2. **Simulator**: pin `crosspoint-simulator` before recording any screenshot
   evidence. The plan currently names the project but not a commit.
3. **Furble**: build/test at `c0080868`, not at the local detached `8feaf591`.
   The camera source is identical across the gap, but a "pinned build" claim is
   wrong without the SHA.
4. **KDE Itinerary / ZXing / Jellyfin / Moonfin**: these are live candidates in
   the register, not pinned dependencies. Pin them only if code or fixtures are
   copied; otherwise record the version tested.

## Claim grading used in the refined plan

| Grade | Meaning |
| --- | --- |
| **V** | Verified in the pinned source, a compiled host check, or a local artifact. |
| **D** | Stated by the issuer/vendor in a live official document; not independently field-tested. |
| **R** | Third-party report or forum post; useful lead, no denominator. |
| **A** | Assumption or design choice; must be tested before release. |

No source row is promoted from D/R to V merely because it appears in the PDF.
The most important example: DB staff saying an Aztec is "generally accepted" is
an informal report (R); it does not override the published Navigator rule or
prove acceptance of a detached copy.

## Reproduce

```sh
python3 tools/check_sources.py
python3 tools/check_sources.py --github   # authenticated; checks the 51 exact pins
```

The network check is intentionally opt-in. A clean offline run proves only that
the local register is internally consistent.
