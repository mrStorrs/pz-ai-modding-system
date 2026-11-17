"""Clipped sack sections keep interpolated unit normals across their cell seam."""

import math
import unittest
from model_geometry import Mesh
from raccoon_industrial_cement import partition_normals


class CementPartitionTests(unittest.TestCase):
    def test_clip_preserves_interpolated_smooth_normal(self):
        mesh = Mesh()
        mesh.face(
            [(0, 0, 0), (1, 0, 0), (0, 1, 0)],
            "paper",
            [(0, 0), (1, 0), (0, 1)],
            [(0, 0, 1), (0, 0.6, 0.8), (0.6, 0, 0.8)],
        )
        part = partition_normals(
            mesh, {"SpriteGridPos": "0,0", "_GridCells": ((0, 0), (1, 0))}
        )
        matches = []
        for i, (points, _, _) in enumerate(part.faces):
            self.assertIn(i, part.face_normals)
            for point, normal in zip(points, part.face_normals[i]):
                self.assertAlmostEqual(sum(v * v for v in normal), 1)
                if point == (0.5, 0, 0):
                    matches.append(normal)
        self.assertTrue(matches)
        expected = (0, 0.3 / math.sqrt(0.9), 0.9 / math.sqrt(0.9))
        for normal in matches:
            for actual, value in zip(normal, expected):
                self.assertAlmostEqual(actual, value)


if __name__ == "__main__":
    unittest.main()
