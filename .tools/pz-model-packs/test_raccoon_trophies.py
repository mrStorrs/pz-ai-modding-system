"""Protect closed rounded trophy heads, wall mounts and mirrored source poses."""

import unittest
from collections import defaultdict
from PIL import Image
from raccoon_trophies import head, make, shield
from model_geometry import Mesh
from test_raccoon_bathroom import first_surface


class TrophyTests(unittest.TestCase):
    def test_shield_front_and_back_face_outward(self):
        mesh = Mesh()
        shield(
            mesh,
            {},
            [
                (87, 67),
                (96, 73),
                (106, 78),
                (112, 87),
                (114, 98),
                (111, 107),
                (105, 113),
                (96, 111),
                (87, 106),
                (84, 94),
                (84, 77),
            ],
        )
        self.assertAlmostEqual(
            2 - first_surface(mesh, (0.03, 2, 1.50), (0, -1, 0)), -0.412
        )
        self.assertAlmostEqual(
            -2 + first_surface(mesh, (0.03, -2, 1.50), (0, 1, 0)), -0.49
        )

    def test_rounded_head_is_a_closed_volume_with_opposite_shared_edge_winding(self):
        mesh = head(
            [0, 0, 128, 128, 0, 0, 128, 256],
            Image.new("RGBA", (128, 128), (180, 160, 130, 255)),
            [(80, 70), (95, 72), (100, 95), (90, 105), (78, 95)],
            {},
            "shisan_bedroom_38_test",
        )
        edges = defaultdict(list)
        for ps, mat, uv in mesh.faces:
            ps = [tuple(round(v, 7) for v in p) for p in ps]
            for a, b in zip(ps, ps[1:] + ps[:1]):
                edges[tuple(sorted((a, b)))].append((a, b))
        self.assertTrue(edges)
        for group in edges.values():
            self.assertEqual(len(group), 2)
            self.assertEqual(group[0], group[1][::-1])
        points = [p for ps, mat, uv in mesh.faces for p in ps]
        self.assertGreater(max(p[1] for p in points) - min(p[1] for p in points), 0.15)

    def test_east_art_uses_a_mirrored_wall_pose_without_changing_source_properties(
        self,
    ):
        pixels = Image.new("RGBA", (128, 128), (180, 160, 130, 255))
        values = [0, 0, 128, 128, 0, 0, 128, 256]
        art = {
            "shisan_bedroom_38": (values, pixels),
            "shisan_bedroom_42": (values, pixels),
        }
        for index in (38, 42):
            props = {"Facing": "E"}
            south = make(
                "RaccoonCityB42",
                f"shisan_bedroom_{index}",
                {"Facing": "S"},
                values,
                pixels,
                {},
                source_art=art,
            )[0]
            east = make(
                "RaccoonCityB42",
                f"shisan_bedroom_{index+1}",
                props,
                values,
                pixels,
                {},
                source_art=art,
            )[0]
            self.assertEqual(props, {"Facing": "E"})
            self.assertEqual(len(south.faces), len(east.faces))
            for (a, mat, uv), (b, other, other_uv) in zip(south.faces, east.faces):
                self.assertEqual([(y, x, z) for x, y, z in a[::-1]], b)
                self.assertEqual(uv[::-1], other_uv)


if __name__ == "__main__":
    unittest.main()
