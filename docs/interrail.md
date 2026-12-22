# Rail Planner interoperability work

W33 is an explicit reverse-engineering task for app behavior and data formats. W34 qualifies the source and W38 builds the display. Start W33 once W01 establishes the working tree. Keep it independent of the camera port. A missing live sample leaves the app-code result unknown. It should not delay purely synthetic work.

The target is the issued mobile ticket from My Pass → Show ticket. A pass cover, trip share, timetable, generic membership barcode, PDF reservation and a self-encoded itinerary are all wrong inputs. Aztec is the expected format to investigate. The official guide only calls it a barcode. Verify each supported app build. Keep the original symbol even when a parser can read individual records.

## Evidence and scope

Read sources I1–I5 and the conditions for the actual issue date. In v19, §7.8.2 addresses reverse engineering, §9.6 covers online checks and §12.1 covers inspections. Record the applicable terms and basis for the research separately from the result. This kit makes no determination of local legal enforceability. Do not equate reader decoding with transport authority. No provider has been contacted.

Work locally on owned test material, published interfaces and interoperable file formats. Map public intents, declared MIME types, export structure and observed state changes. Keep an evidence table for each app build and OS. Record differences across versions. A missing export is useful evidence. Keep private user identifiers, original pass data and account secrets out of the repository, issue tracker and cloud services. Do not derive signing material, forge a ticket or substitute a changed validity. Use a second person only with synthetic cases or permission.

## Execution

| Test | Reproducible operation | Required result |
| --- | --- | --- |
| IR06 | Compare My Pass, My Trip, a reservation and any user-facing export. Inventory which representations carry the issued ticket and which contain only travel metadata. Document offline reopening, source selection, build and provenance. | One row per interface. Unsupported or unknown is valid evidence. |
| IR07 | On isolated test inputs use ZXing-C++ to classify Aztec, QR or other and read raw bytes. Vary quiet zone and orientation. For identifiable UIC records compare field types with Zügli. Use two different synthetic records with the same itinerary. | Never transcode opaque bytes. Check raw equality in memory. Persist only the result and length, never the ticket, its raw digest or identifiers. |
| IR08 | Compare reopen, restart, airplane mode, reconnection, authorized journey addition or removal, reordering, a missed connection, switching day or traveler, time-zone change and an app update. Vary a single factor at a time. Test risky changes on a simulated trip. | Classify matrix change, decoded-byte change, and visible trip change independently. Do not infer the rotation period from one comparison. |
| IR09 | New build switch RAIL_PREVIEW_TEST, off in shipping builds. Enroll a dedicated test identity. Store the source matrix only for the active preview in volatile memory. Bind to selected traveler, day, normalized ordered leg set and source revision. Accept only an isolated test profile. | Original test symbol remains unchanged. No normal catalog, sleep, screenshot or crash export may include it. Reject changes to its binding. |
| IR10 | Feed one synthetic binary Aztec, QR control and one app-origin test case when available through the W35 stream. Reuse the production compositor. Confirm orientation, quiet zone, TEST label and original byte equality from final pixels on host, then use an independent physical scanner per panel. | Report separate results for test format, actual app origin, transport, panel and inspection. No actual source means the app-origin test remains unrun. |
| IR11 | Invalidate on stale evidence, replacement, cancellation, interrupted transfer before verification, unknown clock, day or traveler mismatch, Back or sleep. Use the 15-second default plus one explicit extension (30 s maximum) without automatic renewal. | Neutral frame or itinerary and an explicit Open Rail Planner action. Never restore preview after restart. A failed refresh or sudden battery loss can leave the prior frame visible. |
| IR12 | Send an authenticated BLE receipt with an older source timestamp, then a confirmed online observation for the other traveler. Repeat at 17:59, 18:00 and 24:00 elapsed, with wall-clock rollback and after airplane-mode return. | Neither message extends this person’s clock. Show check status only. Online app access is a separate action. |

### Phone-off demonstration

W38 must exercise the complete phone → X4C path as well as a desktop fixture. In the isolated preview build, hand the verified matrix to the display worker, close BLE, then power down the sender. Keep the local view available for the remaining bounded preview. A completed transfer can end without erasing the frame. An incomplete one can never be displayed. Count time from verified receipt and clear on the earlier of the source deadline or 15 seconds (30 s only after the explicit extension). The active flag in the reference policy means an active local preview, independent of the BLE connection.

Run a second rehearsal with a synthetic day ticket and a separate test-only encrypted cache on the reader. Complete BLE sync before departure. Then shut down the sender, sleep, wake, select the same journey and verify the original test bytes on screen. Exercise expiration, offline revocation evidence already received, day changes and opaque replacement. Never claim access to revocations created elsewhere while offline. No real Pass is used for this persistent-storage test. Document what would have to be established about app issuance, refresh and acceptance to release an offline view.

## Exit report

Produce records/rail-planner.csv from the supplied header and a short decision in docs/rail-planner-observations.md. Separate observed, simulated, inferred and unknown. Report the first failing layer and attach only synthetic reproductions. Preserve a documented app handoff regardless of the result. An eligible original paper Pass is the independent route where offered. The shipping mobile inspection path remains the original Rail Planner app under current conditions.
