"""Protect exclusive shelf sections, open bays and identical-art model pairs."""

import unittest
from PIL import Image
from model_geometry import Mesh
import raccoon_supermarket_shelves1 as run
import raccoon_supermarket_shelves2 as bulk
import raccoon_supermarket_shelves3 as timber
import raccoon_supermarket_shelves5 as steel
import raccoon_shelving_aliases as aliases
from test_raccoon_bathroom import first_surface

NAMES = {
    f"shisan_furniture_2_{i}"
    for i in (0, 1, 2, 8, 9, 10, 16, 17, 20, 21, 6, 7, 24, 25, 28, 29, 32, 33, 36, 37)
}


def art():
    image = Image.new("RGBA", (128, 256), (150, 150, 130, 255))
    return {n: ([0, 0, 128, 256, 0, 0, 128, 256], image.copy()) for n in NAMES}


def model(module, n, props, source=None, images=None):
    source = art() if source is None else source
    v, im = source[n]
    return module.make(
        "RaccoonCityB42", n, props, v, im, {} if images is None else images, source
    )[0]


class ShelvingTests(unittest.TestCase):
    def test_multicell_run_has_no_duplicated_world_triangles(self):
        source = art()
        for facing, ids in (("S", (0, 1, 2)), ("E", (10, 9, 8))):
            assembly = Mesh()
            seen = set()
            for cell, index in enumerate(ids):
                gx, gy = (cell, 0) if facing == "S" else (0, cell)
                m = model(
                    run,
                    f"shisan_furniture_2_{index}",
                    {"Facing": facing, "SpriteGridPos": f"{gx},{gy}"},
                    source,
                )
                assembly.add(m.transformed(dx=gx, dy=gy))
            for ps, key, uv in assembly.faces:
                for i in range(1, len(ps) - 1):
                    triangle = tuple(
                        sorted(
                            tuple(round(c, 7) for c in p)
                            for p in (ps[0], ps[i], ps[i + 1])
                        )
                    )
                    self.assertNotIn(triangle, seen)
                    seen.add(triangle)
            pts = [p for ps, key, uv in assembly.faces for p in ps]
            axis = 0 if facing == "S" else 1
            self.assertAlmostEqual(
                max(p[axis] for p in pts) - min(p[axis] for p in pts), 3.06
            )
            self.assertAlmostEqual(min(p[2] for p in pts), 0)

    def test_bulk_rack_only_reads_its_own_four_references(self):
        source = art()
        source["unrelated_broken_art"] = None
        for repeat in range(2):
            images = {}
            m = model(bulk, "shisan_furniture_2_17", {"Facing": "E"}, source, images)
            self.assertTrue({k for ps, k, uv in m.faces} <= images.keys())
            self.assertTrue(
                all(
                    im.getchannel("A").getextrema() == (255, 255)
                    for im in images.values()
                )
            )

    def test_same_art_pairs_have_identical_finished_geometry(self):
        source = art()
        for name, original in aliases.PAIRS.items():
            fn = timber if original.endswith(("_6", "_7")) else steel
            facing = "S" if name.endswith(("_24", "_32", "_36")) else "E"
            self.assertEqual(
                model(fn, original, {"Facing": facing}, source).faces,
                model(aliases, name, {"Facing": facing}, source).faces,
            )
        source["shisan_furniture_2_25"][1].putpixel((60, 110), (0, 0, 0, 255))
        with self.assertRaisesRegex(ValueError, "artwork diverged"):
            model(aliases, "shisan_furniture_2_24", {"Facing": "S"}, source)

    def test_wood_cubbies_are_open_and_mesh_stays_lightweight(self):
        m = model(timber, "shisan_furniture_2_6", {"Facing": "S"})
        self.assertAlmostEqual(2 - first_surface(m, (0, 2, 0.12), (0, -1, 0)), -0.428)
        self.assertLess(m.triangles(), 1200)
        self.assertAlmostEqual(min(p[2] for ps, k, uv in m.faces for p in ps), 0)

    def test_price_prints_are_on_fascia_and_do_not_block_bays(self):
        m = model(steel, "shisan_furniture_2_28", {"Facing": "S"})
        white = [
            p for ps, key, uv in m.faces if key.endswith("_price_white") for p in ps
        ]
        self.assertTrue(white)
        self.assertTrue(all(abs(p[1] + 0.1619) < 1e-8 for p in white))
        self.assertAlmostEqual(2 - first_surface(m, (0, 2, 0.6), (0, -1, 0)), -0.484)
        self.assertLess(m.triangles(), 600)


if __name__ == "__main__":
    unittest.main()
