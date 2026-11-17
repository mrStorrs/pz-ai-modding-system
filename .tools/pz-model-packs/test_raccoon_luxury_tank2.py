"""Protect irregular reef surfaces and thin curved glass from open shells."""

import unittest
from collections import Counter
from model_geometry import Mesh
from raccoon_luxury_tank2 import reef_lobe, arcwall


class BowAquariumTests(unittest.TestCase):
    def check_closed_surface(self, build):
        square = Mesh()
        build(square)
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

    def test_reef_and_curved_glass_are_closed_and_outward(self):
        for build in (
            lambda m: reef_lobe(m, 0, 0.2, 1, 0.13, 0.1, 0.15, "stone"),
            lambda m: arcwall(m, 0.524, 0.530, 0.790, 1.462, "glass"),
        ):
            self.check_closed_surface(build)


if __name__ == "__main__":
    unittest.main()
