"""Protect searchlight ground contact, connected lamp frame and source finish."""

import unittest
from PIL import Image
from raccoon_military_searchlight import make
from test_raccoon_bathroom import first_surface


def model(alpha=255):
    im = Image.new("RGBA", (128, 256), (80, 110, 80, alpha))
    v = [0, 0, 128, 256, 0, 0, 128, 256]
    return make(
        "RaccoonCityB42",
        "shisan_furniture_2_104",
        {"Facing": "S"},
        v,
        im,
        {},
        {"shisan_furniture_2_104": (v, im)},
    )[0]


class SearchlightTests(unittest.TestCase):
    def test_black_plinth_rests_on_floor_beneath_stepped_base(self):
        m = model()
        self.assertAlmostEqual(-1 + first_surface(m, (0.2, 0.1, -1), (0, 0, 1)), 0)
        self.assertAlmostEqual(1 - first_surface(m, (0.2, 0.1, 1), (0, 0, -1)), 0.355)

    def test_lamp_frame_spans_both_crossbars(self):
        m = model()
        hit = 2 - first_surface(m, (2, -0.17, 2.35), (-1, 0, 0))
        self.assertGreater(hit, 0.22)
        self.assertLess(hit, 0.26)

    def test_solid_paint_rejects_missing_source_pixels(self):
        with self.assertRaisesRegex(ValueError, "source alpha"):
            model(0)


if __name__ == "__main__":
    unittest.main()
