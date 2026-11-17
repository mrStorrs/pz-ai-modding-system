"""The seat cushion rests on the pan through a closed flat underside."""

import unittest
from collections import Counter
from model_geometry import Mesh
from raccoon_kfc_chair import pad


class ChairSupportTests(unittest.TestCase):
    def test_cushion_has_closed_supported_underside(self):
        mesh = Mesh()
        pad(mesh, "cushion")
        bottom = mesh.faces[0][0]
        self.assertGreater(len(bottom), 3)
        self.assertTrue(all(abs(p[2] - 0.393) < 1e-9 for p in bottom))
        edges = Counter()
        for ps, _, _ in mesh.faces:
            for p, q in zip(ps, ps[1:] + ps[:1]):
                edges[(p, q)] += 1
        self.assertTrue(all(n == edges[(q, p)] for (p, q), n in edges.items()))
        self.assertEqual(min(p[2] for ps, _, _ in mesh.faces for p in ps), 0.393)


if __name__ == "__main__":
    unittest.main()
