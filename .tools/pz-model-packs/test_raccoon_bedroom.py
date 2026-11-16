"""Protect complete furniture assemblies, clear wardrobe bays and floor contact."""

import math
import unittest
from PIL import Image
from raccoon_bedroom import make
from test_raccoon_bathroom import triangles, cross, dot, first_surface


def build(index, **props):
    return make(
        "RaccoonCityB42",
        f"shisan_bedroom_{index}",
        props,
        [0, 0, 128, 256, 0, 0, 128, 256],
        Image.new("RGBA", (128, 256)),
        {},
    )[0]


def area(mesh):
    total = 0
    for a, b, c in triangles(mesh):
        n = cross(
            tuple(y - x for x, y in zip(a, b)), tuple(y - x for x, y in zip(a, c))
        )
        total += math.sqrt(dot(n, n)) / 2
    return total


class RaccoonBedroomTests(unittest.TestCase):
    def test_floor_standing_storage_and_console_touch_the_floor(self):
        for index in (0, 2, 6, 18, 48):
            mesh = build(index, Facing="S")
            self.assertAlmostEqual(
                min(p[2] for ps, mat, uv in mesh.faces for p in ps), 0
            )

    def test_console_and_wardrobe_sections_preserve_the_whole_surface_once(self):
        for index, count in ((18, 2), (48, 3)):
            whole = area(build(index, Facing="S"))
            for facing in ("S", "E"):
                cells = tuple((i, 0) if facing == "S" else (0, i) for i in range(count))
                parts = [
                    build(
                        index, Facing=facing, SpriteGridPos=f"{x},{y}", _GridCells=cells
                    )
                    for x, y in cells
                ]
                self.assertAlmostEqual(sum(area(m) for m in parts), whole, delta=0.0001)

    def test_clear_glass_sections_do_not_hide_the_wardrobe_interior(self):
        mesh = build(48, Facing="S")
        self.assertAlmostEqual(
            2 - first_surface(mesh, (0.60, 2, 1.10), (0, -1, 0)), -0.285, places=6
        )

    def test_reference_empty_upper_section_is_not_filled_with_generic_clutter(self):
        mesh = build(48, Facing="S")
        self.assertAlmostEqual(
            2 - first_surface(mesh, (-0.10, 2, 2.25), (0, -1, 0)), -0.285, places=6
        )

    def test_six_garments_stay_inside_their_three_physical_bays(self):
        mesh = build(48, Facing="S")
        bay = 2.68 / 3
        for j in range(6):
            points = [
                p
                for ps, mat, uv in mesh.faces
                if mat == "raccoon_wardrobe_garment_" + str(j)
                for p in ps
            ]
            self.assertTrue(points)
            left = -0.34 + (j // 2) * bay
            right = left + bay
            self.assertGreaterEqual(min(p[0] for p in points), left + 0.014)
            self.assertLessEqual(max(p[0] for p in points), right - 0.014)


if __name__ == "__main__":
    unittest.main()
