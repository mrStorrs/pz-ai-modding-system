"""Protect true recessed amplifier grips and the surrounding solid wall."""

import unittest
from model_geometry import Mesh
from raccoon_guitar_amplifier import side
from test_raccoon_bathroom import first_surface


class AmplifierTests(unittest.TestCase):
    def test_both_handles_recess_behind_the_case_wall(self):
        for sign in (-1, 1):
            with self.subTest(sign=sign):
                mesh = Mesh()
                side(mesh, sign, "vinyl", "recess")
                direction = (-sign, 0, 0)
                cavity = first_surface(mesh, (sign * 2, -0.26, 0.44), direction)
                wall = first_surface(mesh, (sign * 2, -0.26, 0.54), direction)
                self.assertAlmostEqual(cavity - wall, 0.025)
                self.assertAlmostEqual(wall, 2 - 0.29)


if __name__ == "__main__":
    unittest.main()
