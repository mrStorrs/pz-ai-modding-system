"""Keep the footboard connected at the hi-hat fulcrum."""

import unittest
from PIL import Image
from raccoon_black_hi_hat import make
from test_raccoon_bathroom import first_surface


class HiHatTests(unittest.TestCase):
    def test_footboard_reaches_the_stand_fulcrum(self):
        values = [0, 0, 128, 256, 0, 0, 128, 256]
        image = Image.new("RGBA", (128, 256), (172, 162, 99, 255))
        mesh, _ = make(
            "RaccoonCityB42",
            "shisan_furniture_5_68",
            {"Facing": "S"},
            values,
            image,
            {},
            {"shisan_furniture_5_68": (values, image)},
        )
        x = -0.10 - 2**-0.5 * 0.01
        y = 0.20 - 2**-0.5 * 0.01
        height = 0.1 - first_surface(mesh, (x, y, 0.1), (0, 0, -1))
        self.assertGreater(height, 0.078)
        self.assertLess(height, 0.084)


if __name__ == "__main__":
    unittest.main()
