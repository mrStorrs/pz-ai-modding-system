"""Protect whole machine partitions and the second facing's exposed mechanism."""

import unittest
from PIL import Image
from model_geometry import Mesh
from raccoon_tire_machine import make


class TireChangerTests(unittest.TestCase):
    def test_both_whole_assemblies_are_unique_and_second_facing_rotates(self):
        image = Image.new("RGBA", (128, 256), (70, 80, 140, 255))
        art = {
            f"shisan_furniture_4_{i}": ([0, 0, 128, 256, 0, 0, 128, 256], image)
            for i in range(4)
        }
        for facing, cells in (
            ("S", ((2, 0, 0), (3, 1, 0))),
            ("E", ((1, 0, 0), (0, 0, 1))),
        ):
            assembled = Mesh()
            images = {}
            for suffix, gx, gy in cells:
                n = f"shisan_furniture_4_{suffix}"
                values, im = art[n]
                m, _ = make(
                    "RaccoonCityB42",
                    n,
                    {"Facing": facing, "SpriteGridPos": f"{gx},{gy}"},
                    values,
                    im,
                    images,
                    art,
                )
                assembled.add(m.transformed(dx=gx, dy=gy))
            triangles = []
            for ps, _, _ in assembled.faces:
                for i in range(1, len(ps) - 1):
                    triangles.append(
                        tuple(
                            sorted(
                                tuple(round(v, 7) for v in p)
                                for p in (ps[0], ps[i], ps[i + 1])
                            )
                        )
                    )
            self.assertEqual(len(triangles), len(set(triangles)))
            self.assertAlmostEqual(
                min(p[2] for ps, _, _ in assembled.faces for p in ps), 0
            )
            if facing == "E":
                self.assertTrue(
                    any(
                        k == "tire_machine_steel"
                        and all(
                            0.30 <= x <= 0.45
                            and 0.33 <= y <= 0.50
                            and 0.32 <= z <= 0.44
                            for x, y, z in ps
                        )
                        for ps, k, _ in assembled.faces
                    )
                )


if __name__ == "__main__":
    unittest.main()
