"""Protect open display shelves, exclusive grid ownership and vending recesses."""

import unittest
from PIL import Image
from raccoon_frozen_display import make as display, whole
from raccoon_vending_machine import make as vending
from test_raccoon_bedroom import area
from test_raccoon_bathroom import first_surface


def art():
    pixels = Image.new("RGBA", (128, 256), (185, 180, 140, 255))
    return {
        f"shisan_furniture_1_{i}": ([0, 0, 128, 256, 0, 0, 128, 256], pixels)
        for i in (80, 81, 82, 86, 94)
    }


def machine(facing="S"):
    source = art()
    return vending(
        "RaccoonCityB42",
        "shisan_furniture_1_86",
        {"Facing": facing},
        [],
        source["shisan_furniture_1_86"][1],
        {},
        source,
    )[0]


class RetailTests(unittest.TestCase):
    def test_display_parts_retain_whole_surface_once_in_both_facings(self):
        source = art()
        full = whole({}, source)
        for facing, cells in (
            ("S", [(0, 0), (1, 0), (2, 0)]),
            ("E", [(0, 0), (0, 1), (0, 2)]),
        ):
            parts = []
            for x, y in cells:
                mesh = display(
                    "RaccoonCityB42",
                    "shisan_furniture_1_80",
                    {"Facing": facing, "SpriteGridPos": f"{x},{y}"},
                    [],
                    source["shisan_furniture_1_80"][1],
                    {},
                    source,
                )[0]
                parts.append(mesh)
                self.assertLess(mesh.triangles(), 1000)
            self.assertAlmostEqual(
                sum(area(m) for m in parts), area(full), delta=0.0001
            )

    def test_display_four_open_shelf_bays_and_lower_bins(self):
        mesh = whole({}, art())
        for z in (0.9, 1.2, 1.5, 1.85):
            self.assertAlmostEqual(
                2 - first_surface(mesh, (0, 2, z), (0, -1, 0)), -0.369
            )
        for x in (0, 1, 2):
            self.assertAlmostEqual(
                0.7 - first_surface(mesh, (x, 0.30, 0.7), (0, 0, -1)), 0.205
            )
        self.assertAlmostEqual(min(p[2] for ps, c, u in mesh.faces for p in ps), 0)

    def test_vending_display_and_delivery_recesses_are_accessible(self):
        mesh = machine()
        self.assertAlmostEqual(
            2 - first_surface(mesh, (-0.11, 2, 1.06), (0, -1, 0)), -0.055
        )
        self.assertAlmostEqual(
            2 - first_surface(mesh, (-0.02, 2, 0.28), (0, -1, 0)), -0.15
        )

    def test_vending_pose_preserves_surface_area_and_grounded_shell(self):
        s, e = machine("S"), machine("E")
        self.assertAlmostEqual(area(s), area(e), places=6)
        for mesh in (s, e):
            self.assertAlmostEqual(min(p[2] for ps, c, u in mesh.faces for p in ps), 0)
            self.assertLess(mesh.triangles(), 1500)


if __name__ == "__main__":
    unittest.main()
