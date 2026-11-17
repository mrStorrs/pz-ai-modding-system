"""Protect short cloth profiles and consistent printed-fabric density."""

import unittest
from model_geometry import Mesh
from raccoon_wardrobe4 import garment, whole
from test_raccoon_storage_batch import art
from raccoon_wardrobe5 import cloth_shell


class WardrobeFinishingTests(unittest.TestCase):
    def test_short_and_long_garment_shells_keep_outward_side_normals(self):
        for bottom, top in ((0.534, 0.75), (0.98, 2.01)):
            m = Mesh()
            cloth_shell(m, 0, bottom, top, "cloth")
            for points, c, u in m.faces:
                a = [points[1][j] - points[0][j] for j in range(3)]
                b = [points[2][j] - points[0][j] for j in range(3)]
                nx = a[1] * b[2] - a[2] * b[1]
                ny = a[2] * b[0] - a[0] * b[2]
                cx = sum(p[0] for p in points) / len(points)
                cy = sum(p[1] for p in points) / len(points) + 0.015
                self.assertGreaterEqual(nx * cx + ny * cy, -1e-10)

    def test_ivory_wardrobe_keeps_the_visible_source_fabric_in_each_facing(self):
        for facing, suffix in (("S", "_pattern"), ("E", "_floral")):
            mesh = whole({}, art(), facing)
            central = [
                c
                for points, c, u in mesh.faces
                if abs(sum(p[0] for p in points) / len(points) - 0.5) < 1e-6
                and min(p[2] for p in points) < 1.5 < max(p[2] for p in points)
                and c.endswith(("_pattern", "_floral"))
            ]
            self.assertTrue(central)
            self.assertTrue(all(c.endswith(suffix) for c in central))

    def test_printed_coat_preserves_density_across_unequal_height_rows(self):
        m = Mesh()
        garment(m, 0, 0.3, 2.3, 0.8, "coat_pattern")
        density = []
        for ps, c, uv in m.faces:
            if (
                len(ps) != 4
                or abs(ps[0][2] - ps[1][2]) > 1e-8
                or abs(ps[0][0] - ps[1][0]) < 0.12
            ):
                continue
            dz = abs(ps[3][2] - ps[0][2])
            if dz > 0.01:
                density.append(abs(uv[3][1] - uv[0][1]) / dz)
        self.assertGreater(len(density), 1)
        self.assertAlmostEqual(min(density), max(density), places=6)


if __name__ == "__main__":
    unittest.main()
