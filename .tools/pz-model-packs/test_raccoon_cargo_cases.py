"""Protect closed-case mounts, independent builds and distinct reference ends."""

import unittest
from PIL import Image
import raccoon_military_crate3 as ammo
import raccoon_cyber_crate4 as triton
import raccoon_cyber_crate5 as armored
from test_raccoon_bathroom import first_surface
from test_raccoon_bedroom import area


def build(module, index, facing="S"):
    im = Image.new("RGBA", (128, 256), (120, 110, 80, 255))
    art = {
        f"shisan_furniture_2_{i}": ([0, 0, 128, 256, 0, 0, 128, 256], im.copy())
        for i in (*range(84, 88), 108, 109, 110, 111)
    }
    name = f"shisan_furniture_2_{index}"
    v, im = art[name]
    images = {}
    mesh, _ = module.make(
        "RaccoonCityB42", name, {"Facing": facing}, v, im, images, art
    )
    return mesh, images, art


class CargoCaseTests(unittest.TestCase):
    def test_ammunition_grip_recess_is_attached_to_shell(self):
        m, _, _ = build(ammo, 84)
        recess = [f for f in m.faces if f[1].endswith("handle_recess")]
        for sign, x in ((-1, -0.52), (1, 0.5)):
            ps = [p for points, _, _ in recess for p in points if p[0] * sign > 0]
            self.assertLess(min(p[0] * sign for p in ps), x * sign)
            self.assertGreater(max(p[0] * sign for p in ps), x * sign)
        # Upper latch inset meets its mounting plate rather than hovering forward.
        self.assertAlmostEqual(
            1 - first_surface(m, (-0.27, 1, 0.23), (0, -1, 0)), -0.027
        )

    def test_separate_builds_have_all_referenced_materials(self):
        for module, index in ((ammo, 84), (triton, 108), (armored, 110)):
            for repeat in range(3):
                m, images, _ = build(module, index)
                self.assertTrue({key for ps, key, uv in m.faces} <= images.keys())
                self.assertAlmostEqual(
                    min(p[2] for ps, key, uv in m.faces for p in ps), 0
                )
                self.assertLess(m.triangles(), 1500)

    def test_ammunition_rotates_without_changing_surface_area(self):
        first, _, _ = build(ammo, 84)
        for f in ("E", "N", "W"):
            mesh, _, _ = build(ammo, 84, f)
            self.assertAlmostEqual(area(first), area(mesh), places=6)

    def test_triton_keeps_x_brace_and_different_grille_end(self):
        mesh, _, _ = build(triton, 108)
        # X-shaped relief occupies the positive end; the opposite end has a grid.
        diagonals = []
        for ps, key, uv in mesh.faces:
            if min(p[0] for p in ps) > 0.5 and key.endswith("_cream"):
                ys = {round(p[1], 5) for p in ps}
                zs = {round(p[2], 5) for p in ps}
                if len(ys) > 1 and len(zs) > 1:
                    diagonals.append(ps)
        self.assertTrue(diagonals)
        self.assertAlmostEqual(
            1 - first_surface(mesh, (1, -0.2, 0.30), (-1, 0, 0)), 0.505
        )
        self.assertAlmostEqual(
            -1 + first_surface(mesh, (-1, -0.2, 0.2), (1, 0, 0)), -0.507
        )

    def test_armored_case_requires_both_actual_end_references(self):
        _, _, art = build(armored, 110)
        art.pop("shisan_furniture_2_111")
        v, im = art["shisan_furniture_2_110"]
        with self.assertRaisesRegex(ValueError, "both original end views"):
            armored.make(
                "RaccoonCityB42",
                "shisan_furniture_2_110",
                {"Facing": "S"},
                v,
                im,
                {},
                art,
            )

    def test_armored_source_graphic_rejects_transparent_finish(self):
        _, _, art = build(armored, 110)
        v, im = art["shisan_furniture_2_110"]
        im.putalpha(0)
        with self.assertRaisesRegex(ValueError, "silhouette"):
            armored.make(
                "RaccoonCityB42",
                "shisan_furniture_2_110",
                {"Facing": "S"},
                v,
                im,
                {},
                art,
            )


if __name__ == "__main__":
    unittest.main()
