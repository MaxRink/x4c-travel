import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from x4c_travel import cbor


class TestCBOR(unittest.TestCase):
    def test_round_trip(self):
        value = {"b": [1, 2, 3], "a": {"z": True, "n": None, "x": b"\x00\xff"}}
        encoded = cbor.dumps(value)
        self.assertEqual(cbor.loads(encoded), value)

    def test_canonical_key_order(self):
        encoded = cbor.dumps({"b": 1, "a": 2, "aa": 3})
        # Major type 5, three pairs; text keys sorted by encoded bytes.
        self.assertEqual(encoded[0], 0xA3)
        self.assertEqual(encoded[1:3], b"\x61a")
        self.assertEqual(encoded[3], 0x02)

    def test_reject_duplicate_and_indefinite(self):
        with self.assertRaises(cbor.CBORError):
            cbor.loads(b"\xa2\x61a\x01\x61a\x02")
        with self.assertRaises(cbor.CBORError):
            cbor.loads(b"\x9f\x01\xff")
        with self.assertRaises(cbor.CBORError):
            cbor.loads(b"\x18\x01")  # non-shortest integer 1

    def test_reject_trailing_and_utf8(self):
        with self.assertRaises(cbor.CBORError):
            cbor.loads(b"\x01\x01")
        with self.assertRaises(cbor.CBORError):
            cbor.loads(b"\x61\xff")

    def test_limits(self):
        with self.assertRaises(cbor.CBORError):
            cbor.loads(b"\x81" * 17 + b"\x00")


if __name__ == "__main__":
    unittest.main()
