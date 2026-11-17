"""Rear hoop and front spurs must support the complete three-drum assembly."""

import unittest
from PIL import Image
from raccoon_black_kick_drum import make, PREFIX


class KickDrumTests(unittest.TestCase):
    def test_rear_hoop_and_both_spurs_share_ground(self):
        values = [0, 0, 128, 256, 0, 0, 128, 256]
        image = Image.new("RGBA", (128, 256), (10, 20, 30, 255))
        mesh, _ = make(
            "RaccoonCityB42",
            "shisan_furniture_5_65",
            {"Facing": "S"},
            values,
            image,
            {},
            {"shisan_furniture_5_65": (values, image)},
        )
        for material in ("dark_hoop", "feet"):
            with self.subTest(material=material):
                bottom = min(
                    z
                    for ps, key, uv in mesh.faces
                    if key == PREFIX + material
                    for x, y, z in ps
                )
                self.assertAlmostEqual(bottom, 0, places=7)


if __name__ == "__main__":
    unittest.main()
