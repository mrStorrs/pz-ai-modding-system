"""Protect complete prep tables, open hopper geometry, storage and visible controls."""

import unittest
from PIL import Image
from model_geometry import Mesh
from raccoon_grinder_table import make, palette, hopper, grinder, potatoes, tray_stack
from test_raccoon_bedroom import area
from test_raccoon_bathroom import first_surface


def colors():
    image = Image.new("RGBA", (128, 256), (160, 150, 100, 255))
    return palette({}, {f"shisan_furnace_{i}": ([], image) for i in (5, 6)})


def build(**props):
    image = Image.new("RGBA", (128, 256), (160, 150, 100, 255))
    art = {f"shisan_furnace_{i}": ([], image) for i in (5, 6)}
    return make(
        "RaccoonCityB42", "shisan_furnace_5", props, [], image, {}, source_art=art
    )[0]


class GrinderTableTests(unittest.TestCase):
    def test_two_cells_retain_the_whole_table_once_and_stay_grounded(self):
        for facing, cells in (("S", ((0, 0), (1, 0))), ("E", ((0, 0), (0, 1)))):
            whole = build(Facing=facing)
            pieces = [
                build(Facing=facing, SpriteGridPos=f"{x},{y}", _GridCells=cells)
                for x, y in cells
            ]
            self.assertAlmostEqual(
                sum(area(m) for m in pieces), area(whole), delta=0.0001
            )
            self.assertAlmostEqual(min(p[2] for ps, m, u in whole.faces for p in ps), 0)

    def test_hopper_has_a_real_basin_floor_and_an_open_feed_neck(self):
        mesh = Mesh()
        hopper(mesh, colors())
        floor = 2 - first_surface(mesh, (0.93, -0.16, 2), (0, 0, -1))
        rim = 2 - first_surface(mesh, (0.85, -0.335, 2), (0, 0, -1))
        feed = 2 - first_surface(mesh, (0.85, -0.16, 2), (0, 0, -1))
        self.assertAlmostEqual(floor, 1.53)
        self.assertGreater(rim, 1.59)
        self.assertLess(feed, 1.45)

    def test_motor_cap_is_closed_and_the_stop_button_is_visible(self):
        mesh = Mesh()
        c = colors()
        grinder(mesh, c)
        self.assertGreater(2 - first_surface(mesh, (2, -0.16, 1.38), (-1, 0, 0)), 1.45)
        button = Mesh()
        button.faces = [f for f in mesh.faces if f[1] == c["red"]]
        point = (1.275, -0.016, 1.265)
        direction = (-1, -1, -0.81649658)
        origin = tuple(point[i] - 3 * direction[i] for i in range(3))
        self.assertAlmostEqual(
            first_surface(mesh, origin, direction),
            first_surface(button, origin, direction),
            places=5,
        )

    def test_crate_grip_is_not_closed_by_a_solid_end_panel(self):
        mesh = Mesh()
        potatoes(mesh, colors())
        hit = -2 + first_surface(mesh, (-2, -0.16, 0.65), (1, 0, 0))
        self.assertGreater(hit, -0.325)
        self.assertLess(hit, 0.3)

    def test_six_tray_stack_fits_between_the_shelf_and_worktop(self):
        mesh = Mesh()
        tray_stack(mesh, colors())
        low = min(p[2] for ps, m, u in mesh.faces for p in ps)
        high = max(p[2] for ps, m, u in mesh.faces for p in ps)
        self.assertGreater(low, 0.388)
        self.assertLess(high, 1.075)
        self.assertGreater(high - low, 0.6)


if __name__ == "__main__":
    unittest.main()
