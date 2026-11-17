"""Keep an excluded figure out of generic fallback model generation."""

import unittest
from furniture_scope import reason


class FurnitureScopeTests(unittest.TestCase):
    def test_kitagawa_exclusion_is_limited_to_verified_owner_and_four_sprites(self):
        for i in range(36, 40):
            self.assertIn(
                "excluded from model generation",
                reason("RaccoonCityB42", f"shisan_furniture_5_{i}", {}),
            )
            self.assertIsNone(reason("OtherOwner", f"shisan_furniture_5_{i}", {}))
        for i in (32, 35, 40, 43):
            self.assertIsNone(
                reason(
                    "RaccoonCityB42", f"shisan_furniture_5_{i}", {"GroupName": "Bar"}
                )
            )


if __name__ == "__main__":
    unittest.main()
