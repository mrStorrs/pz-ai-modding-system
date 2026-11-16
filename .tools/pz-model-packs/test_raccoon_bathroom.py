"""Verify open fixture cavities, intact bath assemblies and source mounting heights."""

import math
import unittest
from PIL import Image
from raccoon_bathroom import make


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def triangles(mesh):
    for ps, mat, uv in mesh.faces:
        for j in range(1, len(ps) - 1):
            yield ps[0], ps[j], ps[j + 1]


def first_surface(mesh, origin, direction):
    hits = []
    for a, b, c in triangles(mesh):
        e1 = tuple(y - x for x, y in zip(a, b))
        e2 = tuple(y - x for x, y in zip(a, c))
        p = cross(direction, e2)
        det = dot(e1, p)
        if det < 1e-9:
            continue
        offset = tuple(x - y for x, y in zip(origin, a))
        u = dot(offset, p) / det
        q = cross(offset, e1)
        v = dot(direction, q) / det
        t = dot(e2, q) / det
        if u >= -1e-8 and v >= -1e-8 and u + v <= 1 + 1e-8 and t >= 0:
            hits.append(t)
    if not hits:
        raise AssertionError("Fixture has no visible surface along the probe ray")
    return min(hits)


def build(index, **props):
    return make(
        "RaccoonCityB42",
        f"shisan_bathroom_{index}",
        props,
        [0, 0, 128, 256, 0, 0, 128, 256],
        Image.new("RGBA", (128, 256)),
        {},
    )[0]


class RaccoonBathroomTests(unittest.TestCase):
    def test_vanity_body_cannot_cover_the_recessed_basin(self):
        for index, floor in ((0, 1.055), (4, 0.875)):
            mesh = build(index, Facing="S")
            visible = 5 - first_surface(mesh, (0.05, 0.02, 5), (0, 0, -1))
            self.assertAlmostEqual(visible, floor, places=6)

    def test_open_toilet_exposes_its_bowl_while_modern_lid_stays_closed(self):
        for index, height in ((24, 0.445), (28, 0.26)):
            mesh = build(index, Facing="S")
            self.assertAlmostEqual(
                5 - first_surface(mesh, (0, 0.15, 5), (0, 0, -1)), height, places=6
            )

    def test_urinal_has_a_real_concave_opening_and_solid_inner_back(self):
        mesh = build(20, Facing="S")
        self.assertAlmostEqual(
            2 - first_surface(mesh, (0, 2, 0.90), (0, -1, 0)), -0.19, places=6
        )

    def test_open_lid_edges_are_in_front_of_the_tank(self):
        mesh = build(28, Facing="S")
        front = 2 - first_surface(mesh, (0.20, 2, 0.76), (0, -1, 0))
        self.assertGreater(front, -0.19)

    def test_bath_grid_partition_retains_each_surface_once_in_every_facing(self):
        def area(mesh):
            return sum(
                math.sqrt(dot(n, n)) / 2
                for a, b, c in triangles(mesh)
                for n in [
                    cross(
                        tuple(y - x for x, y in zip(a, b)),
                        tuple(y - x for x, y in zip(a, c)),
                    )
                ]
            )

        whole = area(build(8, Facing="S"))
        for facing, cells in (
            ("S", ((0, 0), (1, 0))),
            ("E", ((0, 1), (0, 0))),
            ("N", ((0, 0), (1, 0))),
            ("W", ((0, 1), (0, 0))),
        ):
            parts = [
                build(8, Facing=facing, SpriteGridPos=f"{x},{y}", _GridCells=cells)
                for x, y in cells
            ]
            self.assertAlmostEqual(sum(area(m) for m in parts), whole, delta=0.0001)

    def test_lower_paper_rolls_match_the_source_pose_and_thirty_pixel_drop(self):
        for high, low, facing in ((32, 35, "S"), (33, 34, "E")):
            upper = build(high, Facing=facing)
            lower = build(low, Facing="S")
            up = [p for ps, mat, uv in upper.faces for p in ps]
            down = [p for ps, mat, uv in lower.faces for p in ps]
            for axis in (0, 1):
                self.assertAlmostEqual(
                    min(p[axis] for p in up), min(p[axis] for p in down)
                )
                self.assertAlmostEqual(
                    max(p[axis] for p in up), max(p[axis] for p in down)
                )
            self.assertAlmostEqual(
                min(p[2] for p in up) - min(p[2] for p in down), 30 / 78.383666
            )


if __name__ == "__main__":
    unittest.main()
