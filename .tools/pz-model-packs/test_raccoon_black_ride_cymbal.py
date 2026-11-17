"""The tilted cymbal bell must connect to its mounting stud."""

import unittest
from raccoon_black_ride_cymbal import plate_mesh
from test_raccoon_bathroom import first_surface


class RideCymbalTests(unittest.TestCase):
    def test_stud_bridges_the_space_below_the_bell(self):
        mesh = plate_mesh({}, "metal", "rubber")
        distance = first_surface(mesh, (0.04, 0, 0.04), (-1, 0, 0))
        self.assertGreater(distance, 0.030)
        self.assertLess(distance, 0.033)


if __name__ == "__main__":
    unittest.main()
