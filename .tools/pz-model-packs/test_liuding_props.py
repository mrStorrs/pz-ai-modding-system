"""Protect holes, stacked parts and multi-square bamboo from proxy regressions."""

import unittest
from PIL import Image
from liuding_props import make
from silhouette_volume import panel


class LiuDingPropsTests(unittest.TestCase):
    def test_cutout_panel_preserves_center_hole_and_source_height(self):
        image = Image.new("RGBA", (8, 8), (130, 90, 45, 255))
        for y in range(2, 6):
            for x in range(2, 6):
                image.putpixel((x, y), (0, 0, 0, 0))
        mesh, point, axis, normal = panel(
            "panel", (0, 0, 8, 8, 64, 20, 128, 256), image, "wood"
        )
        fronts = [uv for ps, mat, uv in mesh.faces if mat == "panel"]
        self.assertTrue(fronts)
        self.assertFalse(
            any(
                min(u for u, v in uv) < 0.5 < max(u for u, v in uv)
                and min(v for u, v in uv) < 0.5 < max(v for u, v in uv)
                for uv in fronts
            )
        )
        self.assertGreater(min(p[2] for ps, mat, uv in mesh.faces for p in ps), 2)

    def test_mounted_panel_retains_wall_plane_and_source_projection(self):
        image = Image.new("RGBA", (8, 8), (130, 130, 130, 255))
        mesh, point, axis, normal = panel(
            "panel",
            (0, 0, 8, 8, 64, 120, 128, 256),
            image,
            "metal",
            direction=(0, 1),
            fixed=-0.47,
        )
        x, y, z = point(4, 4)
        self.assertAlmostEqual(x, -0.47)
        self.assertAlmostEqual(64 * (x - y) + 64, 68)
        self.assertAlmostEqual(224 + 32 * (x + y) - 78.383666 * z, 124)

    def test_every_bamboo_row_section_keeps_its_local_clump(self):
        for index, position in ((8, "0,0"), (9, "1,0"), (10, "2,0")):
            mesh, label = make(
                "LiuDing_Tiles",
                f"LiuDing_Tiles_coffee_02_{index}",
                {
                    "GroupName": "bamboo_01",
                    "Facing": "N",
                    "SpriteGridPos": position,
                    "_GridCells": [(0, 0), (1, 0), (2, 0)],
                },
                (0, 0, 64, 180, 32, 40, 128, 256),
                None,
                {},
            )
            self.assertTrue(mesh.faces)
            self.assertLess(
                max(abs(p[0]) for ps, mat, uv in mesh.faces for p in ps), 0.65
            )

    def test_tabletop_grill_has_no_floor_length_legs(self):
        props = {"GroupName": "Charcoal grill_2", "Facing": "W"}
        mesh, label = make(
            "LiuDing_Tiles", "LiuDing_Tiles_veteran BBQ_41", props, None, None, {}
        )
        self.assertLess(max(p[2] for ps, mat, uv in mesh.faces for p in ps), 0.30)

    def test_nested_stools_have_separate_seat_layers(self):
        mesh, label = make(
            "LiuDing_Tiles",
            "LiuDing_Tiles_veteran BBQ_16",
            {"GroupName": "white plastic stool_3"},
            None,
            None,
            {},
        )
        levels = {
            round(p[2], 3)
            for ps, mat, uv in mesh.faces
            for p in ps
            if all(abs(q[2] - p[2]) < 1e-6 for q in ps)
            and max(q[0] for q in ps) - min(q[0] for q in ps) > 0.3
        }
        self.assertGreater(len(levels), 6)
        self.assertGreater(max(levels), 0.8)

    def test_open_crate_keeps_an_empty_center_above_dividers(self):
        mesh, label = make(
            "LiuDing_Tiles",
            "LiuDing_Tiles_veteran BBQ_64",
            {"GroupName": "beer", "CustomName": "case1_LD02", "Facing": "S"},
            None,
            None,
            {},
        )
        for ps, mat, uv in mesh.faces:
            if min(p[2] for p in ps) > 0.28:
                self.assertFalse(
                    min(p[0] for p in ps) < 0 < max(p[0] for p in ps)
                    and min(p[1] for p in ps) < 0 < max(p[1] for p in ps)
                )


if __name__ == "__main__":
    unittest.main()
