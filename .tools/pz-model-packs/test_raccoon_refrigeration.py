"""Protect real basins/lids, source graphics and complete freezer assemblies."""

import unittest
from PIL import Image
from model_geometry import Mesh
from raccoon_refrigeration import make, INDICES
from test_raccoon_bedroom import area
from test_raccoon_bathroom import first_surface


def build(index, facing="S", **props):
    image = Image.new("RGBA", (128, 256), (190, 190, 170, 255))
    art = {
        f"shisan_furniture_1_{i}": ([0, 0, 128, 256, 0, 0, 128, 256], image)
        for i in INDICES
    }
    return make(
        "RaccoonCityB42",
        f"shisan_furniture_1_{index}",
        dict(Facing=facing, **props),
        [],
        image,
        {},
        art,
    )[0]


class RefrigerationTests(unittest.TestCase):
    def test_two_cell_cases_retain_the_whole_object_once(self):
        for index in (64, 72, 96):
            for facing, cells in (("S", ((0, 0), (1, 0))), ("E", ((0, 0), (0, 1)))):
                whole = build(index, facing)
                parts = [
                    build(index, facing, SpriteGridPos=f"{x},{y}", _GridCells=cells)
                    for x, y in cells
                ]
                self.assertAlmostEqual(
                    sum(area(m) for m in parts), area(whole), delta=0.0001
                )
                self.assertLess(max(m.triangles() for m in parts), 1200)
                self.assertAlmostEqual(
                    min(p[2] for ps, c, u in whole.faces for p in ps), 0
                )

    def test_low_cases_have_real_basin_floors_below_the_glass_rim(self):
        for index in (64, 72):
            mesh = build(index)
            self.assertAlmostEqual(
                1 - first_surface(mesh, (0.25, 0, 1), (0, 0, -1)), 0.30
            )
            self.assertGreater(
                1 - first_surface(mesh, (0.25, 0.45, 1), (0, 0, -1)), 0.60
            )

    def test_sliding_lids_cover_a_real_recessed_well(self):
        mesh = build(96)
        top = 2 - first_surface(mesh, (0.25, 0, 2), (0, 0, -1))
        well = Mesh()
        well.faces = [
            f for f in mesh.faces if f[1] != "raccoon_supermarket_frosted_lids"
        ]
        floor = 2 - first_surface(well, (0.25, 0, 2), (0, 0, -1))
        self.assertGreater(top, 0.94)
        self.assertAlmostEqual(floor, 0.54)

    def test_upright_photo_uses_projection_even_at_a_trim_boundary(self):
        mesh = build(118)
        front = [
            f
            for f in mesh.faces
            if f[1] == "raccoon_upright_fridge_art"
            and all(abs(p[1] - 0.363) < 1e-6 for p in f[0])
        ]
        self.assertEqual(len(front), 1)
        u, v = front[0][2][0]
        self.assertLess(u, 0.60)
        self.assertGreater(v, 0.90)

    def test_upright_has_grounded_casters_and_a_projecting_handle(self):
        mesh = build(118)
        points = [p for ps, c, u in mesh.faces for p in ps]
        self.assertAlmostEqual(min(p[2] for p in points), 0)
        self.assertGreater(max(p[1] for p in points), 0.415)
        self.assertLess(mesh.triangles(), 1200)


if __name__ == "__main__":
    unittest.main()
