"""Protect rounded case shells and stock contact with actual shelf surfaces."""

import unittest
from collections import Counter
from model_geometry import Mesh
from raccoon_vending5 import profile_prism, left_wall_profile, header_profile, product


class DrinksRefrigeratorTests(unittest.TestCase):
    def test_rounded_header_is_closed_and_outward(self):
        square = Mesh()
        profile_prism(square, header_profile(), -0.2, 0.2, "steel")
        mesh = square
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
                    p = tuple(round(v, 9) for v in p)
                    q = tuple(round(v, 9) for v in q)
                    edges[tuple(sorted((p, q)))] += 1
                    directed[(p, q)] += 1
        self.assertTrue(all(n == 2 for n in edges.values()))
        self.assertTrue(all(n == directed[(q, p)] for (p, q), n in directed.items()))
        self.assertGreater(volume, 0)

    def test_every_product_type_rests_on_its_shelf(self):
        materials = {
            k: k
            for k in (
                "can_metal",
                "red_can",
                "carton_white",
                "carton_green",
                "cola",
                "red_cap",
                "green_bottle",
                "green_cap",
                "brown_bottle",
                "gold_cap",
            )
        }
        labels = {k: "label_" + k for k in ("can", "cola", "milk", "green", "gold")}
        for kind in ("can", "milk", "cartgreen", "cola", "green", "brown"):
            for detailed in (True, False):
                with self.subTest(kind=kind, detailed=detailed):
                    item = Mesh()
                    product(item, kind, 0, 0, 1, detailed, materials, labels)
                    points = [p for ps, key, uv in item.faces for p in ps]
                    self.assertAlmostEqual(min(p[2] for p in points), 1, places=7)
                    self.assertLess(max(p[2] for p in points), 1.34)
                    self.assertLess(max(abs(p[0]) for p in points), 0.05)
                    self.assertLess(max(abs(p[1]) for p in points), 0.05)

    def test_can_label_follows_the_shell_and_reads_left_to_right(self):
        import math

        materials = {k: k for k in ("can_metal", "red_can")}
        item = Mesh()
        product(item, "can", 0, 0, 0, True, materials, {"can": "print"})
        radius = max(
            math.hypot(x, y)
            for ps, key, uv in item.faces
            if key == "red_can"
            for x, y, z in ps
        )
        for ps, key, uv in item.faces:
            if key != "print":
                continue
            for x, y, z in ps:
                self.assertGreaterEqual(math.hypot(x, y) - radius, 0)
                self.assertLess(math.hypot(x, y) - radius, 0.001)
            mean_x = sum(p[0] for p in ps) / len(ps)
            mean_u = sum(p[0] for p in uv) / len(uv)
            self.assertGreater(
                sum((p[0] - mean_x) * (q[0] - mean_u) for p, q in zip(ps, uv)), 0
            )


if __name__ == "__main__":
    unittest.main()
