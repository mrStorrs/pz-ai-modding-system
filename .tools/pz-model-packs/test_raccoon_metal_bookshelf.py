"""Protect the open rack's exclusive sections and supplied book-color variant."""

import unittest
from raccoon_metal_bookshelf import make, whole
from test_raccoon_bedroom import area
from test_raccoon_bathroom import first_surface


class MetalBookshelfTests(unittest.TestCase):
    def test_two_sections_keep_the_whole_open_rack_once(self):
        for facing, cells in (("S", ((0, 0), (1, 0))), ("E", ((0, 0), (0, 1)))):
            full = whole({}, facing)
            parts = []
            for x, y in cells:
                parts.append(
                    make(
                        "RaccoonCityB42",
                        "shisan_furniture_2_124",
                        {"Facing": facing, "SpriteGridPos": f"{x},{y}"},
                        [],
                        None,
                        {},
                    )[0]
                )
            self.assertAlmostEqual(
                sum(area(m) for m in parts), area(full), delta=0.0001
            )
            self.assertAlmostEqual(
                -2 + first_surface(full, (0.53, -2, 0.3), (0, 1, 0)), -0.275
            )
            self.assertAlmostEqual(min(p[2] for ps, c, u in full.faces for p in ps), 0)

    def test_green_end_volume_is_only_in_the_supplied_e_variant(self):
        for facing, expected in (("S", False), ("E", True)):
            mesh = whole({}, facing)
            self.assertEqual(
                any(c.endswith("_cover_green") for ps, c, u in mesh.faces), expected
            )
            book_points = [p for ps, c, u in mesh.faces if "_cover_" in c for p in ps]
            self.assertAlmostEqual(min(p[2] for p in book_points), 0.126)


if __name__ == "__main__":
    unittest.main()
