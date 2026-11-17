"""Protect open cage wires and contained, rooted aquarium contents."""

import math
import unittest
from PIL import Image
from raccoon_birdcage3 import make as cage
from raccoon_fish_tank5 import make as tank
from test_raccoon_bathroom import first_surface


class CageAquariumTests(unittest.TestCase):
    def test_cage_window_has_no_solid_proxy_wall(self):
        m, _ = cage(
            "RaccoonCityB42",
            "shisan_furniture_4_67",
            {},
            [],
            Image.new("RGBA", (1, 1)),
            {},
        )
        with self.assertRaises(AssertionError):
            first_surface(m, (2, 0.05, 0.44), (-1, 0, 0))
        self.assertAlmostEqual(min(p[2] for ps, k, u in m.faces for p in ps), 0)

    def test_aquatic_leaves_stay_rooted_inside_water(self):
        n = "shisan_furniture_4_31"
        v = [0, 0, 46, 184, 44, 51, 128, 256]
        im = Image.new("RGBA", (46, 184), (180, 200, 160, 255))
        images = {}
        m, _ = tank("RaccoonCityB42", n, {}, v, im, images, {n: (v, im)})
        pts = [
            p
            for ps, k, u in m.faces
            if k in ("fish_tank5_green", "fish_tank5_green_light")
            for p in ps
        ]
        self.assertLess(
            max(math.hypot(x - 0.0234375, y + 0.0234375) for x, y, z in pts), 0.159
        )
        self.assertGreaterEqual(min(z for x, y, z in pts), 0.172 - 1e-7)
        self.assertAlmostEqual(min(p[2] for ps, k, u in m.faces for p in ps), 0)


if __name__ == "__main__":
    unittest.main()
