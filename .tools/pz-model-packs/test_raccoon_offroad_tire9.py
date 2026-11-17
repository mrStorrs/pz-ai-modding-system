"""Protect the single flat wheel's open axle and source-size silhouette."""

import unittest
from PIL import Image
from raccoon_offroad_tire9 import make
from test_raccoon_bathroom import first_surface


class FlatWheelTests(unittest.TestCase):
    def test_open_axle_grounding_and_source_height(self):
        values = [0, 0, 82, 66, 26, 182, 128, 256]
        m, _ = make(
            "RaccoonCityB42",
            "shisan_furniture_4_24",
            {},
            values,
            Image.new("RGBA", (82, 66), (60, 60, 60, 255)),
            {},
        )
        with self.assertRaises(AssertionError):
            first_surface(m, (0.075, 0.025, 3), (0, 0, -1))
        self.assertAlmostEqual(min(p[2] for ps, _, _ in m.faces for p in ps), 0)
        top = min(
            224 + 32 * (x + y) - 78.383666 * z for ps, _, _ in m.faces for x, y, z in ps
        )
        self.assertAlmostEqual(top, 182, delta=2)


if __name__ == "__main__":
    unittest.main()
