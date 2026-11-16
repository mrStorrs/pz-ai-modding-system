"""Protect reference-specific range poses, usable cavities and cell ownership."""

import unittest
from PIL import Image
from model_geometry import Mesh
from raccoon_ranges import make, palette, pot, basket, cabinet
from test_raccoon_bathroom import first_surface
from test_raccoon_bedroom import area


def build(kind, facing="S", **props):
    index = {1: 16, 2: 17, 3: 19, 4: 24, 5: 25, 6: 27}[kind]
    image = Image.new("RGBA", (128, 256), (150, 151, 143, 255))
    return make(
        "RaccoonCityB42",
        f"shisan_furnace_{index}",
        dict(Facing=facing, **props),
        [],
        image,
        {},
        {f"shisan_furnace_{i}": ([], image) for i in (16, 24)},
    )[0]


class CommercialRangeTests(unittest.TestCase):
    def test_each_family_is_grounded_and_partitioned_once_in_both_views(self):
        for kind in range(1, 7):
            for facing in ("S", "E"):
                with self.subTest(kind=kind, facing=facing):
                    whole = build(kind, facing)
                    self.assertAlmostEqual(
                        min(p[2] for ps, c, u in whole.faces for p in ps), 0
                    )
                    cells = (
                        ((0, 0),)
                        if kind in (1, 4)
                        else (((0, 0), (1, 0)) if facing == "S" else ((0, 0), (0, 1)))
                    )
                    sections = [
                        build(kind, facing, SpriteGridPos=f"{x},{y}", _GridCells=cells)
                        for x, y in cells
                    ]
                    self.assertAlmostEqual(
                        sum(area(s) for s in sections), area(whole), delta=0.0001
                    )
                    self.assertLess(
                        max(sum(len(p) - 2 for p, c, u in s.faces) for s in sections),
                        5000,
                    )

    def test_controls_follow_the_source_specific_front_in_each_facing(self):
        for kind in range(1, 7):
            for facing in ("S", "E"):
                mesh = build(kind, facing)
                points = [
                    p for ps, c, u in mesh.faces if c.endswith("_knob") for p in ps
                ]
                axis = 1 if facing == "S" else 0
                average = sum(p[axis] for p in points) / len(points)
                expected = (1 if kind >= 4 else -1) * (1 if facing == "S" else -1)
                self.assertGreater(average * expected, 0.35)

    def test_storage_bay_is_open_through_both_long_sides(self):
        image = Image.new("RGBA", (128, 256), (150, 151, 143, 255))
        c = palette({}, {f"shisan_furnace_{i}": ([], image) for i in (16, 24)})
        for kind in (3, 6):
            mesh = Mesh()
            cabinet(mesh, kind, c)
            for origin, direction in (
                ((-0.30, 2, 0.70), (0, -1, 0)),
                ((-0.30, -2, 0.70), (0, 1, 0)),
            ):
                with self.assertRaisesRegex(AssertionError, "no visible surface"):
                    first_surface(mesh, origin, direction)

    def test_cooking_pot_exposes_its_bottom_below_the_rim(self):
        image = Image.new("RGBA", (128, 256), (150, 151, 143, 255))
        c = palette({}, {f"shisan_furnace_{i}": ([], image) for i in (16, 24)})
        mesh = Mesh()
        pot(mesh, 0, 0, 1, 0.18, 0.26, c, spoon=False)
        self.assertAlmostEqual(2 - first_surface(mesh, (0, 0, 2), (0, 0, -1)), 1.025)
        self.assertGreater(2 - first_surface(mesh, (0.175, 0, 2), (0, 0, -1)), 1.25)

    def test_vegetable_well_is_not_sealed_by_the_countertop(self):
        image = Image.new("RGBA", (128, 256), (150, 151, 143, 255))
        c = palette({}, {f"shisan_furnace_{i}": ([], image) for i in (16, 24)})
        mesh = Mesh()
        cabinet(mesh, 3, c)
        self.assertLess(2 - first_surface(mesh, (-0.30, -0.31, 2), (0, 0, -1)), 0.8)

    def test_empty_fryer_basket_has_open_wire_floor(self):
        image = Image.new("RGBA", (128, 256), (150, 151, 143, 255))
        c = palette({}, {f"shisan_furnace_{i}": ([], image) for i in (16, 24)})
        mesh = Mesh()
        basket(mesh, 0, 0, c, False)
        with self.assertRaisesRegex(AssertionError, "no visible surface"):
            first_surface(mesh, (0.025, 0, 2), (0, 0, -1))


if __name__ == "__main__":
    unittest.main()
