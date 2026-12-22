#!/usr/bin/env python3
"""Offline verification intended for a fresh laptop with no network.

Checks the synthetic bundles, two-slot publication, frame geometry and source
register consistency. Optional ZXing decoding is exercised by tests/test_frame,
not here, so this script has no third-party requirements.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from x4c_travel import bundle, frame, link  # noqa: E402

KEY = bytes.fromhex(json.loads((ROOT / "fixtures/keys/synthetic.json").read_text())["key_hex"])


def main() -> int:
    g1 = (ROOT / "fixtures/bundles/synthetic-g1.x4ct").read_bytes()
    g2 = (ROOT / "fixtures/bundles/synthetic-g2.x4ct").read_bytes()
    m1, a1 = bundle.parse_bundle(g1, KEY)
    m2, a2 = bundle.parse_bundle(g2, KEY)
    assert m1["generation"] == 1 and m2["generation"] == 2
    assert len(a1) == 2 and all(a.role in bundle.ROLES for a in a1.values())
    for aid, asset in {**a1, **a2}.items():
        if asset.role == "symbol":
            assert len(asset.data) == bundle.FRAME_BYTES
            assert (asset.width, asset.height) in bundle.FRAME_SIZES

    store = bundle.TwoSlotStore()
    store.initialize()
    r1 = store.publish(g1, KEY)
    r2 = store.publish(g2, KEY)
    assert (r1.slot, r2.slot) == ("a", "b")
    best = store.load_best(KEY)
    assert best is not None and best[0]["generation"] == 2
    # A corrupt newest commit must not silently resurrect generation 1.
    store.files["travel-data/b/commit.cbor"] = b"\x00"
    assert store.load_best(KEY) is None

    # Fake link: unchanged generation moves no artwork; g2 commits.
    store2 = bundle.TwoSlotStore()
    store2.initialize()
    receiver = link.FakeReceiver(store2, KEY)
    assert link.FakeTransfer(link.SenderTransfer(g1, KEY), receiver).run() == "committed"
    assert link.FakeTransfer(link.SenderTransfer(g1, KEY), receiver).run() == "unchanged"
    assert link.FakeTransfer(link.SenderTransfer(g2, KEY), receiver).run() == "committed"

    # Optical fixtures are valid 48,000-byte 1-bpp frames even without Pillow.
    cases = json.loads((ROOT / "fixtures/optical/cases.json").read_text())
    for name, case in cases.items():
        data = (ROOT / "fixtures/optical" / case["frame"]).read_bytes()
        body = data.split(b"\n", 2)[2]
        assert len(body) == frame.FRAME_BYTES, name
        assert data.startswith(f"P4\n{case['width']} {case['height']}\n".encode()), name

    sources = json.loads((ROOT / "spec/sources.json").read_text())
    assert len(sources) == 222  # register from the original 70-page PDF
    print("verify_offline: PASS")
    print(f"bundles: g1={len(g1)} B, g2={len(g2)} B; assets={len(a1)}/{len(a2)}")
    print(f"optical fixture cases: {len(cases)}; source IDs: {len(sources)}")
    print("scope: synthetic/host only; no radio, hardware, optical scan or issuer check")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:  # noqa: BLE001
        print(f"verify_offline: FAIL: {exc}", file=sys.stderr)
        raise SystemExit(1)
