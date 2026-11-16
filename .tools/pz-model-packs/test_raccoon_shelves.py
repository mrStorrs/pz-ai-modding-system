"""Protect three-tier open shelving with complete two-cell assemblies."""

import unittest
from PIL import Image
from raccoon_shelves import make, INDICES
from test_raccoon_bedroom import area
from test_raccoon_bathroom import first_surface


def build(index=32, facing="S", **props):
    image = Image.new("RGBA", (128, 256), (130, 140, 140, 255))
    return make(
        "RaccoonCityB42",
        f"shisan_furniture_1_{index}",
        dict(Facing=facing, **props),
        [],
        image,
        {},
        {
            f"shisan_furniture_1_{i}": ([0, 0, 128, 256, 0, 0, 128, 256], image)
            for i in INDICES
        },
    )[0]


class MetalShelfTests(unittest.TestCase):
    def test_both_facings_retain_one_complete_three_tier_frame(self):
        for index in (32, 48, 56):
            for facing, cells in (("S", ((0, 0), (1, 0))), ("E", ((0, 0), (0, 1)))):
                whole = build(index, facing)
                parts = [
                    build(index, facing, SpriteGridPos=f"{x},{y}", _GridCells=cells)
                    for x, y in cells
                ]
                self.assertAlmostEqual(
                    sum(area(m) for m in parts), area(whole), delta=0.0001
                )
                self.assertAlmostEqual(
                    min(p[2] for ps, c, u in whole.faces for p in ps), 0
                )
                self.assertLess(sum(m.triangles() for m in parts), 400)

    def test_shelf_gaps_are_not_filled_by_panels_or_extra_middle_posts(self):
        for index in (32, 48, 56):
            mesh = build(index)
            for z in (0.40, 1.20):
                with self.assertRaisesRegex(AssertionError, "no visible surface"):
                    first_surface(mesh, (0.50, 2, z), (0, -1, 0))

    def test_all_three_tiers_have_closed_horizontal_tops(self):
        for index, levels in ((32, (0.10, 0.84, 1.58)), (48, (0.075, 0.855, 1.655))):
            mesh = build(index)
            for z in levels:
                self.assertAlmostEqual(
                    z + 0.05 - first_surface(mesh, (0.50, 0, z + 0.05), (0, 0, -1)), z
                )


if __name__ == "__main__":
    unittest.main()
