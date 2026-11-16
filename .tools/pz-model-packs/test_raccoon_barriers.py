"""Protect thin metal road barriers, open rungs and the two-plane corner."""

import unittest
from PIL import Image
from raccoon_barriers import make
from test_raccoon_bathroom import first_surface


def build(index=124, **props):
    image = Image.new("RGBA", (128, 256), (126, 85, 49, 255))
    return make(
        "RaccoonCityB42",
        f"shisan_furniture_1_{index}",
        props,
        [],
        image,
        {},
        {"shisan_furniture_1_124": ([], image)},
    )[0]


class RoadBarrierTests(unittest.TestCase):
    def test_straight_barriers_are_thin_grounded_metal_frames(self):
        for facing in ("S", "E"):
            mesh = build(Facing=facing)
            vs = [p for ps, c, u in mesh.faces for p in ps]
            self.assertAlmostEqual(min(p[2] for p in vs), 0)
            self.assertLess(max(p[2] for p in vs), 0.75)
            axis = 1 if facing == "S" else 0
            self.assertLess(max(p[axis] for p in vs) - min(p[axis] for p in vs), 0.22)
            self.assertLess(mesh.triangles(), 1000)

    def test_gaps_between_the_vertical_rungs_are_open(self):
        mesh = build(Facing="S")
        with self.assertRaisesRegex(AssertionError, "no visible surface"):
            first_surface(mesh, (-0.29, 2, 0.40), (0, -1, 0))

    def test_corner_keeps_both_perpendicular_rails(self):
        mesh = build(126)
        self.assertGreater(2 - first_surface(mesh, (0, 2, 0.730), (0, -1, 0)), -0.50)
        self.assertGreater(2 - first_surface(mesh, (2, 0, 0.730), (-1, 0, 0)), -0.50)
        self.assertLess(mesh.triangles(), 2000)


if __name__ == "__main__":
    unittest.main()
