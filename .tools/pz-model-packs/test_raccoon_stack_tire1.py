"""Protect the full seven-wheel stack's open axle and fitted source scale."""

import unittest
from PIL import Image
from raccoon_stack_tire1 import make
from test_raccoon_bathroom import first_surface


class TireStackTests(unittest.TestCase):
    def test_stack_axle_remains_open_to_the_ground(self):
        values = [0, 0, 94, 189, 20, 58, 128, 256]
        image = Image.new("RGBA", (94, 189), (70, 70, 70, 255))
        m, _ = make(
            "RaccoonCityB42",
            "shisan_furniture_4_16",
            {},
            values,
            image,
            {},
            {"shisan_furniture_4_16": (values, image)},
        )
        with self.assertRaises(AssertionError):
            first_surface(m, (-0.025, 0.025, 3), (0, 0, -1))
        self.assertAlmostEqual(min(p[2] for ps, _, _ in m.faces for p in ps), 0)
        top = min(
            224 + 32 * (x + y) - 78.383666 * z for ps, _, _ in m.faces for x, y, z in ps
        )
        self.assertAlmostEqual(top, 58, delta=2)


if __name__ == "__main__":
    unittest.main()
