"""Keep the source's real tray counts and solid rack decks across complete grid sections."""

import unittest
from PIL import Image
from model_geometry import Mesh
from rocco_displays import make


class RoccoDisplayTests(unittest.TestCase):
    def model(self, name, group, custom, props=None):
        images = {}
        return make(
            "Roccos_Tiles",
            name,
            dict(
                {"GroupName": group, "CustomName": custom, "Facing": "S"},
                **(props or {}),
            ),
            [0, 0, 128, 256, 0, 0, 128, 256],
            Image.new("RGBA", (128, 256), (130, 130, 120, 255)),
            images,
        )[0]

    def test_two_and_three_tray_carts_keep_their_source_counts(self):
        for group, expected in (("2 Floor", 2), ("3 Floor", 3)):
            m = self.model("Roccos_Tiles_Store_01_11", group, "Little Metal Shelves")
            floors = [
                ps
                for ps, mat, uv in m.faces
                if len(ps) == 24
                and max(p[2] for p in ps) - min(p[2] for p in ps) < 1e-8
                and all(p[2] > 0.1 for p in ps)
                and sum(
                    ps[i][0] * ps[(i + 1) % len(ps)][1]
                    - ps[(i + 1) % len(ps)][0] * ps[i][1]
                    for i in range(len(ps))
                )
                > 0
            ]
            self.assertEqual(len(floors), expected)

    def test_large_rack_sections_reassemble_four_continuous_solid_decks(self):
        assembly = Mesh()
        for x in (0, 1):
            m = self.model(
                "Roccos_Tiles_Shelf_01_" + str(18 + x),
                "Large Metal Blue",
                "Modern Shelves",
                {"SpriteGridPos": f"{x},0", "_GridCells": ((0, 0), (1, 0))},
            )
            self.assertTrue(m.faces)
            assembly.add(m.transformed(dx=x))
        tops = [
            ps
            for ps, mat, uv in assembly.faces
            if mat == "begonia_rack_shelf" and len({round(p[2], 4) for p in ps}) == 1
        ]
        levels = {round(ps[0][2], 3) for ps in tops}
        self.assertEqual(len(levels), 8)
        vertices = [p for ps, mat, uv in assembly.faces for p in ps]
        self.assertGreater(
            max(p[0] for p in vertices) - min(p[0] for p in vertices), 1.8
        )
        self.assertLess(assembly.triangles(), 5000)

    def test_tilted_bins_stay_above_the_floor(self):
        m = self.model("Roccos_Tiles_Store_01_13", "3 Floor Veg", "Wooden Shelves")
        self.assertGreaterEqual(min(p[2] for ps, mat, uv in m.faces for p in ps), 0)


if __name__ == "__main__":
    unittest.main()
