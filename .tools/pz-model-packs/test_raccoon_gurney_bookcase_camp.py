"""Protect a folding trolley, six open bookcase bays and a suspended camp bowl."""

import unittest
from PIL import Image
from raccoon_gurney import make as gurney
from raccoon_wooden_bookcase import make as bookcase
from raccoon_camp_pot import make as camp_pot
from test_raccoon_bathroom import first_surface
from test_raccoon_bedroom import area


def build(function, index, **props):
    image = Image.new("RGBA", (128, 256), (155, 134, 89, 255))
    return function(
        "RaccoonCityB42",
        f"shisan_furniture_1_{index}",
        props,
        [],
        image,
        {},
        {f"shisan_furniture_1_{i}": ([], image) for i in (10, 121, 127)},
    )[0]


class GurneyBookcaseCampTests(unittest.TestCase):
    def test_gurney_is_one_complete_two_cell_trolley_in_both_facings(self):
        for facing, cells in (("S", ((0, 0), (0, 1))), ("E", ((0, 0), (1, 0)))):
            whole = build(gurney, 120, Facing=facing)
            parts = [
                build(
                    gurney,
                    120,
                    Facing=facing,
                    SpriteGridPos=f"{x},{y}",
                    _GridCells=cells,
                )
                for x, y in cells
            ]
            self.assertAlmostEqual(
                sum(area(m) for m in parts), area(whole), delta=0.0001
            )
            self.assertAlmostEqual(min(p[2] for ps, c, u in whole.faces for p in ps), 0)
            self.assertLess(max(m.triangles() for m in parts), 3000)

    def test_gurney_has_a_raised_head_and_an_open_undercarriage(self):
        mesh = build(gurney, 120, Facing="S")
        self.assertGreater(2 - first_surface(mesh, (0, -0.25, 2), (0, 0, -1)), 1.05)
        self.assertLess(2 - first_surface(mesh, (0, 1.25, 2), (0, 0, -1)), 0.90)
        with self.assertRaisesRegex(AssertionError, "no visible surface"):
            first_surface(mesh, (2, 0.50, 0.35), (-1, 0, 0))

    def test_bookcase_has_six_open_compartments_instead_of_a_flat_face(self):
        mesh = build(bookcase, 8, Facing="S")
        for i in range(6):
            self.assertAlmostEqual(
                2 - first_surface(mesh, (0, 2, 0.18 + i * 0.335), (0, -1, 0)), -0.193
            )
        self.assertAlmostEqual(min(p[2] for ps, c, u in mesh.faces for p in ps), 0)

    def test_bookcase_back_is_closed_in_rear_facings(self):
        mesh = build(bookcase, 10, Facing="N")
        self.assertAlmostEqual(2 - first_surface(mesh, (0, 2, 1.20), (0, -1, 0)), 0.24)

    def test_camp_pot_is_a_deep_open_bowl_above_grounded_ash(self):
        mesh = build(camp_pot, 127)
        floor = 2 - first_surface(mesh, (-0.06, -0.12, 2), (0, 0, -1))
        rim = 2 - first_surface(mesh, (0.074, -0.04, 2), (0, 0, -1))
        self.assertLess(floor, 0.10)
        self.assertGreater(floor, 0.04)
        self.assertGreater(rim, 0.30)
        self.assertAlmostEqual(min(p[2] for ps, c, u in mesh.faces for p in ps), 0)
        self.assertLess(mesh.triangles(), 3500)


if __name__ == "__main__":
    unittest.main()
