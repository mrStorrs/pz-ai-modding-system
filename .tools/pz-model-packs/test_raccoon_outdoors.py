"""Protect damaged dumpster openings, grounding and recessed equipment details."""

import unittest
from PIL import Image
from raccoon_slums_bin import make as damaged, whole
from raccoon_street_bin import make as street
from raccoon_fire_cabinet import make as fire
from raccoon_fuel_new import make as fuel
from test_raccoon_bedroom import area
from test_raccoon_bathroom import first_surface


def art():
    im = Image.new("RGBA", (128, 256), (90, 100, 80, 255))
    return {
        f"shisan_furniture_2_{i}": ([0, 0, 128, 256, 0, 0, 128, 256], im)
        for i in (42, 43, 72, 73, 74, 75, 76, 77, 94, 95)
    }


def model(fn, index, facing="S", **props):
    source = art()
    name = f"shisan_furniture_2_{index}"
    v, im = source[name]
    return fn("RaccoonCityB42", name, dict(Facing=facing, **props), v, im, {}, source)[
        0
    ]


class OutdoorsTests(unittest.TestCase):
    def test_damaged_bin_surface_is_owned_once_in_both_facings(self):
        full = whole({}, art())
        for facing, cells in (("S", ((0, 0), (1, 0))), ("E", ((0, 0), (0, 1)))):
            parts = [
                model(damaged, 72, facing, SpriteGridPos=f"{x},{y}") for x, y in cells
            ]
            self.assertAlmostEqual(
                sum(area(m) for m in parts), area(full), delta=0.0001
            )
            self.assertLess(max(m.triangles() for m in parts), 1000)

    def test_torn_end_has_actual_hole_and_bottom_fragments(self):
        m = whole({}, art())
        open_ray = first_surface(m, (2, 0.05, 0.45), (-1, 0, 0))
        closed_ray = first_surface(m, (2, 0.05, 0.20), (-1, 0, 0))
        self.assertGreater(open_ray, closed_ray + 0.5)

    def test_street_bin_casters_reach_ground_at_all_four_corners(self):
        m = model(street, 76)
        for x in (-0.344, 0.344):
            for y in (-0.232, 0.232):
                pts = [
                    p
                    for ps, c, u in m.faces
                    if c.endswith("_black")
                    for p in ps
                    if abs(p[0] - x) < 0.05 and abs(p[1] - y) < 0.03
                ]
                self.assertTrue(pts)
                self.assertAlmostEqual(min(p[2] for p in pts), 0)

    def test_fire_bottles_rest_on_base_and_cabinet_keeps_closed_back(self):
        m = model(fire, 42)
        bodies = [p for ps, c, u in m.faces if c.endswith("_red") for p in ps]
        self.assertAlmostEqual(min(p[2] for p in bodies), 0.035)
        self.assertAlmostEqual(1 - first_surface(m, (0.50, 1, 1.9), (0, -1, 0)), -0.35)
        self.assertLess(m.triangles(), 4000)

    def test_fuel_upper_display_is_recessed_and_poses_preserve_area(self):
        s, e = model(fuel, 94), model(fuel, 95, "E")
        self.assertAlmostEqual(
            2 - first_surface(s, (0.08, 2, 1.35), (0, -1, 0)), -0.055
        )
        self.assertAlmostEqual(area(s), area(e), places=6)
        self.assertAlmostEqual(min(p[2] for ps, c, u in s.faces for p in ps), 0)


if __name__ == "__main__":
    unittest.main()
