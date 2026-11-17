"""Protect supported cargo, genuine locker openings and aligned roof art."""

import unittest
from PIL import Image
import raccoon_military_crate1 as open_case
import raccoon_military_crate2 as transit
import raccoon_gun_locker1 as locker
import raccoon_fuel_old as pump
from test_raccoon_bedroom import area
from test_raccoon_bathroom import first_surface


def model(module, index, facing="S"):
    im = Image.new("RGBA", (128, 256), (120, 110, 80, 255))
    art = {
        f"shisan_furniture_2_{i}": ([0, 0, 128, 256, 0, 0, 128, 256], im)
        for i in (80, 81, 82, 83, 88, 89, 90, 91, 100, 101)
    }
    name = f"shisan_furniture_2_{index}"
    v, im = art[name]
    return module.make("RaccoonCityB42", name, {"Facing": facing}, v, im, {}, art)[0]


class MilitaryFuelTests(unittest.TestCase):
    def test_white_cargo_rests_on_the_actual_chest_floor(self):
        m = model(open_case, 88)
        cargo = [p for ps, c, u in m.faces if c.endswith("_bundle") for p in ps]
        self.assertAlmostEqual(min(p[2] for p in cargo), 0.058)
        self.assertGreater(max(p[2] for p in cargo), 0.32)

    def test_transit_case_keeps_ground_and_area_in_all_four_poses(self):
        s = model(transit, 80)
        for facing in ("S", "E", "N", "W"):
            mesh = model(transit, 80, facing)
            self.assertAlmostEqual(area(mesh), area(s), places=6)
            self.assertAlmostEqual(min(p[2] for ps, c, u in mesh.faces for p in ps), 0)
            self.assertLess(mesh.triangles(), 1500)

    def test_locker_has_closed_left_door_and_open_right_and_bottom_bays(self):
        m = model(locker, 90)
        for x, z, want in (
            (-0.25, 1, 0.224),
            (0.26, 0.62, -0.425),
            (-0.25, 0.2, -0.425),
        ):
            self.assertAlmostEqual(2 - first_surface(m, (x, 2, z), (0, -1, 0)), want)

    def test_pump_roof_uses_rectangular_uvs_and_keeps_recess(self):
        m = model(pump, 100)
        roof = [
            f
            for f in m.faces
            if f[1].endswith("_red") and all(abs(p[2] - 1.73) < 1e-8 for p in f[0])
        ]
        self.assertEqual(len(roof), 1)
        points, key, uv = roof[0]
        for p, t in zip(points, uv):
            if abs(p[1] + 0.185) < 1e-8:
                self.assertAlmostEqual(t[1], 0)
            if abs(p[1] - 0.345) < 1e-8:
                self.assertAlmostEqual(t[1], 1)
        self.assertAlmostEqual(
            2 - first_surface(m, (0.08, 2, 1.35), (0, -1, 0)), -0.055
        )


if __name__ == "__main__":
    unittest.main()
