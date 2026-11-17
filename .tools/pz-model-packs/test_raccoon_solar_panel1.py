"""Protect the open solar stand and its finite panel backing in both facings."""

import unittest
from PIL import Image
from raccoon_solar_panel1 import make
from test_raccoon_bathroom import first_surface


class SolarStandTests(unittest.TestCase):
    def test_stand_is_open_and_panel_has_a_solid_rear(self):
        image = Image.new("RGBA", (128, 256), (40, 45, 60, 255))
        values = [0, 0, 128, 256, 0, 0, 128, 256]
        art = {"shisan_furniture_4_48": (values, image)}
        for suffix, facing in ((48, "S"), (49, "E")):
            m, _ = make(
                "RaccoonCityB42",
                f"shisan_furniture_4_{suffix}",
                {"Facing": facing},
                values,
                image,
                {},
                art,
            )
            local = m.transformed(90) if facing == "E" else m
            with self.assertRaises(AssertionError):
                first_surface(local, (3, 0, 0.15), (-1, 0, 0))
            self.assertAlmostEqual(min(p[2] for ps, _, _ in m.faces for p in ps), 0)
            front = 3 - first_surface(local, (0, 0, 3), (0, 0, -1))
            back = -1 + first_surface(local, (0, 0, -1), (0, 0, 1))
            self.assertGreater(front - back, 0.01)
            self.assertLess(front - back, 0.1)


if __name__ == "__main__":
    unittest.main()
