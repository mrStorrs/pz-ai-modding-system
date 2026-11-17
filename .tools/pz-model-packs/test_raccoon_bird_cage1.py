"""Protect fine translucent cage sides, open structure and contained occupants."""

import unittest
from PIL import Image
from model_geometry import Mesh
from raccoon_bird_cage1 import make
from test_raccoon_bathroom import first_surface


class BirdCageTests(unittest.TestCase):
    def test_frame_stays_open_and_birds_stay_inside(self):
        image = Image.new("RGBA", (52, 93), (120, 55, 25, 255))
        art = {"shisan_furniture_4_54": ([0, 0, 52, 93, 57, 134, 128, 256], image)}
        for suffix, facing, ox, oy in ((54, "S", 57, 134), (55, "E", 19, 133)):
            images = {}
            m, _ = make(
                "RaccoonCityB42",
                f"shisan_furniture_4_{suffix}",
                {"Facing": facing},
                [0, 0, 52, 93, ox, oy, 128, 256],
                image,
                images,
                art,
            )
            local = m.transformed(90) if facing == "E" else m
            opaque = Mesh()
            opaque.faces = [f for f in local.faces if f[1] != "bird_cage1_fine_screen"]
            pane = [
                p
                for ps, k, _ in local.faces
                if k == "bird_cage1_fine_screen"
                for p in ps
            ]
            lo = [min(p[i] for p in pane) for i in range(3)]
            hi = [max(p[i] for p in pane) for i in range(3)]
            clear = 0
            for fx in (-0.65, -0.35, 0, 0.35, 0.65):
                for fz in (0.25, 0.5, 0.75):
                    origin = (
                        (lo[0] + hi[0]) / 2 + fx * (hi[0] - lo[0]) / 2,
                        hi[1] + 1,
                        lo[2] + fz * (hi[2] - lo[2]),
                    )
                    try:
                        first_surface(opaque, origin, (0, -1, 0))
                    except AssertionError:
                        clear += 1
            self.assertGreaterEqual(clear, 6)
            self.assertEqual(
                images["bird_cage1_fine_screen"].getchannel("A").getextrema(), (50, 50)
            )
            keys = {
                "bird_cage1_" + k
                for k in ("bird_yellow", "bird_wings", "beaks", "eyes", "feet")
            }
            birds = [p for ps, k, _ in local.faces if k in keys for p in ps]
            self.assertTrue(birds)
            self.assertTrue(all(lo[i] < p[i] < hi[i] for p in birds for i in range(3)))
            self.assertAlmostEqual(min(p[2] for ps, _, _ in m.faces for p in ps), 0)


if __name__ == "__main__":
    unittest.main()
