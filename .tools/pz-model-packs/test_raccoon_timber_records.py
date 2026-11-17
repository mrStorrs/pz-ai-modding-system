"""Protect real binder page edges, grounded records and measured crate shape."""

import unittest
from PIL import Image
from model_geometry import Mesh
import raccoon_office_filing_cabinet as records
import raccoon_solid_wood_crate7 as crate
from test_raccoon_bathroom import first_surface
from test_raccoon_bedroom import area


def source():
    im = Image.new("RGBA", (128, 256), (140, 100, 65, 255))
    return {
        f"shisan_furniture_2_{i}": ([0, 0, 128, 256, 0, 0, 128, 256], im.copy())
        for i in (44, 45, 46, 47, 120, 121, 122, 123, 114, 115, 116, 117)
    }


class TimberRecordsTests(unittest.TestCase):
    def test_binder_pages_are_visible_between_separate_covers(self):
        m = Mesh()
        colors = {n: n for n in ("paper", "label", "ring")}
        records.binder(m, 0, 0, 0.10, 0.40, "cover", colors)
        self.assertAlmostEqual(1 - first_surface(m, (0, 0, 1), (0, 0, -1)), 0.387)
        self.assertAlmostEqual(1 - first_surface(m, (0.048, 0, 1), (0, 0, -1)), 0.40)

    def test_records_and_loose_sheet_rest_on_actual_supports(self):
        m = records.whole({}, source())
        blue = [p for ps, key, uv in m.faces if key.endswith("_blue") for p in ps]
        self.assertAlmostEqual(min(p[2] for p in blue), 0.122)
        shelf = [p[2] for p in blue if 0.8 < p[2] < 1.4]
        self.assertAlmostEqual(min(shelf), 0.902)
        loose = [
            p[2]
            for ps, key, uv in m.faces
            if key.endswith("_paper")
            for p in ps
            if 0.44 < p[2] < 0.5
        ]
        self.assertAlmostEqual(min(loose), 0.443)

    def test_cabinet_glazing_overlaps_its_frame_mounts(self):
        m = records.whole({}, source())
        pane = [p for ps, key, uv in m.faces if key.endswith("_glass") for p in ps]
        self.assertLess(min(p[2] for p in pane), 0.927)
        self.assertGreater(max(p[2] for p in pane), 2.401)
        self.assertLess(min(p[0] for p in pane), 0.487)

    def test_cabinet_sections_preserve_area_without_duplicate_triangles(self):
        art = source()
        reference = records.whole({}, art)
        for facing, pairs in [
            ("S", [(44, 0, 0), (45, 1, 0)]),
            ("E", [(47, 0, 0), (46, 0, 1)]),
            ("N", [(120, 0, 0), (121, 1, 0)]),
            ("W", [(123, 0, 0), (122, 0, 1)]),
        ]:
            assembly = Mesh()
            images = {}
            for index, gx, gy in pairs:
                n = f"shisan_furniture_2_{index}"
                v, im = art[n]
                m, _ = records.make(
                    "RaccoonCityB42",
                    n,
                    {"Facing": facing, "SpriteGridPos": f"{gx},{gy}"},
                    v,
                    im,
                    images,
                    art,
                )
                assembly.add(m.transformed(dx=gx, dy=gy))
            self.assertAlmostEqual(area(assembly), area(reference), places=6)
            seen = set()
            for ps, key, uv in assembly.faces:
                for i in range(1, len(ps) - 1):
                    tri = tuple(
                        sorted(
                            tuple(round(v, 7) for v in p)
                            for p in (ps[0], ps[i], ps[i + 1])
                        )
                    )
                    self.assertNotIn(tri, seen)
                    seen.add(tri)

    def test_crate_projection_matches_reference_width_and_height(self):
        art = source()
        for index, facing in zip(range(114, 118), ("S", "E", "N", "W")):
            n = f"shisan_furniture_2_{index}"
            v, im = art[n]
            images = {}
            m, _ = crate.make(
                "RaccoonCityB42", n, {"Facing": facing}, v, im, images, art
            )
            points = [p for ps, k, uv in m.faces for p in ps]
            xs = [64 * (x - y) for x, y, z in points]
            ys = [32 * (x + y) - 78.383666 * z for x, y, z in points]
            self.assertLess(abs(max(xs) - min(xs) - 100), 5)
            self.assertLess(abs(max(ys) - min(ys) - 90), 5)
            self.assertAlmostEqual(min(p[2] for p in points), 0)


if __name__ == "__main__":
    unittest.main()
