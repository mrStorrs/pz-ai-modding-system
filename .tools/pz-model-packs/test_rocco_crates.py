import math
import unittest

from rocco_crates import make


class RoccoCrateTests(unittest.TestCase):
    def test_models_match_stack_pitch_and_align_across_facings(self):
        for base, width in ((8, 0.89), (16, 0.86), (24, 0.86)):
            for index, facing in enumerate(("E", "S"), base):
                with self.subTest(sprite=index):
                    mesh, _ = make(
                        "Roccos_Tiles",
                        f"Roccos_Tiles_Case_02_{index}",
                        {"Facing": facing, "Surface": "32"},
                        None,
                        None,
                        {},
                    )
                    vertices = [p for face, _, _ in mesh.faces for p in face]
                    self.assertAlmostEqual(min(p[2] for p in vertices), 0)
                    self.assertAlmostEqual(
                        max(p[2] for p in vertices), math.sqrt(6) / 3
                    )
                    frame = [
                        p
                        for face, material, _ in mesh.faces
                        if "crate_wood_frame" in material or "military_crate_edge_" in material
                        for p in face
                    ]
                    for axis in range(2):
                        low = min(p[axis] for p in frame)
                        high = max(p[axis] for p in frame)
                        self.assertAlmostEqual(low, -width / 2)
                        self.assertAlmostEqual(high, width / 2)
