"""Prevent the lizard feet from floating above their actual curved perch."""

import unittest
from model_geometry import Mesh
from raccoon_lizard_tank import climbing_log, FOOT_CONTACTS
from test_raccoon_bathroom import first_surface


class LizardPerchTests(unittest.TestCase):
    def test_all_four_feet_touch_the_curved_log(self):
        wood = Mesh()
        climbing_log(wood, "wood")
        for x, y, z in FOOT_CONTACTS.values():
            h = z + 0.01 - first_surface(wood, (x, y, z + 0.01), (0, 0, -1))
            self.assertGreater(z - h, -0.004)
            self.assertLess(z - h, 0.004)
