# Android/app reverse-engineering workstream

Status: **partial artifacts analyzed (static only)**. On 22 Dec 2026 the
user's Pixel was attached and the DB Navigator 26.23.2, Rail Planner 54.11.0
and BahnBonus 3.9.0b2713381 split APK sets were pulled to a workspace outside
git. Their manifests, resources and JADX trees were inspected; reports are in
`re/db-navigator/`, `re/rail-planner/` and `re/bahnbonus/`, with the broader
API surface in `docs/research/review-api-surface.md`. No login, network call,
ticket/voucher action or live account was used.

Lufthansa, Miles & More and Accor now have a deep static report
(`docs/research/review-lufthansa-miles-accor.md`). No Alipay/WeChat artifact was
present in the pulled set, so those remain unanalyzed. EVENTIM.Pass,
Ticketmaster and unrelated travel APKs are also still unanalyzed. The Phase 0
dynamic checks (OAuth redirect ownership, fresh Motics enrollment, BahnBonus
token acquisition) remain untested.

This work is for interoperability and user-visible export/display questions.
It does not authorize bypassing signatures, certificate pinning, integrity
checks, account controls, issuer rules or payment authorization. Do not extract
or publish live tickets, account tokens, personal data or signing material.

## Targets and questions

Package IDs must be verified from the supplied APK; the values below are
starting points, not claims.

| Priority | Target | Package (verify) | Questions that matter to the X4C plan |
| --- | --- | --- | --- |
| P0 | DB Navigator | `de.hafas.android.db` | **Static report complete:** device-binding statuses, Motics/attestation API, materialization endpoints, ticket model, PDF exceptions, deep links, local caches. BC100-specific source/acceptance remains dynamic/unknown. |
| P0 | Interrail Rail Planner | `org.eurail.railplanner` | **Static report complete:** Cognito app clients, device registration, pass/ticket/security-image endpoints, image tokens, encrypted local image DB, `FLAG_SECURE`/KeyGuard, offline/refresh strings. Exact lifecycle remains runtime-tested only. |
| P0 | BahnBonus | `com.deutschebahn.bahnbonus` | **Static report complete:** OIDC client/scopes, loyalty/benefits/rewards/voucher APIs, Aztec payload/render/brightness, Room cache, production `FLAG_SECURE` helper, backup/auth-state risk. Rotation/redemption lifetime remains runtime-tested only. |
| P1 | Lufthansa | `com.lufthansa.android.lufthansa` | **Static report complete:** OneID OAuth/PKCE/DPoP/Approov, server-issued HTML/PKPass/PDF boarding passes, M&M status/mileage read, service-card QR, deep links, screenshot/export limits. Live pass remains official-app only. |
| P1 | Miles & More | `com.plannet.milesandmoreapp` | **Static report complete:** OAuth/PKCE/DPoP/Approov, Flutter secure storage, loyalty/statement surface, separate injected DB banking module (2-hour barcode belongs to banking). Attestation/client registration is the gate. |
| P1 | Accor | `com.accor.appli.hybrid` | **Static report complete:** DaVinci/Ping OIDC without observed PKCE, exported redirect handler, Tink refresh token, GraphQL loyalty/bookings, PairIP/ThreatMetrix, Duve key handoff. Live passes/keys stay official. |
| P1 | EVENTIM.Pass | package to verify | Screenshot/offline/transfer rules; static vs rotating; add-on and Kombiticket separation. |
| P1 | Ticketmaster | package to verify | Moving-barcode interval; device binding; app-only restrictions; whether any static issuer document exists. |
| P2 | Alipay / WeChat | `com.eg.android.AlipayGphone`, `com.tencent.mm` | Not present in the pulled artifacts, so **unanalyzed**. Payer vs payee QR paths, wearable provisioning/offline claims, expiry/refresh, official SDK/deep-link surfaces. Never extract or replay payment credentials. |
| P2 | DB/airport/transit companion apps | as needed | Only for a concrete display/export question; do not expand into account automation. |

Open-source projects are reviewed from source, not decompiled: Zügli,
FossWallet, KDE Itinerary, ZXing-C++, pretix, Jellyfin/Moonfin and UIC
barcode/918.3 references.

## Artifact handling

1. Obtain the APK/split set from the user's own installation (`pm path` +
   `adb pull`) or an official/authorized source. Do not send an account,
   ticket, wallet token or device backup. A split APK set is one artifact.
2. Record target name, version name/code, package, min/target SDK, split names,
   source, acquisition date and SHA-256 of every file. Store binaries outside
   the repository; never commit them.
3. Use a static-only first pass. Do not sign in, bypass integrity checks,
   disable pinning, hook a live account or run a payment/inspection flow.
4. Keep findings at class/method/string level. Redact names, IDs, tokens,
   PNRs, barcodes, certificate pins and raw payloads. A digest of a public
   package is allowed; a digest of a personal ticket is not.
5. Separate observed/static facts, inferred behavior and runtime-confirmed
   behavior. A decompiled branch is not proof that a server accepts the result.
6. A second pass with a test account/device needs a separate written scope and
   an issuer-authorized test path. It is not part of the default queue.

## Static pass (per artifact)

```sh
# One directory per target, outside the repo.
sh tools/apk_inventory.sh /absolute/path/to/target.apk /absolute/path/to/out

# The script records manifests and searches for export/display surfaces; it
# never installs, launches, signs in to, or modifies the APK.
```

Look for:

- `AndroidManifest.xml` exported components, deep links, FileProvider paths,
  share/print/view intents, associated domains and wallet integrations.
- `ACTION_SEND`, `ACTION_VIEW`, `createChooser`, `PrintManager`,
  `PdfDocument`, `FileProvider`, `ContentProvider`, `Wallet`, `PassKit`,
  `pkpass`, MIME types and save/export activities.
- Barcode/QR libraries and the class that constructs the displayed payload.
  Distinguish a generated code from an image downloaded from the issuer.
- Offline cache/database names, encryption/Keystore use, expiry/refresh logic,
  device-binding identifiers and root/integrity checks. Do not bypass them.
- Flutter/React Native/Kotlin/Java/native boundaries. A Flutter app needs
  `libapp.so`/asset inspection, not only JADX Java output.
- PDF/print generation and whether the exported document contains the same
  barcode as the screen.

Useful tools already present: `jadx`, `apktool`, `apkanalyzer`; optional
`aapt2`, `apkeep`; REA's Android provider requires a caller-supplied JADX MCP
JAR and JDK, so it is not assumed available.

## Deliverables per target

`re/<target>/REPORT.md` plus a machine-readable `facts.json`:

- artifact identity and scope;
- entry points and user-visible export paths;
- symbol/payload source and refresh behavior (observed or unknown);
- offline behavior and storage protection (observed or unknown);
- official-action/deep-link candidates;
- what remains prohibited or unresolved;
- whether the result changes any bundle policy, and if not, why.

A finding never promotes an item to class A or proves issuer acceptance. It can
only establish what the app contains or what a static code path does. The
issuer/field test remains separate.

## Immediate blocker and request

Already available on the attached test device: DB Navigator, BahnBonus, Rail
Planner, Lufthansa, Miles & More and Accor split sets (pulled outside git).
The next artifact request is specifically:

- the EVENTIM.Pass or Ticketmaster APK/split set for the next deep view, or an
  Alipay/WeChat artifact if payment-code behavior is in scope; or
- an approved sacrificial test account and a spare device for Phase 0 OAuth/
  Motics checks. Never use the live BC100 account for those tests.

Without a supplied/verified artifact or test account, the correct status is
**untested**, not "reverse engineered". This is recorded in the refined plan's
RE gate rather than filled with guesses.

To export from your own Android device (never share account data):

```sh
adb devices -l
adb shell pm list packages | grep -Ei 'bahn|interrail|eurail|alipay|wechat|tencent|eventim|ticketmaster|lufthansa|bahnbonus'
adb shell pm path com.deutschebahn.bahnbonus
adb pull /data/app/.../base.apk /absolute/path/outside/repo/com.deutschebahn.bahnbonus/base.apk
```

For split APKs, pull every path printed by `pm path` into one directory and
record the package version (`adb shell dumpsys package <pkg> | grep version`).
