"""Protect optional smooth normals without changing existing hard-edge exports."""

import math
import json
import tempfile
import unittest
from pathlib import Path
from PIL import Image
from model_geometry import Mesh, Atlas
from preview_pack import read_obj
from preview_assembly import assemble


def corner(second_material="skin"):
    mesh = Mesh()
    mesh.face([(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)], "skin")
    mesh.face([(0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0)], second_material)
    return mesh


class SmoothNormalsTests(unittest.TestCase):
    def test_shared_vertices_smooth_but_material_boundaries_stay_hard(self):
        mesh = corner().smooth(["skin"])
        self.assertAlmostEqual(mesh.face_normals[0][1][0], math.sqrt(0.5))
        self.assertEqual(mesh.face_normals[0][1], mesh.face_normals[1][3])
        hard = corner("trim").smooth(["skin", "trim"])
        self.assertEqual(hard.face_normals[0][1], (1, 0, 0))
        self.assertEqual(hard.face_normals[1][3], (0, 1, 0))

    def test_obj_normals_survive_roundtrip_rotation_and_assembly(self):
        mesh = corner().smooth(["skin"])
        atlas = Atlas({"skin": Image.new("RGBA", (8, 8), "white")})
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            assets = root / "42.22/media/models"
            assets.mkdir(parents=True)
            atlas.image.save(assets / "placeables.png")
            (assets / "placeables.mtl").write_text(
                "newmtl atlas\nmap_Kd placeables.png\n"
            )
            mesh.write(assets / "model.obj", atlas)
            loaded, _ = read_obj(assets / "model.obj")
            (root / "coverage.json").write_text(
                json.dumps(
                    {"sprites": {"model": {"properties": {"SpriteGridPos": "1,0"}}}}
                )
            )
            assembled, _ = assemble(root, ["model"])
            self.assertEqual(loaded.face_normals, assembled.face_normals)
            self.assertAlmostEqual(
                assembled.faces[0][0][0][0] - loaded.faces[0][0][0][0], 1
            )
        assembly = Mesh()
        assembly.box(-1, 0, -1, 0, -1, 0, "base")
        assembly.add(loaded.transformed(90, dx=3, scale=2))
        self.assertEqual(assembly.triangles(), 16)
        self.assertEqual(set(assembly.face_normals), {6, 7})
        self.assertAlmostEqual(
            assembly.face_normals[6][1][0], -math.sqrt(0.5), places=6
        )
        self.assertAlmostEqual(assembly.face_normals[6][1][1], math.sqrt(0.5), places=6)
        for normals in assembly.face_normals.values():
            for normal in normals:
                self.assertAlmostEqual(sum(q * q for q in normal), 1, places=6)

    def test_export_rejects_incomplete_uv_records(self):
        mesh = Mesh()
        mesh.face([(0, 0, 0), (1, 0, 0), (0, 1, 0)], "skin", [(0, 0), (1, 0)])
        atlas = Atlas({"skin": Image.new("RGBA", (8, 8), "white")})
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(ValueError, "UV count"):
                mesh.write(Path(directory) / "invalid.obj", atlas)


if __name__ == "__main__":
    unittest.main()
