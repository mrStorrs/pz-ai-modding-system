"""Protect chair solidity, cup cavities and distinct laptop lid orientation."""

import unittest
from PIL import Image
from raccoon_bedroom_props import make
from test_raccoon_bathroom import first_surface


def build(index, facing="S"):
    return make(
        "RaccoonCityB42",
        f"shisan_bedroom_{index}",
        {"Facing": facing},
        [],
        Image.new("RGBA", (1, 1)),
        {},
    )[0]


class BedroomPropTests(unittest.TestCase):
    def test_chair_has_a_solid_back_instead_of_the_old_ladder_opening(self):
        mesh = build(24)
        front = 2 - first_surface(mesh, (0, 2, 0.80), (0, -1, 0))
        rear = -2 + first_surface(mesh, (0, -2, 0.80), (0, 1, 0))
        self.assertGreater(front, rear)
        self.assertLess(front - rear, 0.08)

    def test_chair_legs_touch_ground_and_seat_is_usable(self):
        mesh = build(24)
        self.assertAlmostEqual(min(p[2] for ps, mat, uv in mesh.faces for p in ps), 0)
        self.assertAlmostEqual(2 - first_surface(mesh, (0, 0, 2), (0, 0, -1)), 0.530)

    def test_book_cup_has_a_visible_inner_floor_below_the_rim(self):
        mesh = build(14)
        self.assertAlmostEqual(
            2 - first_surface(mesh, (-0.055, -0.133, 2), (0, 0, -1)), 0.075
        )

    def test_rear_laptop_variants_turn_the_lid_without_changing_source_metadata(self):
        props = {"Facing": "S"}
        m = make(
            "RaccoonCityB42",
            "shisan_bedroom_30",
            props,
            [],
            Image.new("RGBA", (1, 1)),
            {},
        )[0]
        self.assertEqual(props, {"Facing": "S"})
        front = build(28)
        a = [p for ps, mat, uv in front.faces for p in ps]
        b = [p for ps, mat, uv in m.faces for p in ps]
        for i in (0, 1):
            self.assertAlmostEqual(min(p[i] for p in a), -max(p[i] for p in b))


if __name__ == "__main__":
    unittest.main()
