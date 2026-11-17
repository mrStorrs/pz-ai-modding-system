"""Protect the six-wheel stack's axle and closed outward swept tread shells."""

import unittest
from collections import Counter
from PIL import Image
from model_geometry import Mesh
from raccoon_stack_tire2 import make, lug
from test_raccoon_bathroom import first_surface


class SixWheelTests(unittest.TestCase):
    def test_actual_rim_axis_is_clear_through_grounded_source_sized_stack(self):
        values = [0, 0, 93, 168, 19, 76, 128, 256]
        m, _ = make(
            "RaccoonCityB42",
            "shisan_furniture_4_17",
            {},
            values,
            Image.new("RGBA", (93, 168), (60, 60, 60, 255)),
            {},
        )
        lip = [p for ps, k, _ in m.faces if k == "stack_tire2_worn_lip" for p in ps]
        x = sum(p[0] for p in lip) / len(lip)
        y = sum(p[1] for p in lip) / len(lip)
        with self.assertRaises(AssertionError):
            first_surface(m, (x, y, 3), (0, 0, -1))
        self.assertAlmostEqual(min(p[2] for ps, _, _ in m.faces for p in ps), 0)
        top = min(
            224 + 32 * (x + y) - 78.383666 * z for ps, _, _ in m.faces for x, y, z in ps
        )
        self.assertAlmostEqual(top, 76, delta=1)

    def test_both_swept_tread_handednesses_are_closed_and_outward(self):
        for side in (-1, 1):
            mesh = Mesh()
            lug(mesh, 0, side, "tread", "dark")
            edges = Counter()
            directed = Counter()
            volume = 0
            for ps, _, _ in mesh.faces:
                for i in range(1, len(ps) - 1):
                    a, b, c = ps[0], ps[i], ps[i + 1]
                    volume += (
                        sum(
                            a[j]
                            * (
                                b[(j + 1) % 3] * c[(j + 2) % 3]
                                - b[(j + 2) % 3] * c[(j + 1) % 3]
                            )
                            for j in range(3)
                        )
                        / 6
                    )
                    for p, q in ((a, b), (b, c), (c, a)):
                        p = tuple(round(x, 9) for x in p)
                        q = tuple(round(x, 9) for x in q)
                        edges[tuple(sorted((p, q)))] += 1
                        directed[(p, q)] += 1
            self.assertTrue(all(n == 2 for n in edges.values()))
            self.assertTrue(
                all(n == directed[(q, p)] for (p, q), n in directed.items())
            )
            self.assertGreater(volume, 0)


if __name__ == "__main__":
    unittest.main()
