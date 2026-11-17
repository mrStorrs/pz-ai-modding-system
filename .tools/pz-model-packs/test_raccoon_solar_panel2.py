"""Protect exclusive solar partitions, open stand and finite backing."""

import unittest
from PIL import Image
from model_geometry import Mesh
from raccoon_solar_panel2 import make
from test_raccoon_bathroom import first_surface


class SolarAssemblyTests(unittest.TestCase):
    def test_partitions_stand_aperture_and_panel_backing(self):
        image = Image.new("RGBA", (128, 256), (70, 80, 140, 255))
        art = {
            f"shisan_furniture_4_{i}": ([0, 0, 128, 256, 0, 0, 128, 256], image)
            for i in range(50, 54)
        }
        for facing, cells in (
            ("S", ((51, 0, 0), (50, 0, 1))),
            ("E", ((52, 0, 0), (53, 1, 0))),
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
            local = assembled.transformed(90) if facing == "E" else assembled
            with self.assertRaises(AssertionError):
                first_surface(local, (3, 0.60, 0.15), (-1, 0, 0))
            front = 3 - first_surface(local, (0, 0.45, 3), (0, 0, -1))
            back = -1 + first_surface(local, (0, 0.45, -1), (0, 0, 1))
            self.assertGreater(front - back, 0.01)
            self.assertLess(front - back, 0.10)


if __name__ == "__main__":
    unittest.main()
