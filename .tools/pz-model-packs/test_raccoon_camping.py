"""Protect the complete camping station, its open storage and hollow cookware."""

import unittest
from PIL import Image
from model_geometry import Mesh
from raccoon_camping import make, palette, hood, cabinet, side_tables
from test_raccoon_bedroom import area
from test_raccoon_bathroom import first_surface


def colors():
    image = Image.new("RGBA", (128, 256), (172, 176, 163, 255))
    return palette({}, {f"shisan_furnace_{i}": ([], image) for i in (88, 89)})


def build(facing="S", **props):
    image = Image.new("RGBA", (128, 256), (172, 176, 163, 255))
    return make(
        "RaccoonCityB42",
        "shisan_furnace_88",
        dict(Facing=facing, **props),
        [],
        image,
        {},
        {f"shisan_furnace_{i}": ([], image) for i in (88, 89)},
    )[0]


class CampingStationTests(unittest.TestCase):
    def test_whole_station_is_partitioned_once_in_both_facings(self):
        for facing, cells in (("S", ((0, 0), (1, 0))), ("E", ((0, 0), (0, 1)))):
            whole = build(facing)
            parts = [
                build(facing, SpriteGridPos=f"{x},{y}", _GridCells=cells)
                for x, y in cells
            ]
            self.assertAlmostEqual(
                sum(area(m) for m in parts), area(whole), delta=0.0001
            )
            self.assertAlmostEqual(min(p[2] for ps, c, u in whole.faces for p in ps), 0)
            self.assertLess(max(m.triangles() for m in parts), 5000)

    def test_hood_side_caps_face_outward(self):
        mesh = Mesh()
        hood(mesh, colors())
        self.assertAlmostEqual(
            -2 + first_surface(mesh, (-2, -0.25, 1.60), (1, 0, 0)), -0.43
        )
        self.assertAlmostEqual(
            3 - first_surface(mesh, (3, -0.25, 1.60), (-1, 0, 0)), 1.434
        )

    def test_lower_storage_does_not_have_a_solid_front(self):
        mesh = Mesh()
        cabinet(mesh, colors())
        self.assertLess(2 - first_surface(mesh, (-0.10, 2, 0.35), (0, -1, 0)), -0.36)

    def test_side_table_goblet_has_a_real_open_bowl(self):
        mesh = Mesh()
        side_tables(mesh, colors())
        floor = 2 - first_surface(mesh, (1.64, -0.25, 2), (0, 0, -1))
        rim = 2 - first_surface(mesh, (1.675, -0.25, 2), (0, 0, -1))
        self.assertAlmostEqual(floor, 1.24)
        self.assertGreater(rim, 1.34)

    def test_side_tables_preserve_the_pot_and_bottle_platforms(self):
        mesh = Mesh()
        side_tables(mesh, colors())
        vertices = [p for ps, c, u in mesh.faces for p in ps]
        self.assertLess(min(p[0] for p in vertices), -0.86)
        self.assertGreater(max(p[0] for p in vertices), 1.86)
        self.assertGreater(max(p[2] for p in vertices), 1.46)


if __name__ == "__main__":
    unittest.main()
