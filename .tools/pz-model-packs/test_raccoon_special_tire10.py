"""Protect beveled tread shells from gaps and inward-facing surfaces."""

import unittest
from collections import Counter
from model_geometry import Mesh
from raccoon_special_tire10 import lug


class TractorTreadTests(unittest.TestCase):
    def check_closed_tread(self, side):
        square = Mesh()
        lug(square, 0, side, "wear", "rubber")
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

    def test_both_tread_hands_are_closed_and_outward(self):
        for side in (-1, 1):
            self.check_closed_tread(side)


if __name__ == "__main__":
    unittest.main()
