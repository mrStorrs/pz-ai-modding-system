"""Source correspondence, hidden lighting and exact cropped nearest-pixel fields."""

import unittest
from PIL import Image
from model_geometry import Mesh
from projected_surface_finishes import finish_projected_surfaces

VALUES = (0, 0, 128, 256, 0, 0, 128, 256)


def source_image():
    im = Image.new("RGBA", (128, 256))
    im.putdata([(x, y, (x + y) % 255, 255) for y in range(256) for x in range(128)])
    return im


def finish(z=1, **kwargs):
    mesh = Mesh()
    mesh.face(
        [
            (-0.125, -0.125, z),
            (0.125, -0.125, z),
            (0.125, 0.125, z),
            (-0.125, 0.125, z),
        ],
        "paint",
    )
    images = {
        "art": source_image(),
        "paint": Image.new("RGBA", (1, 1), (80, 70, 60, 255)),
    }
    before = mesh.faces[0][0][:]
    finish_projected_surfaces(mesh, "art", {"paint"}, VALUES, images, **kwargs)
    assert mesh.faces[0][0] == before
    return mesh, images[mesh.faces[0][1]]


class ProjectedSurfaceFinishTests(unittest.TestCase):
    def test_source_correspondence_preserves_uv_pixels_without_moving_geometry(self):
        baseline, reference = finish()
        corrected, image = finish(1.5, source_point=lambda p: (p[0], p[1], p[2] - 0.5))
        _, uncorrected = finish(1.5)
        self.assertEqual(baseline.faces[0][2], corrected.faces[0][2])
        self.assertEqual(reference.size, image.size)
        self.assertEqual(reference.tobytes(), image.tobytes())
        self.assertNotEqual(reference.tobytes(), uncorrected.tobytes())
        self.assertEqual({p[2] for p in corrected.faces[0][0]}, {1.5})

    def test_hidden_albedo_retains_real_lighting_instead_of_baking_its_inverse(self):
        outputs = []
        for albedo in [False, True]:
            mesh = Mesh()
            mesh.face([(-0.1, 0, 0), (0.1, 0, 0), (0.1, 0, 1), (-0.1, 0, 1)], "paint")
            images = {
                "art": source_image(),
                "paint": Image.new("RGBA", (1, 1), (90, 70, 50, 255)),
            }
            original = mesh.faces[0][0][:]
            finish_projected_surfaces(
                mesh, "art", {"paint"}, VALUES, images, hidden_is_albedo=albedo
            )
            self.assertEqual(mesh.faces[0][0], original)
            outputs.append(images[mesh.faces[0][1]].getpixel((1, 1)))
        self.assertEqual(
            outputs[0], tuple(round(c / 0.65) for c in (90, 70, 50)) + (255,)
        )
        self.assertEqual(outputs[1], (90, 70, 50, 255))

    def test_cropped_field_matches_independent_full_canvas_nearest_oracle(self):
        _, field = finish()
        self.assertEqual(field.size, (34, 19))
        center = 145.616334
        seeds = [
            (x, y)
            for y in range(137, 154)
            for x in range(48, 80)
            if abs(x + 0.5 - 64) / 16 + abs(y + 0.5 - center) / 8 <= 1 + 1e-8
        ]
        seeds.sort(key=lambda p: (p[0] < 64, p[1], p[0]))
        shade = 0.65 + 0.35 * 0.8660254
        for y in range(137, 154):
            for x in range(48, 80):
                sx, sy = min(seeds, key=lambda p: (p[0] - x) ** 2 + (p[1] - y) ** 2)
                rgb = (sx, sy, (sx + sy) % 255)
                expected = tuple(min(255, round(c / shade)) for c in rgb) + (255,)
                self.assertEqual(
                    field.getpixel((x - 48 + 1, y - 137 + 1)), expected, (x, y)
                )


if __name__ == "__main__":
    unittest.main()
