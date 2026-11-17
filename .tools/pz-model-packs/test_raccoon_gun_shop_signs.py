"""Preserve the last source tile's real sign overhang instead of clipping it."""

import unittest
from PIL import Image
from raccoon_gun_shop_sign2 import NAMES, source_sheet


class GunShopSignTests(unittest.TestCase):
    def test_final_ninety_pixel_tile_retains_pixels_beyond_four_cell_width(self):
        art = {}
        for index, name in enumerate(NAMES[:4]):
            width = 90 if index == 3 else 64
            im = Image.new("RGBA", (width, 1), (index + 1, 80, 90, 255))
            art[name] = ([0, 0, width, 1, 0, 0, 128, 256], im)
        sheet = source_sheet(art)
        self.assertEqual(sheet.getpixel((281, 96)), (4, 80, 90, 255))
        self.assertEqual(sheet.getpixel((282, 96))[3], 0)


if __name__ == "__main__":
    unittest.main()
