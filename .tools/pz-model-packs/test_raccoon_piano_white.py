"""Other white piano parts cannot seed the raised lid's recovered finish."""

import unittest

from raccoon_piano_white import lid_source_mask


class PianoLidFinishTests(unittest.TestCase):
    def test_lid_sampling_excludes_the_keyboard_area(self):
        for facing in "SE":
            with self.subTest(facing=facing):
                mask = lid_source_mask((640, 440), (0, 0, 640, 440), facing)
                for point in ((350, 320), (400, 300), (500, 320)):
                    self.assertEqual(mask.getpixel(point), 0)

    def test_observed_lid_survives_original_source_trim_offsets(self):
        for facing, point in (("S", (350, 180)), ("E", (440, 180))):
            with self.subTest(facing=facing):
                full = lid_source_mask((640, 440), (0, 0, 640, 440), facing)
                trimmed = lid_source_mask((350, 300), (250, 100, 600, 400), facing)
                self.assertEqual(full.getpixel(point), 255)
                self.assertEqual(
                    trimmed.getpixel((point[0] - 250, point[1] - 100)), 255
                )


if __name__ == "__main__":
    unittest.main()
