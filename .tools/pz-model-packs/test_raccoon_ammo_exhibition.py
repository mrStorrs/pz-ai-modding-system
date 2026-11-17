"""Protect the empty tray and independent transparent case walls."""

import unittest
from PIL import Image
from raccoon_ammo_exhibition import make
from model_geometry import Mesh
from test_raccoon_bathroom import first_surface


class ExhibitionTests(unittest.TestCase):
    def test_all_facings_keep_empty_tray_beneath_transparent_glazing(self):
        image = Image.new("RGBA", (128, 256), (170, 175, 180, 255))
        values = [0, 0, 128, 256, 0, 0, 128, 256]
        for index, facing in enumerate(("S", "E", "N", "W"), 32):
            images = {}
            m, _ = make(
                "RaccoonCityB42",
                f"shisan_furniture_4_{index}",
                {"Facing": facing},
                values,
                image,
                images,
                {"shisan_furniture_4_32": (values, image)},
            )
            opaque = Mesh()
            opaque.faces = [
                f for f in m.faces if not f[1].endswith("ammo_exhibition_glass")
            ]
            self.assertAlmostEqual(
                2 - first_surface(opaque, (0, 0, 2), (0, 0, -1)), 0.414
            )
            self.assertAlmostEqual(min(p[2] for ps, k, u in m.faces for p in ps), 0)
            glass = next(
                im for k, im in images.items() if k.endswith("ammo_exhibition_glass")
            )
            self.assertEqual(glass.getchannel("A").getextrema(), (44, 44))


if __name__ == "__main__":
    unittest.main()
