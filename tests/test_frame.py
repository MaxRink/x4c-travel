import io
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from x4c_travel import frame

try:
    from PIL import Image
except ImportError:  # pragma: no cover
    Image = None
try:
    import zxingcpp
except ImportError:  # pragma: no cover
    zxingcpp = None


class TestFrame(unittest.TestCase):
    def test_blank(self):
        f = frame.blank_frame()
        self.assertEqual(len(f), 48000)
        self.assertEqual(set(f), {0})
        self.assertEqual(len(frame.blank_frame(800, 480)), 48000)

    def test_bad_size(self):
        with self.assertRaises(frame.FrameError):
            frame.blank_frame(100, 100)

    def test_pixel_packing(self):
        buf = bytearray(frame.blank_frame())
        frame.set_pixel(buf, 480, 0, 0)
        frame.set_pixel(buf, 480, 9, 0)
        self.assertEqual(buf[0], 0x80)
        self.assertEqual(buf[1], 0x40)

    def test_render_simple_matrix(self):
        rendered = frame.render_matrix([[1, 1], [1, 1]])
        self.assertGreaterEqual(rendered.scale, 1)
        self.assertEqual(len(rendered.frame), 48000)
        # A black 2x2 symbol at integer scale should set some bits and leave a
        # white margin at the edge.
        self.assertTrue(any(rendered.frame))
        self.assertFalse(rendered.frame[0] & 0x80)

    @unittest.skipUnless(Image is not None and zxingcpp is not None, "optional optical dependencies not installed")
    def test_qr_and_aztec_round_trip(self):
        for matrix, payload in (
            (frame.qr_matrix("X4C-SYNTHETIC-QR"), b"X4C-SYNTHETIC-QR"),
            (frame.aztec_matrix(b"X4C-SYNTHETIC-AZTEC\x00\xff"), b"X4C-SYNTHETIC-AZTEC\x00\xff"),
        ):
            rendered = frame.render_matrix(matrix)
            image = Image.open(io.BytesIO(frame.frame_to_pbm(rendered.frame)))
            decoded = zxingcpp.read_barcodes(image)
            self.assertTrue(decoded)
            self.assertEqual(decoded[0].bytes, payload)

    def test_landscape(self):
        rendered = frame.render_matrix([[1]], width=800, height=480)
        self.assertEqual(len(rendered.frame), 48000)


if __name__ == "__main__":
    unittest.main()
