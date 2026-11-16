"""Protect open oven volume, a hinged door and four grounded appliance poses."""

import unittest
from PIL import Image
from raccoon_flipcover import make
from test_raccoon_bathroom import first_surface


def build(facing="S"):
    image = Image.new("RGBA", (128, 256), (139, 145, 137, 255))
    return make(
        "RaccoonCityB42",
        "shisan_furnace_32",
        {"Facing": facing},
        [],
        image,
        {},
        {"shisan_furnace_32": ([], image)},
    )[0]


class FlipCoverTests(unittest.TestCase):
    def test_open_oven_reaches_the_inner_back_wall(self):
        mesh = build()
        self.assertAlmostEqual(
            2 - first_surface(mesh, (0, 2, 0.70), (0, -1, 0)), -0.225
        )

    def test_door_clears_the_cavity_and_has_a_solid_inner_surface(self):
        mesh = build()
        top = 2 - first_surface(mesh, (0, 0.70, 2), (0, 0, -1))
        self.assertGreater(top, 0.35)
        self.assertLess(top, 0.45)
        self.assertLess(
            max(p[2] for ps, c, u in mesh.faces if c.endswith("_glass") for p in ps),
            0.5,
        )

    def test_cover_is_raised_above_the_hob_and_feet_stay_grounded(self):
        for facing in ("S", "E", "N", "W"):
            mesh = build(facing)
            vertices = [p for ps, c, u in mesh.faces for p in ps]
            self.assertAlmostEqual(min(p[2] for p in vertices), 0)
            self.assertGreater(max(p[2] for p in vertices), 1.79)
            self.assertLess(mesh.triangles(), 3500)

    def test_rear_service_wires_are_visible_in_the_open_chassis(self):
        mesh = build()
        wires = [f for f in mesh.faces if f[1].endswith("_wire")]
        self.assertTrue(wires)
        self.assertLess(max(p[1] for ps, c, u in wires for p in ps), -0.32)
        self.assertGreater(min(p[2] for ps, c, u in wires for p in ps), 0.30)


if __name__ == "__main__":
    unittest.main()
