# R06 / cross-language bundle-v1 decoder evidence

- **ID/scope:** R06 (refined queue), decoder slice of W05/W07. Independent
  Kotlin and C++ readers for the frozen `bundle-v1` manifest, envelope and
  assets. No display, storage, SD import, BLE or issuer integration yet.
- **Implementation commits:**
  - Kotlin/TripDeck `feat/bundle-v1-decoder`: `33339231570e0ebd3099b5a0da56065a01015b78`
  - C++/CrossPoint `feat/bundle-v1-decoder`: `6178e4cdd1a0b22ead8f73fe03f155f51e3e91fb`
  - Reference fixes in this kit: `a607e37` (signed times), `00d031c`
    (kind/authority matrix), `a38cd4d` (boolean schema version).
- **Baseline/dependencies:** CrossPoint `ba853763…`, FreeInk submodule
  `564922d…`; TripDeck `main` at `b1ed243`; spec `spec/bundle-v1.md`; public
  synthetic key `fixtures/keys/synthetic.json`. Kotlin JDK 17, no external
  CBOR/JSON library. C++17, no Arduino/NimBLE dependency, isolated SHA-256/HMAC.
- **Changed files:** Kotlin `app/src/main/java/dev/maxrink/tripdeck/core/bundle/`
  (`BundleV1.kt`, `Cbor.kt`, `BundleV1Error.kt`) and `BundleV1Test.kt`;
  C++ `lib/TravelCore/{BundleV1,Sha256,ByteRange}.{h,cpp}` and
  `test/bundle_v1/`; one `add_subdirectory(bundle_v1)` line in
  `test/CMakeLists.txt`. Synthetic fixtures copied unchanged into both test
  trees.
- **Synthetic inputs:** `fixtures/bundles/synthetic-g1.x4ct` and `g2.x4ct`
  (615-byte manifests; details 155 B `49fa59e1…`; frame `778b037e…`/`f1f9aec2…`;
  manifest SHA-256 `96f6d690…`/`88959556…`). Only fake text, a test-pattern
  frame and an opaque revocation. No ticket, PNR, voucher, payment or identity.
- **Expected/actual:** both decoders produce the same manifest fields, item and
  asset identifiers, view order, asset bytes/digests, dimensions and
  revocations as the Python reference. G1/G2 are byte-identical to the kit
  fixtures. Malformed input is rejected before display; no payload is logged.
- **Commands/results:**
  - `python3 scripts/check.py` → 52 tests OK, 1 optional optical skip.
  - Kotlin `./gradlew testDebugUnitTest` → 68 bundle tests + 7 policy tests,
    0 failures; `lintDebug` green (warnings pre-existing, none in bundle code).
  - C++ host harness → 87/87 GoogleTest cases, 4 suites; `-Werror` clean;
    ASan/UBSan 87/87 with no diagnostics (macOS leak detection unavailable).
  - Differential: both fixtures identical; 1528 re-signed malformed envelopes,
    72 structured field mutations and the exhaustive 112-case
    kind/authority/symbol matrix → **0 divergences** after the fixes.
  - Matrix/test-bite checks: removing the C++ matrix call makes the suite fail;
    Kotlin has independent hardcoded reject pairs and a `v=true` regression.
- **Not run / untested:** real X4C panel, SD two-slot store, cable import,
  BLE/link-v1, sleep/Quick Resume, optical decode, generation floor/rollback,
  issuer or account data. The C++ API requires a contiguous body (up to 4 MiB)
  and is host/test-only until a streaming reader exists; the target has
  ~380 KB usable RAM.
- **Privacy/recovery:** fixtures are synthetic and public; the HMAC key is a
  test vector and the envelope authenticator is explicitly not production key
  custody. Decoders never log payloads; Kotlin `BundleItem.toString()` omits
  label/ID. No hardware or SD state was written. Rollback is the pinned
  baseline; no submodule or PlatformIO change.
- **Status:** decoder slice **PASS** for the cross-language contract, with the
  residuals above. Two-slot store, display policy, text admission and sleep
  privacy are the next ink work (R07/R08/R10); they are not claimed here.
- **Review:** independent Kotlin review CLEAN; independent C++ review CLEAN
  after the matrix fix. Residual non-blocking C++ nit: `Sha256::transform`
  stack schedule is not zeroed; the rest of the key/pad material is.
