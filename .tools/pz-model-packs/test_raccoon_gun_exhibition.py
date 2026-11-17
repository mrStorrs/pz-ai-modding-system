"""Protect the empty glass case from an opaque depth-box regression."""

import unittest
from PIL import Image
from model_geometry import Mesh
from raccoon_gun_exhibition import make
from test_raccoon_bathroom import first_surface


class EmptyExhibitionTests(unittest.TestCase):
    def test_empty_upper_case_remains_transparent_and_plinth_solid(self):
        image = Image.new("RGBA", (128, 128), (175, 175, 160, 255))
        values = [0, 0, 128, 128, 0, 128, 128, 256]
        art = {"shisan_furniture_4_36": (values, image)}
        for suffix, facing, rotation in (
            (36, "S", 0),
            (37, "E", 90),
            (38, "N", 180),
            (39, "W", 270),
        ):
            images = {}
            m, _ = make(
                "RaccoonCityB42",
                f"shisan_furniture_4_{suffix}",
                {"Facing": facing},
                values,
                image,
                images,
                art,
            )
            opaque = Mesh()
            opaque.faces = [f for f in m.faces if f[1] != "gun_exhibition_glass"]
            local = opaque.transformed(rotation)
            with self.assertRaises(AssertionError):
                first_surface(local, (0, 3, 0.87), (0, -1, 0))
            self.assertGreater(first_surface(local, (0, 3, 0.2), (0, -1, 0)), 0)
            self.assertEqual(
                images["gun_exhibition_glass"].getchannel("A").getextrema(), (70, 70)
            )
            self.assertAlmostEqual(min(p[2] for ps, _, _ in m.faces for p in ps), 0)


if __name__ == "__main__":
    unittest.main()
