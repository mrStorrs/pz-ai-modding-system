"""Protect complete freezer assemblies, real shell cavities and raised menu cards."""

import unittest
from PIL import Image
from model_geometry import Mesh
from raccoon_freezer import make, oyster
from test_raccoon_bedroom import area
from test_raccoon_bathroom import first_surface


def build(**props):
    values = [0, 0, 128, 256, 0, 0, 128, 256]
    pixels = Image.new("RGBA", (128, 256), (180, 190, 180, 255))
    art = {f"shisan_kitchen_{i}": (values, pixels) for i in (40, 41, 42)}
    return make(
        "RaccoonCityB42", "shisan_kitchen_40", props, values, pixels, {}, source_art=art
    )[0]


class FreezerTests(unittest.TestCase):
    def test_three_sections_retain_every_surface_once_in_both_facings(self):
        whole = area(build(Facing="S"))
        for facing, cells in (
            ("S", ((0, 0), (1, 0), (2, 0))),
            ("E", ((0, 2), (0, 1), (0, 0))),
        ):
            parts = [
                build(Facing=facing, SpriteGridPos=f"{x},{y}", _GridCells=cells)
                for x, y in cells
            ]
            self.assertAlmostEqual(sum(area(m) for m in parts), whole, delta=0.0001)

    def test_shell_center_reaches_a_real_cavity_floor_below_its_raised_lip(self):
        mesh = Mesh()
        oyster(mesh, 0, 0, "shell", "flesh")
        self.assertAlmostEqual(2 - first_surface(mesh, (0, 0, 2), (0, 0, -1)), 0.460)
        self.assertGreater(max(p[2] for ps, mat, uv in mesh.faces for p in ps), 0.50)

    def test_case_is_grounded_and_menu_boards_stay_above_the_product_bed(self):
        mesh = build(Facing="S")
        self.assertAlmostEqual(min(p[2] for ps, mat, uv in mesh.faces for p in ps), 0)
        printed = [
            p
            for ps, mat, uv in mesh.faces
            if mat.startswith("raccoon_freezer_menu_") and "paper" not in mat
            for p in ps
        ]
        self.assertTrue(printed)
        self.assertGreaterEqual(min(p[2] for p in printed), 0.425)
        self.assertLess(max(p[2] for p in printed), 0.85)


if __name__ == "__main__":
    unittest.main()
