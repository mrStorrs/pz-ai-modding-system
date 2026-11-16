"""Protect open tire centers, grounded timber and both distinct support structures."""

import unittest
from PIL import Image
from model_geometry import Mesh
from raccoon_timber_supports import tire, timber, make
from test_raccoon_bathroom import first_surface, triangles, cross, dot


def build(index):
    facing = ("S", "E", "N", "W")[(index - 80) % 4]
    image = Image.new("RGBA", (98, 156), (100, 85, 55, 255))
    art = {"shisan_furnace_80": ([0, 0, 98, 156, 4, 98, 128, 256], image)}
    return make(
        "RaccoonCityB42",
        f"shisan_furnace_{index}",
        {"Facing": facing},
        [],
        image,
        {},
        source_art=art,
    )[0]


class TimberSupportTests(unittest.TestCase):
    def test_tire_is_an_outward_solid_ring_with_a_clear_center(self):
        mesh = Mesh()
        tire(mesh, {"rubber": "rubber", "tread": "tread", "bead": "bead"})
        self.assertGreater(
            sum(dot(a, cross(b, c)) / 6 for a, b, c in triangles(mesh)), 0.04
        )
        with self.assertRaises(AssertionError):
            first_surface(mesh, (0, 0, 1), (0, 0, -1))
        self.assertGreater(1 - first_surface(mesh, (0.25, 0, 1), (0, 0, -1)), 0.10)

    def test_splayed_posts_have_flat_closed_feet(self):
        mesh = Mesh()
        timber(mesh, (0.2, -0.3, 0), (0, 0, 1.4), "bark", "end", True)
        self.assertEqual(min(p[2] for ps, m, u in mesh.faces for p in ps), 0)
        feet = [p[2] for p in mesh.faces[0][0]]
        self.assertEqual(max(feet), 0)
        self.assertGreater(
            sum(dot(a, cross(b, c)) / 6 for a, b, c in triangles(mesh)), 0
        )

    def test_corner_has_the_second_upper_rail_missing_from_the_straight_support(self):
        origin = (-2, -0.105, 1.48)
        self.assertLess(first_surface(build(84), origin, (1, 0, 0)), 2)
        with self.assertRaises(AssertionError):
            first_surface(build(80), origin, (1, 0, 0))

    def test_every_pose_is_grounded_and_keeps_three_tires(self):
        for index in range(80, 88):
            mesh = build(index)
            self.assertAlmostEqual(min(p[2] for ps, m, u in mesh.faces for p in ps), 0)
            tire_faces = [
                (ps, m, u)
                for ps, m, u in mesh.faces
                if any(
                    m.endswith("raccoon_support_" + s)
                    for s in ("rubber", "tread", "bead")
                )
            ]
            wheel = Mesh()
            tire(wheel, {"rubber": "rubber", "tread": "tread", "bead": "bead"})
            reference_volume = sum(
                dot(a, cross(b, c)) / 6 for a, b, c in triangles(wheel)
            )
            low = [p for ps, m, u in tire_faces for p in ps if p[2] < 0.23 - 1e-6]
            radius_scale = (max(p[0] for p in low) - min(p[0] for p in low)) / 0.70
            tires = Mesh()
            tires.faces = tire_faces
            volume = sum(dot(a, cross(b, c)) / 6 for a, b, c in triangles(tires))
            self.assertAlmostEqual(
                volume, 3 * reference_volume * radius_scale**2, places=6
            )
            self.assertLess(sum(len(ps) - 2 for ps, m, u in mesh.faces), 4000)


if __name__ == "__main__":
    unittest.main()
