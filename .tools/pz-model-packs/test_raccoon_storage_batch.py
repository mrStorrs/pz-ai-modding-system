"""Protect whole storage assemblies, open bays and connected ornate cornices."""

import unittest
from PIL import Image
from model_geometry import Mesh
import raccoon_luxury_bed as bed
import raccoon_wardrobe1 as walnut
import raccoon_wardrobe3 as draped
import raccoon_wardrobe4 as ivory
import raccoon_wardrobe5 as filled
from test_raccoon_bedroom import area
from test_raccoon_bathroom import first_surface


def art():
    image = Image.new("RGBA", (128, 256), (170, 145, 110, 255))
    return {
        f"shisan_furniture_1_{i}": ([0, 0, 128, 256, 0, 0, 128, 256], image)
        for i in range(128)
    }


class StorageBatchTests(unittest.TestCase):
    def test_all_five_assemblies_keep_surface_once_per_facing(self):
        source = art()
        v, im = source["shisan_furniture_1_0"]
        for module, index, shape in (
            (bed, 0, (2, 2)),
            (walnut, 16, (3, 1)),
            (draped, 38, (2, 1)),
            (ivory, 104, (2, 1)),
            (filled, 112, (3, 1)),
        ):
            for facing in ("S", "E"):
                cells = [(x, y) for x in range(shape[0]) for y in range(shape[1])]
                actual = cells if facing == "S" else [(y, x) for x, y in cells]
                images = {}
                if module == walnut:
                    full = module.whole(images, source, (v, im))
                elif module == ivory:
                    full = module.whole(images, source, facing)
                elif module == filled:
                    full = module.whole(images, im, v, facing)
                else:
                    full = module.whole(images, source)
                parts = []
                for x, y in actual:
                    props = {
                        "Facing": facing,
                        "SpriteGridPos": f"{x},{y}",
                        "_GridCells": actual,
                    }
                    part = module.make(
                        "RaccoonCityB42",
                        f"shisan_furniture_1_{index}",
                        props,
                        v,
                        im,
                        images,
                        source,
                    )[0]
                    parts.append(part)
                    self.assertLess(part.triangles(), 5000)
                    self.assertAlmostEqual(
                        min(p[2] for ps, c, u in part.faces for p in ps), 0
                    )
                self.assertAlmostEqual(
                    sum(area(m) for m in parts), area(full), delta=0.001
                )

    def test_walnut_tall_bay_and_center_cubby_are_open(self):
        source = art()
        m = walnut.whole({}, source, source["shisan_furniture_1_16"])
        for x, z in ((0, 1.2), (0.8, 0.48), (2, 1.2)):
            self.assertAlmostEqual(2 - first_surface(m, (x, 2, z), (0, -1, 0)), -0.425)
        self.assertGreater(2 - first_surface(m, (0, 2, 0.2), (0, -1, 0)), 0.45)

    def test_walnut_cream_headers_close_at_front_above_open_bays(self):
        source = art()
        m = walnut.whole({}, source, source["shisan_furniture_1_16"])
        for x in (0, 1, 2):
            self.assertAlmostEqual(
                2 - first_surface(m, (x, 2, 2.25), (0, -1, 0)), 0.479
            )

    def test_draped_wardrobe_has_connected_curved_front_fascia(self):
        m = draped.whole({}, art())
        m.faces = [
            f for f in m.faces if not f[1].endswith(("_source_crest", "_crest_edge"))
        ]
        self.assertAlmostEqual(2 - first_surface(m, (0.5, 2, 1.90), (0, -1, 0)), 0.46)

    def test_ivory_cap_rises_smoothly_without_floating_cornice_rows(self):
        m = ivory.whole({}, art())
        center = 3 - first_surface(m, (0.5, 0, 3), (0, 0, -1))
        edge = 3 - first_surface(m, (-0.075, 0, 3), (0, 0, -1))
        self.assertGreater(center - edge, 0.09)
        for z in (2.607, 2.647):
            self.assertLess(first_surface(m, (-0.3, 2, z), (0, -1, 0)), 2)

    def test_ivory_cap_overhang_has_a_closed_underside(self):
        m = ivory.whole({}, art())
        self.assertAlmostEqual(
            2.66 + first_surface(m, (0.5, 0.442, 2.66), (0, 0, 1)), 2.675
        )

    def test_pillow_seam_closes_every_edge(self):
        from collections import Counter

        m = Mesh()
        bed.pillow(m, 0, 0, 0, 1, 1, 0.2, "cloth")
        edges = Counter()
        for points, c, u in m.faces:
            for a, b in zip(points, points[1:] + points[:1]):
                edges[tuple(sorted((a, b)))] += 1
        self.assertTrue(edges)
        self.assertEqual(set(edges.values()), {2})

    def test_pillows_have_a_rounded_crown_and_usable_volume(self):
        m = Mesh()
        bed.pillow(m, 0, 0, 0, 1, 1, 0.2, "cloth")
        center = 1 - first_surface(m, (0, 0, 1), (0, 0, -1))
        edge = 1 - first_surface(m, (0.48, 0, 1), (0, 0, -1))
        self.assertGreater(center, edge)
        self.assertGreater(center, 0.19)


if __name__ == "__main__":
    unittest.main()
