"""Ensure the well masonry remains hollow around the water cavity."""

import math
import unittest
from model_geometry import Mesh
from raccoon_the_ring import block
from test_raccoon_bathroom import first_surface


class WellCavityTests(unittest.TestCase):
    def test_annular_wall_has_an_open_center_and_solid_coping(self):
        mesh = Mesh()
        for i in range(12):
            a = i * math.tau / 12
            block(
                mesh,
                a + 0.006,
                a + math.tau / 12 - 0.006,
                0.315,
                0.5,
                0.607,
                0.69,
                "stone",
            )
        with self.assertRaises(AssertionError):
            first_surface(mesh, (0, 0, 2), (0, 0, -1))
        self.assertAlmostEqual(
            2 - first_surface(mesh, (0.4, 0.05, 2), (0, 0, -1)), 0.69, places=7
        )
