"""Preserve solid arcade gun shells and the rounded cabinet."""

import unittest
from collections import Counter
from model_geometry import Mesh
from raccoon_arcade_machine5 import gun_shell, cabinet_base


class ArcadeMachine5Tests(unittest.TestCase):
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

    def test_gun_shell_is_closed_outward(self):
        mesh = Mesh()
        gun_shell(mesh, 0, "shell")
        self.assert_closed_outward(mesh)

    def test_rounded_base_is_closed_outward(self):
        mesh = Mesh()
        cabinet_base(mesh, {"black": "black"})
        self.assert_closed_outward(mesh)


if __name__ == "__main__":
    unittest.main()
