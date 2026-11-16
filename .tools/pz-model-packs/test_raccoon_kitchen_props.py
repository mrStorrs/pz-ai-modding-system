"""Protect usable cavities and solid suspended cuts rather than sprite cards."""

import unittest
from model_geometry import Mesh
from raccoon_place_settings import goblet, make
from raccoon_hanging_meat import cut, oval_link
from test_raccoon_bathroom import first_surface, triangles, cross, dot


class KitchenPropsTests(unittest.TestCase):
    def test_goblet_opening_reaches_the_bowl_floor(self):
        mesh = Mesh()
        goblet(mesh, 0, 0, {"glass": "glass", "brass": "brass"})
        floor = 1 - first_surface(mesh, (0, 0, 1), (0, 0, -1))
        self.assertAlmostEqual(floor, 0.155, places=5)
        self.assertGreater(1 - first_surface(mesh, (0.033, 0, 1), (0, 0, -1)), 0.20)

    def test_chain_links_face_outward_in_both_alternating_planes(self):
        for alternating in (False, True):
            mesh = Mesh()
            oval_link(mesh, (0, 0, 0), (0.1, 0.2, 0.9), 0.025, alternating, "steel")
            volume = sum(dot(a, cross(b, c)) / 6 for a, b, c in triangles(mesh))
            self.assertGreater(volume, 0)

    def test_tabletop_settings_start_at_the_placement_surface(self):
        for i in (2, 3, 6, 7):
            mesh = make(
                "RaccoonCityB42",
                f"shisan_kitchen_{i}",
                {"Facing": "E" if i > 3 else "S"},
                [],
                None,
                {},
            )[0]
            self.assertEqual(min(p[2] for ps, mat, uv in mesh.faces for p in ps), 0)

    def test_hanging_cut_is_a_closed_outward_solid_with_depth(self):
        mesh = Mesh()
        cut(
            mesh,
            [
                (50, 83, 1),
                (53, 92, 5),
                (56, 103, 10),
                (53, 120, 10),
                (46, 139, 4),
                (42, 148, 1),
            ],
            0.18,
            0.13,
            "back",
        )
        edges = {}
        volume = 0
        for a, b, c in triangles(mesh):
            volume += dot(a, cross(b, c)) / 6
            for p, q in ((a, b), (b, c), (c, a)):
                key = tuple(sorted((p, q)))
                edges[key] = edges.get(key, 0) + (1 if p < q else -1)
        self.assertTrue(all(n == 0 for n in edges.values()))
        for cap in (mesh.faces[0], mesh.faces[-1]):
            heights = [p[2] for p in cap[0]]
            self.assertAlmostEqual(max(heights) - min(heights), 0)
        self.assertGreater(volume, 0.005)
        self.assertGreater(
            max(p[0] for ps, m, u in mesh.faces for p in ps)
            - min(p[0] for ps, m, u in mesh.faces for p in ps),
            0.24,
        )


if __name__ == "__main__":
    unittest.main()
