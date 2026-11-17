"""Covered shoulder skin must not pierce the clinician's short sleeves."""

import unittest

from model_geometry import Mesh
from raccoon_institute_doctor import PALETTE, PREFIX, arms


class DoctorSleeveTests(unittest.TestCase):
    def test_arm_skin_starts_below_the_covered_shoulder(self):
        keys = {category: PREFIX + category for category in PALETTE}
        for view in (48, 49, 50, 51):
            with self.subTest(view=view):
                mesh = Mesh()
                arms(mesh, keys, view)
                skin = [
                    p
                    for points, material, _ in mesh.faces
                    if material == keys["skin"]
                    for p in points
                ]
                self.assertTrue(skin)
                self.assertLess(max(p[2] for p in skin), 1.38)


if __name__ == "__main__":
    unittest.main()
