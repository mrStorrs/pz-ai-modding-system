"""Protect cup and handle openings, the open tub and usable cart storage bays."""

import unittest
from PIL import Image
from model_geometry import Mesh
from raccoon_coffee_cart import cup, carafe, frame, make, palette
from test_raccoon_bathroom import first_surface


def colors():
    image = Image.new("RGBA", (89, 141), (140, 140, 130, 255))
    return palette({}, {"shisan_furnace_13": ([], image)})


class CoffeeCartTests(unittest.TestCase):
    def test_paper_cup_opening_reaches_the_inner_floor(self):
        mesh = Mesh()
        cup(mesh, 0, 0, 0, colors())
        self.assertAlmostEqual(1 - first_surface(mesh, (0, 0, 1), (0, 0, -1)), 0.009)
        self.assertGreater(1 - first_surface(mesh, (0.028, 0, 1), (0, 0, -1)), 0.05)

    def test_carafe_handle_has_a_real_open_center(self):
        mesh = Mesh()
        carafe(mesh, 0, 0, 0, colors())
        with self.assertRaises(AssertionError):
            first_surface(mesh, (0.095, 1, 0.11), (0, -1, 0))
        self.assertLess(first_surface(mesh, (0.108, 1, 0.11), (0, -1, 0)), 1)

    def test_blue_tub_is_open_below_the_cabinet(self):
        mesh = Mesh()
        frame(mesh, colors())
        floor = 0.4 - first_surface(mesh, (0.15, 0, 0.4), (0, 0, -1))
        rim = 0.4 - first_surface(mesh, (0.334, 0, 0.4), (0, 0, -1))
        self.assertAlmostEqual(floor, 0.222)
        self.assertGreater(rim, 0.31)

    def test_canister_bay_and_lower_storage_are_not_covered_by_a_solid_panel(self):
        mesh = Mesh()
        frame(mesh, colors())
        y = 2 - first_surface(mesh, (-0.27, 2, 0.51), (0, -1, 0))
        self.assertGreater(y, 0.23)
        self.assertLess(y, 0.27)
        with self.assertRaises(AssertionError):
            first_surface(mesh, (0, 2, 0.35), (0, -1, 0))

    def test_casters_reach_the_floor_in_both_source_poses(self):
        image = Image.new("RGBA", (89, 141), (140, 140, 130, 255))
        art = {"shisan_furnace_13": ([], image)}
        for i, facing in ((13, "S"), (14, "E")):
            mesh = make(
                "RaccoonCityB42",
                f"shisan_furnace_{i}",
                {"Facing": facing},
                [],
                image,
                {},
                source_art=art,
            )[0]
            self.assertAlmostEqual(min(p[2] for ps, m, u in mesh.faces for p in ps), 0)


if __name__ == "__main__":
    unittest.main()
