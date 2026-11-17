"""Protect source-fitted cylinders, real cavity depth and continuous paint seams."""

import unittest
from PIL import Image
from raccoon_metal_drum import make, shape
from test_raccoon_bathroom import first_surface


def fixture(filled=False):
    im = Image.new("RGBA", (71, 113), (180, 175, 160, 255))
    v = [0, 0, 71, 113, 31, 127, 128, 256]
    art = {f"shisan_furniture_3_{i}": (v, im.copy()) for i in (48, 49)}
    images = {}
    mesh, _ = make(
        "RaccoonCityB42",
        f"shisan_furniture_3_{49 if filled else 48}",
        {},
        v,
        im,
        images,
        art,
    )
    return mesh, images, shape(v, im)


class MetalDrumTests(unittest.TestCase):
    def test_empty_cavity_reaches_inner_floor_and_full_surface_is_higher(self):
        empty, _, p = fixture()
        full, _, _ = fixture(True)
        origin = (p["dx"], p["dy"], 3)
        floor = 3 - first_surface(empty, origin, (0, 0, -1))
        liquid = 3 - first_surface(full, origin, (0, 0, -1))
        self.assertAlmostEqual(floor, 0.65 * p["vertical"])
        self.assertAlmostEqual(liquid, 0.978 * p["vertical"])

    def test_body_fits_source_silhouette_and_ground(self):
        m, _, p = fixture()
        points = [v for ps, k, uv in m.faces for v in ps]
        screenx = [64 * (x - y) + 64 for x, y, z in points]
        self.assertAlmostEqual(max(screenx) - min(screenx), 70, delta=0.2)
        self.assertAlmostEqual(min(z for x, y, z in points), 0)
        self.assertLess(m.triangles(), 1500)

    def test_paint_and_inner_texture_have_periodic_seams(self):
        _, images, _ = fixture()
        for key in ("metal_drum_0_source_paint", "metal_drum_0_source_inner"):
            im = images[key]
            self.assertEqual(
                list(im.crop((0, 0, 1, im.height)).getdata()),
                list(im.crop((im.width - 1, 0, im.width, im.height)).getdata()),
            )


if __name__ == "__main__":
    unittest.main()
