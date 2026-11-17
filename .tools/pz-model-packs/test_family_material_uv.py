"""Atlas packing cannot make out-of-range source material coordinates safe."""

import unittest
from model_geometry import Mesh
from review_family import validate_local_uv


class FamilyMaterialUVTests(unittest.TestCase):
    def test_rejects_invalid_source_material_coordinates(self):
        for uv in (
            [(0, 0), (-0.02, 0), (0, 1)],
            [(0, 0), (1.02, 0), (0, 1)],
            [(0, 0), (float("nan"), 0), (0, 1)],
            [],
        ):
            with self.subTest(uv=uv):
                mesh = Mesh()
                mesh.face([(0, 0, 0), (1, 0, 0), (0, 1, 0)], "source", uv)
                with self.assertRaisesRegex(ValueError, "Local material UV"):
                    validate_local_uv(mesh, "fixture")

    def test_accepts_material_corners_and_interior(self):
        mesh = Mesh()
        mesh.face(
            [(0, 0, 0), (1, 0, 0), (0, 1, 0)], "source", [(0, 0), (1, 0), (0.5, 1)]
        )
        validate_local_uv(mesh, "fixture")


if __name__ == "__main__":
    unittest.main()
