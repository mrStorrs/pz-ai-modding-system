"""Protect thin wall screens, CRT volume and source-measured wall anchors."""

import math
import unittest
from PIL import Image
from raccoon_tv import make
from model_geometry import Mesh
from test_raccoon_bathroom import first_surface


def build(index):
    facing = {
        0: "S",
        1: "E",
        2: "S",
        3: "E",
        4: "S",
        5: "E",
        6: "N",
        7: "W",
        72: "N",
        73: "W",
    }[index]
    values = [0, 0, 128, 256, 0, 0, 128, 256]
    image = Image.new("RGBA", (128, 256), (100, 100, 100, 255))
    art = {f"shisan_tv_{i}": (values, image) for i in (4, 72)}
    return make(
        "RaccoonCityB42",
        f"shisan_tv_{index}",
        {"Facing": facing},
        values,
        image,
        {},
        source_art=art,
    )[0]


class RaccoonTVTests(unittest.TestCase):
    def test_wall_screen_is_thin_and_keeps_its_source_mounting_height(self):
        for index, axis in ((0, 1), (1, 0)):
            mesh = build(index)
            points = [p for ps, mat, uv in mesh.faces for p in ps]
            self.assertLess(
                max(p[axis] for p in points) - min(p[axis] for p in points), 0.08
            )
            self.assertAlmostEqual(min(p[2] for p in points), 0.83)

    def test_crt_has_a_curved_screen_and_two_separate_rear_lobes(self):
        mesh = build(4)
        center = 1 - first_surface(mesh, (-0.13, 1, 0.31), (0, -1, 0))
        edge = 1 - first_surface(mesh, (-0.455, 1, 0.31), (0, -1, 0))
        self.assertGreater(center, edge + 0.025)
        rear = -2 + first_surface(mesh, (-0.20, -2, 0.20), (0, 1, 0))
        gap = -2 + first_surface(mesh, (0.012, -2, 0.20), (0, 1, 0))
        self.assertLess(rear, gap - 0.20)
        for index in (4, 5, 6, 7):
            self.assertEqual(
                min(p[2] for ps, m, u in build(index).faces for p in ps), 0
            )

    def test_crt_side_handle_faces_are_visible_from_both_sides(self):
        mesh = build(4)
        right = 1 - first_surface(mesh, (1, -0.14, 0.455), (-1, 0, 0))
        left = -1 + first_surface(mesh, (-1, -0.14, 0.455), (1, 0, 0))
        self.assertAlmostEqual(right, 0.463)
        self.assertAlmostEqual(left, -0.510)

    def test_bar_cable_loop_is_visible_below_the_screen_in_the_reference_view(self):
        mesh = build(2)
        cable = Mesh()
        cable.faces = [f for f in mesh.faces if f[1].endswith("raccoon_tv_red")]
        self.assertTrue(cable.faces)
        direction = (-1, -1, -0.81649658)
        point = (-0.11, -0.46, 1.22)
        origin = tuple(point[i] - 3 * direction[i] for i in range(3))
        self.assertAlmostEqual(
            first_surface(mesh, origin, direction),
            first_surface(cable, origin, direction),
            places=5,
        )

    def test_bar_mount_feet_follow_the_measured_source_pixels(self):
        for index, reference in (
            (2, (116, 133)),
            (3, (13, 134)),
            (72, (57, 166)),
            (73, (74, 164)),
        ):
            mesh = build(index)
            height = 1.08 if index == 72 else 1.10
            feet = [
                p for ps, m, u in mesh.faces for p in ps if abs(p[2] - height) < 1e-6
            ]
            pixels = [
                (64 * (x - y) + 64, 224 + 32 * (x + y) - 78.383666 * z)
                for x, y, z in feet
            ]
            self.assertLess(min(math.dist(p, reference) for p in pixels), 3.2)


if __name__ == "__main__":
    unittest.main()
