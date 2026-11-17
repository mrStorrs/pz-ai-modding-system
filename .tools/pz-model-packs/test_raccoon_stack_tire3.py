"""Protect the full five-wheel stack's open axle and fitted source scale."""

import unittest
from PIL import Image
from raccoon_stack_tire3 import make
from test_raccoon_bathroom import first_surface


class TireStackTests(unittest.TestCase):
    def test_stack_axle_remains_open_to_the_ground(self):
        values = [0, 0, 89, 150, 18, 96, 128, 256]
        image = Image.new("RGBA", (89, 150), (70, 70, 70, 255))
        m, _ = make("RaccoonCityB42", "shisan_furniture_4_18", {}, values, image, {})
        with self.assertRaises(AssertionError):
            first_surface(m, (-0.012, 0.012, 3), (0, 0, -1))
        self.assertAlmostEqual(min(p[2] for ps, _, _ in m.faces for p in ps), 0)
        top = min(
            224 + 32 * (x + y) - 78.383666 * z for ps, _, _ in m.faces for x, y, z in ps
        )
        self.assertAlmostEqual(top, 96, delta=2)


if __name__ == "__main__":
    unittest.main()
