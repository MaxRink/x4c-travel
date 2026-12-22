import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from x4c_travel import bundle

KEY = bytes.fromhex(
    "00112233445566778899aabbccddeeff"
    "00112233445566778899aabbccddeeff"
)


class TestBundle(unittest.TestCase):
    def setUp(self):
        self.root, self.assets = bundle.synthetic_assets(1)
        self.data = bundle.build_bundle(self.root, self.assets, KEY)

    def test_round_trip(self):
        manifest, assets = bundle.parse_bundle(self.data, KEY)
        self.assertEqual(manifest["generation"], 1)
        self.assertEqual(set(assets), {bundle.DETAILS, bundle.FRAME})
        self.assertEqual(len(assets[bundle.FRAME].data), bundle.FRAME_BYTES)

    def test_wrong_key(self):
        with self.assertRaises(bundle.BundleError):
            bundle.parse_bundle(self.data, b"x" * 32)

    def test_signed_times_round_trip(self):
        root, assets = bundle.synthetic_assets(1)
        root["created"] = -1
        root["items"][0]["checked"] = -2
        data = bundle.build_bundle(root, assets, KEY)
        manifest, _ = bundle.parse_bundle(data, KEY)
        self.assertEqual(manifest["created"], -1)
        self.assertEqual(manifest["items"][0]["checked"], -2)

    def test_tamper(self):
        bad = bytearray(self.data)
        bad[-1] ^= 0x01
        with self.assertRaises(bundle.BundleError):
            bundle.parse_bundle(bytes(bad), KEY)

    def test_payer_rejected(self):
        root, assets = bundle.synthetic_assets(1)
        root["items"][0]["kind"] = "payer"
        root["items"][0]["authority"] = "issuer-only"
        with self.assertRaises(bundle.BundleError):
            bundle.build_bundle(root, assets, KEY)

    def test_boolean_schema_rejected(self):
        root, assets = bundle.synthetic_assets(1)
        root["v"] = True
        by_id = {asset.id: asset for asset in assets}
        with self.assertRaises(bundle.BundleError):
            bundle.validate_manifest(root, by_id)

    def test_unknown_key_rejected(self):
        root, assets = bundle.synthetic_assets(1)
        root["extra"] = 1
        with self.assertRaises(bundle.BundleError):
            bundle.build_bundle(root, assets, KEY)

    def test_kind_authority_matrix(self):
        for kind, allowed in bundle.KIND_AUTHORITIES.items():
            for authority in bundle.AUTHORITIES:
                root, assets = bundle.synthetic_assets(1)
                root["items"][0]["kind"] = kind
                root["items"][0]["authority"] = authority
                # Details-only view set isolates the authority matrix from the
                # separate symbol-admission rules.
                root["items"][0]["views"] = [bundle.DETAILS]
                details_only = [assets[0]]
                if kind == "payer" or authority not in allowed:
                    with self.assertRaises(bundle.BundleError, msg=f"{kind}/{authority}"):
                        bundle.build_bundle(root, details_only, KEY)
                else:
                    bundle.build_bundle(root, details_only, KEY)

    def test_bad_frame_rejected(self):
        root, assets = bundle.synthetic_assets(1)
        assets[1] = bundle.Asset(bundle.FRAME, bundle.ITEM, "symbol", 480, 800, b"\x00" * 100)
        with self.assertRaises(bundle.BundleError):
            bundle.build_bundle(root, assets, KEY)

    def test_blank_symbol_rejected(self):
        root, assets = bundle.synthetic_assets(1)
        assets[1] = bundle.Asset(bundle.FRAME, bundle.ITEM, "symbol", 480, 800, b"\x00" * bundle.FRAME_BYTES)
        with self.assertRaises(bundle.BundleError):
            bundle.build_bundle(root, assets, KEY)

    def test_generation_must_advance(self):
        store = bundle.TwoSlotStore()
        store.initialize()
        store.publish(self.data, KEY)
        root, assets = bundle.synthetic_assets(1)
        one = bundle.build_bundle(root, assets, KEY)
        with self.assertRaises(bundle.BundleError):
            store.publish(one, KEY)

    def test_two_slot_publication(self):
        store = bundle.TwoSlotStore()
        store.initialize()
        store.publish(self.data, KEY)
        root, assets = bundle.synthetic_assets(2)
        second = bundle.build_bundle(root, assets, KEY)
        result = store.publish(second, KEY)
        self.assertEqual(result.slot, "b")
        loaded = store.load_best(KEY)
        self.assertIsNotNone(loaded)
        self.assertEqual(loaded[0]["generation"], 2)

    def test_old_generation_cannot_restore(self):
        store = bundle.TwoSlotStore()
        store.initialize()
        store.publish(self.data, KEY)
        root, assets = bundle.synthetic_assets(2)
        store.publish(bundle.build_bundle(root, assets, KEY), KEY)
        # Corrupt the newer slot's commit; the floor still forbids the old one.
        store.files["travel-data/b/commit.cbor"] = b"\x00"
        self.assertIsNone(store.load_best(KEY))

    def test_corrupt_floor_fails_closed(self):
        store = bundle.TwoSlotStore()
        store.initialize()
        store.publish(self.data, KEY)
        store.files["state/floor"] = b"\x00"
        self.assertIsNone(store.load_best(KEY))

    def test_missing_asset_fails(self):
        store = bundle.TwoSlotStore()
        store.initialize()
        store.publish(self.data, KEY)
        prefix = "travel-data/a/assets/"
        store.files.pop(prefix + bundle.sha256_hex(self.assets[1].data))
        self.assertIsNone(store.load_best(KEY))


if __name__ == "__main__":
    unittest.main()
