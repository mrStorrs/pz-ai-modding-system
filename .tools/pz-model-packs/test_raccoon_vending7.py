"""Preserve closed drink shells and their actual shelf contact."""

import unittest
from collections import Counter
from model_geometry import Mesh
from raccoon_vending7 import bottle


class FantaStockTests(unittest.TestCase):
    def test_joined_bottle_profile_is_closed_and_outward(self):
        square = Mesh()
        bottle(square, 0, 0, 0, "body", "label", "cap", False, True)
        square.faces = [f for f in square.faces if f[1] != "label"]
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

    def test_stock_support_and_curved_labels(self):
        import math

        for can in (True, False):
            for detailed in (True, False):
                with self.subTest(can=can, detailed=detailed):
                    item = Mesh()
                    bottle(item, 0, 0, 1, "body", "print", "cap", can, detailed)
                    solid = [f for f in item.faces if f[1] != "print"]
                    self.assertAlmostEqual(
                        min(z for ps, k, u in solid for x, y, z in ps), 1
                    )
                    radius = max(
                        math.hypot(x, y) for ps, k, u in solid for x, y, z in ps
                    )
                    for ps, key, uv in item.faces:
                        if key != "print":
                            continue
                        for x, y, z in ps:
                            self.assertGreater(math.hypot(x, y) - radius, 0)
                            self.assertLess(math.hypot(x, y) - radius, 0.001)
                        mx = sum(p[0] for p in ps) / len(ps)
                        mu = sum(p[0] for p in uv) / len(uv)
                        self.assertGreater(
                            sum((p[0] - mx) * (q[0] - mu) for p, q in zip(ps, uv)), 0
                        )


if __name__ == "__main__":
    unittest.main()
