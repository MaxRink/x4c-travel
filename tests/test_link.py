import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from x4c_travel import bundle, link

KEY = bytes.fromhex(
    "00112233445566778899aabbccddeeff"
    "00112233445566778899aabbccddeeff"
)


def g1():
    root, assets = bundle.synthetic_assets(1)
    return bundle.build_bundle(root, assets, KEY)


def g2():
    root, assets = bundle.synthetic_assets(2)
    return bundle.build_bundle(root, assets, KEY)


class TestLink(unittest.TestCase):
    def test_mtu_23_fragment_size(self):
        self.assertEqual(link.max_fragment(23), 18)
        data = b"x" * 100
        seq = 0
        chunks = [data[i : i + 18] for i in range(0, len(data), 18)]
        reassembler = link.SegmentReassembler()
        for chunk in chunks:
            segment = link.encode_segment(seq, chunk, mtu=23)
            self.assertLessEqual(len(segment), 20)
            reassembler.feed(segment, mtu=23)
            seq += 1
        self.assertEqual(bytes(reassembler.buffer), data)

    def test_gap_and_duplicate_rejected(self):
        r = link.SegmentReassembler()
        r.feed(link.encode_segment(0, b"a"))
        with self.assertRaises(link.LinkError):
            r.feed(link.encode_segment(2, b"c"))
        with self.assertRaises(link.LinkError):
            r.feed(link.encode_segment(0, b"a"))

    def test_record_round_trip(self):
        body = b"hello" * 100
        encoded = link.encode_record(link.HELLO, body)
        decoder = link.RecordDecoder()
        self.assertEqual(decoder.feed(encoded), [(link.HELLO, body)])
        with self.assertRaises(link.LinkError):
            link.encode_record(link.HELLO, b"x" * (link.MAX_RECORD + 1))

    def test_transfer_commits_one_generation(self):
        store = bundle.TwoSlotStore()
        store.initialize()
        receiver = link.FakeReceiver(store, KEY)
        transfer = link.FakeTransfer(link.SenderTransfer(g1(), KEY), receiver)
        self.assertEqual(transfer.run(), "committed")
        loaded = store.load_best(KEY)
        self.assertEqual(loaded[0]["generation"], 1)

    def test_second_generation_replaces(self):
        store = bundle.TwoSlotStore()
        store.initialize()
        receiver = link.FakeReceiver(store, KEY)
        self.assertEqual(link.FakeTransfer(link.SenderTransfer(g1(), KEY), receiver).run(), "committed")
        self.assertEqual(link.FakeTransfer(link.SenderTransfer(g2(), KEY), receiver).run(), "committed")
        self.assertEqual(store.load_best(KEY)[0]["generation"], 2)

    def test_unchanged_sends_no_artwork(self):
        store = bundle.TwoSlotStore()
        store.initialize()
        receiver = link.FakeReceiver(store, KEY)
        link.FakeTransfer(link.SenderTransfer(g1(), KEY), receiver).run()
        transfer = link.FakeTransfer(link.SenderTransfer(g1(), KEY), receiver)
        self.assertEqual(transfer.run(), "unchanged")

    def test_interruption_resumes(self):
        store = bundle.TwoSlotStore()
        store.initialize()
        receiver = link.FakeReceiver(store, KEY)
        transfer = link.FakeTransfer(link.SenderTransfer(g1(), KEY, chunk_size=15), receiver)
        first = transfer.run(steps=5)
        self.assertEqual(first, "paused")
        self.assertEqual(transfer.run(), "committed")
        self.assertEqual(store.load_best(KEY)[0]["generation"], 1)

    def test_bad_offset_rejected(self):
        store = bundle.TwoSlotStore()
        store.initialize()
        receiver = link.FakeReceiver(store, KEY)
        sender = link.SenderTransfer(g1(), KEY)
        receiver.handle(link.HELLO, sender.hello_body())
        digest = next(iter(receiver.expected))
        receiver.handle(link.BEGIN, {"object": digest, "size": receiver.expected[digest], "offset": 0})
        with self.assertRaises(link.LinkError):
            receiver.handle(link.DATA, {"object": digest, "offset": 5, "bytes": b"x" * 5})


if __name__ == "__main__":
    unittest.main()
