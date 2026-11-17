"""Preserve complete UV records on the beveled crate battens."""

import unittest
from model_geometry import Mesh
from raccoon_military_crate8 import box


class MilitaryCrateTests(unittest.TestCase):
    def test_beveled_batten_has_one_uv_per_vertex(self):
        mesh = Mesh()
        box(mesh, 0, 0.12, 0, 0.52, 0, 0.026, "wood", True)
        self.assertTrue(any(len(ps) > 4 for ps, key, uv in mesh.faces))
        for ps, key, uv in mesh.faces:
            self.assertEqual(len(ps), len(uv))
            self.assertTrue(all(0 <= q <= 1 for pair in uv for q in pair))


if __name__ == "__main__":
    unittest.main()
