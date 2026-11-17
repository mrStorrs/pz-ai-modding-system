"""Protect aquarium leaves and curved roots against open or inward surfaces."""

import unittest
from collections import Counter
from model_geometry import Mesh
from raccoon_luxury_tank1 import leaf, ribbon, driftwood


class AquariumOrganicTests(unittest.TestCase):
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

    def test_organic_surfaces_are_closed_and_outward(self):
        for build in (
            lambda m: leaf(m, (0, 0, 0.1), (0.1, 0, 0.3), 0.025, "leaf"),
            lambda m: ribbon(m, 0, 0, 0.9, 2, "leaf"),
            lambda m: driftwood(
                m, [(0, 0, 0.2), (0.2, 0.1, 0.3), (0.5, 0.12, 0.25)], 0.03, "wood"
            ),
        ):
            self.check_closed_surface(build)


if __name__ == "__main__":
    unittest.main()
