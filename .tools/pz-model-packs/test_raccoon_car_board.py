"""Protect exclusive cell partitioning of the continuous supported chalkboard."""

import unittest
from PIL import Image
from model_geometry import Mesh
from raccoon_car_board import make


class ChalkboardTests(unittest.TestCase):
    def test_each_whole_board_has_one_copy_of_every_triangle(self):
        art = {
            f"shisan_furniture_4_{i}": (
                [0, 0, 128, 256, 0, 0, 128, 256],
                Image.new("RGBA", (128, 256), (85, 65, 45, 255)),
            )
            for i in (4, 5, 6, 7)
        }
        for facing, cells in (
            ("S", ((4, 0, 0), (5, 1, 0))),
            ("E", ((7, 0, 0), (6, 0, 1))),
        ):
            assembled = Mesh()
            images = {}
            for suffix, gx, gy in cells:
                n = f"shisan_furniture_4_{suffix}"
                values, image = art[n]
                m, _ = make(
                    "RaccoonCityB42",
                    n,
                    {"Facing": facing, "SpriteGridPos": f"{gx},{gy}"},
                    values,
                    image,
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


if __name__ == "__main__":
    unittest.main()
