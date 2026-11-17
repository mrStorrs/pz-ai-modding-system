"""Protect finite cloth shells against closed but inward-facing geometry."""

import unittest
from collections import Counter
from model_geometry import Mesh
from raccoon_model_ship1 import sail, triangle_sail


class ShipClothTests(unittest.TestCase):
    def test_square_and_triangular_cloth_are_closed_and_outward(self):
        square = Mesh()
        sail(square, 0, 1, 0.47, 0.22, "linen")
        triangle = Mesh()
        triangle_sail(triangle, -0.002, 0.002, [(0, 0), (1, 0), (0, 1)], "linen")
        for mesh in (square, triangle):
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
            self.assertTrue(
                all(n == directed[(q, p)] for (p, q), n in directed.items())
            )
            self.assertGreater(volume, 0)


if __name__ == "__main__":
    unittest.main()
