"""Protect closed padding and non-overlapping pocket rims."""

import unittest
from collections import Counter
from model_geometry import Mesh
from raccoon_fishing_chair import quilt_pad, cup
from test_raccoon_bathroom import first_surface, triangles


class FishingChairTests(unittest.TestCase):
    def test_quilt_padding_is_closed_and_outward(self):
        square = Mesh()
        quilt_pad(square, 0.67, 0.763, "cloth")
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

    def test_pocket_rim_is_not_duplicated_and_floor_is_solid(self):
        pocket = Mesh()
        cup(pocket, 0, 0, 0.39, "cloth")
        keys = [
            tuple(sorted(tuple(round(v, 8) for v in p) for p in tri))
            for tri in triangles(pocket)
        ]
        self.assertEqual(len(keys), len(set(keys)))
        self.assertAlmostEqual(
            0.54 - first_surface(pocket, (0, 0, 0.54), (0, 0, -1)), 0.395, places=7
        )


if __name__ == "__main__":
    unittest.main()
