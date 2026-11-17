"""Preserve closed drink shells and their actual shelf contact."""

import unittest
from collections import Counter
from model_geometry import Mesh
from raccoon_vending6 import can, bottle


class PepsiStockTests(unittest.TestCase):
    def test_joined_bottle_profile_is_closed_and_outward(self):
        square = Mesh()
        bottle(square, 0, 0, 0, "body", "label", "cap")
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

    def test_can_detail_levels_and_bottles_rest_on_shelves(self):
        for detailed in (True, False):
            item = Mesh()
            can(item, 0, 0, 1, "body", "metal", detailed)
            self.assertAlmostEqual(
                min(z for ps, k, u in item.faces for x, y, z in ps), 1, places=7
            )
            self.assertLess(max(z for ps, k, u in item.faces for x, y, z in ps), 1.25)
        item = Mesh()
        bottle(item, 0, 0, 1, "body", "label", "cap")
        self.assertAlmostEqual(
            min(z for ps, k, u in item.faces for x, y, z in ps), 1, places=7
        )
        self.assertLess(max(z for ps, k, u in item.faces for x, y, z in ps), 1.34)


if __name__ == "__main__":
    unittest.main()
