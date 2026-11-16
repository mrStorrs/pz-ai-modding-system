"""Protect parent-finished structure, source poses and nonoverlapping trim."""

import unittest
from PIL import Image
from raccoon_ornate_bookcase import make as ornate, build_bookshelf
from raccoon_indoor_bin import make as bin_model
from raccoon_metal_ladder import make as ladder
from test_raccoon_bathroom import first_surface


def art():
    return {
        "shisan_furniture_1_108": (
            [],
            Image.new("RGBA", (104, 173), (123, 60, 26, 255)),
        ),
        "shisan_furniture_2_78": (
            [0, 0, 41, 60, 41, 171, 128, 256],
            Image.new("RGBA", (41, 60), (130, 126, 113, 255)),
        ),
    }


def build(fn, name, **props):
    a = art()
    v, im = next(iter(a.values()))
    return fn("RaccoonCityB42", name, props, v, im, {}, a)[0]


class AgentSmallFamilyFinishingTests(unittest.TestCase):
    def test_bookcase_base_has_no_floating_horizontal_layer(self):
        mesh = build_bookshelf()
        for z in (0.035, 0.0675, 0.090, 0.135):
            self.assertTrue(
                any(
                    min(p[2] for p in ps) <= z <= max(p[2] for p in ps)
                    for ps, c, u in mesh.faces
                )
            )

    def test_bookcase_right_trim_has_no_overlapping_coplanar_rectangles(self):
        planes = {}
        for ps, c, u in build_bookshelf().faces:
            if (
                len(ps) != 4
                or min(p[0] for p in ps) < 0.46
                or max(p[0] for p in ps) - min(p[0] for p in ps) > 1e-8
            ):
                continue
            a = [ps[1][i] - ps[0][i] for i in range(3)]
            b = [ps[2][i] - ps[0][i] for i in range(3)]
            if a[1] * b[2] - a[2] * b[1] <= 0:
                continue
            rectangle = (
                min(p[1] for p in ps),
                max(p[1] for p in ps),
                min(p[2] for p in ps),
                max(p[2] for p in ps),
            )
            key = round(ps[0][0], 7)
            for other in planes.get(key, []):
                self.assertFalse(
                    min(rectangle[1], other[1]) - max(rectangle[0], other[0]) > 1e-8
                    and min(rectangle[3], other[3]) - max(rectangle[2], other[2]) > 1e-8
                )
            planes.setdefault(key, []).append(rectangle)

    def test_bookcase_four_bays_remain_open(self):
        mesh = build(
            ornate,
            "shisan_furniture_1_108",
            Facing="S",
            GroupName="Woodiness",
            CustomName="Bookshelf2",
        )
        for z in (0.32, 0.57, 0.82, 1.06):
            self.assertAlmostEqual(
                2 - first_surface(mesh, (0, 2, z), (0, -1, 0)), -0.245
            )
        self.assertLess(mesh.triangles(), 4000)

    def test_bin_is_grounded_and_keeps_both_pedal_poses(self):
        for facing in ("S", "E"):
            mesh = build(bin_model, "shisan_furniture_2_78", Facing=facing)
            points = [p for ps, c, u in mesh.faces for p in ps]
            self.assertAlmostEqual(min(p[2] for p in points), 0)
            self.assertLess(max(p[2] for p in points), 0.58)
            pedal = [p for ps, c, u in mesh.faces if c.endswith("_pedal") for p in ps]
            axis = 1 if facing == "S" else 0
            self.assertGreater(max(p[axis] for p in pedal), 0.23)

    def test_ladder_mirror_retains_area_and_grounded_feet(self):
        from test_raccoon_bedroom import area

        s = build(ladder, "shisan_furniture_2_102", Facing="S")
        e = build(ladder, "shisan_furniture_2_103", Facing="E")
        self.assertAlmostEqual(area(s), area(e), places=6)
        for mesh in (s, e):
            self.assertAlmostEqual(min(p[2] for ps, c, u in mesh.faces for p in ps), 0)
            self.assertLess(mesh.triangles(), 1000)


if __name__ == "__main__":
    unittest.main()
