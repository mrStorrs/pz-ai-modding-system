"""Protect the structural column's open channels in both source facings."""

import unittest
from PIL import Image
from raccoon_steel_column import make
from test_raccoon_bathroom import first_surface


class SteelColumnTests(unittest.TestCase):
    def test_channels_stay_open_and_floor_grounded(self):
        image = Image.new("RGBA", (79, 248), (100, 65, 50, 255))
        art = {"shisan_furniture_4_14": ([0, 0, 79, 248, 23, 2, 128, 256], image)}
        for suffix, facing, dx, dy, rotation in (
            (14, "S", 0.11, 0.13, 0),
            (15, "E", 0.16, 0.10, 90),
        ):
            m, _ = make(
                "RaccoonCityB42",
                f"shisan_furniture_4_{suffix}",
                {"Facing": facing},
                art["shisan_furniture_4_14"][0],
                image,
                {},
                art,
            )
            local = m.transformed(dx=-dx, dy=-dy).transformed(rotation)
            for y in (-0.15, 0.15):
                with self.assertRaises(AssertionError):
                    first_surface(local, (0, y, 3), (0, 0, -1))
            self.assertAlmostEqual(min(p[2] for ps, _, _ in m.faces for p in ps), 0)


if __name__ == "__main__":
    unittest.main()
