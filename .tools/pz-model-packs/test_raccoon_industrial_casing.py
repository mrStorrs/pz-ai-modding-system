"""Concrete pipes have closed outward walls while their bores remain open."""

import unittest
from test_raccoon_bathroom import first_surface
from collections import Counter
from model_geometry import Mesh
from raccoon_industrial_casing import pipe


class ConcretePipeTests(unittest.TestCase):
    def assert_closed_outward(self, mesh):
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

    def test_both_socket_orientations_keep_open_bore_and_closed_wall(self):
        for bell_positive in (False, True):
            with self.subTest(bell_positive=bell_positive):
                mesh = Mesh()
                pipe(mesh, 0, False, bell_positive)
                self.assert_closed_outward(mesh)
                origin_x = -2
                axis_z = 0.233 - 0.053 * ((origin_x + 0.42) / 1.84)
                with self.assertRaises(AssertionError):
                    first_surface(mesh, (origin_x, 0, axis_z), (1, 0, -0.053 / 1.84))


if __name__ == "__main__":
    unittest.main()
