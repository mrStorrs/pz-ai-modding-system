"""Validate the curved, tilted and mirrored special props before native export."""

import unittest
from PIL import Image, ImageDraw
from rocco_special_props import make, chair


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


class SpecialPropTests(unittest.TestCase):
    def model(self, index):
        image = Image.new("RGBA", (128, 256))
        ImageDraw.Draw(image).rectangle((63, 130, 65, 224), fill=(140, 140, 120, 255))
        props = (
            {
                "Facing": "S",
                "GroupName": "Blue",
                "SpriteGridPos": "0,0",
                "_GridCells": ((0, 0), (1, 0)),
            }
            if 8 <= index <= 15
            else {"Facing": "S"}
        )
        return make(
            "Roccos_Tiles",
            "Roccos_Tiles_Props_02_" + str(index),
            props,
            [0, 0, 128, 256, 0, 0, 128, 256],
            image,
            {},
        )[0]

    def test_every_special_prop_has_consistent_triangle_fans(self):
        for index in range(36):
            with self.subTest(index=index):
                mesh = self.model(index)
                self.assertTrue(mesh.faces)
                self.assertLessEqual(mesh.triangles(), 5000)
                for ps, mat, uv in mesh.faces:
                    normal = cross(
                        [ps[1][k] - ps[0][k] for k in range(3)],
                        [ps[2][k] - ps[0][k] for k in range(3)],
                    )
                    for j in range(1, len(ps) - 1):
                        triangle = cross(
                            [ps[j][k] - ps[0][k] for k in range(3)],
                            [ps[j + 1][k] - ps[0][k] for k in range(3)],
                        )
                        self.assertGreater(
                            sum(normal[k] * triangle[k] for k in range(3)),
                            1e-25,
                            (index, mat, ps),
                        )

    def test_round_table_stacks_keep_circular_platforms(self):
        for index in (34, 35):
            mesh = self.model(index)
            discs = [
                ps
                for ps, mat, uv in mesh.faces
                if len(ps) == 24 and len({round(p[2], 5) for p in ps}) == 1
            ]
            self.assertGreaterEqual(len(discs), 6)

    def test_chair_back_shell_faces_point_outward(self):
        for index in (23, 25):
            mesh = chair(index, {})
            shell = [
                ps
                for ps, mat, uv in mesh.faces
                if all(p[1] in (-0.40, -0.22) and p[2] >= 0.26 for p in ps)
            ]
            self.assertEqual(len(shell), 10)
            for ps in shell:
                normal = cross(
                    [ps[1][k] - ps[0][k] for k in range(3)],
                    [ps[2][k] - ps[0][k] for k in range(3)],
                )
                center = [
                    sum(p[k] for p in ps) / len(ps) - (0.0, -0.31, 0.60)[k]
                    for k in range(3)
                ]
                self.assertGreater(sum(a * b for a, b in zip(normal, center)), 0)


if __name__ == "__main__":
    unittest.main()
