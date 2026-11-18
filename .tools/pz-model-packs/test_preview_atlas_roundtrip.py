import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageChops

from model_geometry import Atlas, Mesh
from preview_pack import read_obj
from render_preview import render


class PreviewAtlasRoundTripTests(unittest.TestCase):
    def test_exported_atlas_uvs_render_the_same_texels_as_local_uvs(self):
        tile = Image.new("RGBA", (4, 4))
        tile.putdata([(x * 75, y * 75, 180, 255) for y in range(4) for x in range(4)])
        atlas = Atlas({"test_print": tile})
        mesh = Mesh()
        mesh.face(
            [(-0.4, 0, 0), (-0.4, 0, 0.7), (0.4, 0, 0.7), (0.4, 0, 0)],
            "test_print",
            [(0.07, 0.91), (0.07, 0.08), (0.92, 0.08), (0.92, 0.91)],
        )
        with tempfile.TemporaryDirectory(prefix="pz-preview-") as directory:
            root = Path(directory)
            atlas.image.save(root / "placeables.png")
            (root / "placeables.mtl").write_text(
                "newmtl atlas\nmap_Kd placeables.png\n"
            )
            mesh.write(root / "test.obj", atlas)
            loaded, texture = read_obj(root / "test.obj")
            expected = render(mesh, atlas)
            actual = render(loaded, texture)
        self.assertGreater(len(expected.getcolors(expected.width * expected.height)), 5)
        self.assertIsNone(ImageChops.difference(expected, actual).getbbox())


if __name__ == "__main__":
    unittest.main()
