"""Cropped artwork retains stable UVs when a facing is generated again."""

import unittest
from PIL import Image
from raccoon_arcade_machine3 import whole, NAMES


class ArcadeMachine3Tests(unittest.TestCase):
    def test_cached_art_crop_keeps_geometry_and_uvs_identical(self):
        art = {
            name: (
                [0, 0, 128, 256, 0, 0, 128, 256],
                Image.new("RGBA", (128, 256), (150, 155, 160, 255)),
            )
            for name in NAMES
        }
        before = {name: image.tobytes() for name, (_, image) in art.items()}
        images = {}
        for facing in ("S", "E"):
            cold = whole(images, art, facing)
            warm = whole(images, art, facing)
            self.assertEqual(cold.faces, warm.faces)
            materials = {material for _, material, _ in warm.faces}
            self.assertTrue(
                {"arcade_machine3_art_S", "arcade_machine3_art_E"}.issubset(materials)
            )
            key = "arcade_machine3_art_" + facing
            self.assertIn("projection_rect", images[key].info)
            self.assertTrue(
                all(
                    0 <= u <= 1 and 0 <= v <= 1
                    for _, material, coords in warm.faces
                    if material == key
                    for u, v in coords
                )
            )
        self.assertEqual(
            before, {name: image.tobytes() for name, (_, image) in art.items()}
        )


if __name__ == "__main__":
    unittest.main()
