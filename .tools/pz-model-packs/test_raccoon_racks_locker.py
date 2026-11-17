"""Protect mounted empty racks, nonoverlapping wire runs and real locker voids."""

import unittest
from PIL import Image
from raccoon_magazine_entertainment import make as magazine
from raccoon_magazine_sexy import make as alias_rack
from raccoon_newspaper_shelf import whole as wire_rack
from raccoon_gun_locker2 import make as locker
from test_raccoon_bathroom import first_surface


def model(fn, index, facing="S"):
    im = Image.new("RGBA", (128, 256), (155, 150, 130, 255))
    art = {
        f"shisan_furniture_2_{i}": ([0, 0, 128, 256, 0, 0, 128, 256], im)
        for i in (48, 49, 50, 51, 96, 97)
    }
    name = f"shisan_furniture_2_{index}"
    v, im = art[name]
    return fn("RaccoonCityB42", name, {"Facing": facing}, v, im, {}, art)[0]


class RackLockerTests(unittest.TestCase):
    def test_tarnished_rear_is_only_in_the_supplied_n_view(self):
        for facing in ("S", "E", "N", "W"):
            mesh = model(magazine, 48, facing)
            self.assertEqual(
                any(c.endswith("_rear_tarnish") for ps, c, u in mesh.faces),
                facing == "N",
            )
            self.assertAlmostEqual(min(p[2] for ps, c, u in mesh.faces for p in ps), 0)

    def test_identical_art_families_share_geometry_and_reject_source_drift(self):
        im = Image.new("RGBA", (128, 256), (150, 150, 140, 255))
        art = {
            f"shisan_furniture_2_{i}": ([0, 0, 128, 256, 0, 0, 128, 256], im.copy())
            for i in (*range(48, 52), *range(56, 60))
        }
        for facing, index in (("S", 48), ("E", 49), ("N", 50), ("W", 51)):
            name = f"shisan_furniture_2_{index}"
            v, pixels = art[name]
            props = {"Facing": facing}
            first = magazine("RaccoonCityB42", name, props, v, pixels, {}, art)[0]
            second = alias_rack(
                "RaccoonCityB42",
                f"shisan_furniture_2_{index+8}",
                props,
                v,
                pixels,
                {},
                art,
            )[0]
            self.assertEqual(first.faces, second.faces)
        art["shisan_furniture_2_58"][1].putpixel((64, 64), (0, 0, 0, 255))
        with self.assertRaisesRegex(ValueError, "artwork diverged"):
            alias_rack(
                "RaccoonCityB42",
                "shisan_furniture_2_56",
                {"Facing": "S"},
                v,
                pixels,
                {},
                art,
            )

    def test_magazine_pocket_arm_reaches_the_rear_post(self):
        m = model(magazine, 48)
        self.assertAlmostEqual(
            -0.5 + first_surface(m, (-0.5, -0.25, 0.693), (1, 0, 0)), -0.433
        )

    def test_newspaper_grid_has_no_overlapping_collinear_wire_walls(self):
        mesh = wire_rack({})
        runs = {}
        for points, c, u in mesh.faces:
            if not c.endswith("_wire") or len(points) != 4:
                continue
            a = [(points[0][i] + points[1][i]) / 2 for i in range(3)]
            b = [(points[2][i] + points[3][i]) / 2 for i in range(3)]
            if abs(b[2] - a[2]) < 0.25:
                continue
            slope = (b[1] - a[1]) / (b[2] - a[2])
            key = (round(a[0], 6), round(slope, 6), round(a[1] - slope * a[2], 6))
            runs.setdefault(key, []).append(tuple(sorted((a[2], b[2]))))
        self.assertTrue(runs)
        for spans in runs.values():
            spans.sort()
            for a, b in zip(spans, spans[1:]):
                self.assertLessEqual(a[1], b[0] + 1e-7)
        self.assertAlmostEqual(min(p[2] for ps, c, u in mesh.faces for p in ps), 0)

    def test_locker_keeps_usable_voids_behind_its_glazed_front(self):
        m = model(locker, 96)
        m.faces = [f for f in m.faces if not f[1].endswith("_glass")]
        for x, z in ((-0.2, 1), (0.30, 0.6), (-0.2, 0.15)):
            self.assertAlmostEqual(2 - first_surface(m, (x, 2, z), (0, -1, 0)), -0.385)
        self.assertAlmostEqual(min(p[2] for ps, c, u in m.faces for p in ps), 0)


if __name__ == "__main__":
    unittest.main()
