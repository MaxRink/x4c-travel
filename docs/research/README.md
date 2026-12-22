# Research reports

Independent reviews used to refine the plan. Reports state their evidence class
(`[S]` static, `[D]` document, `[I]` inferred, `[U]` untested). None used a live
account, issuer call, payment or ticket action.

| Report | Subject | Status |
| --- | --- | --- |
| `review-travel-facts.md` | DB/Interrail/loyalty/payment policy facts | Reference |
| `review-plan-coherence.md` | Plan contradictions and scope | Integrated |
| `review-hardware-firmware.md` | X4C/Furble hardware and firmware risks | Reference |
| `review-camera-furble.md` | Camera capture and Furble constraints | Reference |
| `review-ble-power.md` | BLE power/transfer budget | Reference |
| `review-api-surface.md` | DB Navigator / Rail Planner / BahnBonus API and auth surface | Static; FLAG_SECURE claims corrected by the deeper report |
| `review-deep-apk-integration.md` | Device identity, Motics, image tokens, issuer matrix; Lufthansa/Miles&More/Accor survey | Static; dynamic tests pending |
| `review-lufthansa-miles-accor.md` | LH OneID/DPoP/Approov, M&M loyalty vs banking, Accor DaVinci/GraphQL; export and handoff matrix | Static; 10 test-account unknowns remain |
| `review-tripdeck-blueprint.md` | TripDeck implementation design | Design; adapter code not started |
| `review-open-questions-resolution.md` | 40+ open questions with verdicts and decisive tests | Authoritative resolution matrix |

The APK trees and captures are kept outside git. Do not add binaries, tokens,
certificates or personal data here.
