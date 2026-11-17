"""Keep the reptile supported by its perch and all contents inside the glass."""

import unittest
from unittest.mock import patch
from model_geometry import Mesh
from raccoon_luxury_tank4 import whole, FOOT_CONTACTS
from test_raccoon_bathroom import first_surface


class TerrariumContentsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        keys = "black glass glassedge rock rocklight wood woodlight lizard spine eye dish dishinside hood backing sand".split()
        with patch("raccoon_luxury_tank4.textures", return_value={k: k for k in keys}):
            cls.mesh = whole({}, {})

    def test_all_four_feet_touch_actual_wood(self):
        wood = Mesh()
        wood.faces = [f for f in self.mesh.faces if f[1] == "woodlight"]
        for x, y, z in FOOT_CONTACTS.values():
            height = z + 0.01 - first_surface(wood, (x, y, z + 0.01), (0, 0, -1))
            self.assertLess(z - height, 0.004)
            self.assertGreater(z - height, -0.012)

    def test_contents_cannot_cross_the_glass_or_hood(self):
        materials = {
            "rock",
            "woodlight",
            "lizard",
            "spine",
            "eye",
            "dish",
            "dishinside",
        }
        for ps, key, uv in self.mesh.faces:
            if key not in materials:
                continue
            for x, y, z in ps:
                self.assertTrue(
                    -0.505 < x < 0.505 and -0.445 < y < 0.074 and 0.085 < z < 0.69,
                    (x, y, z),
                )
