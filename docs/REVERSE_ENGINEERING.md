# Android/app reverse-engineering workstream

Status: **artifact-blocked**. No target APK is present in the workspace, no
Android device is attached (`adb devices` is empty), and the public APK mirrors
tried from this host were unreachable. There is therefore no APK finding in this
repository yet. The workstream is prepared so the first supplied artifact can
be handled reproducibly.

This work is for interoperability and user-visible export/display questions.
It does not authorize bypassing signatures, certificate pinning, integrity
checks, account controls, issuer rules or payment authorization. Do not extract
or publish live tickets, account tokens, personal data or signing material.

## Targets and questions

Package IDs must be verified from the supplied APK; the values below are
starting points, not claims.

| Priority | Target | Package (verify) | Questions that matter to the X4C plan |
| --- | --- | --- | --- |
| P0 | DB Navigator | `de.hafas.android.db` | Where is the current BC100 Aztec sourced? Is there a user-visible PDF/download/share/print route? What is cached offline? Does it rotate or change on refresh? Is there a documented deep link for the official action? |
| P0 | Interrail Rail Planner | Play listing "Eurail/Interrail Rail Planner"; package to verify | Is My Pass → Show ticket reachable offline? What is the exact barcode symbology and source lifecycle? Is there a permitted export? What changes on traveler/day/leg edits? |
| P0 | BahnBonus | `com.deutschebahn.bahnbonus` | Which benefits are app-only QR/scan flows versus printable/PDF? Are status and dining/lounge codes rotating or device-bound? What does the app show offline? |
| P1 | Lufthansa | package to verify | Is a printable pass or issuer-provided pkpass/PDF available? What is stored offline? Are baggage/lounge/status views app-account-only? |
| P1 | EVENTIM.Pass | package to verify | Screenshot/offline/transfer rules; static vs rotating; add-on and Kombiticket separation. |
| P1 | Ticketmaster | package to verify | Moving-barcode interval; device binding; app-only restrictions; whether any static issuer document exists. |
| P2 | Alipay / WeChat | `com.eg.android.AlipayGphone`, `com.tencent.mm` | Payer vs payee QR paths, wearable provisioning/offline claims, expiry/refresh, official SDK/deep-link surfaces. Never extract or replay payment credentials. |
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

To start, provide one of:

- the target APK or split APK set pulled from your own device, with version and
  source; or
- an official download URL reachable from this host; or
- attach the Android device and authorize `adb pull` for the specific packages.

Without an artifact, the correct status is **untested**, not "reverse
engineered". This is recorded in the refined plan's RE gate rather than filled
with guesses.

To export from your own Android device (never share account data):

```sh
adb devices -l
adb shell pm list packages | grep -Ei 'bahn|interrail|eurail|alipay|wechat|tencent|eventim|ticketmaster|lufthansa|bahnbonus'
adb shell pm path com.deutschebahn.bahnbonus
adb pull /data/app/.../base.apk /absolute/path/outside/repo/com.deutschebahn.bahnbonus/base.apk
```

For split APKs, pull every path printed by `pm path` into one directory and
record the package version (`adb shell dumpsys package <pkg> | grep version`).
