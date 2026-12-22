# Travel, payment, ticketing and library fact-check

**Plan reviewed:** `plan-text.txt` (X4C engineering plan, 22 Dec 2026)
**Check date:** 22 December 2026
**Scope:** DB/BC100, BahnBonus, Interrail, 40C3/FOSDEM/pretix/EVENTIM/Ticketmaster, Lufthansa/Miles & More/ALL Accor, China payments/transit, and the proposed library stack.
**Method:** official PDFs and public pages fetched directly where possible; official pages used through search-indexed content when the site blocked direct access. No purchase, booking, payment, account or checkout action was taken.

**Access failures (recorded, not hidden):** `lufthansa.com` returned 403 to direct fetches; `eventim.de` and `revolut.com` timed out; `swatch.com` and some `support.google.com` pages failed direct fetch; `pagopace.de` returned 429; `raw.githubusercontent.com` reset connections. Lufthansa, Eventim, Swatch and Google claims below were checked against official indexed pages or official sibling pages, and are marked accordingly. GitHub contents were read through read-only authenticated API calls.

## Highest-impact findings

1. **BC100 PDF/print fallback is much narrower than the plan’s “official PDF with permitted paper presentation” wording suggests.** It exists only before device binding, must be requested from DB customer service, and is irreversible: after PDF issuance the Navigator Handy-Ticket can no longer be used. After binding, neither a printout nor another digital reproduction is valid. See item 1.
2. **The included Deutschlandticket is a voluntary extra, not a contractual entitlement.** DB can end it when the Deutschlandticket tariff ends; it is a separate contract and is usable only as a Handy-Ticket in DB Navigator. See item 2.
3. **The BahnBonus Platinum companion benefit is two single companion journeys (outbound and return) for one person, not “two … return-trip benefits.”** See item 4.
4. **EVENTIM.Pass QR codes normally become visible only 24 hours before the event.** “Load the ticket before losing connectivity” is unsafe if done days earlier; the ticket must be opened online inside that 24-hour window. See item 17.
5. **“Do not snapshot or cache” Ticketmaster tickets is too absolute.** Ticketmaster’s app automatically saves the ticket on the device and wallet copies work offline; the correct rule is no manual screenshot/copy, not no offline cache. See item 18.
6. **The library section understates the BookLore/BookOrbit situation.** BookLore is maintenance-only and points to BookOrbit; BookOrbit carries additional AGPL terms, and public reporting identifies it as the same developer as BookLore and recommends caution after the earlier project collapse. That is a trust/licence decision, not a neutral upgrade. See item 35.
7. **Beijing/Shanghai transit acceptance is broader in Beijing but narrower in practice than the plan implies.** Beijing now supports five card networks at all gates, while Shanghai requires an eligible ODA card and small-amount password-free payment. See item 28.

## Detailed claim review

### DB / BahnCard 100 / BahnBonus

#### 1. BC100 digital issuance, device binding, PDF/print fallback, offline display

**Claim (pp. 10, 12, 19, 22):** BC100 is a Navigator-bound pass; an official PDF can be used with permitted paper presentation for an unbound card; a bound pass remains phone-dependent; the QR can be shown offline.

**Verdict: partly true.** The core device-binding and offline claims are correct, but the PDF/print language needs the missing conditions.

**Correction / evidence:**
- DB conditions §3.2.3.1: after linking, the BC100 can be shown for inspection **only on the linked device in DB Navigator**; “a printout or any other form of digital reproduction is not valid for travel.” Up to three self-service device changes per annual card (one for Probe).
- §3.2.3.2: PDF is an alternative **only while device binding has not yet been activated**. It must be ordered through DB customer service, is sent by email, and may be shown digitally or printed. Once the PDF is issued, use as a Navigator Handy-Ticket is no longer possible.
- DB FAQ D2 confirms the linked QR can be opened **without an internet connection** in the train.
- Therefore the plan should say: “PDF/print is a pre-binding, customer-service-requested, irreversible alternative; it is not a fallback for an already-bound BC100.”

**Evidence:** [DB Conditions, 13 Dec 2026, §3.2.3.1–3.2.3.2, p. 49](https://assets.static-bahn.de/dam/jcr%3A6d67f496-ee16-40fd-b51c-b1161d03da9a/Bef%C3%B6rderungsbedingungen%20der%20DB%20AG%20-%20Stand%2013.12.2026.8482b055f1f59036996337949e7b0450.pdf#page=49); [DB FAQ: offline presentation](https://www.bahn.de/faq/bc100-digital-internet-zug); [DB: digital BC100 since 14 June 2026](https://www.bahn.de/angebot/bahncard/vorteile/digitalebahncard100).

#### 2. Deutschlandticket included with BC100 from 14 June 2026

**Claim (pp. 23, 19):** For BC100 purchases from 14 June 2026 the included Deutschlandticket is in Navigator; earlier deliveries are separate.

**Verdict: partly true.** The date split is correct, but “included” overstates the legal status.

**Correction:** DB’s conditions describe a **free Deutschlandticket limited to the BC100’s validity period**, provided as a **voluntary benefit with no legal entitlement**, and DB may end it when the Deutschlandticket tariff ends. It is a **separate contract** and may be used **only as a Handy-Ticket via the DB customer account in DB Navigator**. The DB FAQ confirms purchases through 13 June 2026 received it by email, and purchases from 14 June 2026 find it in Navigator under “Meine Reisen → BahnCards, Zeitkarten & Abos.”

**Evidence:** [DB Conditions §3.1.1.1, p. 48](https://assets.static-bahn.de/dam/jcr%3A6d67f496-ee16-40fd-b51c-b1161d03da9a/Bef%C3%B6rderungsbedingungen%20der%20DB%20AG%20-%20Stand%2013.12.2026.8482b055f1f59036996337949e7b0450.pdf#page=48); [DB FAQ on BC100 + Deutschlandticket](https://www.bahn.de/faq/deutschlandticket-bahncard100-ab-wann).

#### 3. BahnBonus free drinks and Platinum dining discount

**Claim (pp. 29–30):** Free drinks 8/12/12 per status period, full beverage range; Platinum 30% across the onboard range, up to four times daily; €5 voucher for 250 points; points on amount paid after vouchers, rounded up, no status points from catering.

**Verdict: verified.**

**Correction / keep wording:** These figures match DB’s current status table and FAQ. The €16 / €4-drink break-even arithmetic is also correct (€4 ÷ 0.30 = €13.33), but it assumes the 30% discount and free drink are not stacked; the plan already says not to promise stacking.

**Evidence:** [DB BahnBonus status levels](https://www.bahn.de/service/bahnbonus/status-level); [DB status-benefit FAQ](https://www.bahn.de/faq/pk/service/bahnbonus/statusvorteile); [DB onboard catering points](https://www.bahn.de/service/bahnbonus/bahnbonus-bordgastronomie).

#### 4. Platinum companion travel count

**Claim (p. 29):** “Platinum includes two first-class companion return-trip benefits for one person.”

**Verdict: contradicted.** This is the clearest numerical error in the BahnBonus section.

**Correction:** DB says **“Zwei Mitfahrerfreifahrten (Hin- und Rückfahrt) für eine Person in der 1. Klasse”** — two companion **single journeys**, one outbound and one return, for one person in first class. That is one round trip for one companion, not two round trips.

**Evidence:** [DB BahnBonus Platin](https://www.bahn.de/service/bahnbonus/status-level/platin).

#### 5. DB Lounge access and guests

**Claim (pp. 29, 31):** Silver 8 day passes; Gold/Platinum standard access; Platinum Premium; BC100 first class qualifies for Comfort and Premium; one guest in Comfort with a qualifying same-day DB long-distance ticket; no Premium guest.

**Verdict: verified.**

**Correction / keep wording:** DB’s lounge page lists BC100 1st class holders (and one accompanying person) among ordinary entrants, and separately lists BC100 1st class for Premium areas. The guest restriction is correct: Premium does not admit accompanying persons. All entrants still need a valid same-day DB long-distance ticket. A Silver day pass can be reused across participating lounges that day by the holder and one qualifying guest.

**Evidence:** [DB Lounge access rules](https://www.bahn.de/service/zug/db-lounge); [DB status-benefit FAQ](https://www.bahn.de/faq/pk/service/bahnbonus/statusvorteile).

#### 6. Status period, points, €5 reward, app-only benefits, no live API

**Claim (pp. 29–32):** Status period normally 12 months; 1 reward point per euro paid after vouchers, rounded up; no status points in catering; €5 catering voucher for 250 points; app-only status proofs; no verified live balance/redemption API.

**Verdict: verified**, with one wording caveat.

**Correction:** “Normally 12 months” is right, but the period starts on reaching the threshold and can be replaced by an upgrade. The app-only statement is explicit in DB’s FAQ: all status benefits are redeemed via the BahnBonus app; DB Navigator cannot redeem them. “No live API verified” is a reasonable **negative finding**, not proof that no partner interface exists; keep it framed as “no public/self-service API documented.”

**Evidence:** [DB status levels](https://www.bahn.de/service/bahnbonus/status-level); [DB status FAQ](https://www.bahn.de/faq/pk/service/bahnbonus/statusvorteile); [DB onboard catering](https://www.bahn.de/service/bahnbonus/bahnbonus-bordgastronomie).

### Interrail

#### 7. Version 19 applicability dates

**Claim (p. 27):** v19 from 10 September 2026; v18 from 11 June through 9 September 2026; earlier holders directed to support.

**Verdict: verified.**

**Correction:** Keep this wording. The conditions apply by **purchase or obtain date**, not travel date; v19 also removed the old paper-Pass activation clause.

**Evidence:** [Interrail conditions page](https://www.interrail.com/en/terms-conditions/interrail-pass-conditions-of-use); [v19 PDF](https://www.interrail.com/content/dam/_new-structure/doc/terms/v19_interrail_pass_conditions_of_use.pdf).

#### 8. 24-hour online check versus the three-day FAQ

**Claim (p. 27):** v19 requires opening Rail Planner online at least every 24 hours; a help page still says three days; follow the conditions.

**Verdict: verified.** The plan correctly identifies a live contradiction.

**Correction:** v19 §9.6.2 says the app must be opened online at least once every 24 hours; otherwise the pass becomes inactive and invalid. The current “Do I need to be online?” support page also says 24 hours. A separate FAQ still says three days and is stale. No change needed except perhaps a direct citation to §9.6.2.

**Evidence:** [v19 §9.6.2](https://www.interrail.com/content/dam/_new-structure/doc/terms/v19_interrail_pass_conditions_of_use.pdf); [24-hour official support page](https://www.interrail.com/en-int/support/already-bought-pass/do-i-need-to-be-online-to-use-the-app-s-other-features-); [conflicting three-day FAQ](https://www.interrail.com/en/interrail-passes/interrail-mobile-pass/mobile-pass-faq/do-i-need-to-be-online-to-show-my-ticket-).

#### 9. Inspection: app or original paper, no screenshots

**Claim (pp. 27, 55):** Mobile inspection requires Rail Planner; copies/screenshots are excluded; a barcode alone cannot satisfy the check; an original paper Pass is the phone-independent alternative.

**Verdict: partly true.** The mobile rule is right; “inspection still requires Rail Planner” is wrong for paper-pass holders.

**Correction:** For a **mobile Pass**, only the pass in Rail Planner is accepted; the inspector may scan the QR and inspect the whole ticket, including personal and journey details. Screenshots, images, videos or other copies of the layout are expressly excluded. For a **paper Pass**, the original Rail Pass plus Pass Cover/My Trip page are required; no app is needed. The plan should say “mobile inspection requires Rail Planner; paper inspection requires the original paper pass.”

**Evidence:** [v19 §12.1.1–12.1.2](https://www.interrail.com/content/dam/_new-structure/doc/terms/v19_interrail_pass_conditions_of_use.pdf); [Interrail inspection support](https://www.interrail.com/en/support/already-bought-pass/mobile-pass-ticket-inspection).

#### 10. Journeys must be added before boarding and remain on the pass

**Claim (p. 27):** Add each journey before boarding; keep it on the pass; a barcode alone is insufficient.

**Verdict: verified.**

**Correction:** Keep wording. v19 §9.4.1 also requires each leg of a multi-leg journey to be added separately, and the journey must remain on the pass for the entire journey. §9.4.3 prevents editing after the travel day ends.

**Evidence:** [v19 §9.4](https://www.interrail.com/content/dam/_new-structure/doc/terms/v19_interrail_pass_conditions_of_use.pdf); [Rail Planner getting started](https://www.interrail.com/en/interrail-passes/interrail-mobile-pass/getting-started).

#### 11. Home-country allowance and overnight trains

**Claim (p. 28):** German resident usually gets one outbound and one inbound Global Pass journey; a direct overnight Flexi trip can use the departure day if arrival is within validity; a further pass-covered train after midnight needs a second day.

**Verdict: verified.**

**Correction:** Keep wording. The home-country rule is one journey out and one journey back, each of which may include connections; the app may count a through-journey as one of them even without a stop. The overnight rule uses local time and applies only to a **direct** overnight train/ferry with no change after midnight; a change after midnight needs a second travel day.

**Evidence:** [Interrail home-country rules](https://www.interrail.com/en/interrail-passes/what-is-interrail/travel-your-own-country); [v19 §11.1.1](https://www.interrail.com/content/dam/_new-structure/doc/terms/v19_interrail_pass_conditions_of_use.pdf).

#### 12. Reservation printing

**Claim (p. 27):** Flag print-required reservations; print when required; a reservation is a separate entitlement.

**Verdict: verified.**

**Correction:** Keep wording. Interrail’s reservation page says most reservation tickets are valid only when printed and often cannot be shown on a mobile device; the conditions on the individual ticket control. Paper reservation tickets are sent by registered mail and are not attached to the confirmation email.

**Evidence:** [Interrail reservation delivery](https://www.interrail.com/en/book-reservations/your-reservation-is-booked).

#### 13. Paper Pass as the phone-free alternative

**Claim (pp. 10, 27):** An original paper Interrail Pass is a phone-independent alternative “where offered.”

**Verdict: partly true.** Paper passes are still sold, but v19 removed the old activation clause and paper use still has setup rules.

**Correction:** Do not present a paper pass as zero-setup. Interrail’s purchase conditions require a nominated start date within 11 months and say it cannot be changed; the 2026 pass guide still describes activation at a ticket desk/at checkout and requires journey details in My Trip before boarding. The “where offered” qualifier is essential.

**Evidence:** [Interrail Pass Purchase Conditions §8.2](https://www.interrail.com/en/terms-conditions/pass-purchase-conditions); [2026 Pass Guide](https://www.interrail.com/content/dam/_new-structure/doc/pass-guides/pass-guides-2026/interrail_pass_guide_2026.pdf); [v19 §10](https://www.interrail.com/content/dam/_new-structure/doc/terms/v19_interrail_pass_conditions_of_use.pdf).

### Events and airlines

#### 14. 40C3 delivery, mobile admission and “static” assumption

**Claim (p. 33):** 40C3 supports Passbook and display on a mobile device of the holder’s choice; asks for full brightness; e-paper not confirmed; a static pass is a strong test candidate.

**Verdict: verified for delivery, partly true for “static.”**

**Correction:** The official 40C3 ticket page says you can present the ticket on a **mobile device of your choice** and should turn the display to full brightness; Passbook format is supported. It also says tickets are not personalised and can be handed over, and that a wristband, once collected, cannot be shared. It does **not** guarantee a static symbology or lifetime. Test the actual `.pkpass`/PDF barcode; do not call it static until observed.

**Evidence:** [40C3 tickets page](https://events.ccc.de/congress/2026/infos/tickets/).

#### 15. FOSDEM 2027 admission

**Claim (p. 33):** FOSDEM 2027 needs no registration; use an agenda-only card.

**Verdict: verified.**

**Correction:** Keep wording. FOSDEM’s FAQ says no registration is required and attendance is free, including talks and facilities.

**Evidence:** [FOSDEM 2027 FAQ](https://fosdem.org/2027/faq/).

#### 16. pretix ticket secrets

**Claim (pp. 33–34):** A pretix ticket has a unique entry secret with value even if it contains no name/booking details; keep order links private.

**Verdict: verified.**

**Correction:** Keep wording. pretix’s default is a random 32-character secret encoded as a QR code, unique per sold product; it validates admission/merchandise and is checked against the scanner database. With the optional signature scheme, the secret encodes product/variation/date and is Ed25519-signed. Either way it is a bearer credential; do not publish it.

**Evidence:** [pretix ticket secrets](https://docs.pretix.eu/guides/ticket-secrets/).

#### 17. EVENTIM.Pass app-only and screenshot rules

**Claim (p. 33):** Official app only; a screenshot is insufficient; load tickets before losing connectivity; keep Kombiticket separate.

**Verdict: partly true.** App-only and no-screenshot are correct; the timing advice is incomplete and can fail.

**Correction:** EVENTIM.Pass can only be retrieved and shown in the EVENTIM.App; printouts/screenshots are not accepted; once opened, tickets are available offline. **However, the admission QR is normally visible only 24 hours before the event** (official German guide and Eventim NL page). Opening the order days earlier does not necessarily cache a usable QR. Say: “Open the ticket online within the 24-hour window, then keep it offline.” Do not imply it can be loaded at any time.

**Evidence:** [EVENTIM.Pass German campaign](https://www.eventim.de/campaign/pass/); [official five-step PDF: QR visible only 24h before](https://www.eventim.de/obj/media/DE-eventim/pdf/EVENTIM.Pass-Anleitung-in-fuenf-Schritten-122022.pdf); [Eventim NL: QR visible 24h before](https://www.eventim.nl/campaign/en/eventim-pass).

#### 18. Ticketmaster moving barcode and offline caching

**Claim (p. 33):** Moving-line tickets refresh every 15 seconds; do not snapshot or cache them; use the authorized app or supported wallet.

**Verdict: partly true.** The 15-second refresh is right; the blanket “do not cache” instruction conflicts with Ticketmaster’s own offline design.

**Correction:** Ticketmaster says a moving/SafeTix barcode refreshes every 15 seconds and screenshots will not get you in. But once viewed in the Ticketmaster app, the ticket is **automatically saved on that device** and can be used offline; adding to Apple/Google Wallet also works offline. The correct rule is: no manual screenshots/copies, no extraction into the X4C; use the app/wallet’s own offline cache and confirm event-specific rules.

**Evidence:** [Ticketmaster moving barcode](https://help.ticketmaster.com/hc/en-us/articles/26584309038353-Why-do-my-tickets-have-a-moving-barcode); [Ticketmaster offline/wallet guidance](https://help.ticketmaster.com/hc/en-us/articles/22926422411537-How-do-I-use-the-Ticketmaster-App).

#### 19. Lufthansa online and automatic check-in timing

**Claim (p. 35):** Online check-in from 30 hours; eligible automatic check-in around 23 hours; check operating carrier/codeshare/document rules.

**Verdict: verified.** Direct Lufthansa pages returned 403, but the official indexed content states both timings.

**Correction:** Keep wording. Automatic check-in is limited to eligible flights (notably Schengen flights and bookings made up to 24 hours before departure); codeshares and other carriers need their own channel. Online check-in is for Lufthansa/Austrian/SWISS-operated flights, not arbitrary codeshares.

**Evidence:** [Lufthansa online check-in](https://www.lufthansa.com/us/en/online-check-in-info); [Lufthansa automatic check-in](https://www.lufthansa.com/us/en/automatic-check-in).

#### 20. Lufthansa Express Rail timing, separate passes and City-Ticket

**Claim (p. 35):** Check in at least 15 minutes before train departure; train boarding pass is the rail ticket; check “+City”; keep Rail&Fly and BC100 separate.

**Verdict: verified.**

**Correction:** Keep wording. Lufthansa says online/mobile check-in is open from 30 hours before the flight until 15 minutes before the train departs; one boarding pass is issued for the train and one for the flight, and the train boarding pass is the DB ticket. The City-Ticket is marked “+City” and is valid on the day until end of service or 03:00, with Siegburg/Basel exceptions.

**Evidence:** [Lufthansa Express Rail briefing](https://www.lufthansa.com/xx/en/prepare-for-your-trip/getting-to-and-from-the-airport/lufthansa-express-rail-briefing); [Lufthansa Group City-Ticket note](https://business.lufthansagroup.com/xx/en/news/lh-express-rail-city-ticket-2025).

#### 21. Lufthansa Operations API and personal boarding-pass export

**Claim (pp. 35–36):** Optional Operations API adapter with credentials server-side; no supported universal personal boarding-pass export; use official web/counter for changes and check-in.

**Verdict: verified** as a cautious design claim.

**Correction:** The public Flight Status API takes a flight number and local departure date, with a documented range of about 7 days past to 5 days future, and requires API access; it does not return a personal boarding pass. The plan should keep “valid access and caching rights” as a hard gate. “No universal export” is a reasonable negative finding, not a guarantee that no airline-specific partner flow exists.

**Evidence:** [Lufthansa Flight Status API](https://developer.lufthansa.com/docs/read/api_details/operations/Flight_Status); [Lufthansa partner check-in deep links](https://developer.lufthansa.com/docs/read/api_partner/customer_deeplinks/Checkin_Deeplinks).

#### 22. ALL Accor welcome drink and consecutive stays

**Claim (p. 32):** Track ALL Accor welcome-drink reminders; do not count consecutive stays as separate welcome drinks automatically.

**Verdict: partly true.** The benefit is real, but the exclusion is narrower than the plan suggests.

**Correction:** ALL Accor terms §9.8 gives Silver+ members a welcome drink per **eligible stay**, via a digital voucher, for the member and accompanying person(s) sharing the room. **Consecutive stays in the same hotel** with same-day check-out/check-in count as one stay; multiple reservations at the same hotel for identical dates also yield one voucher. Consecutive stays at different hotels are not covered by that same-hotel aggregation. Keep the reminder conservative but say “same-hotel consecutive stays.”

**Evidence:** [ALL Accor terms §9.8](https://all.accor.com/a/en/loyalty-program/legal/terms-and-conditions.html).

### Payments and transit

#### 23. Physical contactless card and cash ranking

**Claim (pp. 6–7):** Physical contactless bank card is rank 1; cash rank 2; a card works at an accepting terminal, but issuer/terminal/network failures remain; cash is the outage fallback.

**Verdict: verified** as an engineering ranking, not a measured acceptance guarantee.

**Correction:** Keep the qualifiers. A German contactless card with chip/PIN is the strongest independent instrument, but “works” must remain “works at an accepting terminal with a card/issuer that permits the transaction.” In China, foreign-card POS acceptance is merchant-specific and QR-only shops may not accept cards; cash remains the local fallback only where cash is accepted. Do not turn the ranking into a claim that all terminals accept foreign cards.

**Evidence:** [Bundesbank on contactless cards](https://www.bundesbank.de/de/aufgaben/themen/kontaktlos-einfach-und-bequem-bezahlen-665072); [Chinese government overview of visitor payment options](https://english.www.gov.cn/news/202404/11/content_WS6617c858c6d0868f4e8e5f4d.html).

#### 24. Swatch Pay, Fidesmo and Pagopace passive accessories

**Claim (p. 6):** Swatch Pay, supported Fidesmo wearables or a payment ring are passive tokenized accessories; no wearable battery needed; contactless only; PIN/token/re-provisioning still apply.

**Verdict: partly true.** Swatch and Fidesmo support the passive-payment model; Pagopace was not verifiable here.

**Correction:** Swatch’s official page says the NFC chip is powered by the terminal and the watch does not use its battery; activation is via the Swatch Pay app/box, and over-limit transactions still require the card PIN at the terminal. Fidesmo Pay lists supported banks/cards and devices, but support is bank/country/device-specific. Pagopace returned HTTP 429 and its passive-ring claim is **unverified**; do not list it as established without a current product/bank check.

**Evidence:** [Swatch Pay](https://www.swatch.com/en-en/swatch-pay/how-it-works.html); [Swatch Group: terminal powers the chip](https://www.swatchgroup.com/en/swatch-group/innovation-powerhouse/internet-things/swatch-pay-coming-switzerland); [Fidesmo Pay](https://fidesmo.com/de/consumer/fidesmo-pay/); [Pagopace (access failed, 429)](https://www.pagopace.de/collections/nfc-bezahlringe).

#### 25. Apple Watch, Wear OS, Garmin Pay and power reserve

**Claim (pp. 6, 9):** Apple Watch can pay without paired iPhone; Wear OS needs a separate watch card; Garmin has a 24-hour unlock interval while worn and re-authentication after removal; Pixel should not be relied on after power-down; Apple Express Mode power reserve is limited.

**Verdict: verified**, with one conservative/unverified subclaim.

**Correction:** Apple confirms Apple Watch can make Apple Pay purchases when the iPhone is off/out of range; Google confirms adding a card to the watch is separate and “you don’t need your phone to pay”; Garmin’s 24-hour rule is a **passcode/unlock** interval, not an offline payment allowance, and removal/disabled heart-rate monitoring requires the passcode again. Apple Express Mode power reserve is officially “up to five hours” for some cards/passes/keys and is unavailable after a manual shutdown. The **Pixel “no payment after power-down”** claim is not stated as a universal Google guarantee; keep it as a conservative test instruction, not a factual absolute.

**Evidence:** [Apple Watch without iPhone](https://support.apple.com/en-us/108300); [Google Wallet watch card](https://support.google.com/wallet/answer/12059876?hl=en); [Garmin Pay passcode](https://www8.garmin.com/manuals/webhelp/GUID-708A8F4D-9A78-49CF-9528-DE109BBCC472/EN-US/GUID-109340CD-8504-4FA8-9E70-83A071C6CC86.html); [Apple Express Mode power reserve](https://support.apple.com/en-us/105123).

#### 26. Alipay and Weixin watch provisioning/offline payment

**Claim (p. 8):** Huawei documents mainland-device support, binding by scanning, funding/daily limit, and offline watch payment; foreign cards on a phone do not prove watch eligibility; Huawei identifies overseas WeChat accounts as a possible blocker.

**Verdict: partly true.** The mainland-device, binding, daily-limit and offline-payment claims are verified; the overseas-account attribution is not supported by the Huawei pages reviewed.

**Correction:** Huawei’s Alipay and WeChat watch pages both state the feature is supported only on **mainland China version devices**, and that the watch can pay while disconnected from the phone and offline. Both document binding by scanning the watch’s code and setting a daily limit/funding order. The fetched Huawei pages do **not** say overseas WeChat accounts are blocked; they say mainland device. Treat overseas-account/foreign-card eligibility as an untested account-specific question, not a Huawei-documented blocker.

**Evidence:** [Huawei Alipay watch](https://consumer.huawei.com/cn/support/content/zh-cn00737001/); [Huawei WeChat watch](https://consumer.huawei.com/cn/support/content/zh-cn16053539/); [Huawei Alipay binding/offline](https://consumer.huawei.com/cn/support/content/zh-cn15818839/).

#### 27. e-CNY hardware wallet in Shenzhen

**Claim (p. 8):** Bank of China documented passport-based e-CNY hard-wallet issuance in Shenzhen with foreign Visa/Mastercard loading; this does not confirm Beijing/Shanghai service.

**Verdict: verified**, but the evidence is a 2024 pilot and city-specific.

**Correction:** The BOC article says foreign visitors can apply with a passport at self-service issuance machines at Shenzhen Bao’an Airport, Luohu port and 17 outlets in major business districts, and top up with overseas Visa/Mastercard; payment is by tapping the card. It does not establish current availability, fees, limits, refunds or acceptance in Beijing/Shanghai. The plan’s caveats are necessary; add “verify the service is still offered before travel.”

**Evidence:** [Bank of China Shenzhen hard-wallet article, 22 Apr 2024](https://wap.bankofchina.com/bif/bi1/202404/t20240422_24934704.html).

#### 28. Beijing and Shanghai transit-card acceptance

**Claim (pp. 6, 8):** Beijing documents eligible foreign Visa/Mastercard taps and BEIJING PASS; Shanghai lists UnionPay, Visa, Mastercard, Amex, JCB and e-CNY hardware wallets; use the same instrument on entry/exit.

**Verdict: partly true.** The named methods are real, but Beijing is understated and Shanghai omits practical prerequisites.

**Correction:**
- **Beijing:** as of March 2026 the official Beijing page says all 29 lines/523 stations and S2 support contactless **UnionPay, Mastercard, Visa, JCB and American Express** at all gates, not just Visa/Mastercard. The plan’s narrower list is safe but outdated. BEIJING PASS remains a separate stored-value card for transport, selected attractions and some convenience stores.
- **Shanghai:** the official page lists UnionPay, Visa, Mastercard, Amex, JCB and eligible e-CNY hardware wallets across the metro network, but requires an eligible contactless/ODA card and **small-amount password-free payment** enabled, with sufficient balance/credit. The plan should state this prerequisite; “eligible” is doing a lot of work.

**Evidence:** [Beijing five-network/all-gate announcement, Mar 2026](https://english.beijing.gov.cn/travellinginbeijing/essentials/inboundtourismfacilitationmeasures/202603/t20260326_4566767.html); [Beijing subway guide](https://english.beijing.gov.cn/travellinginbeijing/transportation/beijingsubway/202512/t20251229_4374803.html); [Shanghai metro guide](https://english.shanghai.gov.cn/en-Individuals-Transportation-PublicTransport/20260813/f257d5c373db4da3a8bde717b9f46b27.html); [Shanghai network-wide Tap to Ride, 2025](https://english.shanghai.gov.cn/en-Latest-WhatsNew/20250627/d8f21f2e7d3b45a5b03757e35039b806.html).

#### 29. Alipay scanned-code invalidation

**Claim (p. 8):** Alipay invalidates a payment code after scanning even if the transaction fails; never reuse an image.

**Verdict: verified.**

**Correction:** Keep wording. Alipay’s developer help says the payment code can be used only once and becomes invalid after being scanned regardless of transaction success.

**Evidence:** [Alipay developer help](https://global.alipay.com/developer/helpcenter/detail?_route=sg&categoryId=67616&knowId=201602452335&sceneCode=AC_DEV).

#### 30. PayPal, Revolut, Wise, Wero and Stripe QR requests

**Claim (p. 7):** A pre-generated PayPal, Revolut, Wise or authorized collection link can request repayment while the user’s phone is dead; the payer uses their own device.

**Verdict: partly true.** PayPal, Wise, Wero and Stripe support shareable links/QRs; Revolut could not be verified, and “pre-generated” is provider-specific.

**Correction:** PayPal supports a personal QR code that others scan to send money; Wise supports shareable payment links/QRs, with active requests valid for 30 days; Wero supports requesting money and QR/contact flows in its supported countries; Stripe Payment Links can generate a QR whose image does not expire, though the underlying link can be deactivated. Revolut’s official page timed out, so its “Revolut.me” link claim is **unverified** here. Do not assume every request QR is static or offline-safe; the payer’s app/network and the request’s expiry still govern.

**Evidence:** [PayPal QR](https://www.paypal.com/de/cshelp/article/wie-kann-ich-paypal-qr-code-verwenden-um-zahlungen-zu-senden-oder-zu-empfangen--help1113); [Wise request money](https://wise.com/help/articles/2WvlZST6DiDMUBhyl1N4zM/how-do-i-request-money); [Wero](https://wero-wallet.eu/de/geld-senden); [Stripe payment-link QR](https://docs.stripe.com/payment-links/share); [Revolut page, access failed](https://help.revolut.com/en-DE/help/transfers/payment-links/revolut-me-link/).

### Library stack

#### 31. Jellyfin Books + OPDS plugin compatibility and Basic auth

**Claim (pp. 37, 39):** Jellyfin Books through its OPDS plugin; verify server/plugin compatibility; plugin uses HTTP Basic auth; CrossPoint can use it.

**Verdict: verified**, with a version-specific warning.

**Correction:** The plugin’s stable **v7 targets Jellyfin 10.11 / net9**; **v8 targets Jellyfin 12.0 / net10** and is the line matching current Jellyfin 12.4. The cited `J2` source is v8, so its Basic-auth code should not be used as evidence for a 10.11 deployment. “Install the matching release” is not optional. Basic auth is implemented in the plugin; use TLS and a dedicated low-privilege user.

**Evidence:** [Jellyfin OPDS plugin](https://github.com/jellyfin/jellyfin-plugin-opds); [v7 build manifest, target 10.11](https://github.com/jellyfin/jellyfin-plugin-opds/blob/v7/build.yaml); [v8 build manifest, target 12.0](https://github.com/jellyfin/jellyfin-plugin-opds/blob/v8/build.yaml); [Jellyfin 12.4 release](https://github.com/jellyfin/jellyfin/releases/tag/v12.4); [J2 Basic-auth code](https://github.com/jellyfin/jellyfin-plugin-opds/blob/423b19ae5041c577c1fcf7f594ecb67723dd9dcf/Jellyfin.Plugin.Opds/OpdsApi.cs).

#### 32. CrossPoint OPDS catalogs and Calibre Basic auth

**Claim (pp. 37–39):** CrossPoint saves multiple catalogs and supports HTTP Basic; Calibre Content Server serves `/opds`; use Basic over verified TLS, or the Calibre Wireless plugin.

**Verdict: verified.**

**Correction:** Keep wording. CrossPoint supports up to eight saved OPDS servers and HTTP Basic auth, not Digest. Calibre’s default auth mode is Digest unless SSL is configured, so the Calibre server must be explicitly set to Basic for CrossPoint, over TLS. The Calibre Wireless plugin path is separate and works as described.

**Evidence:** [CrossPoint OPDS guide](https://crosspointreader.com/guides/opds-catalogs); [CrossPoint user guide](https://github.com/crosspoint-reader/crosspoint-reader/blob/master/USER_GUIDE.md); [Calibre server auth](https://manual.calibre-ebook.com/generated/en/calibre-server.html); [CrossPoint Calibre plugin](https://github.com/crosspoint-reader/calibre-plugins).

#### 33. Moonfin reader and progress behavior

**Claim (pp. 37, 39):** Moonfin uses a real EPUB reader, offline views and server progress where supported; it stores EPUB CFI/location information and conditionally reports progress; no running Moonfin process is needed on the X4C.

**Verdict: verified.** The pinned `book_reader_screen.dart` matches the plan’s description.

**Correction:** Keep wording, but pin the version. At the cited 21 Dec 2026 commit, Moonfin stores an EPUB.js CFI locally, checks `supportsBookProgressReports`, converts the position fraction to Jellyfin ticks, and calls `updatePlayedPosition`; it also has a local chapter/offset fallback. This is version-sensitive, so record the Moonfin build tested.

**Evidence:** [Moonfin README](https://github.com/Moonfin-Client/Moonfin-Core/blob/8e42e9cefa152ec41ce1217ea44daf70d005194d/README.md); [pinned book_reader_screen.dart](https://github.com/Moonfin-Client/Moonfin-Core/blob/8e42e9cefa152ec41ce1217ea44daf70d005194d/lib/ui/screens/playback/book_reader_screen.dart).

#### 34. Readarr retirement and Chaptarr fork

**Claim (pp. 38):** Readarr announces retirement; keep an existing working instance isolated until migration is tested; Chaptarr is a Readarr-derived manager for books and audiobooks.

**Verdict: verified for Readarr; partly true for Chaptarr** because the plan omits Chaptarr’s maturity/deployment limits.

**Correction:** Readarr’s repository was archived on **27 June 2025** and its README says the project is retired. Chaptarr is an active, independent Readarr fork for ebooks and audiobooks, but its own README calls it **beta software**, warns of possible breaking changes, and says **Docker is the only supported deployment** at present. Add those caveats before treating it as a drop-in replacement.

**Evidence:** [Readarr retirement notice](https://readarr.com/); [Readarr archived repo](https://github.com/Readarr/Readarr); [Chaptarr README](https://github.com/Chaptarr/chaptarr).

#### 35. BookLore, BookOrbit and Grimmory

**Claim (p. 38):** BookLore’s upstream points to BookOrbit; evaluate BookOrbit and Grimmory independently for OPDS/progress; check release, licence and migration.

**Verdict: partly true / material omission.** The pointer is real, but the trust and licence context is missing.

**Correction:** BookLore’s README now says BookOrbit is its “official successor” and that BookLore is in **maintenance mode**. BookOrbit is AGPLv3 **with additional terms** (prominent “Powered by BookOrbit” attribution, source-offer requirements for modified versions, and trademark restrictions). Public reporting in September 2026 identified the BookOrbit developer as BookLore’s original developer and raised undisclosed-identity, code-quality and contributor/licence concerns; it recommended caution. Grimmory is a separate community fork of BookLore with OPDS, KOReader/Kobo progress and multi-user support. Treat BookOrbit as a trust/licence decision, not a neutral upgrade; test Grimmory as the independent community alternative rather than assuming it is risk-free.

**Evidence:** [BookLore README](https://github.com/booklore-app/booklore); [BookOrbit README and additional terms](https://github.com/bookorbit/bookorbit); [BookOrbit OPDS docs](https://github.com/bookorbit/bookorbit-site/blob/main/src/content/docs/opds.md); [Grimmory](https://github.com/grimmory-tools/grimmory); [Self-Host Weekly, 18 Sep 2026](https://selfh.st/weekly/2026-09-18/).

#### 36. Shelfmark as request layer

**Claim (pp. 38):** Shelfmark is a candidate for book discovery/requests; route authorized material into staging; a request is not a readable book.

**Verdict: verified**, with a maintenance caveat.

**Correction:** Shelfmark supports search/requests, multi-user approvals and automatic imports into Calibre/Calibre-Web/CWA/Grimmory/Audiobookshelf, so the design fits. Its README now says it is **feature-stable and maintained on a best-effort basis**, with no roadmap for new features. Keep it optional and do not make the travel shelf depend on its download sources.

**Evidence:** [Shelfmark README](https://github.com/calibrain/shelfmark).

## Source/access notes and residual uncertainty

- **DB:** Primary conditions PDF (effective 13 Dec 2026) and BahnBonus pages fetched successfully. BC100/Navigator FAQ and Deutschlandticket FAQ fetched successfully. Section numbers quoted above are from the PDF’s own numbering, not PDF page numbers alone.
- **Interrail:** v19 PDF fetched successfully; v19 applicability page, 24-hour support page, three-day conflicting FAQ, home-country page and reservation page fetched. The v19 PDF is authoritative over the stale three-day FAQ.
- **Events:** 40C3, FOSDEM and pretix pages fetched directly. `eventim.de` timed out on direct fetch; the official German five-step PDF and Eventim NL campaign page were used, and both confirm the 24-hour QR window. Ticketmaster pages fetched.
- **Airlines:** `lufthansa.com` returned 403 to direct fetch; timings were verified from official Lufthansa pages returned through search and from Lufthansa Group/DB pages. This is weaker than a direct fetch, but the 30-hour/23-hour/15-minute figures are consistent across those official sources.
- **Payments:** Alipay/Huawei, BOC, Beijing, Shanghai, PayPal, Wise, Wero and Stripe pages fetched successfully. Swatch official content came through search because direct fetch failed; Pagopace (429) and Revolut (timeout) remain unverified. Google support pages were partly fetched through search results.
- **Library:** GitHub raw downloads were blocked/reset; files were read through authenticated, read-only GitHub API calls. `J2` is v8 (Jellyfin 12 line); do not apply it blindly to Jellyfin 10.11.
- **No dead links found** among the official URLs actually fetched. The failures above are access controls/timeouts, not 404s.

**Overall:** The plan is unusually careful for a travel/engineering document and already flags several important boundaries. The changes with the highest safety value are: tighten the BC100 PDF/print conditions, fix the Platinum companion count, add the EVENTIM 24-hour QR window, stop saying “do not cache” Ticketmaster tickets, add the BookOrbit trust/licence warning, and add the Shanghai/Beijing card prerequisites.
