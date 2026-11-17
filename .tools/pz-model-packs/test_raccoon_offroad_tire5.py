"""Protect curved tread solids and the open wheel stack center."""

import collections
import unittest
from PIL import Image
from model_geometry import Mesh
from test_raccoon_bathroom import first_surface
from raccoon_offroad_tire5 import lug, make, project_observed_rubber


class OffroadTreadTests(unittest.TestCase):
    def test_each_curved_tread_shell_is_closed_with_consistent_winding(self):
        for lo, hi, shear in ((0.015, 0.140, 2.1), (0.145, 0.263, -2.1)):
            m = Mesh()
            lug(m, 0.31, lo, hi, 0.13, "rubber", shear)
            counts = collections.Counter()
            balance = collections.Counter()
            for ps, k, u in m.faces:
                for a, b in zip(ps, ps[1:] + ps[:1]):
                    a = tuple(round(v, 8) for v in a)
                    b = tuple(round(v, 8) for v in b)
                    key = tuple(sorted((a, b)))
                    counts[key] += 1
                    balance[key] += 1 if a < b else -1
            self.assertEqual(set(counts.values()), {2})
            self.assertFalse(any(balance.values()))
            volume = 0
            for ps, k, u in m.faces:
                for j in range(1, len(ps) - 1):
                    a, b, c = ps[0], ps[j], ps[j + 1]
                    volume += (
                        sum(
                            a[i]
                            * (
                                b[(i + 1) % 3] * c[(i + 2) % 3]
                                - b[(i + 2) % 3] * c[(i + 1) % 3]
                            )
                            for i in range(3)
                        )
                        / 6
                    )
            self.assertGreater(volume, 0)

    def test_foreground_metal_is_replaced_by_clean_rubber_not_stretched_into_it(self):
        image = Image.new("RGBA", (128, 256), (60, 62, 65, 255))
        image.putpixel((64, 159), (180, 75, 30, 255))
        values = [0, 0, 128, 256, 0, 0, 128, 256]
        images = {}
        project_observed_rubber(
            Mesh(),
            images,
            "finish",
            values,
            image,
            (64, 159, 12, 12),
            set(),
            0,
            (60, 62, 65),
        )
        self.assertEqual(images["finish"].getpixel((64, 159)), (60, 62, 65, 255))
        self.assertEqual(images["finish"].getpixel((10, 100)), (60, 62, 65, 255))

    def test_stack_bore_stays_open_to_floor(self):
        image = Image.new("RGBA", (84, 106), (70, 75, 76, 255))
        values = [0, 0, 84, 106, 21, 137, 128, 256]
        m, _ = make("RaccoonCityB42", "shisan_furniture_4_20", {}, values, image, {})
        with self.assertRaises(AssertionError):
            first_surface(m, (-0.01171875, 0.01171875, 3), (0, 0, -1))
        self.assertAlmostEqual(min(p[2] for ps, k, u in m.faces for p in ps), 0)
        self.assertLess(m.triangles(), 5000)
        source_top = min(
            224 + 32 * (x + y) - 78.383666 * z for ps, k, u in m.faces for x, y, z in ps
        )
        self.assertAlmostEqual(source_top, 137, delta=1.0)


if __name__ == "__main__":
    unittest.main()
