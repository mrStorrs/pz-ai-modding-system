"""A source cast shadow must not turn into a solid base below the tripod."""

import unittest
from PIL import Image
from raccoon_black_drum_stool import make
from test_raccoon_bathroom import first_surface


class DrumStoolTests(unittest.TestCase):
    def test_tripod_has_open_floor_between_legs(self):
        mesh, _ = make(
            "RaccoonCityB42",
            "shisan_furniture_5_69",
            {"Facing": "S"},
            [0, 0, 128, 256, 0, 0, 128, 256],
            Image.new("RGBA", (128, 256), (20, 25, 30, 255)),
            {},
        )
        self.assertAlmostEqual(min(z for ps, k, u in mesh.faces for x, y, z in ps), 0)
        with self.assertRaises(AssertionError):
            first_surface(mesh, (0.14, 0.008, 0.10), (0, 0, -1))


if __name__ == "__main__":
    unittest.main()
