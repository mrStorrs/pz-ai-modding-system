"""Protect the source-sized two-wheel stack and its visible shallow hub floor."""

import math
import unittest
from PIL import Image
from raccoon_offroad_tire6 import make
from test_raccoon_bathroom import first_surface


def model():
    image = Image.new("RGBA", (84, 86), (70, 75, 76, 255))
    values = [0, 0, 84, 86, 24, 160, 128, 256]
    return make(
        "RaccoonCityB42",
        "shisan_furniture_4_21",
        {},
        values,
        image,
        {},
        {"shisan_furniture_4_21": (values, image)},
    )[0]


class TwoWheelTests(unittest.TestCase):
    def test_grounded_stack_preserves_clear_axle_and_source_height(self):
        m = model()
        with self.assertRaises(AssertionError):
            first_surface(m, (0.01171875, -0.01171875, 3), (0, 0, -1))
        self.assertAlmostEqual(min(p[2] for ps, k, u in m.faces for p in ps), 0)
        top = min(
            224 + 32 * (x + y) - 78.383666 * z for ps, k, u in m.faces for x, y, z in ps
        )
        self.assertAlmostEqual(top, 160, delta=1)

    def test_hub_floor_is_not_hidden_deep_inside_rim(self):
        m = model()
        a = math.pi / 10
        r = 0.09 * 0.9
        z = 3 - first_surface(
            m,
            (0.01171875 + r * math.cos(a), -0.01171875 + r * math.sin(a), 3),
            (0, 0, -1),
        )
        self.assertGreater(z, 0.48)
        self.assertLess(z, 0.50)


if __name__ == "__main__":
    unittest.main()
