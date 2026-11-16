"""Protect chair spindle gaps, curved shell thickness and open arm spaces."""

import unittest
from PIL import Image
from raccoon_kitchen import make
from test_raccoon_bathroom import first_surface


def build(index):
    values = [0, 0, 128, 256, 0, 0, 128, 256]
    pixels = Image.new("RGBA", (128, 256), (20, 65, 66, 255))
    art = {"shisan_kitchen_8": (values, pixels)}
    return make(
        "RaccoonCityB42",
        f"shisan_kitchen_{index}",
        {"Facing": "S"},
        values,
        pixels,
        {},
        source_art=art,
    )[0]


class KitchenChairTests(unittest.TestCase):
    def test_all_chair_types_touch_ground(self):
        for index in (8, 20, 24):
            mesh = build(index)
            self.assertAlmostEqual(
                min(p[2] for ps, mat, uv in mesh.faces for p in ps), 0
            )

    def test_amber_back_contains_four_spindles_with_open_gaps(self):
        mesh = build(20)
        for x in (-0.21, -0.07, 0.07, 0.21):
            self.assertGreater(2 - first_surface(mesh, (x, 2, 0.75), (0, -1, 0)), -0.36)
        with self.assertRaises(AssertionError):
            first_surface(mesh, (0, 2, 0.75), (0, -1, 0))

    def test_teal_shell_has_outward_inner_and_outer_surfaces_and_an_open_arm_gap(self):
        mesh = build(8)
        front = 2 - first_surface(mesh, (0, 2, 0.80), (0, -1, 0))
        rear = -2 + first_surface(mesh, (0, -2, 0.80), (0, 1, 0))
        self.assertGreater(front - rear, 0.03)
        self.assertLess(front - rear, 0.08)
        with self.assertRaises(AssertionError):
            first_surface(mesh, (2, 0.14, 0.54), (-1, 0, 0))


if __name__ == "__main__":
    unittest.main()
