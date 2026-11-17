"""Protect the starter's source-facing round cover and opaque source finishes."""

import unittest
from PIL import Image
from raccoon_portable_generator import whole
from test_raccoon_bathroom import first_surface


class PortableGeneratorTests(unittest.TestCase):
    def test_round_starter_faces_the_source_side(self):
        image = Image.new("RGBA", (113, 113), (80, 65, 45, 255))
        images = {}
        mesh = whole(
            images,
            {"shisan_furniture_4_12": ([0, 0, 113, 113, 10, 135, 128, 256], image)},
        )
        y = 3 - first_surface(mesh, (-0.05, 3, 0.43), (0, -1, 0))
        self.assertAlmostEqual(y, 0.38)
        self.assertAlmostEqual(min(p[2] for ps, _, _ in mesh.faces for p in ps), 0)
        self.assertTrue(
            all(im.getchannel("A").getextrema() == (255, 255) for im in images.values())
        )


if __name__ == "__main__":
    unittest.main()
