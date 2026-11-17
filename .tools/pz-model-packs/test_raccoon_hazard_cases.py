"""Protect the rack's real cavity, inclined display and shared-art contract."""

import unittest
from PIL import Image
from raccoon_hazard_case import make
from raccoon_hazard_case_aliases import make as alias
from test_raccoon_bathroom import first_surface


def fixture():
    im = Image.new("RGBA", (121, 174), (110, 130, 80, 255))
    values = [0, 0, 121, 174, 5, 80, 128, 256]
    art = {f"shisan_furniture_3_{i}": (values, im.copy()) for i in (80, 81, 92, 93)}
    return values, im, art


def model():
    v, im, art = fixture()
    return make(
        "RaccoonCityB42", "shisan_furniture_3_92", {"Facing": "S"}, v, im, {}, art
    )[0]


class HazardCaseTests(unittest.TestCase):
    def test_empty_forward_bay_reaches_low_floor(self):
        self.assertAlmostEqual(
            2 - first_surface(model(), (0, 0.3, 2), (0, 0, -1)), 0.09
        )

    def test_display_back_is_inclined_and_upper_holders_are_open(self):
        m = model()
        low = 2 - first_surface(m, (0, 2, 0.9), (0, -1, 0))
        high = 2 - first_surface(m, (0, 2, 1.2), (0, -1, 0))
        self.assertAlmostEqual(low - high, 0.2, places=5)
        cx = -0.44 + 0.5 * (0.88 / 12)
        hole = 2 - first_surface(m, (cx, -0.425, 2), (0, 0, -1))
        rail = 2 - first_surface(m, (cx + 0.03, -0.425, 2), (0, 0, -1))
        self.assertLess(hole, rail - 0.05)
        self.assertAlmostEqual(rail, 1.455)

    def test_alias_rejects_source_drift(self):
        v, im, art = fixture()
        alias(
            "RaccoonCityB42", "shisan_furniture_3_80", {"Facing": "S"}, v, im, {}, art
        )
        art["shisan_furniture_3_81"][1].putpixel((10, 10), (1, 2, 3, 255))
        with self.assertRaisesRegex(ValueError, "artwork diverged"):
            alias(
                "RaccoonCityB42",
                "shisan_furniture_3_80",
                {"Facing": "S"},
                v,
                im,
                {},
                art,
            )


if __name__ == "__main__":
    unittest.main()
