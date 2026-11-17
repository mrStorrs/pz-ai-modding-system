"""Keep baked metal reflections continuous between adjoining profile faces."""

import unittest
from collections import defaultdict
from model_geometry import Mesh
from raccoon_bar_stool import lathe, metal_finish


class PedestalStoolTests(unittest.TestCase):
    def test_adjacent_metal_faces_share_smooth_periodic_uvs(self):
        mesh = Mesh()
        lathe(
            mesh, [(0, 0), (0.25, 0), (0.27, 0.03), (0.1, 0.08), (0, 0.1)], "metal", 16
        )
        metal_finish(mesh, {}, "metal")
        coordinates = defaultdict(list)
        for ps, key, uv in mesh.faces:
            self.assertEqual(len(ps), len(uv))
            for p, (u, v) in zip(ps, uv):
                self.assertTrue(0 <= u <= 1 and 0 <= v <= 1)
                coordinates[p].append(((2 * u) % 1, v))
        for points in coordinates.values():
            a, b = points[0]
            for u, v in points[1:]:
                distance = abs(a - u)
                self.assertLess(min(distance, 1 - distance), 1e-7)
                self.assertAlmostEqual(b, v)


if __name__ == "__main__":
    unittest.main()
