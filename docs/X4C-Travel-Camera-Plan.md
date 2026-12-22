# X4C travel and camera implementation plan

22 December 2026  |  Encrypted Bluetooth edition  |  Chinese X4 Classic

Personal pilot for Max Rink. Desktop, optional Android, CrossPoint and MaxRink/furble. Estimates and test thresholds are proposed. No hardware was flashed or physically tested.

## Contents

- [Test the trip with the phone switched off](#chapter-4)
- [Give each change one testable outcome](#chapter-5)
- [Rank payment methods for a dead phone](#chapter-6)
- [What the X4C itself can do](#chapter-7)
- [Alipay, Weixin and local transport](#chapter-8)
- [Prove independence at checkout](#chapter-9)
- [Rank the rest of the trip by independence](#chapter-10)
- [Make the phone an optional source](#chapter-11)
- [An offline reader with two shortcuts](#chapter-12)
- [Core milestones and release gates](#chapter-13)
- [Identify the unit before flashing](#chapter-14)
- [Keep a working way back](#chapter-15)
- [Choose the smallest viable firmware](#chapter-16)
- [Put each change in one place](#chapter-17)
- [One shortcut, then back to the book](#chapter-18)
- [Treat each ticket as its own case](#chapter-19)
- [Get the current Aztec onto the screen](#chapter-20)
- [What other BC100 users tried](#chapter-21)
- [Leave the right card on the glass](#chapter-22)
- [Find the source of each update](#chapter-23)
- [Make the scanner test reproducible](#chapter-24)
- [Design a cache that fails safely](#chapter-25)
- [A travel day without connectivity](#chapter-26)
- [Offload the travel day and reservations](#chapter-27)
- [Combine BC100 and Interrail by leg](#chapter-28)
- [One view for all BahnBonus benefits](#chapter-29)
- [Make a dining order easy to prepare](#chapter-30)
- [Which proof should I show at the door?](#chapter-31)
- [Keep coupons, points and tickets distinct](#chapter-32)
- [Start with 40C3, then generalize](#chapter-33)
- [Protect single-use tickets at the gate](#chapter-34)
- [Get to the gate without the phone](#chapter-35)
- [Separate live flight facts from private actions](#chapter-36)
- [Reuse the ebook stack already on the reader](#chapter-37)
- [Connect the *arr stack behind the catalog](#chapter-38)
- [Do not overwrite a reading position](#chapter-39)
- [Prove the BLE role before designing around it](#chapter-40)
- [Make updates resumable and visible](#chapter-41)
- [Refactor Furble once and keep both targets](#chapter-42)
- [Use the fork as a working reference](#chapter-43)
- [Port one profile, then expand by evidence](#chapter-44)
- [Keep shutter timing off the display thread](#chapter-45)
- [Budget for three weeks, then measure](#chapter-46)
- [Separate paying from requesting money](#chapter-47)
- [Receiving money and payment requests](#chapter-48)
- [Build two simulators and a small bench](#chapter-49)
- [Protect the person carrying the reader](#chapter-50)
- [Turn the gates into repeatable tests](#chapter-51)
- [Cut small releases with a way back](#chapter-52)
- [Put the expanded scope in the build order](#chapter-53)
- [What to reuse, compare or leave aside](#chapter-54)
- [Investigate the actual Rail Planner barcode](#chapter-55)
- [Move every small update over encrypted BLE](#chapter-56)
- [Spend power only when something changes](#chapter-57)
- [Test renewal, delivery and battery separately](#chapter-58)
- [Source register and pinned code links](#chapter-59)

<a id="chapter-4"></a>

## Test the trip with the phone switched off

*Priority   /   Independence*

After setup, opening a book, showing an eligible credential and taking a picture must work without the phone. For payment, choose a method that still works if both the phone and X4C are flat.

> **Design decision**  
> Carry a physical payment card and local cash. For a single object, use a removable, unmodified card in a sleeve on the case. The X4C has no verified general-purpose payment credential or contactless terminal interface. The case is a carrier. The bank card authorizes payment.

### What counts as independent

|Class|Required at the point of use|Examples and boundary|
| --- | --- | --- |
|A • reader only|Charged X4C with local data. No phone, Wi-Fi, tethering, provider login or push approval.|Offline EPUB, itinerary and permitted static admission. Merchant validation may still be online. Only a previously retained frame can survive a flat X4C.|
|B • passive backup|An original physical object, no personal powered electronics.|Cash, bank card, paper pass, printout, passive payment ring or transit card. Merchant and issuer infrastructure may still matter.|
|C • separate device|Charged, provisioned device or dedicated accessory. No phone nearby for normal use.|Watch payments and a Furble controller. Enrollment, expiry, unpairing or a risk check can need the phone again.|
|D • network required|X4C or another participant needs a network. The traveler can leave the phone behind only if connectivity exists elsewhere.|Direct OPDS download, refreshed flight status, counterparty scanning a payment request. A cached result is a snapshot.|
|E • phone required|The issuer requires a phone, live action, device binding or approved app and no verified independent route is present.|Bound Navigator BC100 as official proof, Interrail mobile Pass and BahnBonus app benefits. A reminder cannot redeem or validate them.|

### Preflight summary on Home

Show independent items first, then “Bring original”, “Needs network” and “Phone required”. Separate the presentation method from issuer acceptance and last verification. Surface missing original, unknown expiry and unsupported item before leaving. Disable radio waits on every local path. Never advertise that an entire trip is phone-free while any required leg lacks a confirmed A, B or suitable C route.


**Sources**  [H1](https://github.com/Free-Ink/freeink-sdk/blob/dae6a49a6fcfa1709a090c25ed4e691e8df4316d/docs/xteink-x4c-support.md) · [D1](https://assets.static-bahn.de/dam/jcr%3A6d67f496-ee16-40fd-b51c-b1161d03da9a/Bef%C3%B6rderungsbedingungen%20der%20DB%20AG%20-%20Stand%2013.12.2026.8482b055f1f59036996337949e7b0450.pdf#page=49) · [I2](https://www.interrail.com/content/dam/_new-structure/doc/terms/v19_interrail_pass_conditions_of_use.pdf) · [N1](https://www.bahn.de/service/bahnbonus/status-level) · [Y1](https://www.bundesbank.de/de/aufgaben/themen/kontaktlos-einfach-und-bequem-bezahlen-665072) · [Y2](https://english.www.gov.cn/news/202404/11/content_WS6617c858c6d0868f4e8e5f4d.html) · [Y9](https://support.google.com/wallet/answer/12059876?hl=en) · [E1](https://events.ccc.de/congress/2026/infos/tickets/)


<a id="chapter-5"></a>

## Give each change one testable outcome

*Delivery   /   Implementation kit*

Use the accompanying X4C-Implementation-Kit.zip as a work queue. Read START.md, then run the offline verification script. Each task carries an ID, prerequisites, reuse source, owned paths, acceptance check and fallback.

### Reconcile the schedules

Use this schedule for the full build. Pages 13 and 53 give relative ordering for smaller subsets. Allow 15–20 engineer-weeks for one engineer, including encrypted BLE on two host types, Rail Planner research and measurements. External approvals, unknown interfaces and hardware waits are additional. Use the dependency order in work/tasks.psv. W33–40 are inserted among the original tasks.

|Stage|Work and reuse|Exit condition|
| --- | --- | --- |
|Weeks 1–2|Recovery, source locks, simulations, W23 BLE roles, W33 app reverse engineering and a power baseline.|Known safe route or host-only. A missing provider does not prevent local work.|
|Weeks 3–5|Shortcut, sleep, authenticated cache, importer, encrypted cable and W35 secure BLE prototype.|From a powered-off phone, cold-boot into book and local wallet. Replace a synthetic item using a separate computer.|
|Weeks 6–8|Desktop and Android BLE, wake policy, BC100, Rail Planner test codes, flights and events.|Synthetic mixed trip can be reconciled without a phone. Mark required original documents and unverified items.|
|Weeks 9–11|Issuer reminders, vouchers, library and payment checks. Optional Wi-Fi pull only by explicit request.|No live money used by automation. Report each capability by method and actual evidence.|
|Weeks 12–15|Furble export, bridge, one direct body, release safety and bounded timers. Start portable extraction earlier if blocked elsewhere.|Existing targets keep passing. Count physical captures on a named body or keep the feature experimental.|
|Weeks 16–20 as needed|Power, integrated field pilot, key reset, upgrade, fault injection and longer soak.|Release only verified features. Preserve a documented phone-required list.|

> **Scope boundary**  
> The kit tests specified policies, fixture integrity and reusable host code. Its passing checks do not prove embedded firmware, issuer support, app enrollment, optical scanning or production payment acceptance. Those have independent release gates.


**Sources**  [C1](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/README.md) · [C4](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/src/main.cpp) · [C11](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/USER_GUIDE.md) · [F17](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/tests/host/CMakeLists.txt) · [F18](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/docs/companion-test-coverage.md) · [J1](https://github.com/jellyfin/jellyfin-plugin-opds) · [AER1](https://www.lufthansa.com/de/de/online-check-in-info) · [Y1](https://www.bundesbank.de/de/aufgaben/themen/kontaktlos-einfach-und-bequem-bezahlen-665072)


<a id="chapter-6"></a>

## Rank payment methods for a dead phone

*Priority   /   Payments*

Ranked for a Germany-based traveler visiting China. First prioritize ability to spend after setup, then practical acceptance, independence from power and recovery. These ranks are engineering priorities, not measured success rates.

|Rank and class|Method and setup|Limits, failure and next step|
| --- | --- | --- |
|1 • B|Physical contactless bank card with chip and known PIN. Carry a second issuer separately. Check foreign use and spending controls before travel.|Works at an accepting terminal without the phone. Chip and PIN may be needed. Online merchant authorization, issuer declines and step-up can still block it. Try the backup or cash.|
|2 • B|Local cash in modest denominations. Keep EUR and CNY appropriate to the trip.|Best network-outage fallback at cash-accepting locations. Cashless gates, vending, online services and some travel purchases need another method.|
|3 • B|Local stored-value transit card, such as BEIJING PASS, or pre-purchased physical tickets.|Excellent for repeated compatible journeys. Selected stores only. Check balance, reload and refund before departure. Keep a second payment route.|
|4 • B|Passive tokenized accessory. Swatch Pay, a supported Fidesmo wearable or payment ring. Check issuing bank, country and token lifecycle.|No wearable battery needed for passive payment. Contactless terminals only. PIN, risk controls, token expiry and re-provisioning remain. Fewer recovery options than a chip card.|
|5 • C|Separately provisioned Wear OS, Apple Watch or Garmin Pay wallet. Verify the exact watch, card and country.|Works while enrolled and powered at compatible terminals. Watch lock, exhausted offline allowance or issuer revalidation can intervene. Carry the original card.|
|6 • C|Mainland Alipay or Weixin watch on an eligible account. Pair, choose funding and set limits before leaving.|Potentially the most useful option at supported Chinese checkout scanners. Promote only after account, region and merchant tests.|
|7 • B|e-CNY hardware wallet where visitor issuance and acceptance are confirmed.|Useful at supported terminals. Availability, balance, reload and exit refunds vary. Do not equate bank card acceptance with e-CNY acceptance.|

> **Two rankings**  
> At an isolated cash counter, cash moves to first. For QR-heavy China travel, a tested mainland wearable moves ahead of a generic NFC watch. The next pages rank actual reader functions separately.


**Sources**  [Y1](https://www.bundesbank.de/de/aufgaben/themen/kontaktlos-einfach-und-bequem-bezahlen-665072) · [Y2](https://english.www.gov.cn/news/202404/11/content_WS6617c858c6d0868f4e8e5f4d.html) · [Y3](https://english.beijing.gov.cn/travellinginbeijing/transportation/beijingsubway/202512/t20251229_4374803.html) · [Y4](https://english.shanghai.gov.cn/en-Individuals-Transportation-PublicTransport/20260813/f257d5c373db4da3a8bde717b9f46b27.html) · [Y5](https://wap.bankofchina.com/bif/bi1/202404/t20240422_24934704.html) · [Y6](https://english.beijing.gov.cn/specials/transportationcard/index.html) · [Y7](https://consumer.huawei.com/cn/support/content/zh-cn00737001/) · [Y9](https://support.google.com/wallet/answer/12059876?hl=en) · [Y10](https://www8.garmin.com/manuals/webhelp/GUID-708A8F4D-9A78-49CF-9528-DE109BBCC472/EN-US/GUID-109340CD-8504-4FA8-9E70-83A071C6CC86.html) · [Y11](https://support.apple.com/guide/watch/make-purchases-with-apple-pay-apdbe9c11bba/watchos) · [Y14](https://www.swatch.com/de-de/swatch-pay/how-it-works.html) · [Y15](https://fidesmo.com/de/consumer/fidesmo-pay/) · [Y16](https://www.pagopace.de/collections/nfc-bezahlringe) · [P8](https://consumer.huawei.com/cn/support/content/zh-cn16053539/)


<a id="chapter-7"></a>

## What the X4C itself can do

*Priority   /   Reader payments*

A barcode can be an authorization, a prepaid right, a discount or a request for someone else to pay. Give each a different action label, risk policy and independent ranking.

|Rank • point of use|Useful X4C function|Limits and acceptance test|
| --- | --- | --- |
|1 • A conditional|Spend prepaid value at a named merchant using a transferable static voucher explicitly accepted for display. Test dm digital PDF or Rossmann printable voucher format as candidates.|A PDF proves delivery format only. Confirm screen acceptance and required PIN separately. If paper is required use B. Use small value, protected storage, manual reveal, no sleep and no real-money automated test.|
|2 • A conditional|Apply an eligible promotional discount or booking reference at an authorized staffed counter. A DB voucher may work at a machine or service center depending on its type.|Show only a permitted original. The terminal must support the relevant code or entry method. The remaining bill still needs payment. A BahnBonus dining reward delivered in-app stays there.|
|3 • A display / D settlement|Request repayment after a trip using a pre-generated PayPal, Revolut, Wise or authorized collection link. The other party uses their own device.|The user’s phone can be dead while displaying the request. Merchant or payee authorization and the sender’s network may be required. Show “Request shown”, never “Paid” based on a scan.|
|4 • A display / D settlement|Show a SEPA transfer instruction, applicable Wero request or merchant checkout QR. Include beneficiary, amount, purpose and expiry.|The payer checks details and authorizes. Private banking identifiers need a short reveal. A static QR may remain usable after someone photographs it.|
|5 • E excluded|Payer-side Alipay or Weixin Pay codes, arbitrary debit card barcodes, live wallet tokens, app-only vouchers and copied NFC credentials.|No supported generic route established. Reject import as spendable assets. Do not give a merchant a stale image as payment authorization. Use a provisioned instrument.|

### Physical integration experiment

Prototype a removable open-edge card sleeve with one card. Avoid drilling, cutting cards, embedded wiring, shielding or multiple active cards. Check contactless operation with the card outside the case first. If the panel, magnets, cover or orientation interfere, remove the card for taps. Preserve chip access and keep the spare elsewhere. A lost reader must not take all backups with it.


**Sources**  [N8](https://www.bahn.de/service/gutscheine/gutscheine-einloesen) · [Y17](https://www.dm.de/services/services-im-markt/geschenkkarten-3480686) · [Y18](https://www.rossmann.de/de/service-und-hilfe/geschenkgutscheine) · [Y19](https://www.bahn.de/faq/wie-lange-dauert-die-zustellung-meiner-praemie) · [P1](https://aipay.alipay.com/article/4212) · [P5](https://pay.wechatpay.cn/doc/global/v3/en/4012356358) · [P8](https://consumer.huawei.com/cn/support/content/zh-cn16053539/) · [P14](https://www.paypal.com/de/cshelp/article/wie-kann-ich-paypal-qr-code-verwenden-um-zahlungen-zu-senden-oder-zu-empfangen--help1113) · [P15](https://help.revolut.com/en-DE/help/transfers/payment-links/revolut-me-link/) · [P16](https://wero-wallet.eu/de/geld-senden) · [P17](https://www.europeanpaymentscouncil.eu/document-library/guidance-documents/quick-response-code-guidelines-enable-data-capture-initiation?documents_id=607) · [P18](https://docs.stripe.com/payment-links/share) · [P19](https://wise.com/help/articles/2WvlZST6DiDMUBhyl1N4zM/how-do-i-request-money)


<a id="chapter-8"></a>

## Alipay, Weixin and local transport

*Payments   /   Mainland China*

The best phone-free option depends on who presents the code. A powered watch can present its own provisioned payment code at a compatible checkout. A printed QR sticker at a small shop often expects the customer to scan it.

### Enrollment checks before depending on a wallet

|Route|Setup and actual phone-free boundary|
| --- | --- |
|Alipay wearable • C|Huawei documents mainland device support, binding by scanning with Alipay, a funding choice and daily ceiling. Offline watch payment is documented for supported models, including selected tap implementations. Test funding with your actual account. Foreign cards linked to Alipay on a phone do not prove watch eligibility.|
|Weixin wearable • C|Bind through Weixin on a supported mainland device. Confirm account region, limit, preferred funding, local device lock and unbinding procedure. Huawei identifies overseas WeChat accounts as a possible blocker. Phone verification alone is insufficient.|
|Customer scans shop • E|The reader has no camera. No general merchant-QR scanning or payer approval path was verified. Ask whether the shop can scan a watch, take a bank card or accept cash. Do not equate watch tap with a generic UnionPay or EMV tap.|
|Palm payment • conditional|Tencent reports deployments including an airport rail use case. Dedicated reader, prior enrollment and account eligibility are necessary. Do not depend on it without a current site test. Biometric enrollment is optional.|
|Transit • B|Beijing documents eligible foreign Visa and Mastercard taps and BEIJING PASS. Shanghai lists eligible UnionPay, Visa, Mastercard, Amex, JCB and e-CNY hardware wallets. Verify entry signs and use the exact same instrument on exit. A phone and a card can have different identifiers.|

### Hardware wallet experiment

Bank of China documented passport-based e-CNY hard-wallet issuance in Shenzhen with foreign Visa or Mastercard loading. This does not confirm the same service at a Beijing or Shanghai counter. Check issuance, funding, acceptance, limits, loss handling and refund before loading. A closed-loop transit card has different rules. Avoid relying on any device for unsupported routes.

> **When a scan fails**  
> Check the merchant outcome before another attempt. Alipay documents invalidation after scanning even if the transaction fails. Never reuse an image. If the result is uncertain, obtain a receipt and reconcile with the provider before retrying.


**Sources**  [Y2](https://english.www.gov.cn/news/202404/11/content_WS6617c858c6d0868f4e8e5f4d.html) · [Y3](https://english.beijing.gov.cn/travellinginbeijing/transportation/beijingsubway/202512/t20251229_4374803.html) · [Y4](https://english.shanghai.gov.cn/en-Individuals-Transportation-PublicTransport/20260813/f257d5c373db4da3a8bde717b9f46b27.html) · [Y5](https://wap.bankofchina.com/bif/bi1/202404/t20240422_24934704.html) · [Y6](https://english.beijing.gov.cn/specials/transportationcard/index.html) · [Y7](https://consumer.huawei.com/cn/support/content/zh-cn00737001/) · [Y8](https://global.alipay.com/developer/helpcenter/detail?_route=sg&categoryId=67616&knowId=201602452335&sceneCode=AC_DEV) · [Y20](https://www.tencent.com/en-us/articles/2201785.html) · [P1](https://aipay.alipay.com/article/4212) · [P5](https://pay.wechatpay.cn/doc/global/v3/en/4012356358) · [P8](https://consumer.huawei.com/cn/support/content/zh-cn16053539/) · [P9](https://consumer.huawei.com/cn/support/content/zh-cn15850180/)


<a id="chapter-9"></a>

## Prove independence at checkout

*Payments   /   Decision tests*

A drained phone, a watch without network, a merchant without network and a completely unpowered traveler are four different tests. Record results for each method and country separately.

### Battery and connectivity policy

Wear OS needs the card added to the watch separately. Apple Watch can make Apple Pay purchases without the paired iPhone nearby. Garmin documents a 24-hour unlock interval while worn, with re-authentication after removal. This is a passcode policy, not a 24-hour offline payment allowance. Do not invent a universal transaction count or period. Record the issuer’s actual conditions.

Do not count on the Pixel paying once powered down. Apple Express Mode power reserve concerns eligible cards or keys on supported devices for a limited time. It is not a general substitute for a retail wallet. A watch still needs its own charge except for an explicitly passive payment component.

|Test|Setup and expected record|
| --- | --- |
|PM01 • provisioning|Record issuer, card network, country, compatible device, enrollment method, contractual restrictions, expiry, recovery channel and last successful verification. Never store card numbers, passcodes or live payment tokens.|
|PM02 • phone dead|In a provider sandbox or approved test setup, disable the phone fully. Check a merchant scanner, contactless terminal and merchant-presented QR separately. Distinguish “can display” from “approved” and “settled”.|
|PM03 • offline|Repeat without watch data or Wi-Fi. Test only a simulated loss of merchant connectivity in the lab. If provider limits are unknown, label the result “tested once”. No blanket offline guarantee.|
|PM04 • recovery|Simulate PIN required, card insertion required, watch lock, expired token, lost wearable and missing bank app. Verify independent issuer contact and alternate card or cash. Never depend on SMS arriving on a dead phone.|
|PM05 • reader dead|With both personal screens off, rehearse access to backup card, paper originals, cash and ID. Check that the retained display contains no payment, boarding or admission data.|

> **Promotion requirement**  
> Keep support states documented, eligible, provisioned and field-verified separate. Any actual purchase, enrollment or payment requires its own authorization. This research made no transaction. A successful demonstration at one terminal does not guarantee another merchant will support it.


**Sources**  [Y1](https://www.bundesbank.de/de/aufgaben/themen/kontaktlos-einfach-und-bequem-bezahlen-665072) · [Y9](https://support.google.com/wallet/answer/12059876?hl=en) · [Y10](https://www8.garmin.com/manuals/webhelp/GUID-708A8F4D-9A78-49CF-9528-DE109BBCC472/EN-US/GUID-109340CD-8504-4FA8-9E70-83A071C6CC86.html) · [Y11](https://support.apple.com/guide/watch/make-purchases-with-apple-pay-apdbe9c11bba/watchos) · [Y12](https://support.apple.com/en-us/105123) · [Y13](https://support.google.com/pixelphone/answer/3470787?hl=en) · [Y14](https://www.swatch.com/de-de/swatch-pay/how-it-works.html) · [Y15](https://fidesmo.com/de/consumer/fidesmo-pay/) · [Y16](https://www.pagopace.de/collections/nfc-bezahlringe) · [Y21](https://support.apple.com/guide/watch/use-applewatch-without-its-paired-iphone-apd0443fb403/watchos) · [Y22](https://www.swatch.com/en-us/swatchpay.html)


<a id="chapter-10"></a>

## Rank the rest of the trip by independence

*Priority   /   Daily use*

Show the best available proof first. When a phone is unavoidable, say so during setup. Do not spend precious departure time attempting to connect to a phone that is already off.

|Rank and class|What works after setup|What can still fail|
| --- | --- | --- |
|1 • A|Local EPUB, dictionary, bookmarks, meeting points, itinerary, hotel address, seat and map image. All actions local.|Stale information, missing SD or depleted X4C. Retain the original on independent storage.|
|2 • B|BC100 issued as official PDF with permitted paper presentation, original paper Interrail where offered, printed eligible boarding passes and event tickets.|Original issue and print rules, ID, station and route restrictions still apply. A screenshot cannot convert a bound pass.|
|3 • A conditional|40C3 or other permitted static admission, selected merchant voucher, approved static boarding document and optional personal BC100 display.|Require eligibility, fresh source and actual optical success. For a Navigator-bound card the copy remains an experiment. A fallback requiring Navigator is class E.|
|4 • A plus camera|Supported direct camera remote, self-timer and locally managed interval sequences. Camera and reader must both be charged.|Profile-specific pairing and release safety. A bridge adds a powered controller. No live phone location.|
|5 • D|Home Wi-Fi library, direct catalog browsing, remote trip bundle and flight updates through an authorized service.|Trusted connection and server availability. Avoid any design that silently presumes a phone hotspot. Preserve previous content.|
|6 • C|Eligible wearable payment or issuer-approved pass on another device. Separate charger, provisioning and backup instrument.|Issuer restrictions, region, short battery life, revalidation or a phone prompt. A wearable handoff is never automatic.|
|7 • E|Standard Interrail mobile inspection, bound BC100 original, app-only BahnBonus benefits, rotating admissions, merchant QR scan and private airline changes.|Require the issuer channel. Show an alternative at planning time, such as official paper issuance or a staffed airline desk, if available.|

### Definition of done

Cold-boot with the phone powered off, server stopped and time set accurately. Finish the day’s local tasks without a connection prompt. Test a stale clock and wake after expiry. Record independent coverage as required tasks completed over all required tasks. Show any blocked mandatory step even when the percentage is high.


**Sources**  [D1](https://assets.static-bahn.de/dam/jcr%3A6d67f496-ee16-40fd-b51c-b1161d03da9a/Bef%C3%B6rderungsbedingungen%20der%20DB%20AG%20-%20Stand%2013.12.2026.8482b055f1f59036996337949e7b0450.pdf#page=49) · [I1](https://www.interrail.com/en/terms-conditions/interrail-pass-conditions-of-use) · [I2](https://www.interrail.com/content/dam/_new-structure/doc/terms/v19_interrail_pass_conditions_of_use.pdf) · [N1](https://www.bahn.de/service/bahnbonus/status-level) · [E1](https://events.ccc.de/congress/2026/infos/tickets/) · [E5](https://www.eventim.de/faq/de_de/category/eventimpass/subcategory/eventimpass/wie-kann-ich-meine-eventim-pass-tickets-abrufen/) · [E9](https://help.ticketmaster.com/hc/en-us/articles/26584309038353-Why-do-my-tickets-have-a-moving-barcode) · [C1](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/README.md) · [F1](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/README.md) · [Y9](https://support.google.com/wallet/answer/12059876?hl=en)


<a id="chapter-11"></a>

## Make the phone an optional source

*Architecture   /   No phone*

A nearby computer or Android can deliver tickets over encrypted Bluetooth. Use encrypted USB or microSD for recovery. Wi-Fi is optional for large books or maintenance. Disable ticket downloads over Wi-Fi in the default build.

### One contract for three ingestion paths

1. The desktop importer accepts selected PDF, image, .pkpass, itinerary and reservation files. Preserve original sources on the trusted machine. Reuse KItinerary for extraction where supported. Generate the same bounded manifest, policy flags and frames as Android. No private mailbox scan is required.

2. Enroll a separate desktop identity by local confirmation. Provision using an established secure pairing or key-transfer implementation. Until that is reviewed, keep only synthetic and public content on this path. One writer owns a catalog at a time. Switching sender needs an explicit takeover and a full snapshot to avoid incompatible revision chains.

3. A nearby desktop can scan and connect to the reader during a brief BLE window. A distant server can prepare encrypted content for that peer. The default ticket path never starts Wi-Fi. An experimental LAN publisher must be separately enabled, read-only and device-specific. Keep ticket objects out of OPDS.

4. “Sync now” selects encrypted BLE. Do not retry with Wi-Fi. Share one staging, verification, rollback and revocation path across transports. Close the radio after an unchanged response or commit. See pages 56–58 for link security, energy caps and reminder rules.

### Transport gate before sensitive downloads

In the reviewed CrossPoint commit OpdsHttpTransport delegates to HttpDownloader. The latter and SyncRequest call setInsecure(). Review the linked SDK, require validated hostname and chain or a reviewed trust pin for private sources, and exercise bad certificate, clock and redirect tests before personal credentials. Prefer a scoped library user and a separate protected travel endpoint. Keep a cable fallback.

> **Acceptance**  
> With Android off for 72 hours and Wi-Fi disabled, use an enrolled computer over BLE to replace, recheck and revoke an eligible item. Recover via cable. Reject sender conflicts. Resume the last book with no network. Test any opt-in LAN experiment separately.


**Sources**  [C11](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/USER_GUIDE.md) · [C12](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/src/network/OpdsHttpTransport.cpp) · [C13](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/src/network/HttpDownloader.cpp) · [C14](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/src/sync/SyncRequest.cpp) · [C15](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/src/sync/SyncEngine.h) · [S8](https://github.com/KDE/kitinerary) · [T2](https://github.com/TheEnbyperor/zuegli/blob/f63a6d1363ed70ca08b17915c8650eecba794070/main/views/passes.py) · [T4](https://github.com/SeineEloquenz/fosswallet/blob/7707ba09b7137060b3afe8a2f38e1c30be5ce98c/app/src/main/java/nz/eloque/foss_wallet/model/BarCode.kt) · [B7](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/security/security.html)


<a id="chapter-12"></a>

## An offline reader with two shortcuts

*Direction*

Build a pocket travel display and a deliberate camera remote on the Chinese Xteink X4 Classic. Keep the existing reader useful when the phone, network or camera is unavailable.

> **First release**  
> A book opens exactly where it was left. One local shortcut shows the pinned journey or eligible pass. A separate, explicitly armed screen takes a single photograph. Desktop or phone prepares updates. Provider accounts stay off the reader.

### What changes the design

The BC100 inspection flow depends on how DB issued it. For a bound card, keep Navigator ready. Add a personal one-button Aztec view based on your conversation with DB, plus the itinerary, platform and seat. Research the official PDF route only for an eligible, unbound card. See the travel decision table.

The least disruptive camera experiment uses the existing Furble companion protocol with a separate supported controller. Port just one camera driver directly if carrying a second device defeats the purpose. Prove a picture landed on the camera before adding automation.

The power strategy is local first. Display from a committed cache, refresh during short, visible sessions, then turn the radio off. Allow a reviewed personal BC100 to stay visible by explicit choice. Clear boarding passes and valuable codes before normal sleep. A battery failure can leave the last frame visible.

### Decisions required before hardware deployment

|Unknown|How to settle it|Fallback|
| --- | --- | --- |
|Chinese unit and USB state|Record board, stock version and supported restore path.|Stock trial and desktop simulation.|
|Camera body and lens|Record exact model, firmware, AF mode and remotes menu.|Synthetic peer plus Furble bridge demo.|
|Pass eligibility|Check the original issuer and delivery format for each item.|Details and official phone action.|
|Payment provisioning|Get provider confirmation for the device and funding source.|Phone approval and optional request QR.|

### How to read this plan

Implementation proposal, 22 December 2026. Evidence comes from source review and published documentation. Durations, controls, layouts and thresholds are proposed. No personal device, account, camera or inspection terminal was tested.


**Sources**  [D1](https://assets.static-bahn.de/dam/jcr%3A6d67f496-ee16-40fd-b51c-b1161d03da9a/Bef%C3%B6rderungsbedingungen%20der%20DB%20AG%20-%20Stand%2013.12.2026.8482b055f1f59036996337949e7b0450.pdf#page=49) · [D2](https://www.bahn.de/faq/bc100-digital-internet-zug) · [C1](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/README.md) · [F1](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/README.md) · [F4](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/docs/companion.md) · [H1](https://github.com/Free-Ink/freeink-sdk/blob/dae6a49a6fcfa1709a090c25ed4e691e8df4316d/docs/xteink-x4c-support.md) · [P1](https://aipay.alipay.com/article/4212) · [P8](https://consumer.huawei.com/cn/support/content/zh-cn16053539/)


<a id="chapter-13"></a>

## Core milestones and release gates

*Delivery*

Core schedule for one engineer. The expanded travel scope adds 8–12 engineering days. See “Put the expanded scope in the build order” for the integrated sequence. Hardware and vendor waits are extra.

|Stage and window|Deliverable and dependency|Evidence required to move on|
| --- | --- | --- |
|0 / days 1–2|Inventory, recovery decision, pinned builds, synthetic fixtures.|G0 identifies a safe device route or restricts all work to host and stock.|
|1 / days 3–5|Two desktop simulators, optical test card and BLE feasibility check on a spare S3.|G1 accepts a readable card, measured radio roles and baseline logs.|
|2 / week 2|Reader shortcut and local catalog, trip cards, atomic SD installation.|G2 restores a book, survives interrupted writes and clears private frames.|
|3 / week 3|Android importer, eligibility rules, render pipeline and verified test corpus.|G3 validates pass bytes, expiry, time zones, revocation and forbidden cases.|
|4 / week 4|Paired sync, status, manual retries and travel-day power trace.|G4 passes interruption and privacy tests. Release Travel Preview.|
|5 / week 5|Furble bridge if available, camera worker and simulated target.|G5 proves arming and release safety. Use the peer path if no bridge.|
|6 / weeks 6–7|One direct camera driver and owned-body checks. Budget extra time per protocol.|G6 requires observed captures on a named body and firmware.|
|7 / week 8|Bounded timers, location experiments, combined endurance and upgrade rehearsal.|G7 promotes only passing features to a small field pilot.|
|8 / later|Receive-only QR experiment, further cameras, travel feeds and partner outreach.|Independent sign-off per integration. No payment dependency on G7.|

### Critical path

Do the travel work before the direct camera port. The same scheduler, time source, button policy and radio ownership serve both. Start provider questions and inventory on day one. A blocked flash route stops release on the affected unit, while both simulators and the Android importer can progress.

> **Scope control**  
> If G4 fails, label the build cable-only and keep BLE open. Ship the bridge if direct pairing misses G6. Keep features behind separate build switches so either can be removed without altering saved books or trip files.


**Sources**  [C1](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/README.md) · [C2](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/platformio.ini) · [F4](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/docs/companion.md) · [B6](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/system/ota.html)


<a id="chapter-14"></a>

## Identify the unit before flashing

*Stage 0   /   Hardware*

The original X4, X4 Pro and X4 Classic have different hardware assumptions. Treat the Chinese retail label as an inventory clue. Match the exact board and panel at runtime.

|Component|Known X4C mapping from FreeInk|Use and check|
| --- | --- | --- |
|MCU and memory|ESP32-S3, 16 MB flash, 8 MB PSRAM. Wi-Fi and BLE.|Keep radio buffers internal. Put large display buffers in PSRAM. Measure fragmentation.|
|E-paper|800 × 480, SSD1677, UC8179 or UC8279. BUSY 18, reset 10, rail 1.|Portrait 480 × 800. A full bitplane is 48,000 bytes. Use detected driver and full clean refresh for codes.|
|Physical keys|Power 3, side 0 / 7, bottom Left 5, Right 2, Confirm 8, Back 9. GPIO4 unspecified.|Seven usable keys. Preserve recovery and boot straps. No touch or frontlight.|
|Shared sensor bus|SDA 39, SCL 38 at 400 kHz. BM8563 0x51 and QMI8658 0x6B.|Wall clock, orientation and optional level. No verified IMU interrupt. No assumed external alarm wake.|
|Battery|CW2017 0x63, charge status 21, nominal 920 mAh.|Use SDK gauge initialization. Check charging polarity and low-charge behavior. Measure energy externally.|
|Storage and USB|1-bit SDMMC CLK 41, CMD 42, data 40, active-low power 6. USB OTG 19 / 20.|Offline bundles and cable import. Relinquish the filesystem to the host during mass storage. Verify cable and contacts.|

### Practical hardware limits

No documented on-board imager, GNSS, NFC payment interface, secure element or haptic motor in the reviewed X4C profile. Use the phone for location, scanning and payment, the camera for imaging and the e-paper for persistent status. No audio or vibration dependency.

> **G0 record**  
> In docs/hardware/units.md store a pseudonymous unit ID, packaging and Settings model, firmware, USB enumeration, boot log if available, board tag, panel ID, battery reading and keys tested. Redact serials from shared logs. Never probe an unknown GPIO by driving it.


**Sources**  [H1](https://github.com/Free-Ink/freeink-sdk/blob/dae6a49a6fcfa1709a090c25ed4e691e8df4316d/docs/xteink-x4c-support.md) · [H2](https://github.com/Free-Ink/freeink-sdk/blob/dae6a49a6fcfa1709a090c25ed4e691e8df4316d/libs/hardware/BoardConfig/include/BoardConfig.h) · [H3](https://github.com/Free-Ink/freeink-sdk/blob/dae6a49a6fcfa1709a090c25ed4e691e8df4316d/libs/hardware/Imu/include/Imu.h) · [B1](https://eu.xteink.com/products/xteink-x4-classic-pocket-ereader?variant=50809801212002) · [B8](https://en.cellwise-semi.com/Home/Index/prod_view?id=26)


<a id="chapter-15"></a>

## Keep a working way back

*Stage 0   /   Recovery*

Use a second, recoverable X4C for firmware development. An application that boots once can still leave a locked device unable to receive the next build.

### Step 0.1  /  Inspect stock without writing

Photograph the About and update screens. Copy the microSD contents privately, verify file counts and sample reads, then test on a separate card. Confirm power, cable orientation and data connection on two ports. Record stock reading, refresh latency and idle drain. Determine whether the exact Chinese build exposes Licorice apps. A missing USB device alone does not establish a lock.

### Step 0.2  /  Choose a supported path

Use only the official tool documentation for the exact revision. CrossPoint names CrossPoint and CrossInk for its unlock workflow and warns of permanent lockout. Custom builds have no implied recovery guarantee. If there is no verified restore route, leave that unit on stock. Do not write fuses, erase the chip, replace the partition table or test recovery by interrupting a sole working reader.

|Source layout|Observed address or size|Why it matters|
| --- | --- | --- |
|FreeInk stock notes|Second app 0x7F0000, filesystem 0xFD0000.|Check actual installed partition labels, sizes and bootloader expectations.|
|CrossPoint partitions.csv|Apps 0x10000 and 0x650000, each 0x640000. Filesystem 0xC90000.|Check the effective build configuration and output binary against the actual slot.|
|Furble project|Its own hardware and offsets including 0x20000 in the reviewed configuration.|No Furble image or blind sector copy goes onto the X4C.|

### Step 0.3  /  Make recovery a test

Capture a readable partition inventory via supported diagnostics if available. Record vendor image provenance and checksums. Preserve board calibration, hw_calib and NVS. On a spare, prove return from a known-good release to another approved release and back. Verify keys, storage, radio and panel selection on each boot. Verify rollback support separately before relying on OTA.

> **Stop condition**  
> If image verification, slot capacity, re-entry or calibration preservation is uncertain, close the flash task as blocked. Continue the simulator, stock app and phone work. An SD backup alone cannot restore the firmware.


**Sources**  [C1](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/README.md) · [C2](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/platformio.ini) · [C3](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/partitions.csv) · [H1](https://github.com/Free-Ink/freeink-sdk/blob/dae6a49a6fcfa1709a090c25ed4e691e8df4316d/docs/xteink-x4c-support.md) · [F2](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/platformio.ini) · [B2](https://github.com/crosspoint-reader/crosspoint-tools/issues/56) · [B3](https://github.com/crosspoint-reader/crosspoint-reader/discussions/3769) · [B4](https://crosspointreader.com/#unlock-tool) · [B6](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/system/ota.html)


<a id="chapter-16"></a>

## Choose the smallest viable firmware

*Stage 1   /   Platform*

Run a stock display experiment immediately. Use a downstream CrossPoint build for global keys, radio control and camera work once G0 permits it.

|Candidate|Work to do first|Decision|
| --- | --- | --- |
|Stock CN + Licorice|Check app menu, SDK and X4C compatibility. Try Passes with fake Aztec and QR. Record install, render and sleep behavior.|Fast optical proof if available. Do not assume CN store access, native BLE, lock-screen privileges or secure storage.|
|CrossPoint X4C|Build unmodified at the listed revision. Inspect actual flags, linked SDK, partition selection, boot flow and size.|Primary development base. Keep changes downstream because the project prioritizes reading.|
|CrossInk|Audit its current X4C build, update path and key map. Run the same book and scan trials.|Alternative if a reader feature justifies carrying another patch set. No parallel fork initially.|
|FreeInk + custom app|Prototype minimal renderer or radio worker on a development S3. Keep hardware behind the SDK.|Diagnostic fallback if the reader stack blocks a requirement. Rebuilding EPUB and recovery is expensive.|
|Furble native|Run original firmware only on a documented target. Test a camera there first.|Behavioral reference and optional bridge. Keep Furble UI and board drivers separate.|

### Step 1.1  /  Build and freeze

Create a private working branch x4c/travel-camera from C1. Initialize submodules recursively, save git submodule status, compiler versions and resolved dependencies to docs/build.lock. Run pio run -e x4c -v and retain the map, binary sizes, partition output, CPU settings and NimBLE defines. Compare the resolved FreeInk commit with H1. Preserve an unchanged build job. Remove CROSSPOINT_SERIAL_TEST_HOOKS and review serial logging in the private release profile.

### Step 1.2  /  Use stock as a control

Inspect Passes' Lua encoder, private passes.json and lock screen. Test NUL, high bytes and non-ASCII using synthetic input. Its app-level behavior does not establish a general pass transport. CrossPoint SD plugins expose bounded operations and browser scripts. Global key handling, radio ownership and camera control need native hooks in this design.

> **G1 evidence**  
> Record build logs, a synthetic scan result, measured BLE modes and a decision file for the chosen path. Track upstream changes as small patches with a feature-off build.


**Sources**  [C1](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/README.md) · [C2](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/platformio.ini) · [C8](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/docs/sd-plugins.md) · [C9](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/SCOPE.md) · [L1](https://github.com/clementprdhomme/xteink-passes/tree/7a5e7ac63bfa2c03c77181829109d5f568f362fa) · [L2](https://github.com/clementprdhomme/xteink-passes/blob/7a5e7ac63bfa2c03c77181829109d5f568f362fa/src/lib_aztec.lua) · [L3](https://github.com/clementprdhomme/xteink-passes/blob/7a5e7ac63bfa2c03c77181829109d5f568f362fa/src/utils_storage.lua) · [X1](https://github.com/uxjulia/CrossInk) · [X2](https://inkapp.xteink.com/129-passes) · [F2](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/platformio.ini) · [F16](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/docs/supported-hardware.md)


<a id="chapter-17"></a>

## Put each change in one place

*Stage 1   /   Architecture*

Proposed paths are relative to the project named in the table. Preserve a small integration surface in CrossPoint and keep transport-independent logic testable on a laptop.

|Project and proposed path|Responsibility and first commit|
| --- | --- |
|CrossPoint / platformio.ini, src/main.cpp|Add x4c-travel inheriting x4c. Introduce build switches for travel, sync, bridge, direct camera and labs. Route physical shortcuts after existing recovery checks.|
|CrossPoint / src/activities/travel/ and camera/|TravelActivity, CameraActivity and pairing dialogs. Follow Activity lifecycle. Push and finish through ActivityManager. No blocking I/O inside render.|
|CrossPoint / lib/TravelCore/|Catalog, eligibility states, time policy, item selection, bounded bundle decoder and bitmap layout. Portable C++ with fake clock and filesystem interfaces.|
|CrossPoint / lib/DeviceServices/|RadioLease, StorageLease, SleepGuard, ClockService and PowerPolicy. One owner per scarce resource, expiry and cancellation on every exit.|
|CrossPoint / lib/CameraCore/|Command queue, session state, driver capability table and timer scheduler. BridgeClient and one DirectDriver implement the same interface.|
|Android / companion/android plus import, render and link modules|Reuse Furble Gradle, Kotlin test patterns and BLE lifecycle. Use a separate application ID and isolated travel keys. Desktop import remains independent.|
|New shared project / spec/, fixtures/, tests/|Versioned schema and BLE framing, synthetic golden bundles, reference decoder, test vectors and expected image digests. Pin the same release in both builds.|
|MaxRink/furble / existing tree|Run unchanged tests and use companion protocol. Isolate portable fixes in separate commits only after differential tests identify a need.|

### Interface discipline

UI posts intents. A worker acquires the radio or storage, returns events with a session generation, and drops late callbacks. Render immutable snapshots. A durable commit publishes a new catalog only after all referenced files validate. Boot never restores a camera command or an armed state.

> **Reuse boundary**  
> Record license and attribution for every imported component. Check the precise file and dependencies before distribution. Treat Zügli and FossWallet as behavioral references unless their respective EUPL and GPL terms are addressed.


**Sources**  [C4](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/src/main.cpp) · [C5](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/src/activities/Activity.h) · [C6](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/src/activities/ActivityManager.cpp) · [C7](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/src/MappedInputManager.cpp) · [F3](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/src/CMakeLists.txt) · [F5](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/lib/furble/Camera.h) · [F6](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/src/FurbleControl.cpp) · [T1](https://github.com/TheEnbyperor/zuegli/blob/f63a6d1363ed70ca08b17915c8650eecba794070/main/db_abo.py) · [T5](https://github.com/SeineEloquenz/fosswallet/tree/7707ba09b7137060b3afe8a2f38e1c30be5ce98c)


<a id="chapter-18"></a>

## One shortcut, then back to the book

*Stages 1–2   /   Interface*

Primary action while awake is a single physical key. The BC100 Aztec is the default pin for the personal pilot when a usable source is supplied. No network request is on the display path.

### Step 2.1  /  Add a local shortcut without stealing page turns

Start with a configurable 650 ms hold of bottom Confirm on Home and in the EPUB reader. Audit existing hold actions and user remaps first. If occupied, explicitly offer a replacement binding or bottom Left + Right. Defer only the selected gesture, dispatch short Confirm once on release and suppress the opening release. Side page keys stay unchanged in the book.

Keep Power + Down intact for boot recovery and existing screenshot semantics outside private views. Side Up is GPIO0. Do not repurpose boot straps. Preserve startup Back handling. Block shortcut entry during updates, USB ownership, an active shutter, pairing and unresolved modals. Ignore remote page-turner events for private entry and shutter actions.

### Step 2.2  /  Wake behavior

Use normal Power wake first. On a safe board, test sampling held Confirm after all recovery checks, before costly book reconstruction. If reliable, offer Power + Confirm as fast wake. A true single-key wake requires a proved wake source and a pocket-activation test. Offer an opt-in travel session in which normal Power wake opens the pin until a set end time. Reset to book after timeout or clock uncertainty.

|Screen|Physical actions|Exit and privacy|
| --- | --- | --- |
|Pinned view|Side keys move to other eligible cards. Confirm toggles details. Show item identity outside the code.|Back restores the book. Clear transient items. Only the approved sleep ID may remain.|
|Journey|Bottom Left / Right chooses leg. Confirm opens its attached pass. A menu action requests sync.|Display time and source status. Stay useful offline.|
|Camera|Open via a separate Home tile. Hold Confirm to arm, release fully, then use a fresh press.|Back cancels and disarms. No global shutter.|

### G2 usability checks

Run 100 mixed short and long presses, contact bounce, simultaneous keys, remaps, cold start and launch while paginating a large EPUB. Require zero unintended page changes, captures or leaked screenshots. Restore exact chapter, page, rotation and font. Aim for p95 ≤1.5 s after shortcut recognition and ≤3 s from wake to a clean scan frame. Measure to panel BUSY completion.


**Sources**  [C4](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/src/main.cpp) · [C5](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/src/activities/Activity.h) · [C6](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/src/activities/ActivityManager.cpp) · [C7](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/src/MappedInputManager.cpp) · [H1](https://github.com/Free-Ink/freeink-sdk/blob/dae6a49a6fcfa1709a090c25ed4e691e8df4316d/docs/xteink-x4c-support.md) · [B5](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/system/sleep_modes.html)


<a id="chapter-19"></a>

## Treat each ticket as its own case

*Stages 2–3   /   Travel*

DB staff told you that an Aztec will generally be accepted. That is useful field evidence for a personal demonstration. The published BC100 rules still specify how to present the ticket.

> **BC100 pilot decision**  
> Build the shortcut and an explicitly enabled companion display of your current, legitimately available Aztec. Label it “Copy • Navigator backup” outside the quiet zone. Carry the original offline. A bound account remains phone-dependent for official inspection. Do not describe the copy as independently valid.

|Item|What to show|Acceptance and failure behavior|
| --- | --- | --- |
|BC100 already bound|Personal pilot can pin a faithful copy. Normal mode shows journey details and a Navigator reminder.|DB section 3.2.3.1 requires presentation on the linked device in Navigator. A scanner decode or an individual acceptance cannot establish future validity.|
|BC100 still unbound|Evaluate DB customer service's official PDF option before any binding. Preserve the entire original document and provide page overview and zoom.|Section 3.2.3.2 gives an alternative issuance path. Verify original presentation requirements. Keep original PDF or permitted print backup. No automatic conversion of a bound card.|
|Deutschlandticket|Track independently with its own validity and version. Include a separate pin if supplied and permitted.|Check issuing operator, month changes and restrictions. Do not infer BC100 rules or refresh frequency from this product.|
|Airline or rail pass|Show static, issuer-permitted original code with route, date, time and seat. Keep the official source handy.|Check airport and carrier restrictions. Rotating, app-bound or uncertain formats get a details-only card.|

### Step 2.3  /  Prove the actual source first

On the phone, inventory available issuer files, exports or user-provided original images where permitted. Determine whether the exact BC100 is digital-bound or PDF, whether a legitimate source can be read, and whether bytes change after renewal or a refresh. Do not depend on protected-screen capture, account scraping or a fabricated code. If unavailable, the pin opens the trip and phone prompt.

### Field evidence log

With the original ready, ask whether staff will try the display during a normal inspection. Record date, ticket type, panel, light, scan success, whether staff accepted it and whether the original was requested. Keep identifiers and code content out of the log. On refusal immediately present the official ticket.


**Sources**  [D1](https://assets.static-bahn.de/dam/jcr%3A6d67f496-ee16-40fd-b51c-b1161d03da9a/Bef%C3%B6rderungsbedingungen%20der%20DB%20AG%20-%20Stand%2013.12.2026.8482b055f1f59036996337949e7b0450.pdf#page=49) · [D2](https://www.bahn.de/faq/bc100-digital-internet-zug) · [D3](https://www.bahn.de/faq/deutschlandticket-bahncard100-ab-wann) · [D5](https://www.lufthansa.com/us/en/online-check-in-info) · [D8](https://developers.google.com/wallet/tickets/boarding-passes/resources/rotating-barcodes) · [T3](https://github.com/TheEnbyperor/zuegli/blob/f63a6d1363ed70ca08b17915c8650eecba794070/main/ticket.py)


<a id="chapter-20"></a>

## Get the current Aztec onto the screen

*Stages 2–4   /   BC100 pilot*

The critical experiment is whether the phone can obtain a fresh, faithful symbol when the issuer changes it. Establish that separately from upload speed and e-paper quality.

### BC01  /  Map the source on the actual phone

With the active ticket available, record only the product, issue path, displayed validity, whether a supported share or download action exists, and whether the source is static or refreshed. Check the BC100 and the included Deutschlandticket individually. Look for an issuer document or user-accessible original before considering a third-party converter. Use a private test handset profile where possible.

### BC02  /  Choose the highest working automation level

|Available input|Phone workflow|What the reader reports|
| --- | --- | --- |
|Authorized updatable file or feed|Validate issuer and item identity. On an authorized update or manual refresh, compare the matrix or payload digest and relevant metadata locally. Queue only changes.|Show source check time separately from last BLE transfer. An unchanged check updates freshness without rewriting the image.|
|Static PDF, pass file or user-supplied image|Select the original through the document picker. Detect the correct symbol, present a preview and ask which product to replace. Store a new revision on explicit confirmation.|Show “Manual” and the last source check. A successful reconnect cannot make an old image current.|
|Only Navigator is available|Keep the inspection prompt and trip on the pad. Test the shortcut with a synthetic Aztec until a permitted source exists.|One hold shows the phone prompt. A paired phone can offer a user-tapped notification to open the official app.|

### BC03  /  Establish refresh behavior

Compare the first input with the next authentic refresh, the next day and the next product change. Distinguish changed pixels caused by scaling from changed payload bytes. Check Zügli's subscription refreshDatum and FossWallet's encoding tests for similar cases. Neither establishes this card's renewal schedule. Do not invent a daily regeneration rule.

### BC04  /  Rehearse inspection without a connection

Preload the original in Navigator and confirm that it opens in airplane mode. Turn the phone radio off, open an EPUB, hold the chosen key and scan the pinned item. Back must restore the book. Repeat after reader reboot, date change and interrupted replacement. Then try the staff-assisted field check. Retire only the affected item on revocation.


**Sources**  [D1](https://assets.static-bahn.de/dam/jcr%3A6d67f496-ee16-40fd-b51c-b1161d03da9a/Bef%C3%B6rderungsbedingungen%20der%20DB%20AG%20-%20Stand%2013.12.2026.8482b055f1f59036996337949e7b0450.pdf#page=49) · [D2](https://www.bahn.de/faq/bc100-digital-internet-zug) · [D3](https://www.bahn.de/faq/deutschlandticket-bahncard100-ab-wann) · [T1](https://github.com/TheEnbyperor/zuegli/blob/f63a6d1363ed70ca08b17915c8650eecba794070/main/db_abo.py) · [T2](https://github.com/TheEnbyperor/zuegli/blob/f63a6d1363ed70ca08b17915c8650eecba794070/main/views/passes.py) · [T3](https://github.com/TheEnbyperor/zuegli/blob/f63a6d1363ed70ca08b17915c8650eecba794070/main/ticket.py) · [T4](https://github.com/SeineEloquenz/fosswallet/blob/7707ba09b7137060b3afe8a2f38e1c30be5ce98c/app/src/main/java/nz/eloque/foss_wallet/model/BarCode.kt) · [T5](https://github.com/SeineEloquenz/fosswallet/tree/7707ba09b7137060b3afe8a2f38e1c30be5ce98c) · [S7](https://github.com/zxing-cpp/zxing-cpp)


<a id="chapter-21"></a>

## What other BC100 users tried

*Travel   /   Field reports*

A PDF-issued BC100 is the closest match to the one-button experiment in public reports. No verified report in this review established that a Navigator-bound BC100 on an X4C is routinely accepted.

|Evidence|What was actually reported|Consequence for the pilot|
| --- | --- | --- |
|X / Twitter • indexed|Bahnblogstelle covered the June digital switch. Accessible text did not establish a successful third-party display or how long a symbol stays current.|Use for chronology only. No assumption of static lifetime or acceptance.|
|Reddit • public threads|r/deutschebahn users discussed one active device and problems with assumptions about card-number formats. r/drehscheibe discussed PDF issuance and binding.|Avoid hard-coded card prefixes. Record product, issue path and binding separately. A PDF backup cannot be presumed for a bound pass.|
|Mastodon • partial|An indexed media description on Bianca Kastl’s account mentions device binding. The complete post and replies could not be verified.|Useful lead for device behavior. Exclude from inspection-success evidence.|
|Drehscheibe • September|A passenger described a home-screen shortcut to a cropped PDF Aztec and a card-sized print. Another reported a Wallet copy challenged once, resolved by showing the PDF.|Prototype one-touch entry and immediate full-document fallback. Record when staff ask for more.|
|Drehscheibe • November|The same Wallet contributor again reported usual acceptance and fallback. Another passenger described two successful full-PDF presentations on a laptop, on DB Fernverkehr and Cantus.|Count the Wallet reports as one source. A full-document result says little about a detached code from Navigator.|

### How to extend the evidence

Search terms included BC100, digitale BahnCard 100, Ersatzdokument, Aztec, Wallet, Screenshot, Scheckkarte and Kontrolle. Coverage is limited to publicly indexed material. This is a sample with no denominator. Your direct conversation with DB is separately useful for the field trial. Retain the published conditions as the formal baseline.

> **BC05  /  Evidence log**  
> Per attempt, note issue type, original available, presentation type, service, scanner read, ID requested, acceptance and fallback. Do not retain staff identities, customer numbers or barcode photographs. Distinguish PDF, Navigator and Deutschlandticket in every result.


**Sources**  [R1](https://x.com/Bahnblogstelle/status/2044348478222929952) · [R2](https://www.reddit.com/r/deutschebahn/comments/1ubtc25/eine_woche_digitale_bahncard_100_was_sind_eure/) · [R3](https://www.reddit.com/r/drehscheibe/comments/1vnmfp8/bc100_alternativlos_digital/) · [R4](https://mastodon.social/@bkastl/media) · [R5](https://www.drehscheibe-online.de/foren/read.php?003,11549642,page=1) · [R6](https://www.drehscheibe-online.de/foren/read.php?003,11549642,11567674,page=2) · [R7](https://www.drehscheibe-online.de/foren/read.php?003,11596892,page=1) · [R8](https://www.bahn.de/angebot/bahncard/vorteile/digitalebahncard100) · [D1](https://assets.static-bahn.de/dam/jcr%3A6d67f496-ee16-40fd-b51c-b1161d03da9a/Bef%C3%B6rderungsbedingungen%20der%20DB%20AG%20-%20Stand%2013.12.2026.8482b055f1f59036996337949e7b0450.pdf#page=49)


<a id="chapter-22"></a>

## Leave the right card on the glass

*Travel   /   Sleep display*

Offer “Show while asleep” for the selected personal BC100. The e-paper holds the image through deep sleep with Bluetooth off. This is a local choice for one item, independent of the inspection rules.

### UX  /  Choose what remains visible

In Travel → Item → Sleep display offer Off, Until a chosen time and Until I change it. Default to Off. Preview the exact sleep frame, including a discreet source date outside the code. Require local confirmation once for this specific item. Back still returns to the book. “Hide now” repaints a neutral frame and suspends the setting. The reader can always be used normally.

|Eligibility|Proposed policy|
| --- | --- |
|BC100 or comparable personal ID|Allow persistent display after checking the actual payload and permitted uses. A name-only, non-spendable ID is the intended case. Do not assume a particular BC100 meets it purely from its label.|
|Unknown fields, personal numbers or redeemable rights|Default to brief reveal or issuer app. Check locally for card identifiers, dates, redemption value, access, account lookup and other actions someone could take with a photograph. Do not upload a personal code to a web decoder.|
|Boarding pass, event entry, voucher or payment|Never select automatically or persist. Short local reveal for permitted static assets only. An official-app requirement always wins.|

### Implementation  /  Week 2 with the shortcut

Add SleepDisplayPolicy to TravelCore. Bind approval to item, issuer and payload review. An unchanged refresh preserves preference. Changed payload or capability requires review. In SleepActivity::onEnter choose a freshly composed approved frame, never “last screen”. In src/main.cpp guard both Quick Resume paths. Avoid saveSleepFrameBuffer() for ticket frames and suppress stale /.crosspoint/sleep_frame.bin restore. Keep the book locator separately.

Use an ESP32 timer for an end time or expiry only after wake is proven. Clear at cancellation, known revocation, unpairing or expiry. While offline the reader cannot learn a new revocation. An unpowered screen cannot erase itself. Disclose that before enabling persistence.

> **SL01  /  Hardware test**  
> Open a boarding pass over a pinned BC100, then exercise manual and timeout sleep. Expect only the approved BC100 or neutral fallback. Check SD, USB and wake for leaks. Test 24-hour retention, zero periodic repaint, cold boot, deadline wake, power loss and Hide now.


**Sources**  [C4](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/src/main.cpp) · [C5](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/src/activities/Activity.h) · [C6](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/src/activities/ActivityManager.cpp) · [C10](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/src/activities/boot_sleep/SleepActivity.cpp) · [H1](https://github.com/Free-Ink/freeink-sdk/blob/dae6a49a6fcfa1709a090c25ed4e691e8df4316d/docs/xteink-x4c-support.md) · [B5](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/system/sleep_modes.html) · [T2](https://github.com/TheEnbyperor/zuegli/blob/f63a6d1363ed70ca08b17915c8650eecba794070/main/views/passes.py) · [T3](https://github.com/TheEnbyperor/zuegli/blob/f63a6d1363ed70ca08b17915c8650eecba794070/main/ticket.py) · [D1](https://assets.static-bahn.de/dam/jcr%3A6d67f496-ee16-40fd-b51c-b1161d03da9a/Bef%C3%B6rderungsbedingungen%20der%20DB%20AG%20-%20Stand%2013.12.2026.8482b055f1f59036996337949e7b0450.pdf#page=49)


<a id="chapter-23"></a>

## Find the source of each update

*Stage 3   /   Phone*

A Bluetooth transport can deliver only what the phone can legitimately obtain. Give every item an explicit source, a freshness policy and an owner for renewing it.

### Step 3.1  /  Build a local Android inbox

Use a system document picker and a share target for .pkpass, PDF and image files. Start with one selected item and preview it before saving. Check content signatures, enforce size and nesting limits, deny path traversal and external resource loads, and rasterize untrusted documents in an isolated worker. Keep originals and update credentials in phone-private storage.

|Source or project|Useful implementation detail|Decision for this build|
| --- | --- | --- |
|Zügli / main/db_abo.py, ticket.py, views/passes.py|Subscription refreshDatum handling, customer-card classification, byte-preserving Wallet output.|Use as a reference. A ticket parser does not prove a bound BC100 can auto-refresh. Hosted use transfers personal data. No implicit uploads.|
|FossWallet / BarCode.kt and tests|Android pass updates, encoding cases and binary Latin-1 handling.|Compare decoded output on fixtures. Start with explicit sharing. Do not depend on reading another app's sandbox.|
|Apple pass packages|Validate manifest hashes, issuer signature chain, team and pass IDs with a maintained implementation. Match replacements by type and serial.|Honor revocation and expiry. Use authorized issuer update support only. Without verified updates, require reimport and show last check.|
|Google Wallet|Public object APIs describe issuers managing their own passes. No general user-wallet export was established.|Accept issuer-provided files or supported share actions. Use an official phone handoff for Wallet-only and rotating objects.|

### Step 3.2  /  Run an update experiment

Compare the same item on import, after an issuer refresh, a schedule change and a validity rollover. Store source version separately from device revision. If only a manual source exists, show “Manual • checked 18:20” and offer a renewal reminder. Never manufacture a later validity. For BC100 purchases from 14 June 2026 check Navigator for the included Deutschlandticket. Check earlier deliveries separately.

> **G3 proof**  
> For one authorized test pass demonstrate initial import, unchanged refresh, valid replacement, cancellation and deletion. Revoke a source permission mid-import. Show the previous verified state or a clear unavailable reason with no silent upgrade to “current”.


**Sources**  [T1](https://github.com/TheEnbyperor/zuegli/blob/f63a6d1363ed70ca08b17915c8650eecba794070/main/db_abo.py) · [T2](https://github.com/TheEnbyperor/zuegli/blob/f63a6d1363ed70ca08b17915c8650eecba794070/main/views/passes.py) · [T3](https://github.com/TheEnbyperor/zuegli/blob/f63a6d1363ed70ca08b17915c8650eecba794070/main/ticket.py) · [T4](https://github.com/SeineEloquenz/fosswallet/blob/7707ba09b7137060b3afe8a2f38e1c30be5ce98c/app/src/main/java/nz/eloque/foss_wallet/model/BarCode.kt) · [T5](https://github.com/SeineEloquenz/fosswallet/tree/7707ba09b7137060b3afe8a2f38e1c30be5ce98c) · [D3](https://www.bahn.de/faq/deutschlandticket-bahncard100-ab-wann) · [D6](https://developer.apple.com/documentation/walletpasses/distributing-and-updating-a-pass) · [D7](https://developers.google.com/wallet/tickets/boarding-passes) · [D8](https://developers.google.com/wallet/tickets/boarding-passes/resources/rotating-barcodes) · [D9](https://xn--zgli-0ra.app/) · [A4](https://developer.android.com/privacy-and-security/keystore) · [A7](https://developer.apple.com/documentation/walletpasses/building-a-pass) · [A8](https://developers.google.com/wallet/reference/rest)


<a id="chapter-24"></a>

## Make the scanner test reproducible

*Stage 3   /   Optical design*

Prefer original, lossless symbol geometry when possible. Keep ticket parsing and barcode encoding on the publisher so the X4C has one small, deterministic display path.

### Step 3.3  /  Build the bitplane

1. Keep input bytes separate from decoded text. Preserve messageEncoding, binary control bytes, embedded NULs and leading zeros. Preserve an original module matrix when available. For a trusted static payload, generate the specified symbology and compare a second decoder's raw bytes. Use FossWallet’s no-extra-ECI regression as a test for matching binary cases. Never guess an unknown encoding or change the symbology.

2. Choose portrait for square Aztec and QR. For PDF417 and wide linear codes try landscape. Set scale to floor(min(available width / padded columns, available height / padded rows)). Use whole pixels, correct aspect ratio, white margin appropriate to the symbology, black modules, no dithering, interpolation, grayscale or inversion. Include all finder patterns.

3. Example only, a 95-module square with four white modules per side fits at four pixels per module inside 448 pixels. The output is 412 pixels square. Center it. Allow a larger safe region if it increases scale. Reject clipped or unvalidated low-resolution inputs and direct the user to the original.

4. Compose the label, passenger discriminator, route and freshness outside the quiet zone. Freeze orientation, suspend overlays and do one full clean refresh on entry. Only make visible changes if data or state changes. Render large, pre-generated Chinese text when firmware glyph coverage is uncertain.

### Step 3.4  /  Prove the optical path

|Level|Procedure and proposed pass gate|
| --- | --- |
|Byte integrity|Construct at least 30 synthetic symbols across Aztec, QR, PDF417 and Code 128 with edge sizes and permitted binary cases. Independent decode of each final bitmap must match exactly.|
|Optical bench|Photograph the real panel. Test a second Android device and a dedicated compatible 2D imager, normal and oblique views, dim train and daylight. Record attempts, time and ghosting after a dense book page.|
|Field check|Target ≥29 of 30 first reads within two seconds for each supported format in ordinary light on each claimed panel. Record adverse lighting separately. Verify real acceptance separately from decoding.|

> **Fallback**  
> When evidence fails, try a larger integer scale, full white clear or landscape layout. If still unreliable, show details and the official source action. Never claim a scanner success based on a simulator screenshot.


**Sources**  [L2](https://github.com/clementprdhomme/xteink-passes/blob/7a5e7ac63bfa2c03c77181829109d5f568f362fa/src/lib_aztec.lua) · [T2](https://github.com/TheEnbyperor/zuegli/blob/f63a6d1363ed70ca08b17915c8650eecba794070/main/views/passes.py) · [T4](https://github.com/SeineEloquenz/fosswallet/blob/7707ba09b7137060b3afe8a2f38e1c30be5ce98c/app/src/main/java/nz/eloque/foss_wallet/model/BarCode.kt) · [S7](https://github.com/zxing-cpp/zxing-cpp) · [S8](https://github.com/KDE/kitinerary) · [S9](https://github.com/UnionInternationalCheminsdeFer/UIC-barcode) · [H1](https://github.com/Free-Ink/freeink-sdk/blob/dae6a49a6fcfa1709a090c25ed4e691e8df4316d/docs/xteink-x4c-support.md)


<a id="chapter-25"></a>

## Design a cache that fails safely

*Stages 2–4   /   Data*

Keep one trusted publisher authoritative. The reader needs immutable display assets, just enough metadata to choose one and an independently recoverable catalog.

### Step 2.4  /  Freeze a small versioned contract

In spec/bundle-v1.md define a bounded manifest and binary assets. Choose deterministic CBOR with a maintained parser, 16 KiB manifest cap, 32 items and a 4 MiB transfer cap initially. A frame is 480 × 800 or 800 × 480, one bit per pixel, row-major, most significant bit first, 1 means black. Reject other dimensions, duplicate keys and unknown critical fields before allocating.

|Record|Required data and invariant|
| --- | --- |
|Envelope|Schema, sender ID, reader ID, monotonically increasing generation, creation UTC, full snapshot in v1, file lengths, authenticated digest. No user-controlled paths.|
|Item|Opaque ID, item revision, issuer class, source kind, display policy, valid-from / until, last verified UTC, refresh deadline, zone IDs, linked leg and supported views. Unknown expiry stays unknown.|
|Asset|Opaque ID, role, size, orientation and digest. Separate itinerary text from code pixels. No account tokens, personal login state or original pass service credentials.|
|Changes|New, replace, revoke, delete and pin. Authenticate tombstones and retain the high-water mark to reject stale restores. Require explicit re-enrollment for sender reset.|

### Step 2.5  /  Implement two-slot publication

Stage encrypted assets in the inactive generation under /travel-data/ on SD. Validate lengths and authentication, close, flush and read back before writing the new catalog and commit marker. Maintain two authenticated control records with generation and checksum. Boot selects the newest complete authorized generation. FAT rename alone gives no crash guarantee.

Store revocation and generation floors separately in protected device storage. A failed transfer preserves old allowed items. An authenticated revocation immediately suppresses that item even if the remaining transfer fails. If the required state is missing, hide protected items and request repair. Remove orphans after successful recovery.

> **G2 / G4 failure suite**  
> Inject full card, removal, reset after every write stage, corrupt commit, stale card swap, reordered transfer and duplicate final ACK. Never expose a partial symbol, resurrect a deleted item or damage books. Plain SD import is restricted to public or synthetic data until private enrollment passes.


**Sources**  [B7](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/security/security.html) · [H1](https://github.com/Free-Ink/freeink-sdk/blob/dae6a49a6fcfa1709a090c25ed4e691e8df4316d/docs/xteink-x4c-support.md) · [C5](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/src/activities/Activity.h) · [A4](https://developer.android.com/privacy-and-security/keystore)


<a id="chapter-26"></a>

## A travel day without connectivity

*Stages 3–4   /   Journey*

Use the same catalog for information that matters even when no ticket can be mirrored. Make these views available before enabling any live data provider.

### Step 3.5  /  Build the offline journey deck

Start with manual entry, then add parsed booking files with a confirmation screen. Each leg has local departure and arrival zones, UTC instants, operator, service number, station or airport, terminal, carriage, seat, reservation reference visibility and linked pass. Support multiple travelers with explicit initials. Never cycle to another passenger automatically.

|View|What deserves space|Failure behavior|
| --- | --- | --- |
|Now / next|Current train or flight, platform, seat, transfer duration, destination local time and next action.|If sources disagree, show both timestamps and ask for confirmation. Never silently change airports or dates.|
|Inspection|Pinned BC100 or appropriate boarding pass, large scan area, class and minimum necessary identity.|If missing or expired, show the reason and official app. Keep the next leg accessible.|
|Arrival|Hotel name and address in Chinese and Latin script, nearest station, check-in hours and selected offline map snippet.|Offer large taxi text. No private room number on sleep screen. Validate Chinese glyphs on device.|
|Live changes|On phone, prototype DB OpenBoards for one station. Match by station, dated service and departure. Label planned versus reported times.|Check API access, quota and licensing first. Unmatched services stay scheduled. No prediction of ticket validity from a timetable.|

### Step 3.6  /  Separate time and freshness

Use UTC for storage, IANA zones for each endpoint and monotonic ticks for countdowns. The enrolled publisher supplies a trusted time on authenticated sync. Cross-check the RTC for backward jumps, reset and plausible drift. When uncertain, show stored journey facts with “Check time”, hide validity-sensitive symbols and suspend time-triggered actions.

Start with a five-minute freshness limit for live platform or gate claims and use source deadlines where shorter. Preserve scheduled values. On expiry or a received revocation, suppress the item at the first possible refresh, and never infer renewal when a source is unavailable. A static item inside its validity can display its last-check time under its policy.

> **Travel scenarios**  
> Test a delayed ICE connection, canceled segment, two similar names, a westbound date change, Europe/Berlin DST fold and gap, Asia/Shanghai local departure, overnight trains, missed updates, airline reissue and an exhausted phone. Confirm a stale gate is visibly stale.


**Sources**  [D2](https://www.bahn.de/faq/bc100-digital-internet-zug) · [D3](https://www.bahn.de/faq/deutschlandticket-bahncard100-ab-wann) · [D4](https://developers.deutschebahn.com/db-api-marketplace/apis/node/288481) · [D5](https://www.lufthansa.com/us/en/online-check-in-info) · [D6](https://developer.apple.com/documentation/walletpasses/distributing-and-updating-a-pass) · [D8](https://developers.google.com/wallet/tickets/boarding-passes/resources/rotating-barcodes) · [S8](https://github.com/KDE/kitinerary) · [H1](https://github.com/Free-Ink/freeink-sdk/blob/dae6a49a6fcfa1709a090c25ed4e691e8df4316d/docs/xteink-x4c-support.md) · [F11](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/src/FurbleTimeKeeperPolicy.cpp)


<a id="chapter-27"></a>

## Offload the travel day and reservations

*Travel   /   Interrail*

Build a read-only Interrail companion that keeps the next train, coach, seat, changes and document checklist visible. Page 55 defines the app-issued Aztec research and display path. Inspection still requires Rail Planner. An original paper Pass is the phone-independent alternative where offered.

### IR01  /  Determine the governing conditions

Record purchase or issue date. Interrail assigns version 19 from 10 September 2026, version 18 from 11 June through 9 September and directs earlier holders to support. Under v19 sections 9.4, 9.6 and 12.1, journeys must be added before boarding and stay on the Pass. Inspection covers the entire ticket and personal and journey details. Copies and screenshots are excluded. A barcode alone cannot satisfy that check.

|Task|Reader role|Phone or original document|
| --- | --- | --- |
|Plan versus activate|Display planned legs. Keep “Added to Pass” a separate, explicitly confirmed state.|Use Rail Planner online for activation, travel days and journey changes. A shared itinerary or reservation cannot activate a journey.|
|Offline inspection|Show train, date, required documents and a local action to request a Rail Planner notification.|Open the correct day and traveler in Rail Planner. Carry ID, reservations and applicable supplement proof. Use the official barcode at supported gates.|
|Stay active|Remind after 18 hours and before a long offline leg. Label the time as user-confirmed. At 24 hours show “Open Rail Planner online”.|Open Rail Planner with internet at least every 24 hours under v19. A help page still says three days. Follow the governing conditions and current 24-hour guidance.|
|Seat, sleeper or supplement|Attach itinerary metadata and preview a permitted static document. Flag print-required, app-only or unknown.|Read the issued instructions. Print when required and retain the original. A reservation is a separate entitlement.|

### IR02  /  Limit the data exchanged

Transfer trip and leg IDs, local times, service, coach and seat, document status, reminder time and a masked traveler label. Exclude activation links, passport numbers, ticket images and accounts from the standard itinerary. Use a separate isolated test profile for W38. A BLE commit and phone connectivity alone never reset the Rail Planner reminder.

> **Test**  
> Use the actual app for offline display only after an authorized test trip is ready. Fake the clock in host tests. Confirm that at 24 hours a stale reader cannot assert the pass is valid.


**Sources**  [I1](https://www.interrail.com/en/terms-conditions/interrail-pass-conditions-of-use) · [I2](https://www.interrail.com/content/dam/_new-structure/doc/terms/v19_interrail_pass_conditions_of_use.pdf) · [I3](https://www.interrail.com/en/interrail-passes/interrail-mobile-pass/getting-started) · [I4](https://www.interrail.com/en/support/already-bought-pass/mobile-pass-ticket-inspection) · [I5](https://www.interrail.com/en-int/support/already-bought-pass/do-i-need-to-be-online-to-use-the-app-s-other-features-) · [I6](https://www.interrail.com/en/interrail-passes/interrail-mobile-pass/mobile-pass-faq/do-i-need-to-be-online-to-show-my-ticket-) · [I7](https://www.interrail.com/en/book-reservations/your-reservation-is-booked)


<a id="chapter-28"></a>

## Combine BC100 and Interrail by leg

*Travel   /   Interrail integration*

For a journey from Germany, show exactly which document covers each section and where coverage changes. Flag uncertain boundaries so a missed segment is visible before departure.

### IR03  /  Add the Android import path in week 3

Add import/interrail/TripImport and a TravelCore coverage model. Try Rail Planner’s Share Trip with a synthetic route on the Pixel. Community reports describe a link for importing into another Rail Planner instance. Treat it as a snapshot. Verify a documented export before programmatic parsing. If the link is app-only, keep it on the phone and use selected reservation files or manual legs. Re-share and compare revisions after rerouting.

Zügli’s main/ticket.py recognizes UIC pass records for issuer or security provider 9901. main/views/passes.py distinguishes Global and One Country variants. Reuse classification ideas and synthetic fixtures. A parser cannot establish active travel days, update the official trip or authorize a Wallet substitute.

### IR04  /  Coverage and time rules

|Scenario|Expected behavior and acceptance test|
| --- | --- |
|Germany → Belgium on one ICE|Model separate intervals for BC100 and Interrail, joined at a verified tariff point. Aachen Süd (Gr) is a community example. Require route-specific confirmation for carrier, boundary and time. Flag gaps rather than assuming coverage from the last station.|
|Home-country allowance|For a German resident, track the actual outbound and inbound allowance displayed by Rail Planner. The usual Global Pass includes one each. Never automatically consume or claim to save a use based on GPS or a planner suggestion.|
|Direct overnight train|Under v19 use local time where traveling. A direct overnight Flexi trip can use the departure day if arrival is within overall validity. A further pass-covered train after midnight needs a second day. Warn if arrival exceeds validity.|
|Two travelers and one change|Keep each person's Pass, reservation, status and last check separate. Reroute only the selected person and invalidate confirmation for affected legs. No passenger switching on the sleep screen.|

> **IR05  /  Week 4 acceptance**  
> Replay a canceled train, missed connection, unknown crossing, zone change, daylight-saving fold, late-night transfer, failed BLE sync and a print-only reservation. The device must never activate, cancel or guarantee coverage. Rehearse a phone failure with an original paper Pass where applicable.


**Sources**  [I2](https://www.interrail.com/content/dam/_new-structure/doc/terms/v19_interrail_pass_conditions_of_use.pdf) · [I3](https://www.interrail.com/en/interrail-passes/interrail-mobile-pass/getting-started) · [I7](https://www.interrail.com/en/book-reservations/your-reservation-is-booked) · [I8](https://www.interrail.com/en/interrail-passes/what-is-interrail/travel-your-own-country) · [I9](https://community.interrail.com/interrail-passes-41/copy-of-mytrip-to-travel-partner-9113) · [I10](https://community.interrail.com/interrail-passes-41/share-trip-to-partners-device-21253) · [I11](https://community.interrail.com/interrail-passes-41/interrail-global-pass-with-bahncard-100-2646) · [T2](https://github.com/TheEnbyperor/zuegli/blob/f63a6d1363ed70ca08b17915c8650eecba794070/main/views/passes.py) · [T3](https://github.com/TheEnbyperor/zuegli/blob/f63a6d1363ed70ca08b17915c8650eecba794070/main/ticket.py)


<a id="chapter-29"></a>

## One view for all BahnBonus benefits

*Travel   /   BahnBonus*

Add a Benefits tab next to the inspection card. Show what can be used now, when it expires and which original to present. The 30% dining benefit is a reusable Platinum entitlement with a daily limit.

### BB01  /  Build a versioned benefits catalogue

|Benefit|Silver / Gold / Platinum snapshot|Action on the X4C|
| --- | --- | --- |
|Free drinks|8 / 12 / 12 per status period. DB includes the full beverage range.|Show estimated remaining and expiry. Offer “Open free drinks on phone”. Record confirmed use once.|
|Dining discount|Platinum only, 30% across the onboard range, up to four uses per day.|Track a daily allowance separately from drinks. Show possible savings for an entered order. Never pre-activate a code.|
|DB Lounge|Silver gets eight day passes. Gold and Platinum have standard access with qualifying travel. Platinum adds Premium.|Check ticket, passenger and lounge section. Keep BC100 first-class access independent of status.|
|Seating|Gold and Platinum share access to the status seating area as available. Platinum also has special reservation inventory.|Show eligibility, class and coach when known. A status seat is not a reservation. The companion needs independent eligibility.|
|Companion travel|Platinum includes two first-class companion return-trip benefits for one person.|Track each offer, booking deadline and issued outbound / return ticket. Keep separate from points-funded rewards.|
|Service and partners|All three tiers include 30 Call a Bike minutes per trip, priority service at selected travel centers, status support and partner offers.|Offer phone actions, activation reminder and expiry. Never unlock a bike or submit a booking from a navigation key.|
|Status protection|Platinum offers Silver fallback if no tier is otherwise retained under the published rule.|Show a renewal reminder. Wait for DB confirmation before assigning next period benefits.|

### Model the status period, not the calendar year

Store issuer-reported tier, start, end, last check, reward points, status points and optional per-benefit counts separately. A status period normally lasts 12 months. Upgrades can end prior benefits immediately. Replace the old allowance set rather than adding the new allocation to unused counts. Never assume the holder’s current tier, allowance or BC100 class.

> **Source of truth**  
> The official BahnBonus app provides the status proofs, scan codes and partner actions. Initial release supports private manual snapshots and permitted exports. No live personal balance or third-party redemption API was verified.


**Sources**  [N1](https://www.bahn.de/service/bahnbonus/status-level) · [N2](https://www.bahn.de/faq/pk/service/bahnbonus/statusvorteile) · [N3](https://www.bahn.de/service/bahnbonus/status-level/platin) · [N4](https://www.bahn.de/service/bahnbonus/bahnbonus-bordgastronomie) · [N5](https://www.bahn.de/service/zug/db-lounge) · [N6](https://www.bahn.de/service/mobile/bahnbonus-app)


<a id="chapter-30"></a>

## Make a dining order easy to prepare

*Travel   /   Onboard service*

The first action after inspection should be useful in the train. Display the available options, then let the passenger present the correct app at checkout. Keep spending and redemption deliberate.

### BB02  /  Compare a free drink with the 30% benefit

From Benefits → Bordgastronomie choose drink, discount, value voucher or collect points. Show the local count, its source time and where to find the corresponding control in the phone app. Do not promise stacking. For a €16 order with a €4 drink, a valid 30% discount saves €4.80 compared with €4 for the drink alone. The break-even order value is drink price divided by 0.30. Compare only options eligible for that purchase.

|Checkout step|How and where to implement|
| --- | --- |
|Prepare|Android benefits/BahnBonusCatalog imports a manual or authorized snapshot. Compute estimates in integer cents. X4C BenefitsActivity shows the selected option, expiry and remaining estimate.|
|Show proof|Send a non-sensitive OPEN_PROVIDER request only on explicit press. Android offers a user-tapped notification to launch the installed BahnBonus app. If no verified deep link exists, show concise menu guidance. Offline, the reader still displays instructions.|
|Collect points|Show “Scan before payment” for the app's points QR. DB credits reward points on the amount actually paid after vouchers, rounding up to the next euro. Catering earns no status points. Confirmation may lag.|
|Reconcile|States are available, requested, outcome unknown, confirmed, reversed and expired. A view, tap or successful BLE write cannot prove use. Keep an estimate until the user or an authorized source confirms. Never retry redemption automatically.|

### BB03  /  Keep the €5 dining reward separate

DB also advertises a €5 catering voucher for 250 reward points. Track issue date, value, expiry, allowed channel and redemption separately. It is not a Platinum discount or a drink entitlement. Show the live catalogue before any conversion, as offers can change. Keep vouchers and purchase actions off the sleep screen.

> **Tests**  
> Load a 3-of-4 day, interrupted checkout, duplicate acknowledgment, app unavailable, drink-only purchase, €0 amount paid and a tier upgrade at midnight. A fifth local request warns and offers an account recheck. An unknown daily reset timezone requires an app check.


**Sources**  [N1](https://www.bahn.de/service/bahnbonus/status-level) · [N2](https://www.bahn.de/faq/pk/service/bahnbonus/statusvorteile) · [N3](https://www.bahn.de/service/bahnbonus/status-level/platin) · [N4](https://www.bahn.de/service/bahnbonus/bahnbonus-bordgastronomie) · [N6](https://www.bahn.de/service/mobile/bahnbonus-app) · [N9](https://bahnbonus-praemienwelt.de/) · [N14](https://play.google.com/store/apps/details?id=com.deutschebahn.bahnbonus)


<a id="chapter-31"></a>

## Which proof should I show at the door?

*Travel   /   Lounge*

Choose the simplest qualifying route for the person, date and lounge area. A BC100 first-class holder may qualify independently of BahnBonus. A second-class BC100 alone does not grant that same entitlement.

### BB04  /  Calculate a checklist per person

|Candidate route|Evidence to have ready|Guest and exception handling|
| --- | --- | --- |
|First-class BC100|Qualifying original BC100. DB lists this route for Comfort and Premium areas.|One accompanying person can join in Comfort with a qualifying same-day DB long-distance ticket. Do not assume Premium guest entry.|
|Silver day pass|Use the BahnBonus app and a qualifying same-day DB long-distance ticket. Confirm activation only when entering.|Once redeemed, reuse that day across participating lounges. Count the day once. A qualified guest can accompany the holder in Comfort.|
|Gold or Platinum|Show the BahnBonus app code with the qualifying same-day ticket. Gold gives Comfort. Platinum includes Premium where offered.|Check guest’s own ticket separately. An app scan may verify linked travel automatically. Keep the official travel proof available for a manual check.|
|First-class Flexpreis|Show the qualifying long-distance Flexpreis ticket. Check DB’s tariff and local transport-area exclusions.|No automatic guest entitlement inferred from a single fare. Show station-specific facilities and any special restrictions.|
|Interrail, partner or unclear fare|Display “Check with reception” until current acceptance and the relevant service are established.|A seat reservation, discount voucher or Deutschlandticket alone cannot establish DB long-distance eligibility.|

### BB05  /  Make it useful before arrival

Cache the station directory separately from entitlements. Store entrance directions, hours by day, temporary notices, Premium availability, source link and freshness. Match a station by ID and allow a manual override. Use local time. If today’s hours are uncertain, mark them unverified. Do not expose travel records or lounge credentials on the sleep screen.

### Acceptance tests

Test Berlin with two travelers, Hamburg with only one Premium-eligible guest in the party, a closed lounge, two Silver visits the same day, missed automatic ticket match and an unlinked BC100. Distinguish “likely eligible”, “check ticket” and “confirmed at door”. A failed scan never decrements a day pass by itself.

> **Priority**  
> When a confirmed first-class BC100 route already qualifies, suggest it before consuming a limited Silver day pass. Do not automatically activate or deduct any benefit.


**Sources**  [N1](https://www.bahn.de/service/bahnbonus/status-level) · [N2](https://www.bahn.de/faq/pk/service/bahnbonus/statusvorteile) · [N3](https://www.bahn.de/service/bahnbonus/status-level/platin) · [N5](https://www.bahn.de/service/zug/db-lounge) · [R8](https://www.bahn.de/angebot/bahncard/vorteile/digitalebahncard100)


<a id="chapter-32"></a>

## Keep coupons, points and tickets distinct

*Travel   /   Rewards and vouchers*

A voucher can be an offer, a payment instrument, a booking right or an already-issued ticket. The same artwork and barcode format can represent different rights.

### BB06  /  Add a typed voucher inbox

|Type|Fields and handling|
| --- | --- |
|Promotion or eCoupon|Capture campaign, minimum spend, allowed fares, travel window, booking deadline, holder and redemption channel. DB marketing codes commonly have 16 characters. Confirm terms on the source offer.|
|Stored value|Gift, cancellation, goodwill, passenger-rights and residual vouchers often use seven characters. Keep codes phone-private by default. Track cents and issue a linked residual record only when DB actually supplies it. Do not infer redeemability from length.|
|Travel reward|Track standard, companion, international and Flex variants, travel class, reservation and upgrade offers. Reward pricing can vary by connection, date and demand. Verify at booking. The issued ticket has a new ID and its own rules.|
|Other rewards|Catalogue physical products, partner deals, donations, service offers and temporary campaigns. Show terms, eligibility and expiry. Open the provider for ordering or exchange.|
|Airline and hotel|Miles & More eVoucher availability and upgrade reminders, Lufthansa lounge documents, ALL Accor welcome-drink reminders. Link to the respective stay or flight and original app. Do not count consecutive stays as separate welcome drinks automatically.|

### BB07  /  Implement a generic provider interface

Add Android benefits/Provider with importSnapshot, listOffers, describeRequirement and openOfficialAction. Model entitlement, issued asset, evidence and redemption as separate records. Use a random ID for deduplication plus provider, holder, status period and source revision. Keep valuable codes, passwords and token-bearing URLs out of reader logs and notifications.

The historical robbi5/bahnbonus project is useful for understanding older account models. Its documentation does not establish a current supported API. Begin with explicit user input, selected files and issuer-supported sharing. Enable automated refresh only once an authorized feed and revocation path are proven.

> **Tests**  
> Import the same gift twice, cancel a partially paid journey, receive a residual voucher, upgrade status, book a companion return, and replace a reward ticket. Require no double counting or redemption. Test local reminders 30, 7 and 1 day before expiry, adjustable by item.


**Sources**  [N6](https://www.bahn.de/service/mobile/bahnbonus-app) · [N7](https://www.bahn.de/service/bahnbonus/bahnbonus-freifahrtpraemien) · [N8](https://www.bahn.de/service/gutscheine/gutscheine-einloesen) · [N9](https://bahnbonus-praemienwelt.de/) · [N10](https://github.com/robbi5/bahnbonus) · [N11](https://www.lufthansa.com/de/de/admission-rules.html) · [N12](https://www.miles-and-more.com/it/en/program/status-benefits/evoucher.html) · [N13](https://all.accor.com/a/en/loyalty-program/legal/terms-and-conditions.html)


<a id="chapter-33"></a>

## Start with 40C3, then generalize

*Travel   /   Events*

40C3 supports Passbook and display on a mobile device of the holder’s choice. That makes it a strong candidate for testing a permitted static pass. The event has not confirmed this particular e-paper device.

### EV01  /  Congress admission and companion cards

Model the voucher that lets someone buy a ticket separately from a confirmation, issued ticket and wristband. Wait for the official ticket download. Import the .pkpass on the phone, preview the admission symbol and use an explicit reveal on the X4C. The entry credential may be usable by whoever has it. Do not display it while asleep or include it in shared itineraries.

40C3 asks users to turn up screen brightness. The Classic has no frontlight. Test first with a synthetic pass under venue-like lighting. Keep a working phone or authorized print ready. After wristband collection archive the scan action and prioritize rooms, selected talks, meeting points, return train and hotel directions. FOSDEM 2027 needs no registration, so use an agenda-only card instead.

|Provider or format|Reader decision|
| --- | --- |
|Organizer-issued static PDF, Passbook or pretix|Honor event-specific presentation rules. Allow a short reveal when permitted. Assume the unique entry secret has value even if it encodes no name or booking details. Keep order links private.|
|EVENTIM.Pass|Official app only. A screenshot is insufficient. Remind the holder to load tickets in the app before losing connectivity. Keep any local transport Kombiticket separate.|
|Ticketmaster Mobile Entry|Send to the authorized app or supported wallet. Its moving-line tickets refresh every 15 seconds. Do not snapshot or cache them. Confirm event-specific delivery rules.|
|Google Wallet / contactless|Issuer-approved static credentials with a separate supported source can be evaluated. Rotating, animated, NFC-only and device-bound methods stay on the phone or supported wearable.|
|Other tickets|Use the same rules for exhibitions, museums, cinema, festivals, ferries, parking, coat checks and merchandise. Model timed entry, re-entry and pickup separately.|

> **No ticket required**  
> An event can still have paid workshops, travel, cloakroom or meal rights. Give each its own item and acceptance rule. Admission to a free event never implies these have been booked.


**Sources**  [E1](https://events.ccc.de/congress/2026/infos/tickets/) · [E2](https://fosdem.org/2027/faq/) · [E3](https://docs.pretix.eu/guides/ticket-secrets/) · [E5](https://www.eventim.de/faq/de_de/category/eventimpass/subcategory/eventimpass/wie-kann-ich-meine-eventim-pass-tickets-abrufen/) · [E6](https://www.eventim.de/campaign/pass/) · [E7](https://www.eventim.de/campaign/kombiticket/) · [E8](https://help.ticketmaster.de/hc/en-us/articles/36699925029521-Can-I-print-my-mobile-ticket-and-take-the-paper-ticket-to-get-in) · [E9](https://help.ticketmaster.com/hc/en-us/articles/26584309038353-Why-do-my-tickets-have-a-moving-barcode) · [E10](https://developers.google.com/wallet/tickets/events/use-cases/redemption-methods) · [E11](https://developers.google.com/wallet/tickets/events/resources/rotating-barcodes) · [H1](https://github.com/Free-Ink/freeink-sdk/blob/dae6a49a6fcfa1709a090c25ed4e691e8df4316d/docs/xteink-x4c-support.md)


<a id="chapter-34"></a>

## Protect single-use tickets at the gate

*Travel   /   Admission workflow*

Arrival, presentation and admission are three separate events. The reader can predict an arrival and show an eligible symbol. Only the issuer or a user confirmation establishes the outcome.

### EV02  /  Implement the event model

In Android import/event/ normalize ticket packages and permitted documents into event, occurrence, venue, ticket, add-on and transport records. Keep one stable opaque ID per attendee and right. Store doors, local start, time slot, entrance, section, row, seat, ID policy, scanning rule, re-entry, original source, transfer state and last-checked time. Never use public names as the unique key.

In TravelCore introduce EventPolicy and AdmissionState. Represent pending issue, available, revealed, outcome unknown, entered, transferred, canceled, replaced and expired. A corrected seat changes the record revision. A replacement ticket retires the old asset. Protect against a late sync reintroducing a transferred code.

### EV03  /  On-device flow

1. Open Today → Event. Display local doors, venue, entrance, itinerary and last check. Choose the correct person and ticket. Keep the two travelers’ admissions independent even when one person holds the booking.

2. Hold Confirm to reveal a permitted static ticket for 45 seconds. Lock orientation and suppress overlays, screenshots, quick-resume caching and automatic paging. Back immediately clears. Provide an explicit extension for a slow queue. Block capture of the next ticket by requiring a new press for each reveal.

3. Ask whether entry succeeded. On rejection or uncertainty retain the original-app action and support details. Never start a second redemption automatically. If re-entry is explicitly supported, preserve its own rule. Otherwise archive upon confirmed use.

### EV04  /  Integration tests

Use synthetic pretix-style fixtures and, if available, an organizer-authorized test event. Verify a reader can show a valid static test asset and that a real check-in service determines whether a repeated entry is allowed. No production organizer credentials or API keys belong on the reader.

> **Release tests**  
> Run two tickets on one order, delayed delivery, seat change, canceled performance, transfer during a reveal, invalidated old file, multiple entrances, timed museum entry, separate transit ticket, merchandise collection and failed phone launch. Confirm no valuable symbol reaches the sleep screen.


**Sources**  [E1](https://events.ccc.de/congress/2026/infos/tickets/) · [E3](https://docs.pretix.eu/guides/ticket-secrets/) · [E4](https://docs.pretix.eu/dev/api/resources/checkin.html) · [E5](https://www.eventim.de/faq/de_de/category/eventimpass/subcategory/eventimpass/wie-kann-ich-meine-eventim-pass-tickets-abrufen/) · [E6](https://www.eventim.de/campaign/pass/) · [E7](https://www.eventim.de/campaign/kombiticket/) · [E8](https://help.ticketmaster.de/hc/en-us/articles/36699925029521-Can-I-print-my-mobile-ticket-and-take-the-paper-ticket-to-get-in) · [E9](https://help.ticketmaster.com/hc/en-us/articles/26584309038353-Why-do-my-tickets-have-a-moving-barcode) · [E10](https://developers.google.com/wallet/tickets/events/use-cases/redemption-methods) · [D6](https://developer.apple.com/documentation/walletpasses/distributing-and-updating-a-pass)


<a id="chapter-35"></a>

## Get to the gate without the phone

*Travel   /   Lufthansa*

Prefer an issuer-produced printable boarding pass and an optional X4C view. A printout or airport-issued original provides the strongest battery-independent route. A booking confirmation cannot authorize boarding.

### LH01  /  Prepare the trip on a computer

Use the operating carrier’s check-in channel and the timing shown for the actual booking. Lufthansa advertises online check-in from 30 hours before departure and eligible automatic check-in around 23 hours before. Check eligibility, Travel ID, route, codeshare and document checks. Do not schedule a blind login or an automatic seat change.

Save the issued print file or permitted pass from the airline. A direct download is preferable to a message containing a sign-in link. A traveler can select an email file or attachment locally. No mailbox password, Travel ID session, confirmation link or document scan belongs on the reader. If an airport issues only a check-in confirmation, show “Collect boarding pass at counter”.

### LH02  /  Import and classify each segment

|Input|Reuse and output|
| --- | --- |
|PDF, .pkpass, .eml or itinerary|Use KDE KItinerary in a desktop worker for supported inputs. Compare sanitized output against its Lufthansa fixture. Keep a verified static pass separate from extracted facts. Validate the pass package and issuer before trusting updates.|
|Boarding credential|Use ZXing-C++ to classify and decode where supported. Preserve exact original symbology, raw bytes and leading spaces. A parsed IATA boarding record cannot prove authorization. Require a permitted presentation route and explicit short reveal.|
|Rail feeder|For Express Rail store separate train and flight credentials. The train boarding pass is the rail ticket. Lufthansa specifies check-in at least 15 minutes before train departure. Check +City on the actual pass. Keep Rail&Fly and BC100 as separate products.|
|Group and reissue|Index by traveler, operating carrier, flight or train, origin and local travel date. Mask booking references. Keep distinct cabins and seats. A schedule or seat change triggers review. Only an authoritative replacement invalidates the previous revision as superseded.|

> **Bench test**  
> Two passengers, different cabins, feeder train, codeshare, overnight departure and one reissued seat. Confirm no cross-passenger replacement. A static image is an experimental convenience on this hardware. Bring the official original and identity documents.


**Sources**  [AER1](https://www.lufthansa.com/de/de/online-check-in-info) · [AER2](https://www.lufthansa.com/de/de/automatic-check-in) · [AER10](https://github.com/KDE/kitinerary/blob/master/autotests/pkpassdata/lufthansa.json) · [AER11](https://www.lufthansa.com/no/en/lufthansa-express) · [AER12](https://www.lufthansa.com/fr/en/lufthansa-express-rail) · [AER13](https://www.lufthansa.com/qa/en/prepare-for-your-trip/getting-to-and-from-the-airport/lufthansa-express-rail-briefing) · [S7](https://github.com/zxing-cpp/zxing-cpp) · [S8](https://github.com/KDE/kitinerary) · [T4](https://github.com/SeineEloquenz/fosswallet/blob/7707ba09b7137060b3afe8a2f38e1c30be5ce98c/app/src/main/java/nz/eloque/foss_wallet/model/BarCode.kt) · [D6](https://developer.apple.com/documentation/walletpasses/distributing-and-updating-a-pass)


<a id="chapter-36"></a>

## Separate live flight facts from private actions

*Travel   /   Lufthansa*

Use the official app for account actions when available. Put useful, time-stamped facts on the reader independently. Phone-free operation must survive a lack of API credentials, a canceled flight and an airport Wi-Fi login wall.

|Capability|Implementation|Without a phone|
| --- | --- | --- |
|Flight status, terminal and gate|Optional service adapter for the Lufthansa Operations API. Keep application credentials on a server. Match carrier, number, origin, destination and local departure date. Distinguish estimated, scheduled and actual times.|Cache last good observation. Mark live fields stale after five minutes by default. Local airport displays and staff are the fallback. No screen-based boarding guarantee.|
|Travel ID, booking changes, seat, check-in|Use official web workflows or approved partner links. Developer documentation separates partner check-in links from general operational data. No supported universal personal boarding-pass export was established.|Use a laptop before departure or visit the operating carrier’s counter. Never present a status response as an issued ticket.|
|Bag receipt and baggage belt|Import an explicitly selected baggage receipt email or entry. Show masked tag number and arrival terminal. Bag loading and belt messages normally arrive through airline services.|Keep the physical claim receipt. Check airport signage or baggage service. The X4C is not an electronic baggage tag or tracker.|
|Miles & More and lounges|Track tier expiry, upgrades, lounge type and guest requirements per itinerary. Require correct status proof and boarding pass. A documented Apple Wallet route does not establish a generic export.|Pack an accepted physical service card where available. Test synced watch passes before departure. Some Google Wallet passes require the phone. Check with reception when uncertain.|

### LH03  /  Build and test a provider adapter

Implement LocalFlightSource first. Add LufthansaStatusSource only with valid access and caching rights. Store no passenger data in its request. Use bounded timeouts, respect rate limits and honor the provider’s cache rules. Display “Check airport” for missing, conflicting or canceled data. A reroute may require a new pass.

> **Acceptance**  
> Mock absent access, 401, 429, empty gate, duplicate codeshare, diversion, baggage receipt after phone shutdown, DST change and offline arrival. Expire live claims independently of tickets. Never log PNR, ticket number, full bag tag, names or pass payload.


**Sources**  [AER3](https://www.lufthansa.com/by/en/digital-travel-companion) · [AER4](https://www.lufthansa.com/al/de/digitale-gepaeckservices) · [AER5](https://developer.lufthansa.com/docs/read/api_details/operations/Flight_Status) · [AER6](https://developer.lufthansa.com/docs/read/api_details/operations/Flight_Status_Response) · [AER7](https://developer.lufthansa.com/docs/read/api_partner/customer_deeplinks/Checkin_Deeplinks) · [AER8](https://www.miles-and-more.com/de/de/general-information/help-and-contact/help/adding-card-to-apple-wallet.html) · [AER9](https://www.lufthansa.com/de/de/electronic-bag-tags) · [AER11](https://www.lufthansa.com/no/en/lufthansa-express) · [N11](https://www.lufthansa.com/de/de/admission-rules.html) · [N12](https://www.miles-and-more.com/it/en/program/status-benefits/evoucher.html) · [Y23](https://support.google.com/wallet/answer/14260807?hl=en)


<a id="chapter-37"></a>

## Reuse the ebook stack already on the reader

*Books   /   Library design*

The primary path is Jellyfin Books through its OPDS plugin to CrossPoint. Moonfin is another client of the library. Keep Calibre as a proven fallback for server compatibility, conversion and independent delivery.

### BK01  /  Prove the shortest path

In Jellyfin, create a Books library from a read-only mount of a small, authorized test collection. Include one EPUB 2, one EPUB 3 with images and a non-ASCII title. Verify the server version and OPDS plugin compatibility. Install the matching release, restart if required and test the base path ending in /opds with a dedicated low-privilege library user. Do not place credentials in the URL or logs.

In CrossPoint open Settings → Connectivity → OPDS Servers. Add the full base path, display name and dedicated credentials only after transport verification. Open OPDS Browser from Home or File Transfer, browse, search and download. Close Wi-Fi, restart the reader and reopen with both server and phone off. CrossPoint supports multiple saved catalogs and HTTP Basic authentication. Keep this inside verified TLS for credentials.

|Component|Role and reuse decision|
| --- | --- |
|Jellyfin + OPDS|Reuse Books metadata, catalog, genres, recent and favorite routes where exposed. J2 contains the Basic challenge and authorization paths. Verify actual links, download permission and isolation with a second restricted user.|
|Moonfin|Use its real EPUB reader, offline views and server progress where supported. It remains a sibling client. No need for a running Moonfin process to read on the X4C. Test the actual server backend separately from Silo.|
|Calibre|Start calibre-server with the selected library on an isolated test host. Use /opds and Basic authentication over verified TLS. Alternatively use the CrossPoint Calibre plugin with the reader in Calibre Wireless mode.|
|Direct transfer|USB or SD remains the most dependable air-gapped route. Copy a verified DRM-free EPUB. Keep locally saved copies after Wi-Fi or server removal. No account is necessary to read them.|

> **Decision gate**  
> If the Jellyfin plugin is incompatible, keep Jellyfin for Moonfin and expose the same authorized shelf via Calibre or a separate catalog. Do not write a second EPUB renderer or make a new server mandatory.


**Sources**  [J1](https://github.com/jellyfin/jellyfin-plugin-opds) · [J2](https://github.com/jellyfin/jellyfin-plugin-opds/blob/423b19ae5041c577c1fcf7f594ecb67723dd9dcf/Jellyfin.Plugin.Opds/OpdsApi.cs) · [J3](https://github.com/jellyfin/jellyfin/blob/c8635f98cac37ff11f35db4792d554e54716acd2/MediaBrowser.Providers/Books/OpenPackagingFormat/EpubProvider.cs) · [J4](https://github.com/Moonfin-Client/Moonfin-Core/blob/8e42e9cefa152ec41ce1217ea44daf70d005194d/README.md) · [J5](https://github.com/Moonfin-Client/Moonfin-Core/blob/8e42e9cefa152ec41ce1217ea44daf70d005194d/lib/ui/screens/playback/book_reader_screen.dart) · [J9](https://manual.calibre-ebook.com/generated/en/calibre-server.html) · [J10](https://github.com/crosspoint-reader/calibre-plugins) · [C1](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/README.md) · [C11](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/USER_GUIDE.md) · [C12](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/src/network/OpdsHttpTransport.cpp) · [C13](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/src/network/HttpDownloader.cpp)


<a id="chapter-38"></a>

## Connect the *arr stack behind the catalog

*Books   /   Automation*

Use an optional request and organization layer on the home server. The device sees only a shelf and download links. “Art suites” is interpreted here as *arr-style media managers.

|Priority|Candidate and boundary|Acceptance and fallback|
| --- | --- | --- |
|1 • existing library|Expose the current Jellyfin Books or Calibre library first. Keep its file identifiers stable. Use one metadata writer and read-only views for consumers.|Prove catalog browse, download, reboot, resume and deletion policy before adding another service.|
|2 • requests|Shelfmark is a candidate for book discovery and user requests. Route authorized material into a staging directory. Review duplicate checks before publishing.|A request is not a readable book. Show pending on the publisher until the file validates. Avoid a dependency on an unattended download service.|
|3 • organization|Evaluate Chaptarr as a Readarr-derived manager for books and audiobooks. Readarr announces retirement. Keep an existing working instance isolated until migration is tested.|Validate metadata coverage, language and edition matching. Dry-run against a disposable copy. Never let multiple tools rename the same library tree.|
|4 • specialist catalog|BookLore’s upstream points to BookOrbit. Evaluate BookOrbit and Grimmory independently for OPDS and progress needs. Check selected release, license and data migration before deploying.|Only introduce a second server when it fixes a measured gap. Retest auth, shelf isolation and progress against the live version.|

### BK02  /  Publish a small travel shelf

Use staging → verify → publish → rescan. Keep untrusted imports outside the live catalog until size, archive, MIME, readability and rights checks pass. Normalize only user-authorized DRM-free files. Prefer EPUB. CrossPoint also lists XTC, XTCH, TXT and BMP. A Jellyfin or Moonfin format listing does not imply matching X4C support. Leave complex PDFs and comics on a capable client unless a tested conversion works.

### BK03  /  Optional unattended preparation

A server job can prepare a selected travel shelf from an allowlist or OPDS favorites. The reader explicitly pulls over trusted Wi-Fi while awake. Compare content digest and edition, ensure free space, write a temporary file then verify and publish. Never remove an unread local copy solely because a server item disappears. Exclude all private travel documents from media scans.

> **Tests**  
> Duplicate title, revised edition, malformed ZIP, partial download, no cover, Chinese title, library offline and revoked catalog user. The old book and its bookmarks must survive every rejected update.


**Sources**  [J1](https://github.com/jellyfin/jellyfin-plugin-opds) · [J6](https://github.com/Readarr/Readarr/blob/develop/README.md) · [J7](https://github.com/Chaptarr/chaptarr) · [J8](https://github.com/calibrain/shelfmark) · [J9](https://manual.calibre-ebook.com/generated/en/calibre-server.html) · [J10](https://github.com/crosspoint-reader/calibre-plugins) · [J11](https://github.com/booklore-app/booklore) · [J12](https://github.com/bookorbit/bookorbit-site/blob/main/src/content/docs/opds.md) · [J13](https://github.com/grimmory-tools/grimmory) · [C1](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/README.md) · [C11](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/USER_GUIDE.md)


<a id="chapter-39"></a>

## Do not overwrite a reading position

*Books   /   Progress*

CrossPoint already supports KOReader-compatible progress. Moonfin stores EPUB location information and conditionally reports progress to a server. Protocol and position equivalence still need proof.

### BK04  /  Preserve local progress first

Use src/sync/SyncEngine.h and the existing CrossPoint sync settings. Start in an ask-before-overwrite mode during integration testing. A successful OPDS download alone should never mark a book finished or clear an older position. Pin exact book bytes and record the edition as well as an internal file ID.

### BK05  /  Verify whether any adapter is needed

Inspect Moonfin’s book_reader_screen.dart for the EPUB CFI, position fraction and server feature checks. Compare with the actual Jellyfin item’s returned progress on a synthetic test book. Save at chapter 3, open it in a second Moonfin session, then ask what the server actually persisted. Record whether the specific build preserves a locator, approximate percent or only completion.

|Observation|Action for CrossPoint|
| --- | --- |
|Exact same EPUB and verified locator mapping|Build a read-only proof converting one known position to a chapter plus local anchor. Check the same paragraph on both clients after a font and orientation change. Do not silently write either server.|
|Only percentage available|Display “Approximate progress”. Offer a one-time suggested jump with preview and Undo. Keep bookmarks local. Do not equate server ticks with pages.|
|Different edition, conflicting edits or shared account|Show two labeled positions. Require a choice and retain history. Never use largest percentage as an automatic winner because rereading is valid.|
|Missing capability or unreachable server|Continue local reading. Leave cross-client sync off and use existing KOSync only where proven.|

### Security and integrity tests

Test wrong host, untrusted certificate, expired certificate, clock rollback, HTTP downgrade and cross-origin acquisition links. Confirm secrets are absent from redirect targets and logs. A server outage must not delay exit from a book or overwrite a trip. Preserve the existing reader baseline and keep Wi-Fi off during camera operation.

> **Promotion rule**  
> No unverified bidirectional progress bridge in the initial release. Add writes only after a round-trip test across the same edition with conflicting offline edits preserves both positions and survives interrupted sync.


**Sources**  [C11](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/USER_GUIDE.md) · [C12](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/src/network/OpdsHttpTransport.cpp) · [C13](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/src/network/HttpDownloader.cpp) · [C14](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/src/sync/SyncRequest.cpp) · [C15](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/src/sync/SyncEngine.h) · [J2](https://github.com/jellyfin/jellyfin-plugin-opds/blob/423b19ae5041c577c1fcf7f594ecb67723dd9dcf/Jellyfin.Plugin.Opds/OpdsApi.cs) · [J4](https://github.com/Moonfin-Client/Moonfin-Core/blob/8e42e9cefa152ec41ce1217ea44daf70d005194d/README.md) · [J5](https://github.com/Moonfin-Client/Moonfin-Core/blob/8e42e9cefa152ec41ce1217ea44daf70d005194d/lib/ui/screens/playback/book_reader_screen.dart)


<a id="chapter-40"></a>

## Prove the BLE role before designing around it

*Stages 1 and 4   /   Radio*

CrossPoint uses a BLE central for page turners. The reviewed build disables peripheral and broadcaster roles. Furble companion service behavior cannot simply be turned on in that build.

### Step 1.3  /  Run a two-direction experiment

Compile the baseline and a separate x4c-companion experiment. Inspect the final defines, generated configuration, link map, largest available internal allocation, free heap during a book render and measured connection capacity. The tuned SDK settings and the x4c base environment differ. Verify effective MTU and link count on the actual binary.

|Direction|Implementation and acceptance|Decision|
| --- | --- | --- |
|A • host central|Allow advertising and peripheral roles consistently in the experimental build. X4C exposes a dedicated service only within an explicit sync window. Android or a laptop scans and connects.|Preferred for reconnects. Require both the original central role and new service to function sequentially without leaks.|
|B • X4C central|Check Android advertiser capability, create an app GATT server, advertise a service in a foreground session and let the reader discover it.|Fallback if A breaks the firmware budget. Test process kill and screen-off. Mark foreground-only unless proven.|
|C • no BLE|Pass a validated encrypted bundle via microSD or USB mass storage. Make the host eject before device verification.|First independent path. Remains a diagnostic and recovery option.|

### Step 4.1  /  Enforce one radio owner

RadioLease states are OFF, PAGE_TURNER, SYNC, CAMERA_BRIDGE, CAMERA_DIRECT and MAINTENANCE. A transition requests orderly disconnect, waits for completion with a deadline, clears callbacks and increments the session ID. Busy owners reject conflicting operations. Do not silently drop an active camera or interrupt an exposure. Resume a page turner only by prior policy.

Use at most 20 seconds to find a peer manually. Page 57 defines all deadlines. Never start Wi-Fi as a consequence of a BLE failure. Do not promise inbound BLE during deep sleep. Benchmark Furble's 100 ms fast and 1022.5 ms slow advertising intervals separately.

> **G1 experiment**  
> Run 30 cold connects each way, at least 100 radio-owner switches, minimum MTU and a larger negotiated MTU. Log time, bytes, energy and heap trend. Require clean teardown, no accidental shutter and reliable page-turner recovery.


**Sources**  [C2](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/platformio.ini) · [A1](https://developer.android.com/develop/connectivity/bluetooth/ble/background) · [A2](https://developer.android.com/develop/connectivity/bluetooth/bt-permissions) · [A3](https://developer.android.com/reference/android/bluetooth/BluetoothManager) · [A5](https://github.com/h2zero/NimBLE-Arduino) · [A6](https://github.com/h2zero/esp-nimble-cpp) · [B5](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/system/sleep_modes.html) · [F4](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/docs/companion.md)


<a id="chapter-41"></a>

## Make updates resumable and visible

*Stage 4   /   Sync*

Display the last usable item immediately. Let the user know when a new one has actually committed. A failed transfer must never replace a good frame with an empty screen.

### Step 4.2  /  Enroll one active publisher

On Android request the necessary Nearby Devices permissions in context. Keep location optional and separate. Open pairing by physical action for a short window. Require authenticated LE Secure Connections with numeric comparison confirmed on both displays. Check actual stack support and bond identity across address changes. If authentication fails, disable private BLE. Enforce both layers on page 56.

Use Android Keystore for non-exportable phone keys where supported. Select an established authenticated session and storage library. Bind messages to peer, protocol version, generation and item. Use library-managed nonces and record replay state. Keep reader keys off removable storage. Document limitations of a reader without verified protected key storage before enabling sensitive assets.

### Step 4.3  /  Write spec/link-v1.md and implement a fake peer first

|Phase|Sender and receiver behavior|
| --- | --- |
|HELLO → PLAN|Exchange version range, identity, generation, free space and max frame. Reject incompatible major versions. Request only changed objects.|
|BEGIN → DATA|Validate authenticated manifest and caps. Send item ID, offset and bounded data. Use compact framing or fragments that work with 20-byte ATT values at MTU 23. Limit queued writes.|
|ACK → RESUME|Acknowledge durable contiguous offsets, throttle on low buffers and retry a bounded number of times. Resume only if peer and manifest digest match. Otherwise discard staging.|
|VERIFY → COMMIT|Verify sizes and authentication. Publish the new generation, then acknowledge its ID. Repeated commit is idempotent. Query status after a lost response.|

### Step 4.4  /  Add automation only after manual sync

Qualify an explicit foreground transfer on a computer and the Pixel. Then evaluate CompanionDeviceService or filtered PendingIntent detection subject to Android limits. Use scheduled work to prepare updates, never to promise a precise BLE delivery time. Show last successful commit, pending count and actionable errors on both devices.

> **G4 tests**  
> Deny permissions, force-stop Android, enable battery saver, rotate BLE addresses, remove bonds, use the wrong phone and interrupt at every phase. Target p95 ≤10 seconds for one 48 kB update on the chosen phone in foreground. Report actual results for MTU 23 separately.


**Sources**  [A1](https://developer.android.com/develop/connectivity/bluetooth/ble/background) · [A2](https://developer.android.com/develop/connectivity/bluetooth/bt-permissions) · [A3](https://developer.android.com/reference/android/bluetooth/BluetoothManager) · [A4](https://developer.android.com/privacy-and-security/keystore) · [B7](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/security/security.html) · [F4](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/docs/companion.md) · [F12](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/src/FurbleCompanion.cpp)


<a id="chapter-42"></a>

## Refactor Furble once and keep both targets

*Camera   /   Shared code*

Leave the existing fork in charge of protocol behavior. Add a portable target inside it, consume it at a pinned commit from CrossPoint, and keep an unchanged Furble build green throughout. A new compatibility layer is justified only by a demonstrated dependency.

### RF01  /  First commit is a characterization test

Three original C++17 programs were built and executed against the pinned source files in this research. CameraListProtocol passed the saved-camera index tests, FujifilmProtocol passed its protocol tests and AdvertisementProtocol passed the Sony advertisement tests. These runs used no BLE device. The result establishes a portable subset, not camera support. The kit contains a repeatable compiler script and source checksums.

### RF02  /  Narrow the export before moving files

Create a CMake interface and source list that exports only those three existing translation units and their headers from lib/furble/protocol. Use that list in the Furble host suite and a CrossPoint adapter built with PlatformIO. Reference the pinned source tree, never its entire library through automatic discovery. Reject any portable target including NimBLE, ESP-IDF, M5Unified, LVGL, Arduino or a board header. Keep the existing paths initially.

### RF03  /  Separate wire behavior from device behavior

|Existing owner|Change and test|
| --- | --- |
|Camera.h and Camera.cpp|Leave client callbacks, pairing and radio ownership in the board adapter. Extract one pure selected-profile state machine behind events and actions only after recording peer transcripts.|
|FurbleCompanionService.cpp and companion/android|Reuse trigger, authentication and capability behavior plus the golden corpus. The saved-camera index is a storage codec, not the companion GATT packet format. Avoid conflating them.|
|FurbleUIIntervalometer.cpp and power code|Extract a deterministic timer and cancel policy with an injected clock. Keep existing board presentation, power guards, persistence and recovery behavior outside the shared core.|
|CrossPoint CameraCore|Translate physical events into the shared commands. The X4C alone owns its screen, sleep, leases and local consent. Compile a single BLE host stack.|

> **Regression rule**  
> Run the original targeted tests and all available host tests, Android golden tests and M5StickS3 build before upgrading the pinned dependency. Keep the old dependency revision as the rollback. No upstream repository was changed in this research.


**Sources**  [F5](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/lib/furble/Camera.h) · [F7](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/src/FurbleUIIntervalometer.cpp) · [F12](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/src/FurbleCompanion.cpp) · [F17](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/tests/host/CMakeLists.txt) · [F18](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/docs/companion-test-coverage.md) · [F19](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/lib/furble/protocol/CameraListProtocol.cpp) · [F20](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/lib/furble/protocol/FujifilmProtocol.cpp) · [F21](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/lib/furble/protocol/AdvertisementProtocol.cpp) · [F22](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/lib/furble/Camera.cpp) · [F23](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/companion/android/app/build.gradle.kts) · [A5](https://github.com/h2zero/NimBLE-Arduino) · [A6](https://github.com/h2zero/esp-nimble-cpp)


<a id="chapter-43"></a>

## Use the fork as a working reference

*Stage 5   /   Camera bridge*

The first useful camera milestone is one deliberate capture. Test it on a supported Furble controller if available. The final direct mode can remove the additional hardware.

### Step 5.1  /  Establish the control

Record body model, firmware, lens, drive and focus mode, SD availability and any existing phone pairing. Use single-shot mode on a tripod with a stationary subject. Verify the manufacturer remote first. On a supported M5StickS3 or another listed target, verify the same capture from unmodified MaxRink/furble. Note any pairing conflicts before changing devices.

### Step 5.2  /  Implement BridgeClient behind CameraCore

Use the X4C as a central. Enable companion mode locally on Furble and authenticate according to docs/companion.md. Use a configured companion password and the existing challenge flow for the pilot. Just Works alone lacks MITM protection. Check whether enrolling the reader displaces the prior companion and document how to reconnect the phone. Keep travel data out of this link.

|Interface|Implementation check|
| --- | --- |
|Cameras • b57f4f63…|Subscribe to indications and state notifications. List, assemble records until ID 0xff and show the selected target. Reject malformed lengths. Require exactly one active connected target.|
|Trigger • b57f4f62…|Follow the exact UUIDs in F4. Version 1 uses two bytes for release, press, focus press or focus release. Timed shutter uses four bytes with a little-endian hold. Compare against tests/protocol/golden.|
|Connection|Show pairing, connected, armed and unknown states distinctly. Refresh state after reconnect. Never treat a link acknowledgment or cached 30-second state as proof that an image exists.|

### Step 5.3  /  Instrument the first photo

Log local button event, worker enqueue, accepted command, release attempt and any observable camera event. Compare camera file count and EXIF timestamps before and after each trial. Keep a field for “outcome unknown”. Verify timeout and cancellation under blocked BLE before exposing held commands.

> **G5 evidence**  
> Prove 20 deliberate single shots with exactly 20 new files in the controlled setup, zero photos during reconnect, lock or Back, and no trigger from a stale notification. Without hardware, finish the peer suite and label physical capture pending.


**Sources**  [F1](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/README.md) · [F4](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/docs/companion.md) · [F5](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/lib/furble/Camera.h) · [F6](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/src/FurbleControl.cpp) · [F12](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/src/FurbleCompanion.cpp) · [F13](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/docs/sim.md) · [F16](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/docs/supported-hardware.md)


<a id="chapter-44"></a>

## Port one profile, then expand by evidence

*Stage 6   /   Direct camera*

Select the first driver by the camera you actually own. The fork contains substantial protocol work, yet support varies by camera generation, firmware and operation.

### Step 6.1  /  Extract a narrow boundary

Keep the CrossPoint Arduino and NimBLE-Arduino runtime. Furble uses ESP-IDF, esp-nimble-cpp and its own UI and board dependencies. Start with portable lib/furble/protocol helpers, then wrap only the needed operations from Camera.h and the selected vendor class. Adapt discovery, GATT callbacks, security prompts, clock, logging and persistence through interfaces. Never link both BLE host stacks into one binary.

### Step 6.2  /  Use a capability table

|Profile in the fork|Evidence and first validation exercise|
| --- | --- |
|Fujifilm Basic / Secure|Choose by actual model and firmware. X100VI Secure has command-level evidence in the fork. Confirm a stored image, reconnect and explicit focus support before advertising them.|
|Canon EOS Remote / Smart|Use Remote for shutter tests. Smart adds complexity for location. Probe supported mode on the exact body, test phone pairing conflicts, then AF and release.|
|Nikon Remote / Smart|Treat Remote as shutter only. Do not offer Smart shutter or promise Smart pairing solely from discovery. Test each profile independently.|
|Ricoh GR IV HDF / PENTAX|Verify capture mode fresh before firing. Check numeric comparison, standby and bounded wake. Allow single capture with AF only where supported. Validate every PENTAX variant separately.|
|Sony ZV / ILCE|Separate generations. Check discovery that needs a GATT server and the negotiated payload size for location. Keep unverified ILCE operations experimental.|
|Panasonic LUMIX / DJI Osmo|Host-only or experimental paths go last. Video toggle commands must never be replayed automatically after an uncertain result.|

### Step 6.3  /  Report each operation independently

Maintain docs/cameras.csv with body, firmware, profile, pairing, wake, single shot, focus, hold, location, disconnect behavior and test date. States are unknown, simulated, command observed, hardware verified and unsupported. A successful discovery cannot promote shutter or geotagging.

> **G6 target**  
> For the first body, repeat the bridge benchmark directly, then run 100 armed shots and ten power cycles. Require zero duplicates, zero uncommanded files, and explicit handling of every missing or ambiguous outcome. Record p50 / p95 latency separately from display refresh.


**Sources**  [F1](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/README.md) · [F2](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/platformio.ini) · [F3](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/src/CMakeLists.txt) · [F5](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/lib/furble/Camera.h) · [F6](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/src/FurbleControl.cpp) · [F14](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/docs/protocols/camera-remotes.md) · [F15](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/docs/camera-research/README.md) · [A5](https://github.com/h2zero/NimBLE-Arduino) · [A6](https://github.com/h2zero/esp-nimble-cpp)


<a id="chapter-45"></a>

## Keep shutter timing off the display thread

*Stages 6–7   /   Camera safety*

A slow e-paper refresh must never delay release. One worker owns every shutter transition. Use a monotonic timer for exposure scheduling and reserve display work for meaningful state changes.

### Step 6.4  /  Define explicit states

Disconnected → connecting → ready → armed → focusing or exposing → releasing → ready. Connect and reconnect always return disarmed. Display target and drive mode before arming. Confirm held to arm must be released before a new press can fire. Side key for focus only if supported. Disarm on inactivity, cancellation, target change or loss of the link.

Prioritize release over UI and storage. Handle Back, sleep request, critical battery and timeout in one cancellation path. Stop scheduling, send the appropriate release while connected and wait a bounded time. If delivery is uncertain, display “Check camera”, disarm and require local inspection. Never assume a disconnected body released. Never replay a press.

### Step 7.1  /  Add automation in risk order

|Feature|Minimum design and tests|
| --- | --- |
|Self-timer|2 and 10 seconds first. Cancel at start, near deadline and during screen refresh. One command maximum. Check collision with camera-side delay.|
|Intervalometer|Use absolute monotonic deadlines, counted shots, minimum interval and finite end. Reject overlapping durations, skip missed deadlines and log gaps. No catch-up bursts or automatic reboot resume.|
|Bulb and sustained hold|Require verified release and a camera-side exposure limit or independent failsafe. Prefer bounded body timing. Disable for bodies that can remain open on power loss. Test simulated faults before a short controlled exposure.|
|Geotag / clock|Ask separately for phone location. Pilot cached fixes ≤60 s old and ≤50 m reported accuracy while stationary. Never tag a moving train from an old fix. Validate resulting EXIF coordinates, date and zone. Clear on exit.|
|IMU and pose|Use QMI8658 while awake for orientation lock, remote tilt readout or test-only gestures. The reader's tilt is camera level only when rigidly aligned and calibrated. Disable gesture firing by default.|

> **Promotion rule**  
> For each feature run an injected failure at every state transition, including a blocked renderer. Check hold duration on the body. Travel access, sync, remote keys, pocket motion and restart must cause zero shutter presses.


**Sources**  [F4](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/docs/companion.md) · [F5](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/lib/furble/Camera.h) · [F7](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/src/FurbleUIIntervalometer.cpp) · [F8](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/src/FurbleUIGesture.cpp) · [F9](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/include/FurbleIMU.h) · [F10](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/src/FurblePower.cpp) · [F11](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/src/FurbleTimeKeeperPolicy.cpp) · [F14](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/docs/protocols/camera-remotes.md) · [H3](https://github.com/Free-Ink/freeink-sdk/blob/dae6a49a6fcfa1709a090c25ed4e691e8df4316d/libs/hardware/Imu/include/Imu.h)


<a id="chapter-46"></a>

## Budget for three weeks, then measure

*Stage 7   /   Energy*

The nominal capacity is a planning input. The first target is 21 days for a defined light-travel profile with a 20% reserve. Report camera-heavy use separately.

> **Design budget**  
> 920 mAh × 0.80 / 21 days = 35.05 mAh per day, or 1.46 mA average at the battery. Recalculate from measured usable capacity and temperature. A USB charging trace cannot be substituted directly for battery current.

### Step 7.2  /  Measure the states

Use an appropriately rated external instrument and a safe, documented battery-side test fixture on a spare. If unavailable, use matched stock versus modified multi-day discharge trials and label results approximate. The CW2017 state of charge can show trends. Do not treat it as a laboratory current meter.

|Daily scenario|Collect and compare|
| --- | --- |
|Idle and book baseline|24 h airplane idle, then 30 minutes reading and 50 page turns. Compare stock, clean CrossPoint and feature-off branch on the same board.|
|Light travel target|Repeat reading workload plus 12 shortcut visits of 30 seconds, four automatic BLE opportunities (two changes, one unchanged, one miss) and a manual unchanged check. Sleep the balance.|
|Photo trip|Add 30 minutes connected, 100 releases and a five-minute timer sequence. Record cost per connected minute, per exposure and per screen refresh. Report expected days separately.|
|Worst conditions|No phone, camera out of range, SD retry, screen full clear, charging and low battery. Verify each retry budget ends and returns to idle.|

### Step 7.3  /  Calculate and tune

Integrate charge as sum of current in mA times seconds divided by 3,600. Count overlapping states once. Repeat three comparable traces, keep raw time series, note temperature and battery health and report range. Compare with a seven-day soak and ultimately a full target-duration run.

Deep sleep between sessions, radio off, no continuous discovery. Use manual refresh by default. Explore an opt-in travel-day schedule only when measured standby headroom and Android delivery justify it. Below a provisional 15% suppress unattended sync. Below 5% clear private content and prevent new long exposures, preserving a safe release path.

> **If over budget**  
> Measure cost by state first. Remove reconnect loops, reduce awake time, close idle leases and eliminate redundant rendering. Publish the measured offline and camera profiles even if the 21-day target fails.


**Sources**  [B1](https://eu.xteink.com/products/xteink-x4-classic-pocket-ereader?variant=50809801212002) · [B5](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/system/sleep_modes.html) · [B8](https://en.cellwise-semi.com/Home/Index/prod_view?id=26) · [H1](https://github.com/Free-Ink/freeink-sdk/blob/dae6a49a6fcfa1709a090c25ed4e691e8df4316d/docs/xteink-x4c-support.md) · [F4](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/docs/companion.md) · [F10](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/src/FurblePower.cpp) · [S4](https://www.nordicsemi.com/Products/Development-hardware/Power-Profiler-Kit-2)


<a id="chapter-47"></a>

## Separate paying from requesting money

*Stage 8   /   China payments*

Your verified Alipay and WeChat accounts are useful for phone handoff. Verification on a phone does not establish access to a wearable SDK, offline allowance or supported funding method.

|Flow|Evidence and feasibility|Recommendation|
| --- | --- | --- |
|Alipay 付款码 • user pays|Alipay guidance points to device cooperation, binding and dedicated payment capabilities. Merchant barcode APIs consume a customer code.|No stored payer frame. Investigate wearable partner onboarding, risk review, offline limits and a revocable device identity.|
|Weixin Pay 付款码 • user pays|Quick Pay is merchant-side. Codes can expire. Supported Huawei watches demonstrate a bound offline path with spend limits and unlink controls.|No generic X4C permission established. Ask about supported accounts, foreign cards, watch partnerships and offline provisioning.|
|Merchant shows a QR|Customer scans with an authorized app. The X4C has no documented imager or wallet payment runtime.|Use the phone for scanning and approval. A reader action can request an Android notification linking to the official app.|
|Alipay or Weixin 收款码 • user receives|A provider-issued collection QR is a separate product. Static use, personal versus merchant rules, account and region can differ.|Only display a provider-authorized reusable receive code after explicit review. Check displayed payee and amount. Verify incoming funds in the provider app.|
|UnionPay / Alipay+|Consumer- and merchant-presented QR describe different sides of a payment. Interoperability does not provision this device.|Keep issuer and authorization on the official phone. Investigate merchant display only for an eligible account and supported use.|

### Step 8.1  /  Questions to send before any payer prototype

Request written device eligibility, China versus overseas account support, international funding restrictions, SDK and chip requirements, trusted time, token storage, display refresh guarantees, certification cost, offline cap and reconciliation, revocation on loss and a sandbox. Ask whether a retained e-paper frame after sudden power loss is acceptable. No responses or approvals are assumed.

> **Decision**  
> Do not store, relay or regenerate live spend codes on the reader. A short timeout cannot clear an unpowered e-paper screen. If a partner path is required, prefer an already supported wearable as a separate payment device.


**Sources**  [P1](https://aipay.alipay.com/article/4212) · [P2](https://render.alipay.com/p/yuyan/180020010001201259/bank/WatchPay.htm?page=WatchPay) · [P3](https://global.alipay.com/product-detail.htm?bizCode=OPEN_OFFLINE_PAYMENT-Barcode) · [P4](https://consumer.huawei.com/cn/support/content/zh-cn15818839/) · [P5](https://pay.wechatpay.cn/doc/global/v3/en/4012356358) · [P6](https://pay.wechatpay.cn/doc/v3/partner/4012081932) · [P7](https://pay.wechatpay.cn/doc/v3/institution/4019831087) · [P8](https://consumer.huawei.com/cn/support/content/zh-cn16053539/) · [P9](https://consumer.huawei.com/cn/support/content/zh-cn15850180/) · [P10](https://www.unionpayintl.com/en/servicesProducts/MobilePayment/QRCodePayment/) · [P11](https://www.emvco.com/emv-technologies/qr-codes/) · [P20](https://docs.alipayplus.com/alipayplus/alipayplus/product_intro/cscanb) · [H1](https://github.com/Free-Ink/freeink-sdk/blob/dae6a49a6fcfa1709a090c25ed4e691e8df4316d/docs/xteink-x4c-support.md)


<a id="chapter-48"></a>

## Receiving money and payment requests

*Stage 8   /   Other payments*

Use a separate, opt-in collection screen for shared travel costs. Label it “Receive money” and make it impossible to reach by cycling through boarding passes or the BC100 shortcut.

|Candidate|What the reader could show|Conditions before release|
| --- | --- | --- |
|SEPA / EPC QR|A transfer instruction next to beneficiary, IBAN, currency, amount and reference. The other person confirms in their banking app.|Check current EPC guidelines and invoice context. Verify bank compatibility, checksum, character set, duplicate scans and decimal precision. This is data entry only.|
|PayPal, Revolut.me, Wise|An approved request QR or provider-created link shared by the account owner. Good first test for trip expenses.|Verify recipient identity and region, privacy of alias, amount, expiration and reuse rules. Never infer completion from scanning.|
|Wero|A request produced by a supported bank or Wero app, only if export and redisplay are permitted.|Check whether the code is single-use, dynamic or app-bound. Otherwise use phone handoff.|
|Stripe Payment Links|A provider-generated checkout QR for an eligible business use case.|Optional merchant project. Test mode first. Deactivate links at source. Keep API credentials and payment processing off the reader.|
|Apple Pay, Google Wallet tap, bank cards and transit NFC|Official phone or supported watch action only.|No documented X4C contactless payment hardware or issuer provisioning. Adding an NFC module alone does not establish a payment product.|

### Step 8.2  /  Implement ReceiveCard as its own type

On Android accept only an approved provider export or verified request URL. Display the canonical destination and payee for review. Reject unrecognized links, payer codes and opaque unsupported tokens. A generic QR decoder cannot reliably decide what every token authorizes. Explicitly classify at the source. Keep payment objects out of automatic imports.

Require a deliberate local reveal, a short timer, a full clear and an expiry check on every open. Only an authoritative provider status may display “Paid”. A static request can be copied, replaced or photographed. If that exposure matters, leave it on the phone.

> **Acceptance suite**  
> Use synthetic IBAN fixtures and provider sandbox links. Decode to a second app, compare beneficiary, cents, currency and purpose, and test tampering, expiry, cancellation and offline behavior. Stop before any real authorization. Never send live money in CI.


**Sources**  [P11](https://www.emvco.com/emv-technologies/qr-codes/) · [P12](https://support.google.com/wallet/answer/12059876?hl=en) · [P13](https://support.apple.com/en-gb/guide/security/seccb53a35f0/1/web/1) · [P14](https://www.paypal.com/de/cshelp/article/wie-kann-ich-paypal-qr-code-verwenden-um-zahlungen-zu-senden-oder-zu-empfangen--help1113) · [P15](https://help.revolut.com/en-DE/help/transfers/payment-links/revolut-me-link/) · [P16](https://wero-wallet.eu/de/geld-senden) · [P17](https://www.europeanpaymentscouncil.eu/document-library/guidance-documents/quick-response-code-guidelines-enable-data-capture-initiation?documents_id=607) · [P18](https://docs.stripe.com/payment-links/share) · [P19](https://wise.com/help/articles/2WvlZST6DiDMUBhyl1N4zM/how-do-i-request-money)


<a id="chapter-49"></a>

## Build two simulators and a small bench

*Verification   /   Lab*

The CrossPoint simulator exercises the reader. The Furble simulator exercises camera behavior. Share event fixtures and expected outcomes between them without trying to combine their UI frameworks.

### Track A  /  Reader, storage and optical fixtures

Use the CrossPoint Simulator host-specific sample PlatformIO configuration in a separate worktree. Pin the simulator revision. Install SDL2, curl and the host crypto development libraries per its README. Select SIMULATOR_DEVICE_X4_CLASSIC explicitly. Build the simulator_x4_classic family with SSD1677, UC8179 and UC8279 profiles, verifying available names against the sample. The generic simulator default is the older X4.

Drive CROSSPOINT_SIM_INPUT_SCRIPT using WAIT, button events, SHOT and QUIT. Set the after-wake script for restart. Save only synthetic BMPs. Add test seams for physical chords, BUSY time, corrupt SD and RTC jumps. Compare a masked reference image plus independently decoded payload. Host render success does not measure optical contrast or power.

### Track B  /  Camera semantics

In the pinned Furble tree run sh sim/build.sh and launch sim/build/furble-sim. Use the no-touch path, virtual clock, timed holds and existing peer scenarios. Exercise lib/testing/nimble, lib/testing/peer, sim/BleSim.cpp and tests/protocol/golden. Export a neutral event trace with time, target, action and expected state. Replay against CameraCore and fail on unexpected writes or reordered releases.

### Track C  /  Integration and physical bench

|Equipment or project|Purpose and limit|
| --- | --- |
|Bumble, second S3 or nRF52, nRF Connect|Model discovery, delayed responses, service restarts and loss. Verify target support before relying on any CPU emulator. No simulated link proves antenna range.|
|Recoverable X4C, spare cards, known data cable and Pixel|Check cold wake, orientation, page turner, Android background limits, SD power cycling, low charge and USB ownership.|
|2D scanner, phone, tripod, real body, optional Furble board|Measure scan latency and capture count. Use a button jig or external video to correlate events without recording personal codes.|
|PPK2 or equivalent, BLE sniffer and local log clock|Measure energy and timing on owned test hardware. Capture only synthetic sessions. Separate USB charging from battery-side draw.|

**Sources**  [S1](https://github.com/crosspoint-reader/crosspoint-simulator) · [S2](https://github.com/google/bumble) · [S3](https://github.com/espressif/esp-emulator) · [S4](https://www.nordicsemi.com/Products/Development-hardware/Power-Profiler-Kit-2) · [S5](https://www.nordicsemi.com/Products/Development-tools/nRF-Sniffer-for-Bluetooth-LE) · [S6](https://www.nordicsemi.com/Products/Development-tools/nRF-Connect-for-mobile) · [S7](https://github.com/zxing-cpp/zxing-cpp) · [F4](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/docs/companion.md) · [F13](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/docs/sim.md) · [F16](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/docs/supported-hardware.md) · [H1](https://github.com/Free-Ink/freeink-sdk/blob/dae6a49a6fcfa1709a090c25ed4e691e8df4316d/docs/xteink-x4c-support.md)


<a id="chapter-50"></a>

## Protect the person carrying the reader

*Verification   /   Defensive testing*

Threats include a lost reader, copied SD card, a retained e-paper image, wrong-phone enrollment, malformed documents, stale updates and an unintended camera release.

|Boundary|Control to implement|Negative test and required result|
| --- | --- | --- |
|Lost reader|Separate public journey summaries from private symbols. Opt-in quick reveal trades privacy for convenience. Offer PIN-gated reveal with rate limits and timeout.|Power off mid-view. Document retained pixels. Clear transient frames. Only the approved sleep ID may persist. Never promise remote erase offline.|
|SD and USB|Use authenticated encryption with keys kept off the card. Exclude private paths from search, book covers, thumbnails, web file views and screenshots. Limit diagnostic exports.|Search a card image and logs for synthetic marker strings, QR assets and filenames. Tampered assets fail closed. No plaintext in crash exports.|
|Pairing|Physically approve both endpoints, time out prompts and separate camera bonds from the phone. Remove bonds and protected keys on reset.|Deny a second phone, mismatched confirmation, stale queued callback and retired bond. Re-enrollment starts empty.|
|Hostile input|Bound parser allocation, manifest counts, paths, decompression, image dimensions and worker time. Disable active content in rendered documents.|Run synthetic truncated, nested, oversized and invalid-encoding fixtures. Reject before publish. Preserve the last good catalog.|
|Operational integrity|Separate camera and travel permissions. Disable remote shutter paths outside an armed activity. Keep credentials and live ticket bytes out of metrics.|Inject a page-turner event, stale camera ID, reconnect, conflicting ownership and late callback. Zero unwanted commands.|

### Security boundary before real data

Before using personal passes, document whether application keys survive physical flash access and how the boot environment protects them. Encrypted SD storage alone offers limited protection against theft of the whole reader. If strong key isolation is unavailable, confine the build to low-sensitivity summaries or consciously accepted personal pilot data. Avoid irreversible changes to a retail unit.

> **Lost-device drill**  
> Clear the reader locally when possible, remove the phone association, invalidate supported provider links and follow issuer-specific replacement procedures. Log only policy type, firmware version, duration, error class and a random test ID. Keep raw production captures out of support tickets.


**Sources**  [B7](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/security/security.html) · [A4](https://developer.android.com/privacy-and-security/keystore) · [C4](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/src/main.cpp) · [C5](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/src/activities/Activity.h) · [F4](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/docs/companion.md) · [D8](https://developers.google.com/wallet/tickets/boarding-passes/resources/rotating-barcodes) · [P1](https://aipay.alipay.com/article/4212) · [P8](https://consumer.huawei.com/cn/support/content/zh-cn16053539/)


<a id="chapter-51"></a>

## Turn the gates into repeatable tests

*Verification   /   Acceptance*

Use these IDs as issue acceptance criteria. All thresholds are proposed engineering targets. No test below is reported as passed by this research.

|ID / cadence|Setup and action|Pass evidence|
| --- | --- | --- |
|HW01 • unit|Inventory panel and recovery, boot approved images on a spare.|Map recorded, calibration preserved, safe return shown or deployment blocked.|
|UI01 • PR|Replay 100 key sequences per profile including book, private view, wake and recovery.|No duplicate events. Book restored. Golden frames and redacted event log.|
|TR01 • PR|Run binary symbols, long names, Chinese addresses, time changes and midnight expiry.|Byte match, no clipping, correct zone, no expired symbol.|
|TR02 • bench|Read each candidate code after dense text at multiple angles and lighting levels.|First-read ratio and latency per panel. Record acceptance separately.|
|FS01 • nightly|Reset and remove storage at every stage, including commit before ACK.|Old or new complete generation only. Revocations hold. Books intact.|
|BT01 • nightly|Replay MTU 23, large MTU, reorder, duplicates, no space and denied pairing.|Bounded retries, authenticated peer, consistent status, no partial display.|
|BT02 • bench|30 foreground connects per role, 100 role swaps, phone lock and process death.|No leaked radio owner, correct pending state, page turner returns.|
|CA01 • PR|Replay golden trigger packets, altered lengths, delayed events and disarm races.|Exact packet sizes. No replay. Release outranks render or sync.|
|CA02 • body|20 bridge shots if available, 100 direct, ten power cycles and a controlled disconnect.|Count files and failures, note exact body and profile. Uncertain outcome requires intervention.|
|PW01 • release|Repeat three normalized traces and one seven-day soak. Compare stock.|Daily mAh, p95 latency, heap and battery trend. Verify longer claim separately.|
|PR01 • release|Inspect media, crash exports, last-screen, Quick Resume and sleep behavior.|No recoverable cleartext in approved exports. Document physical limits.|
|PA01 • lab|Use only official sandbox or synthetic receive fixtures. Attempt payer-code import.|Correct payee, amount and expiry. Reject unsupported flows. No live funds.|

> **Evidence packet**  
> Store build ID, device profile, synthetic seed, scenario, expected and actual states, timestamps, failure reason and redacted artifacts in qa/results/<build>/<test>/. A missing bench is “untested”, never a pass.


**Sources**  [S1](https://github.com/crosspoint-reader/crosspoint-simulator) · [S2](https://github.com/google/bumble) · [S4](https://www.nordicsemi.com/Products/Development-hardware/Power-Profiler-Kit-2) · [S7](https://github.com/zxing-cpp/zxing-cpp) · [F13](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/docs/sim.md) · [F14](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/docs/protocols/camera-remotes.md)


<a id="chapter-52"></a>

## Cut small releases with a way back

*Delivery   /   Backlog*

Keep upstream merges small and make the travel display independently shippable. Each change includes a feature-off build and a short rollback note.

### First ten changes in order

|Change|Primary output|Gate|
| --- | --- | --- |
|01 • freeze baseline|Build lock, X4C inventory, license register and restore decision. Open camera and pass-source evidence logs.|HW01|
|02 • host fixtures|CrossPoint simulator profiles, Furble scenario runner, fixture generator and reference decoder.|UI01 / TR01|
|03 • radio probe|Separate experimental environment, role report, link and memory measurements. Decide A, B or cable.|BT02|
|04 • reader entry|Activity shell, hold binding, wake preference, privacy clear and exact return to book.|UI01 / PR01|
|05 • travel store|Schema, fake clock, two-slot publication and signed-off synthetic optical card.|FS01 / TR02|
|06 • phone importer|Share, policy preview, issuer checks, eligible static symbols, trip and address views.|TR01 / TR02|
|07 • transfer|Enrollment, protected storage, interrupted sync and explicit commit status. Tag Travel Preview.|BT01 / BT02 / PR01|
|08 • camera core|Arming, simulated peer, bridge and cancellation. Keep shutter off outside camera.|CA01 / CA02|
|09 • direct body|One driver, visible capability table and file-count report. Optional timers in separate changes.|CA02|
|10 • pilot|Power tuning, update rehearsal and field report. Collection QR stays an independent experiment.|PW01 / PA01|

### Build and release controls

On every change, build the original environment, feature-on variant and host tests with sanitizers where supported. Nightly run seeded parser faults, clock jumps, simulator screenshots, packet traces and radio-owner stress. Before tagging, review actual slot fit, boot stability, heap fragmentation, firmware provenance, dependency notices and schema migration.

> **Rollback runbook**  
> Stop deployment on boot loop, private leak, accidental shot or corrupt catalog. Disable affected flags, return through the verified supported recovery path, discard incompatible staging and rebuild the cache from the phone. Never downgrade around a recorded revocation. Check reading and camera disarm before reuse.


**Sources**  [C1](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/README.md) · [C2](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/platformio.ini) · [C3](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/partitions.csv) · [B6](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/system/ota.html) · [F13](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/docs/sim.md) · [S1](https://github.com/crosspoint-reader/crosspoint-simulator)


<a id="chapter-53"></a>

## Put the expanded scope in the build order

*Delivery   /   Added travel work*

Reserve eight to twelve extra engineering days for the new travel work before the camera milestone if one person implements it all. The original eight-week plan covers the core. Plan roughly ten weeks for the expanded pilot, subject to hardware gates.

|When and effort|Change and dependency|Evidence required|
| --- | --- | --- |
|Week 2 • 1–2 days|After change 04, add item-level sleep consent, clean-frame rendering and guard both Quick Resume paths. Separate shortcut pin from sleep selection.|SL01 and PR01 on an actual X4C. A transient ticket cannot survive normal sleep or leak to storage.|
|Week 3 • 1–2 days|After change 05, add typed entitlements and coverage segments. Build Interrail trip cards, alerts and proof links. Run W33–34 early, then W38.|IR01–05. Check direct night train, country allowance, stale data and confirmed versus merely planned journeys.|
|After core sync • 2–3 days|After change 07, add BB01–05, status snapshots, dining comparison, allowance tracking, lounge rules and phone actions.|Simulate Silver, Gold, Platinum, both BC100 classes and no status. Do not imply DB account access.|
|Before camera • 1 day|Implement BB06–07 for travel rewards, coupons, residual value, partner actions and expiry reminders.|No double spending reported, no exposed balances or codes in logs, and stale snapshots clearly marked.|
|Before camera • 2–3 days|Implement EV01–04. Start with a static conference fixture and a phone-only event. Then add groups, add-ons and replacements.|Optical decoding, admission outcome, transfer, no re-entry, multiple attendees, weak light and offline fallback tested.|
|Pilot • 1 day plus soak|Merge the features into the release matrix, repeat camera safety checks and compare standby with persistent display enabled and disabled.|Power traces, clear behavior and no shutter from any benefits or event action. Field validation follows actual travel.|

### Keep the first release useful

Tag the core reader and travel shortcut independently. A missing provider API should leave a useful local card, instructions and phone action. Extend the automated path only with a supported source. If an event arrives before the firmware has passed its tests, use the official ticket and treat the full reader trial as a later milestone.

> **Final gate**  
> The only persistent symbol is the specific reviewed personal ID chosen by the user. No redemption, profile change, newly synced file or event reminder may implicitly grant that permission.


**Sources**  [C4](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/src/main.cpp) · [C10](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/src/activities/boot_sleep/SleepActivity.cpp) · [N1](https://www.bahn.de/service/bahnbonus/status-level) · [N5](https://www.bahn.de/service/zug/db-lounge) · [N8](https://www.bahn.de/service/gutscheine/gutscheine-einloesen) · [I2](https://www.interrail.com/content/dam/_new-structure/doc/terms/v19_interrail_pass_conditions_of_use.pdf) · [E1](https://events.ccc.de/congress/2026/infos/tickets/) · [E3](https://docs.pretix.eu/guides/ticket-secrets/)


<a id="chapter-54"></a>

## What to reuse, compare or leave aside

*Appendix   /   Project register*

The following index keeps adjacent projects discoverable. Core sources are pinned where available. Secondary candidates need a fresh maintenance, compatibility and license check before adoption.

|Area|Recommended use of projects and hardware|
| --- | --- |
|Reader foundation|C1–C9 CrossPoint, H1–H3 FreeInk and S1 CrossPoint Simulator form the primary implementation chain. X1 CrossInk is the alternate. B2–B4 track recovery constraints.|
|Stock and Lua|L1–L3 Passes for static scans, X2 listing, X3 Inkemu and X4 Studio for low-cost UI trials. X5 InkDrop is transfer inspiration. X13 touch apps need key-based adaptation. Pro behavior is insufficient proof for the Classic.|
|Other reader forks|Review X6 BLE Xteink, X8 companion BLE, X9 Terramoto, X10 discussion and X11 CrossPoint BLE for role switching, framing and phone transport. Compare X7 Glance and X12 Pocket Daily for offline journey layouts. Treat all as candidates.|
|Travel formats|T1–T5 Zügli and FossWallet for conversion and renewal behavior. S7 ZXing-C++, S8 KItinerary, S9 UIC and S13 UIC 918.3 for independent fixtures. S10 Gadgetbridge is a reference for wearable delivery. S11, S12, S14 and S15 help compare subscription and pass workflows.|
|Camera|F1–F16 MaxRink/furble is the baseline. Compare X14 upstream for fixes. Use existing golden tests, virtual peers and host boards before introducing a direct driver. A5 and A6 are different BLE wrappers.|
|Hardware and bench|X4C spare, ESP32-S3 development board, M5StickS3, nRF52, Pixel, SD cards, 2D imager and actual camera. S2–S6 for virtual peers, BLE tools and power measurement. Do not buy an extra board before checking existing hardware.|

### Evidence policy

Repository links in the next pages point to the inspected snapshot or to a project entry point for further evaluation. Vendor and issuer pages remain live. Recheck them at release, especially before changing pass eligibility, payment behavior or recovery instructions. Track commit, SPDX identifier, linked dependencies, copied files, local changes and required notices in docs/third-party.md.


**Sources**  [X1](https://github.com/uxjulia/CrossInk) · [X3](https://github.com/ermakov-oleg/inkemu) · [X5](https://inkapp.xteink.com/1649-inkdrop) · [X6](https://github.com/marginalia-os/ble-xteink) · [X7](https://github.com/Finch-Ing/Glance-DailyAgenda) · [X8](https://github.com/DarkStarDS9/xteink-companion-ble) · [X9](https://github.com/Terramoto/Crosspoint-Reader) · [X10](https://github.com/crosspoint-reader/crosspoint-reader/discussions/3949) · [X11](https://github.com/Viewls2/crosspoint-ble) · [X12](https://github.com/puritysb/pocket-daily-firmware) · [X13](https://github.com/omer-faruq-xteink/touch-licorice-apps) · [X14](https://github.com/gkoh/furble)


<a id="chapter-55"></a>

## Investigate the actual Rail Planner barcode

*Travel   /   App interoperability*

The target is the code issued in My Pass → Show ticket for the selected traveler and travel day. A trip link, seat reservation or newly encoded itinerary cannot stand in for that source.

### W33  /  Reverse engineer the observable format and lifecycle

Treat Aztec as the leading hypothesis. Interrail’s guide says barcode. I found no issuer guarantee of a single symbology, fixed lifetime or external display API. Record purchase cohort, app build, platform, source interface and evidence for each finding. Keep three decisions independent — can we obtain the original, can we render it faithfully, will the issuer accept this display?

|Step|Method and output|Failure behavior|
| --- | --- | --- |
|IR06 • source|Inventory the ticket screen, documented handoff, exported formats, offline behavior and accessible app interfaces. Compare with Share Trip. Use owned or supplied test material within the permitted research scope.|Record unknowns. A missing export remains a finding. Do not treat a reservation barcode as the Pass.|
|IR07 • symbol|Use an isolated sample with ZXing-C++ to identify format, geometry, byte length and whether binary content survives a desktop round trip. Compare public UIC record layouts with Zügli. Preserve the issued matrix.|Report Aztec, QR, other or unknown. Never turn binary into text or regenerate a different code from guessed fields.|
|IR08 • changes|Vary one input at a time. Reopen, go offline, reconnect, switch traveler, edit a leg, cross local midnight and check refresh. Compare symbol and visible details separately. Use simulated changes for costly or irreversible actions.|Record change or no change per tested transition. No assumed lifetime. A change to the selected journey invalidates the prior association.|

### W34 and W38  /  Build and measure a separate preview

Use the original test symbol, integer scaling, a clean white surround and full screen clear. Keep TEST visible outside the code. Match decoded bytes end to end through encrypted BLE. Check wrong day, person, missing leg, expiry, lost link, low power and Back. Never persist an Interrail symbol on the sleep screen.

> **Two distinct decisions**  
> Interrail v19 §7.8.2 restricts reverse engineering. This plan records the term without deciding its enforceability. §§12.1.1–3 require the original app or paper Pass at inspection. Research can proceed independently. Ship a live secondary display only when that presentation is supported. Preserve an immediate app handoff.


**Sources**  [I1](https://www.interrail.com/en/terms-conditions/interrail-pass-conditions-of-use) · [I2](https://www.interrail.com/content/dam/_new-structure/doc/terms/v19_interrail_pass_conditions_of_use.pdf) · [I3](https://www.interrail.com/en/interrail-passes/interrail-mobile-pass/getting-started) · [I4](https://www.interrail.com/en/support/already-bought-pass/mobile-pass-ticket-inspection) · [T2](https://github.com/TheEnbyperor/zuegli/blob/f63a6d1363ed70ca08b17915c8650eecba794070/main/views/passes.py) · [T3](https://github.com/TheEnbyperor/zuegli/blob/f63a6d1363ed70ca08b17915c8650eecba794070/main/ticket.py) · [S7](https://github.com/zxing-cpp/zxing-cpp)


<a id="chapter-56"></a>

## Move every small update over encrypted BLE

*Architecture   /   Bluetooth*

Use the same protocol from a nearby computer or Android. The reader can open a ticket with both radios off. It only needs a peer to receive something new. No ticket operation brings up Wi-Fi automatically.

### W23, W35 and W36  /  One service, two independent senders

Prefer X4C as the peripheral. Advertise a generic service UUID and a private address in a short window. No stable reader name, itinerary, passenger, revision or battery data in advertisements. Desktop uses Bleak and Android reuses Furble’s connection lifecycle. Neither must share its keys. One active catalog writer. Confirm any takeover locally.

|Layer|Implementation|Required evidence|
| --- | --- | --- |
|BLE link|Require authenticated LE Secure Connections, numeric comparison on both screens, MITM protection, encryption and a recognized bond for private service access. Disable legacy pairing and Just Works for this service.|Check actual negotiated security before any private read, write, subscription or indication. Test unknown bond, reset, camera peer and downgraded session.|
|Ordered transport|Start with writes with response and indications. Bound fragment sizes by the negotiated ATT payload, reassemble in order and apply backpressure. Close on gaps or duplicates in stream framing.|Compare short and large MTUs. A broken stream closes the session. Resume durable objects after fresh authentication. Never splice old session bytes.|
|Application|Evaluate mutual TLS 1.3 using the linked Mbed TLS library and stock host TLS over the ordered byte stream. Enroll identities out of band. Check time and exact trust anchors. Disable early data. Keep secret keys off SD.|Verify actual S3 client or server support and memory cost. Test a second app using the same bond. If the stack cannot meet this profile, block private BLE and use reviewed encrypted files.|
|Content|Authenticate and encrypt private bundles independently for local storage and cable. Verify sender, recipient and monotonic generation before exposing a view. Keep travel identity separate from camera control.|Revoke a writer, pull SD and restore an old snapshot. No private frame, status or identifying field appears outside protection.|

> **Smallest transfer wins**  
> Query generation first after authentication. On equality exchange only a small status. For a new full manifest reuse already verified local assets by matching owner and digest, then transmit only missing objects. Commit atomically. No delta patches to code pixels. See page 41 for recovery.


**Sources**  [A1](https://developer.android.com/develop/connectivity/bluetooth/ble/background) · [A4](https://developer.android.com/privacy-and-security/keystore) · [A5](https://github.com/h2zero/NimBLE-Arduino) · [F4](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/docs/companion.md) · [BL1](https://developer.android.com/develop/connectivity/bluetooth/ble/ble-overview) · [BL2](https://docs.espressif.com/projects/esp-techpedia/en/latest/esp-friends/advanced-development/ble-application-note/connection.html) · [BL3](https://bleak.readthedocs.io/en/latest/api/client.html) · [BL4](https://www.rfc-editor.org/rfc/rfc8446.html) · [BL5](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/protocols/mbedtls.html) · [B7](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/security/security.html)


<a id="chapter-57"></a>

## Spend power only when something changes

*Power   /   Operating modes*

Default to deep sleep and local rendering. Turn opportunistic updates on during a trip by choice. Bound every wait even when a paired device is gone. These values are starting points for measurements.

|Mode|When the reader wakes|Radio rule|
| --- | --- | --- |
|Reserve • default|Physical wake only. Show the pinned item from cache or resume the book. Never delay first paint for time sync.|Both radios off. A manual Sync opens BLE discovery for up to 20 seconds. Close immediately when done.|
|Travel • optional|Reuse a normal wake after rendering. Skip if busy, last attempt was under 30 minutes ago, battery is unknown or below 15%, or the energy cap is exhausted.|At most four automatic attempts per rolling 24 hours, up to 4 seconds discovery each. Two successive misses pause automatic attempts until a deliberate retry succeeds. No periodic wake alarm.|
|Scheduled • experiment|Only if a measured need exists while the reader stays closed. Compare one RTC wake before departure plus one before a transfer against wake-only mode. Both count against the same cap.|Require opt-in, trusted deadlines and verified timer wake. Cancel on arrival, low power or two misses. Ship disabled until incremental energy and delivery are measured.|
|Active transfer|Close on ACK, Back, disconnect, 5 seconds without progress or 60 seconds total from opening. Pairing has its own deliberate 60-second window.|No keepalive packets just to preserve a connection. Persist resumable progress and release the radio. A retry is a new bounded session.|
|Critical • below 5%|No new sync or exposure. Complete any necessary shutter release. Clear private pixels while voltage permits. Protect existing local books and public trip details.|No scans, Wi-Fi fallback or retry. A sudden loss can still leave the last frame visible. Avoid promising a timed erase.|

### W37  /  Reduce every other wake cost

Compare panel content digests before refresh. Skip unchanged screen writes except required clear and ghosting cycles. Batch SD reads, flush commits, release leases and use verified board power-down routines. Do not repaint a static ID to update a clock. Defer library indexing, network time and diagnostics. Coalesce reminders at normal wake.

> **Connection limits**  
> ESP32-S3 deep sleep drops BLE. If continuous connection is ever needed for a camera, measure modem sleep plus automatic light sleep with the actual board clock and SDK. Keep it separate from the travel budget.


**Sources**  [B1](https://eu.xteink.com/products/xteink-x4-classic-pocket-ereader?variant=50809801212002) · [B5](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/system/sleep_modes.html) · [H1](https://github.com/Free-Ink/freeink-sdk/blob/dae6a49a6fcfa1709a090c25ed4e691e8df4316d/docs/xteink-x4c-support.md) · [S4](https://www.nordicsemi.com/Products/Development-hardware/Power-Profiler-Kit-2) · [BL6](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/kconfig-reference.html) · [A1](https://developer.android.com/develop/connectivity/bluetooth/ble/background)


<a id="chapter-58"></a>

## Test renewal, delivery and battery separately

*Tests   /   Freshness and power*

Show the source time, delivery time and required next action separately. Receiving a message proves transport success. It cannot attest to an issuer check, extend a credential or keep an app alive on a powered-off phone.

### W39  /  What the Bluetooth keepalive carries

|Clock or action|Rules in the reader and publisher|
| --- | --- |
|Source observation|Only a new, identified issuer observation or explicit user confirmation advances its own timestamp. Preserve the evidence type. Do not infer this from phone connectivity, foreground state, local time corrections or a BLE receipt.|
|Device sync|After authorization exchange an opaque revision and pending status, priority revocations, then changes. Record durable commit time separately. An unchanged catalog transfers no artwork. No automatic reconnect loop.|
|Interrail v19|For each traveler, remind at 18 h and before long offline legs. At 24 h, unknown time or rollback, show “Open Rail Planner online”. Use the app to add each leg before boarding. Never show a green validity claim from a local timer.|
|BC100 and other items|Use each issuer’s known refresh policy. Unknown stays unknown. If an updated original becomes available, enqueue it. No import path means manual renewal. New transport cannot cure an inaccessible source.|

### W40  /  Measure the price of convenience

Integrate battery-side mA × seconds / 3,600 across non-overlapping intervals. First establish a radio-off day that includes the same screen and book work. Repeat identical replays with BLE, then compare an explicitly enabled Wi-Fi control. Include wake, scanning, security handshake, storage and return to sleep. Count failures as energy spent.

Use the smaller of 5% of the daily charge budget and remaining headroom after the radio-off day for automatic sync. The provisional 21-day budget gives at most 1.75 mAh/day for it. If baseline alone exceeds budget, disable automation and fix idle consumption. Manual sync still appears in the total. Replace assumptions with measured usable capacity.

> **Release criteria**  
> Require zero unsolicited Wi-Fi starts and zero periodic wakes in Reserve and Travel. Test 72 hours with no peer, 30 measured connects, 100 role swaps, 3 matched day traces per mode and a 7-day soak. Publish achieved latency, misses and energy per successful delivery. Verify a three-week claim with a full run before advertising it.


**Sources**  [I2](https://www.interrail.com/content/dam/_new-structure/doc/terms/v19_interrail_pass_conditions_of_use.pdf) · [I5](https://www.interrail.com/en-int/support/already-bought-pass/do-i-need-to-be-online-to-use-the-app-s-other-features-) · [B1](https://eu.xteink.com/products/xteink-x4-classic-pocket-ereader?variant=50809801212002) · [B5](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/system/sleep_modes.html) · [S4](https://www.nordicsemi.com/Products/Development-hardware/Power-Profiler-Kit-2) · [A1](https://developer.android.com/develop/connectivity/bluetooth/ble/background) · [BL1](https://developer.android.com/develop/connectivity/bluetooth/ble/ble-overview)


<a id="chapter-59"></a>

## Source register and pinned code links

### Repository baselines

- [crosspoint-reader/crosspoint-reader](https://github.com/crosspoint-reader/crosspoint-reader/tree/ba853763a557c9a7ab407ca3f4d18a3a00c47804) at ba853763a557c9a7ab407ca3f4d18a3a00c47804
- [MaxRink/furble](https://github.com/MaxRink/furble/tree/c008086862b9f56941b0cce6ac6544a0d4983a3b) at c008086862b9f56941b0cce6ac6544a0d4983a3b
- [Free-Ink/freeink-sdk](https://github.com/Free-Ink/freeink-sdk/tree/dae6a49a6fcfa1709a090c25ed4e691e8df4316d) at dae6a49a6fcfa1709a090c25ed4e691e8df4316d
- [TheEnbyperor/zuegli](https://github.com/TheEnbyperor/zuegli/tree/f63a6d1363ed70ca08b17915c8650eecba794070) at f63a6d1363ed70ca08b17915c8650eecba794070
- [SeineEloquenz/fosswallet](https://github.com/SeineEloquenz/fosswallet/tree/7707ba09b7137060b3afe8a2f38e1c30be5ce98c) at 7707ba09b7137060b3afe8a2f38e1c30be5ce98c
- [clementprdhomme/xteink-passes](https://github.com/clementprdhomme/xteink-passes/tree/7a5e7ac63bfa2c03c77181829109d5f568f362fa) at 7a5e7ac63bfa2c03c77181829109d5f568f362fa

### Source index

- **C1** [CrossPoint · lock warning and supported hardware](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/README.md)
- **C2** [X4C build · dependencies, flags and board environments](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/platformio.ini)
- **C3** [CrossPoint · app slots and filesystem offsets](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/partitions.csv)
- **C4** [Boot order, recovery, input dispatch and screenshots](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/src/main.cpp)
- **C5** [Activity lifecycle · scheduling and render policy](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/src/activities/Activity.h)
- **C6** [Navigation · stack and return to reader](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/src/activities/ActivityManager.cpp)
- **C7** [Mapped input · release suppression and key handling](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/src/MappedInputManager.cpp)
- **C8** [SD plugin contract · permitted integration points](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/docs/sd-plugins.md)
- **C9** [Project scope · reader focus and PDF limits](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/SCOPE.md)
- **H1** [FreeInk · X4C board, controller IDs, pinout and stock layout](https://github.com/Free-Ink/freeink-sdk/blob/dae6a49a6fcfa1709a090c25ed4e691e8df4316d/docs/xteink-x4c-support.md)
- **H2** [FreeInk · board profiles and capability flags](https://github.com/Free-Ink/freeink-sdk/blob/dae6a49a6fcfa1709a090c25ed4e691e8df4316d/libs/hardware/BoardConfig/include/BoardConfig.h)
- **H3** [FreeInk · portable IMU interface](https://github.com/Free-Ink/freeink-sdk/blob/dae6a49a6fcfa1709a090c25ed4e691e8df4316d/libs/hardware/Imu/include/Imu.h)
- **F1** [Furble · Fork overview · models, status and known limitations](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/README.md)
- **F2** [Furble · Target definitions · build framework and partitions](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/platformio.ini)
- **F3** [Furble · Source selection and component dependencies](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/src/CMakeLists.txt)
- **F4** [Furble · Companion · trigger protocol, security and camera selection](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/docs/companion.md)
- **F5** [Furble · Camera abstraction · client callbacks and device operations](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/lib/furble/Camera.h)
- **F6** [Furble · Control · device, GPS, settings and target coupling](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/src/FurbleControl.cpp)
- **F7** [Furble · Intervalometer · timing and resume policy](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/src/FurbleUIIntervalometer.cpp)
- **F8** [Furble · Gesture detector · threshold and debounce reference](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/src/FurbleUIGesture.cpp)
- **F9** [Furble · IMU adapter · M5-specific bindings](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/include/FurbleIMU.h)
- **F10** [Furble · Power and resource ownership](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/src/FurblePower.cpp)
- **F11** [Furble · Time source policy](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/src/FurbleTimeKeeperPolicy.cpp)
- **F12** [Furble · Companion service implementation](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/src/FurbleCompanion.cpp)
- **F13** [Furble · Host simulator · panels, clock and scenario controls](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/docs/sim.md)
- **F14** [Furble · Camera remote protocol notes](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/docs/protocols/camera-remotes.md)
- **F15** [Furble · Camera evidence and research index](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/docs/camera-research/README.md)
- **F16** [Furble · Existing target boards and hardware limitations](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/docs/supported-hardware.md)
- **T1** [Zügli · subscription update decisions](https://github.com/TheEnbyperor/zuegli/blob/f63a6d1363ed70ca08b17915c8650eecba794070/main/db_abo.py)
- **T2** [Zügli · Wallet pass rendering and byte handling](https://github.com/TheEnbyperor/zuegli/blob/f63a6d1363ed70ca08b17915c8650eecba794070/main/views/passes.py)
- **T3** [Zügli · ticket type handling](https://github.com/TheEnbyperor/zuegli/blob/f63a6d1363ed70ca08b17915c8650eecba794070/main/ticket.py)
- **T4** [FossWallet · barcode model and character encoding](https://github.com/SeineEloquenz/fosswallet/blob/7707ba09b7137060b3afe8a2f38e1c30be5ce98c/app/src/main/java/nz/eloque/foss_wallet/model/BarCode.kt)
- **T5** [FossWallet · Android pass management, update client and tests](https://github.com/SeineEloquenz/fosswallet/tree/7707ba09b7137060b3afe8a2f38e1c30be5ce98c)
- **L1** [Passes · Licorice project, supported devices and installation](https://github.com/clementprdhomme/xteink-passes/tree/7a5e7ac63bfa2c03c77181829109d5f568f362fa)
- **L2** [Passes · Lua Aztec encoder](https://github.com/clementprdhomme/xteink-passes/blob/7a5e7ac63bfa2c03c77181829109d5f568f362fa/src/lib_aztec.lua)
- **L3** [Passes · local JSON persistence](https://github.com/clementprdhomme/xteink-passes/blob/7a5e7ac63bfa2c03c77181829109d5f568f362fa/src/utils_storage.lua)
- **B1** [Xteink · X4 Classic product and battery specification](https://eu.xteink.com/products/xteink-x4-classic-pocket-ereader?variant=50809801212002)
- **B2** [CrossPoint tools · field report on recovery, issue 56](https://github.com/crosspoint-reader/crosspoint-tools/issues/56)
- **B3** [CrossPoint · field discussion 3769, USB restrictions](https://github.com/crosspoint-reader/crosspoint-reader/discussions/3769)
- **B4** [CrossPoint · official installation and unlock tool](https://crosspointreader.com/#unlock-tool)
- **B5** [Espressif · ESP32-S3 sleep, wake and radio restrictions](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/system/sleep_modes.html)
- **B6** [Espressif · OTA partition and rollback requirements](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/system/ota.html)
- **B7** [Espressif · device security features and provisioning](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/security/security.html)
- **B8** [Cellwise · CW2017 gauge capabilities](https://en.cellwise-semi.com/Home/Index/prod_view?id=26)
- **D1** [DB · Conditions effective 13 December 2026, section 3.2.3](https://assets.static-bahn.de/dam/jcr%3A6d67f496-ee16-40fd-b51c-b1161d03da9a/Bef%C3%B6rderungsbedingungen%20der%20DB%20AG%20-%20Stand%2013.12.2026.8482b055f1f59036996337949e7b0450.pdf#page=49)
- **D2** [DB · offline presentation in Navigator](https://www.bahn.de/faq/bc100-digital-internet-zug)
- **D3** [DB · separate Deutschlandticket with BC100](https://www.bahn.de/faq/deutschlandticket-bahncard100-ab-wann)
- **D4** [DB OpenBoards · station arrivals and departures](https://developers.deutschebahn.com/db-api-marketplace/apis/node/288481)
- **D5** [Lufthansa · online check-in and boarding pass availability](https://www.lufthansa.com/us/en/online-check-in-info)
- **D6** [Apple · pass distribution and updates](https://developer.apple.com/documentation/walletpasses/distributing-and-updating-a-pass)
- **D7** [Google Wallet · boarding pass issuance](https://developers.google.com/wallet/tickets/boarding-passes)
- **D8** [Google Wallet · rotating barcodes](https://developers.google.com/wallet/tickets/boarding-passes/resources/rotating-barcodes)
- **D9** [Zügli · service, ticket collection and use](https://xn--zgli-0ra.app/)
- **A1** [Android · BLE background work and companion services](https://developer.android.com/develop/connectivity/bluetooth/ble/background)
- **A2** [Android · Bluetooth runtime permissions](https://developer.android.com/develop/connectivity/bluetooth/bt-permissions)
- **A3** [Android · BluetoothManager and GATT server](https://developer.android.com/reference/android/bluetooth/BluetoothManager)
- **A4** [Android · Keystore and protection levels](https://developer.android.com/privacy-and-security/keystore)
- **A5** [NimBLE-Arduino · CrossPoint-side stack](https://github.com/h2zero/NimBLE-Arduino)
- **A6** [esp-nimble-cpp · Furble-side stack](https://github.com/h2zero/esp-nimble-cpp)
- **P1** [Alipay · guidance on wearable binding and cooperation](https://aipay.alipay.com/article/4212)
- **P2** [Alipay · watch payment service terms](https://render.alipay.com/p/yuyan/180020010001201259/bank/WatchPay.htm?page=WatchPay)
- **P3** [Alipay · merchant barcode payment](https://global.alipay.com/product-detail.htm?bizCode=OPEN_OFFLINE_PAYMENT-Barcode)
- **P4** [Huawei · supported Alipay wearable onboarding](https://consumer.huawei.com/cn/support/content/zh-cn15818839/)
- **P5** [WeChat Pay · Quick Pay merchant integration](https://pay.wechatpay.cn/doc/global/v3/en/4012356358)
- **P6** [Weixin Pay · merchant payment code protocol](https://pay.wechatpay.cn/doc/v3/partner/4012081932)
- **P7** [Weixin Pay · expired authorization code handling](https://pay.wechatpay.cn/doc/v3/institution/4019831087)
- **P8** [Huawei · Weixin watch binding, limits and revocation](https://consumer.huawei.com/cn/support/content/zh-cn16053539/)
- **P9** [Huawei · account and device restrictions](https://consumer.huawei.com/cn/support/content/zh-cn15850180/)
- **P10** [UnionPay International · QR payment directions](https://www.unionpayintl.com/en/servicesProducts/MobilePayment/QRCodePayment/)
- **P11** [EMVCo · consumer and merchant-presented QR](https://www.emvco.com/emv-technologies/qr-codes/)
- **P12** [Google Wallet · NFC requirements](https://support.google.com/wallet/answer/12059876?hl=en)
- **P13** [Apple · payment security architecture](https://support.apple.com/en-gb/guide/security/seccb53a35f0/1/web/1)
- **P14** [PayPal DE · QR payment and receipt](https://www.paypal.com/de/cshelp/article/wie-kann-ich-paypal-qr-code-verwenden-um-zahlungen-zu-senden-oder-zu-empfangen--help1113)
- **P15** [Revolut · personal payment request links](https://help.revolut.com/en-DE/help/transfers/payment-links/revolut-me-link/)
- **P16** [Wero · person-to-person payments and QR](https://wero-wallet.eu/de/geld-senden)
- **P17** [EPC · SEPA credit transfer QR data capture](https://www.europeanpaymentscouncil.eu/document-library/guidance-documents/quick-response-code-guidelines-enable-data-capture-initiation?documents_id=607)
- **S1** [CrossPoint Simulator · SDL, script runner and X4 Classic](https://github.com/crosspoint-reader/crosspoint-simulator)
- **S2** [Bumble · programmable BLE peers and virtual links](https://github.com/google/bumble)
- **S3** [Espressif · ESP emulator project, evaluate target coverage](https://github.com/espressif/esp-emulator)
- **S4** [Nordic · Power Profiler Kit II](https://www.nordicsemi.com/Products/Development-hardware/Power-Profiler-Kit-2)
- **S5** [Nordic · nRF Sniffer for Bluetooth LE](https://www.nordicsemi.com/Products/Development-tools/nRF-Sniffer-for-Bluetooth-LE)
- **S6** [Nordic · nRF Connect for Mobile](https://www.nordicsemi.com/Products/Development-tools/nRF-Connect-for-mobile)
- **S7** [ZXing-C++ · independent multi-format decoding](https://github.com/zxing-cpp/zxing-cpp)
- **S8** [KDE Itinerary · travel document parsing and fixtures](https://github.com/KDE/kitinerary)
- **S9** [UIC · railway barcode library](https://github.com/UnionInternationalCheminsdeFer/UIC-barcode)
- **S10** [Gadgetbridge · card integrations on supported watches](https://gadgetbridge.org/basics/integrations/cards/)
- **S11** [Railway subscriptions · alternate client models](https://pub.dev/documentation/railway_subscriptions/latest/)
- **S12** [DB PKPass · community conversion reference](https://github.com/xi/db-pkpass)
- **S13** [UIC 918.3 · independent rail format reference](https://github.com/justusjonas74/uic-918-3)
- **S14** [Catima · community pass support discussion 2932](https://github.com/CatimaLoyalty/Android/issues/2932)
- **S15** [ÖPNV Wallet · alternative transit workflow](https://oepnv-wallet.de/)
- **X1** [CrossInk · alternative reader, installation and recovery](https://github.com/uxjulia/CrossInk)
- **X2** [Passes · Licorice app listing](https://inkapp.xteink.com/129-passes)
- **X3** [Inkemu · alternative Lua emulator](https://github.com/ermakov-oleg/inkemu)
- **X4** [Xteink · app studio](https://xtapp-ai.xteink.cc/studio)
- **X5** [InkDrop · book transfer design reference](https://inkapp.xteink.com/1649-inkdrop)
- **X6** [BLE Xteink · ecosystem transport experiments](https://github.com/marginalia-os/ble-xteink)
- **X7** [Glance DailyAgenda · offline agenda inspiration](https://github.com/Finch-Ing/Glance-DailyAgenda)
- **X8** [Xteink companion BLE · phone integration candidate](https://github.com/DarkStarDS9/xteink-companion-ble)
- **X9** [Terramoto · alternative CrossPoint branch](https://github.com/Terramoto/Crosspoint-Reader)
- **X10** [CrossPoint · community BLE discussion 3949](https://github.com/crosspoint-reader/crosspoint-reader/discussions/3949)
- **X11** [CrossPoint BLE · alternate BLE implementation](https://github.com/Viewls2/crosspoint-ble)
- **X12** [Pocket Daily · alternative daily dashboard](https://github.com/puritysb/pocket-daily-firmware)
- **X13** [Touch Licorice apps · app design reference](https://github.com/omer-faruq-xteink/touch-licorice-apps)
- **X14** [Furble upstream · compare device fixes before porting](https://github.com/gkoh/furble)
- **P18** [Stripe · payment link sharing and QR](https://docs.stripe.com/payment-links/share)
- **P19** [Wise · request money and availability](https://wise.com/help/articles/2WvlZST6DiDMUBhyl1N4zM/how-do-i-request-money)
- **P20** [Alipay+ · merchant-presented mode](https://docs.alipayplus.com/alipayplus/alipayplus/product_intro/cscanb)
- **C10** [CrossPoint · sleep image selection and last screen handling](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/src/activities/boot_sleep/SleepActivity.cpp)
- **R1** [X · Bahnblogstelle on the change to digital issuance, indexed excerpt](https://x.com/Bahnblogstelle/status/2044348478222929952)
- **R2** [Reddit · first week of digital BC100, r/deutschebahn](https://www.reddit.com/r/deutschebahn/comments/1ubtc25/eine_woche_digitale_bahncard_100_was_sind_eure/)
- **R3** [Reddit · issue and PDF options, r/drehscheibe](https://www.reddit.com/r/drehscheibe/comments/1vnmfp8/bc100_alternativlos_digital/)
- **R4** [Mastodon · Bianca Kastl, indexed media description only](https://mastodon.social/@bkastl/media)
- **R5** [Drehscheibe · single-tap PDF crop and card-size copy](https://www.drehscheibe-online.de/foren/read.php?003,11549642,page=1)
- **R6** [Drehscheibe · September Wallet report and PDF fallback](https://www.drehscheibe-online.de/foren/read.php?003,11549642,11567674,page=2)
- **R7** [Drehscheibe · November reports on Wallet and laptop presentation](https://www.drehscheibe-online.de/foren/read.php?003,11596892,page=1)
- **R8** [DB · linking, retrieving and presenting the digital BC100](https://www.bahn.de/angebot/bahncard/vorteile/digitalebahncard100)
- **I1** [Interrail · which conditions apply by acquisition date](https://www.interrail.com/en/terms-conditions/interrail-pass-conditions-of-use)
- **I2** [Interrail · v19, travel day, authentication and inspection](https://www.interrail.com/content/dam/_new-structure/doc/terms/v19_interrail_pass_conditions_of_use.pdf)
- **I3** [Interrail · Rail Planner activation and ticket workflow](https://www.interrail.com/en/interrail-passes/interrail-mobile-pass/getting-started)
- **I4** [Interrail · inspection and platform gates](https://www.interrail.com/en/support/already-bought-pass/mobile-pass-ticket-inspection)
- **I5** [Interrail · 24-hour check and foreground app use](https://www.interrail.com/en-int/support/already-bought-pass/do-i-need-to-be-online-to-use-the-app-s-other-features-)
- **I6** [Interrail · conflicting three-day FAQ entry](https://www.interrail.com/en/interrail-passes/interrail-mobile-pass/mobile-pass-faq/do-i-need-to-be-online-to-show-my-ticket-)
- **I7** [Interrail · reservation delivery and mandatory printing](https://www.interrail.com/en/book-reservations/your-reservation-is-booked)
- **I8** [Interrail · home-country journeys and connections](https://www.interrail.com/en/interrail-passes/what-is-interrail/travel-your-own-country)
- **I9** [Interrail community · My Trip links are snapshots](https://community.interrail.com/interrail-passes-41/copy-of-mytrip-to-travel-partner-9113)
- **I10** [Interrail community · 2026 app-to-app trip sharing example](https://community.interrail.com/interrail-passes-41/share-trip-to-partners-device-21253)
- **I11** [Interrail community · Global Pass plus BC100, tariff border examples](https://community.interrail.com/interrail-passes-41/interrail-global-pass-with-bahncard-100-2646)
- **N1** [DB · complete BahnBonus status comparison and upgrade rules](https://www.bahn.de/service/bahnbonus/status-level)
- **N2** [DB · benefit terms, guests, drinks, seating and renewal](https://www.bahn.de/faq/pk/service/bahnbonus/statusvorteile)
- **N3** [DB · Platinum dining, companion travel and reservations](https://www.bahn.de/service/bahnbonus/status-level/platin)
- **N4** [DB · dining points, vouchers and checkout](https://www.bahn.de/service/bahnbonus/bahnbonus-bordgastronomie)
- **N5** [DB · lounges, station directories, access and guest policy](https://www.bahn.de/service/zug/db-lounge)
- **N6** [DB · BahnBonus app and exclusive features](https://www.bahn.de/service/mobile/bahnbonus-app)
- **N7** [DB · reward journey categories and variable points prices](https://www.bahn.de/service/bahnbonus/bahnbonus-freifahrtpraemien)
- **N8** [DB · promotional and stored-value voucher conditions](https://www.bahn.de/service/gutscheine/gutscheine-einloesen)
- **N9** [DB · reward catalogue and redemption](https://bahnbonus-praemienwelt.de/)
- **N10** [robbi5/bahnbonus · historical client research, no support guarantee](https://github.com/robbi5/bahnbonus)
- **N11** [Lufthansa · lounge access and boarding-pass requirements](https://www.lufthansa.com/de/de/admission-rules.html)
- **N12** [Miles & More · eVoucher use and account information](https://www.miles-and-more.com/it/en/program/status-benefits/evoucher.html)
- **N13** [ALL Accor · membership terms section 9.8, welcome drinks](https://all.accor.com/a/en/loyalty-program/legal/terms-and-conditions.html)
- **N14** [DB · BahnBonus Android package listing](https://play.google.com/store/apps/details?id=com.deutschebahn.bahnbonus)
- **E1** [40C3 · ticket delivery, mobile admission and vouchers](https://events.ccc.de/congress/2026/infos/tickets/)
- **E2** [FOSDEM 2027 · admission FAQ](https://fosdem.org/2027/faq/)
- **E3** [pretix · ticket secrets and merchandise scans](https://docs.pretix.eu/guides/ticket-secrets/)
- **E4** [pretix · organizer-side check-in semantics](https://docs.pretix.eu/dev/api/resources/checkin.html)
- **E5** [EVENTIM.Pass · app retrieval and screenshot rules](https://www.eventim.de/faq/de_de/category/eventimpass/subcategory/eventimpass/wie-kann-ich-meine-eventim-pass-tickets-abrufen/)
- **E6** [EVENTIM.Pass · delivery, offline use and transfer](https://www.eventim.de/campaign/pass/)
- **E7** [EVENTIM · separate combined public transport tickets](https://www.eventim.de/campaign/kombiticket/)
- **E8** [Ticketmaster · mobile-only entry in Germany](https://help.ticketmaster.de/hc/en-us/articles/36699925029521-Can-I-print-my-mobile-ticket-and-take-the-paper-ticket-to-get-in)
- **E9** [Ticketmaster · moving barcodes and device storage](https://help.ticketmaster.com/hc/en-us/articles/26584309038353-Why-do-my-tickets-have-a-moving-barcode)
- **E10** [Google Wallet · event redemption and security options](https://developers.google.com/wallet/tickets/events/use-cases/redemption-methods)
- **E11** [Google Wallet · event-specific rotating barcodes](https://developers.google.com/wallet/tickets/events/resources/rotating-barcodes)
- **C11** [CrossPoint · OPDS, Calibre Wireless and progress settings](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/USER_GUIDE.md)
- **C12** [CrossPoint · OPDS transport delegates to HttpDownloader](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/src/network/OpdsHttpTransport.cpp)
- **C13** [CrossPoint · download and TLS client setup](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/src/network/HttpDownloader.cpp)
- **C14** [CrossPoint · sync transport configuration](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/src/sync/SyncRequest.cpp)
- **C15** [CrossPoint · KOReader progress boundary](https://github.com/crosspoint-reader/crosspoint-reader/blob/ba853763a557c9a7ab407ca3f4d18a3a00c47804/src/sync/SyncEngine.h)
- **F17** [Furble · test targets and dependencies](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/tests/host/CMakeLists.txt)
- **F18** [Furble · Android and Apple companion test coverage](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/docs/companion-test-coverage.md)
- **F19** [Furble · portable saved-camera index](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/lib/furble/protocol/CameraListProtocol.cpp)
- **F20** [Furble · portable Fujifilm codec](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/lib/furble/protocol/FujifilmProtocol.cpp)
- **F21** [Furble · portable advertisement parsing](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/lib/furble/protocol/AdvertisementProtocol.cpp)
- **F22** [Furble · existing host and client lifecycle](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/lib/furble/Camera.cpp)
- **Y1** [Bundesbank · contactless cards and terminals](https://www.bundesbank.de/de/aufgaben/themen/kontaktlos-einfach-und-bequem-bezahlen-665072)
- **Y2** [China government · overseas visitor payment options and cash](https://english.www.gov.cn/news/202404/11/content_WS6617c858c6d0868f4e8e5f4d.html)
- **Y3** [Beijing · subway bank cards, smart cards and station tickets](https://english.beijing.gov.cn/travellinginbeijing/transportation/beijingsubway/202512/t20251229_4374803.html)
- **Y4** [Shanghai · contactless gates and e-CNY acceptance](https://english.shanghai.gov.cn/en-Individuals-Transportation-PublicTransport/20260813/f257d5c373db4da3a8bde717b9f46b27.html)
- **Y5** [Bank of China · visitor hard-wallet issuance in Shenzhen](https://wap.bankofchina.com/bif/bi1/202404/t20240422_24934704.html)
- **Y6** [Beijing · BEIJING PASS use and support](https://english.beijing.gov.cn/specials/transportationcard/index.html)
- **Y7** [Huawei · mainland devices, Alipay offline binding, tap and limits](https://consumer.huawei.com/cn/support/content/zh-cn00737001/)
- **Y8** [Alipay · scanned barcode becomes invalid even on failure](https://global.alipay.com/developer/helpcenter/detail?_route=sg&categoryId=67616&knowId=201602452335&sceneCode=AC_DEV)
- **Y9** [Google · separate watch card allows payment without phone](https://support.google.com/wallet/answer/12059876?hl=en)
- **Y10** [Garmin · wallet unlock and wrist removal](https://www8.garmin.com/manuals/webhelp/GUID-708A8F4D-9A78-49CF-9528-DE109BBCC472/EN-US/GUID-109340CD-8504-4FA8-9E70-83A071C6CC86.html)
- **Y11** [Apple · Apple Watch payment workflow](https://support.apple.com/guide/watch/make-purchases-with-apple-pay-apdbe9c11bba/watchos)
- **Y12** [Apple · limited Express Mode power reserve](https://support.apple.com/en-us/105123)
- **Y13** [Google · Pixel contactless payment requirements](https://support.google.com/pixelphone/answer/3470787?hl=en)
- **Y14** [Swatch · battery-independent payment component](https://www.swatch.com/de-de/swatch-pay/how-it-works.html)
- **Y15** [Fidesmo · wearable payments and bank support](https://fidesmo.com/de/consumer/fidesmo-pay/)
- **Y16** [Pagopace · passive NFC payment rings](https://www.pagopace.de/collections/nfc-bezahlringe)
- **Y17** [dm · digital gift card issued as PDF](https://www.dm.de/services/services-im-markt/geschenkkarten-3480686)
- **Y18** [Rossmann · printable store voucher and redemption](https://www.rossmann.de/de/service-und-hilfe/geschenkgutscheine)
- **Y19** [DB · distribution of reward vouchers via BahnBonus](https://www.bahn.de/faq/wie-lange-dauert-die-zustellung-meiner-praemie)
- **J1** [Jellyfin · OPDS plugin root and authentication](https://github.com/jellyfin/jellyfin-plugin-opds)
- **J2** [Jellyfin · OPDS routes and authorization at reviewed revision](https://github.com/jellyfin/jellyfin-plugin-opds/blob/423b19ae5041c577c1fcf7f594ecb67723dd9dcf/Jellyfin.Plugin.Opds/OpdsApi.cs)
- **J3** [Jellyfin · EPUB metadata provider](https://github.com/jellyfin/jellyfin/blob/c8635f98cac37ff11f35db4792d554e54716acd2/MediaBrowser.Providers/Books/OpenPackagingFormat/EpubProvider.cs)
- **J4** [Moonfin · supported libraries and readers](https://github.com/Moonfin-Client/Moonfin-Core/blob/8e42e9cefa152ec41ce1217ea44daf70d005194d/README.md)
- **J5** [Moonfin · EPUB location, server features and progress](https://github.com/Moonfin-Client/Moonfin-Core/blob/8e42e9cefa152ec41ce1217ea44daf70d005194d/lib/ui/screens/playback/book_reader_screen.dart)
- **J6** [Readarr · upstream retirement notice](https://github.com/Readarr/Readarr/blob/develop/README.md)
- **J7** [Chaptarr · collection manager and Readarr fork](https://github.com/Chaptarr/chaptarr)
- **J8** [Shelfmark · requests and library integrations](https://github.com/calibrain/shelfmark)
- **J9** [Calibre · content server options and authentication](https://manual.calibre-ebook.com/generated/en/calibre-server.html)
- **J10** [CrossPoint · Calibre device plugin](https://github.com/crosspoint-reader/calibre-plugins)
- **J11** [BookLore · legacy feature set and successor notice](https://github.com/booklore-app/booklore)
- **J12** [BookOrbit · OPDS setup](https://github.com/bookorbit/bookorbit-site/blob/main/src/content/docs/opds.md)
- **J13** [Grimmory · alternate library candidate](https://github.com/grimmory-tools/grimmory)
- **AER1** [Lufthansa · online check-in, exclusions and printable pass](https://www.lufthansa.com/de/de/online-check-in-info)
- **AER2** [Lufthansa · automatic check-in conditions and timing](https://www.lufthansa.com/de/de/automatic-check-in)
- **AER3** [Lufthansa · app capabilities and baggage notifications](https://www.lufthansa.com/by/en/digital-travel-companion)
- **AER4** [Lufthansa · bag receipts, tracking and carousel](https://www.lufthansa.com/al/de/digitale-gepaeckservices)
- **AER5** [Lufthansa developer · operations and access categories](https://developer.lufthansa.com/docs/read/api_details/operations/Flight_Status)
- **AER6** [Lufthansa developer · flight status fields and exceptions](https://developer.lufthansa.com/docs/read/api_details/operations/Flight_Status_Response)
- **AER7** [Lufthansa developer · partner check-in deep links](https://developer.lufthansa.com/docs/read/api_partner/customer_deeplinks/Checkin_Deeplinks)
- **AER8** [Miles & More · service card and Apple Wallet](https://www.miles-and-more.com/de/de/general-information/help-and-contact/help/adding-card-to-apple-wallet.html)
- **AER9** [Lufthansa · electronic bag tags](https://www.lufthansa.com/de/de/electronic-bag-tags)
- **AER10** [KItinerary · Lufthansa pass fixture example](https://github.com/KDE/kitinerary/blob/master/autotests/pkpassdata/lufthansa.json)
- **AER11** [Lufthansa · rail feeder and Rail&Fly overview](https://www.lufthansa.com/no/en/lufthansa-express)
- **AER12** [Lufthansa · Express Rail timing and separate passes](https://www.lufthansa.com/fr/en/lufthansa-express-rail)
- **Y20** [Tencent · Weixin palm pilot on an airport rail line](https://www.tencent.com/en-us/articles/2201785.html)
- **Y21** [Apple · watch functions away from the paired iPhone](https://support.apple.com/guide/watch/use-applewatch-without-its-paired-iphone-apd0443fb403/watchos)
- **Y22** [Swatch · PIN and insertion fallback](https://www.swatch.com/en-us/swatchpay.html)
- **AER13** [Lufthansa · Express Rail briefing and City-Ticket](https://www.lufthansa.com/qa/en/prepare-for-your-trip/getting-to-and-from-the-airport/lufthansa-express-rail-briefing)
- **Y23** [Google · which passes appear on Wear OS](https://support.google.com/wallet/answer/14260807?hl=en)
- **F23** [Furble · Android app build configuration](https://github.com/MaxRink/furble/blob/c008086862b9f56941b0cce6ac6544a0d4983a3b/companion/android/app/build.gradle.kts)
- **A7** [Apple · building and signing pass packages](https://developer.apple.com/documentation/walletpasses/building-a-pass)
- **A8** [Google · issuer object API reference](https://developers.google.com/wallet/reference/rest)
- **BL1** [Android · protect sensitive BLE data at the application layer](https://developer.android.com/develop/connectivity/bluetooth/ble/ble-overview)
- **BL2** [Espressif · NimBLE security callbacks, pairing and bonding](https://docs.espressif.com/projects/esp-techpedia/en/latest/esp-friends/advanced-development/ble-application-note/connection.html)
- **BL3** [Bleak · desktop GATT client, pairing and disconnect semantics](https://bleak.readthedocs.io/en/latest/api/client.html)
- **BL4** [IETF · TLS 1.3, client authentication and reliable stream requirement](https://www.rfc-editor.org/rfc/rfc8446.html)
- **BL5** [Espressif · Mbed TLS capabilities, versions and configuration](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/protocols/mbedtls.html)
- **BL6** [Espressif · S3 clock sources and BLE sleep configuration](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/kconfig-reference.html)
