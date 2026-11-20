# Model agent work tracker

User-authorized workflow: at most nine builders/refiners plus the parent (ten active threads total).
Builders iteratively refine to the reference before handoff. The parent owns final independent review, final fixes, integration and commit.
Current builder model: `gpt-6-luna`; reasoning: `high`. Configure explicitly rather than relying on defaults.
Builder refinement follows [the current contract](.model-quality/BUILDER_CONTRACT.md). Final-review fixes stay with the parent.

A draft is not a completed model. Only parent-approved commits enter [the completion ledger](MODEL_QUALITY_PROGRESS.md).
Continuous workflow: after reviewing and finishing a handoff, immediately assign a different family to that released builder. Checkpoints do not stop the work.

## Rolling family assignments

| Builder / refiner | Pack | Family | Variants | Status | Artifacts | Parent approval |
|---|---|---|---:|---|---|---|
| /root/frozen_display | cjsRaccoonCity3DModels | shisan_furniture_1 / FrozenTheme / Freezer | 6 | Approved / committed | [frozen_display](.runtime/model-quality/agent-batch-01/frozen_display/REPORT.md) | 1f7bedf8cf34f3b8786ca2894040492c0efb5cff |
| /root/vending_machine | cjsRaccoonCity3DModels | shisan_furniture_1 / Vending / Machine | 2 | Approved / committed | [vending_machine](.runtime/model-quality/agent-batch-01/vending_machine/REPORT.md) | 1f7bedf8cf34f3b8786ca2894040492c0efb5cff |
| /root/luxury_bed | cjsRaccoonCity3DModels | shisan_furniture_1 / Luxury / Bed1 | 8 | Approved / committed | [luxury_bed](.runtime/model-quality/agent-batch-01/luxury_bed/REPORT.md) | 5d6f5ccc6cdce00c90d0462e9b82a9050df631e4 |
| /root/wardrobe1 | cjsRaccoonCity3DModels | shisan_furniture_1 / Luxury / Wardrobe1 | 6 | Approved / committed | [wardrobe1](.runtime/model-quality/agent-batch-01/wardrobe1/REPORT.md) | 18f52fff5c775af7e5629a2b26ece8f772697c09 |
| /root/wardrobe3 | cjsRaccoonCity3DModels | shisan_furniture_1 / Luxury / Wardrobe3 | 4 | Approved / committed | [wardrobe3](.runtime/model-quality/agent-batch-01/wardrobe3/REPORT.md) | 5d6f5ccc6cdce00c90d0462e9b82a9050df631e4 |
| /root/wardrobe4 | cjsRaccoonCity3DModels | shisan_furniture_1 / Luxury / Wardrobe4 | 4 | Approved / committed | [wardrobe4](.runtime/model-quality/agent-batch-01/wardrobe4/REPORT.md) | f0276e5b7dd18f6ffd6a3b5702516d7daeb4f7fb |
| /root/wardrobe5 | cjsRaccoonCity3DModels | shisan_furniture_1 / Luxury / Wardrobe5 | 6 | Approved / committed | [wardrobe5](.runtime/model-quality/agent-batch-01/wardrobe5/REPORT.md) | f0276e5b7dd18f6ffd6a3b5702516d7daeb4f7fb |
| /root/indoor_bin | cjsRaccoonCity3DModels | shisan_furniture_2 / Bin / IndoorBin | 2 | Approved / committed | [indoor_bin](.runtime/model-quality/agent-batch-01/indoor_bin/REPORT.md) | 2a0dbef52eb45e60529f09ba414bb5d0f7ffbff1 |
| /root/metal_ladder | cjsRaccoonCity3DModels | shisan_furniture_2 / Metal / Ladder | 2 | Approved / committed | [metal_ladder](.runtime/model-quality/agent-batch-01/metal_ladder/REPORT.md) | 2a0dbef52eb45e60529f09ba414bb5d0f7ffbff1 |
| /root/frozen_display | cjsRaccoonCity3DModels | shisan_furniture_2 / Bin / SlumsBin1 | 4 | Approved / committed | [slums_bin](.runtime/model-quality/agent-rolling/slums_bin/REPORT.md) | 089950cec4614d129c72359ec2bd02844634163d |
| /root/indoor_bin | cjsRaccoonCity3DModels | shisan_furniture_2 / Bin / StreetBin2 | 2 | Approved / committed | [street_bin](.runtime/model-quality/agent-rolling/street_bin/REPORT.md) | 089950cec4614d129c72359ec2bd02844634163d |
| /root/metal_ladder | cjsRaccoonCity3DModels | shisan_furniture_2 / Fire Fighting / Cabinet | 2 | Approved / committed | [fire_cabinet](.runtime/model-quality/agent-rolling/fire_cabinet/REPORT.md) | 089950cec4614d129c72359ec2bd02844634163d |
| /root/vending_machine | cjsRaccoonCity3DModels | shisan_furniture_2 / Fuel Station / New | 2 | Approved / committed | [fuel_new](.runtime/model-quality/agent-rolling/fuel_new/REPORT.md) | 089950cec4614d129c72359ec2bd02844634163d |
| /root/wardrobe1 | cjsRaccoonCity3DModels | shisan_furniture_2 / Metal / Bookshelf | 4 | Approved / committed | [metal_bookshelf](.runtime/model-quality/agent-rolling/metal_bookshelf/REPORT.md) | 5d6f5ccc6cdce00c90d0462e9b82a9050df631e4 |
| /root/frozen_display | cjsRaccoonCity3DModels | shisan_furniture_2 / Military / Crate2 | 4 | Approved / committed | [military_crate2](.runtime/model-quality/agent-rolling/military_crate2/REPORT.md) | 818c397744f08445c0f760e7fd8d8635a1bcedb3 |
| /root/indoor_bin | cjsRaccoonCity3DModels | shisan_furniture_2 / Military / Crate1 | 2 | Approved / committed | [military_crate1](.runtime/model-quality/agent-rolling/military_crate1/REPORT.md) | 818c397744f08445c0f760e7fd8d8635a1bcedb3 |
| /root/metal_ladder | cjsRaccoonCity3DModels | shisan_furniture_2 / Military / GunLocker1 | 2 | Approved / committed | [gun_locker1](.runtime/model-quality/agent-rolling/gun_locker1/REPORT.md) | 818c397744f08445c0f760e7fd8d8635a1bcedb3 |
| /root/vending_machine | cjsRaccoonCity3DModels | shisan_furniture_2 / Fuel Station / Old | 2 | Approved / committed | [fuel_old](.runtime/model-quality/agent-rolling/fuel_old/REPORT.md) | 818c397744f08445c0f760e7fd8d8635a1bcedb3 |
| /root/luxury_bed | cjsRaccoonCity3DModels | shisan_furniture_2 / Magazine Rack / Entertainment | 4 | Approved / committed | [magazine_entertainment](.runtime/model-quality/agent-rolling/magazine_entertainment/REPORT.md) | 4e2b3a8e237205d35615a3947475bd0481e0cbeb |
| /root/wardrobe3 | cjsRaccoonCity3DModels | shisan_furniture_2 / Newspaper / Shelf | 4 | Approved / committed | [newspaper_shelf](.runtime/model-quality/agent-rolling/newspaper_shelf/REPORT.md) | 4e2b3a8e237205d35615a3947475bd0481e0cbeb |
| /root/wardrobe1 | cjsRaccoonCity3DModels | shisan_furniture_2 / Military / GunLocker2 | 2 | Approved / committed | [gun_locker2](.runtime/model-quality/agent-rolling/gun_locker2/REPORT.md) | 4e2b3a8e237205d35615a3947475bd0481e0cbeb |
| /root/wardrobe5 | cjsRaccoonCity3DModels | shisan_furniture_2 / Military / Crate3 | 4 | Approved / committed | [military_crate3](.runtime/model-quality/agent-rolling/military_crate3/REPORT.md) | 56e936b99f350f0bcb815025271437d470ba17a9 |
| /root/wardrobe4 | cjsRaccoonCity3DModels | shisan_furniture_2 / Magazine Rack / Sexy | 4 | Approved / committed | [magazine_sexy](.runtime/model-quality/agent-rolling/magazine_sexy/REPORT.md) | 4e2b3a8e237205d35615a3947475bd0481e0cbeb |
| /root/frozen_display | cjsRaccoonCity3DModels | shisan_furniture_2 / Cyberpunk / Crate4 | 2 | Approved / committed | [cyber_crate4](.runtime/model-quality/agent-rolling/cyber_crate4/REPORT.md) | 56e936b99f350f0bcb815025271437d470ba17a9 |
| /root/metal_ladder | cjsRaccoonCity3DModels | shisan_furniture_2 / Modern / Supermarket Shelves1 | 6 | Approved / committed | [supermarket_shelves1](.runtime/model-quality/agent-rolling/supermarket_shelves1/REPORT.md) | e9fd8d92308128994b6c3cfe062e9586f43353c7 |
| /root/vending_machine | cjsRaccoonCity3DModels | shisan_furniture_2 / Modern / Supermarket Shelves2 | 4 | Approved / committed | [supermarket_shelves2](.runtime/model-quality/agent-rolling/supermarket_shelves2/REPORT.md) | e9fd8d92308128994b6c3cfe062e9586f43353c7 |
| /root/indoor_bin | cjsRaccoonCity3DModels | shisan_furniture_2 / Cyberpunk / Crate5 | 2 | Approved / committed | [cyber_crate5](.runtime/model-quality/agent-rolling/cyber_crate5/REPORT.md) | 56e936b99f350f0bcb815025271437d470ba17a9 |
| /root/luxury_bed | cjsRaccoonCity3DModels | shisan_furniture_2 / Modern / Supermarket Shelves3 | 2 | Approved / committed | [supermarket_shelves3](.runtime/model-quality/agent-rolling/supermarket_shelves3/REPORT.md) | e9fd8d92308128994b6c3cfe062e9586f43353c7 |
| /root/wardrobe3 | cjsRaccoonCity3DModels | shisan_furniture_2 / Modern / Supermarket Shelves4 | 2 | Approved / committed | [supermarket_shelves4](.runtime/model-quality/agent-rolling/supermarket_shelves4/REPORT.md) | e9fd8d92308128994b6c3cfe062e9586f43353c7 |
| /root/wardrobe1 | cjsRaccoonCity3DModels | shisan_furniture_2 / Modern / Supermarket Shelves5 | 2 | Approved / committed | [supermarket_shelves5](.runtime/model-quality/agent-rolling/supermarket_shelves5/REPORT.md) | e9fd8d92308128994b6c3cfe062e9586f43353c7 |
| /root/wardrobe4 | cjsRaccoonCity3DModels | shisan_furniture_2 / Modern / Supermarket Shelves6 | 2 | Approved / committed | [supermarket_shelves6](.runtime/model-quality/agent-rolling/supermarket_shelves6/REPORT.md) | e9fd8d92308128994b6c3cfe062e9586f43353c7 |
| /root/wardrobe5 | cjsRaccoonCity3DModels | shisan_furniture_2 / Modern / Supermarket Shelves7 | 2 | Approved / committed | [supermarket_shelves7](.runtime/model-quality/agent-rolling/supermarket_shelves7/REPORT.md) | e9fd8d92308128994b6c3cfe062e9586f43353c7 |
| /root/frozen_display | cjsRaccoonCity3DModels | shisan_furniture_2 / Office / Filing Cabinet | 8 | Approved / committed | [office_filing_cabinet](.runtime/model-quality/agent-rolling/office_filing_cabinet/REPORT.md) | a69117aeda07ee769c5d7c2ebac0b56d69f21ec8 |
| /root/indoor_bin | cjsRaccoonCity3DModels | shisan_furniture_2 / SolidWood / Crate7 | 4 | Approved / committed | [solid_wood_crate7](.runtime/model-quality/agent-rolling/solid_wood_crate7/REPORT.md) | a69117aeda07ee769c5d7c2ebac0b56d69f21ec8 |
| /root/metal_ladder | cjsRaccoonCity3DModels | shisan_furniture_2 / Military / Searchlight | 4 | Approved / committed | [military_searchlight](.runtime/model-quality/agent-rolling/military_searchlight/REPORT.md) | a864e413787c7147df46f9dd1d18f4d243adbb44 |
| /root/vending_machine | cjsRaccoonCity3DModels | shisan_furniture_2 / SolidWood / TreasureBox | 2 | Approved / committed | [wood_treasure_box](.runtime/model-quality/agent-rolling/wood_treasure_box/REPORT.md) | a2ff1880f352860076787a126e7840581c4b025e |
| /root/luxury_bed | cjsRaccoonCity3DModels | shisan_furniture_3 / Metal Drum | 10 | Approved / committed | [metal_drum](.runtime/model-quality/agent-rolling/metal_drum/REPORT.md) | 75572cb60b43d90ce0710acf80ff13ea5b338615 |
| /root/wardrobe3 | cjsRaccoonCity3DModels | shisan_furniture_3 / BookStore / Bookshelf | 6 | Approved / committed | [bookstore_bookshelf](.runtime/model-quality/agent-rolling/bookstore_bookshelf/REPORT.md) | 6bea4429918b1186469f0327cb800366a2c30653 |
| /root/wardrobe1 | cjsRaccoonCity3DModels | shisan_furniture_3 / Gun Case / - Random Gun | 2 | Approved / committed | [random_gun_case](.runtime/model-quality/agent-rolling/random_gun_case/REPORT.md) | 56503fc0a25eaadf523db1ba41044583fc22095b |
| /root/wardrobe4 | cjsRaccoonCity3DModels | shisan_furniture_3 / Gun Case / - Rifle | 2 | Approved / committed | [rifle_gun_case](.runtime/model-quality/agent-rolling/rifle_gun_case/REPORT.md) | 56503fc0a25eaadf523db1ba41044583fc22095b |
| /root/wardrobe5 | cjsRaccoonCity3DModels | shisan_furniture_3 / Gun Case / - Shotgun | 2 | Approved / committed | [shotgun_gun_case](.runtime/model-quality/agent-rolling/shotgun_gun_case/REPORT.md) | 56503fc0a25eaadf523db1ba41044583fc22095b |
| /root/frozen_display | cjsRaccoonCity3DModels | shisan_furniture_3 / Medicine / Cabinet | 2 | Approved / committed | [medicine_cabinet](.runtime/model-quality/agent-rolling/medicine_cabinet/REPORT.md) | 36bc9c04f4ba8142d5a2b2a26f56906c65e41b6d |
| /root/indoor_bin | cjsRaccoonCity3DModels | shisan_furniture_3 / Gun Case / - Sniper Rifle | 2 | Approved / committed | [sniper_gun_case](.runtime/model-quality/agent-rolling/sniper_gun_case/REPORT.md) | 56503fc0a25eaadf523db1ba41044583fc22095b |
| /root/metal_ladder | cjsRaccoonCity3DModels | shisan_furniture_3 / Metal / Tool table1 | 4 | Approved / committed | [metal_tool_table](.runtime/model-quality/agent-rolling/metal_tool_table/REPORT.md) | 9dc7be681396aa8a0cc7eb55e4229275c9dac24e |
| /root/frozen_display | cjsRaccoonCity3DModels | shisan_furniture_3 / Vegetable / Rack1 | 8 | Approved / committed | [vegetable_rack1](.runtime/model-quality/agent-rolling/vegetable_rack1/REPORT.md) | 1cf0b2e62e8de5236bc93377dc5df67ebcf38c77 |
| /root/vending_machine | cjsRaccoonCity3DModels | shisan_furniture_3 / Vegetable / Rack2 | 4 | Approved / committed | [vegetable_rack2](.runtime/model-quality/agent-rolling/vegetable_rack2/REPORT.md) | 1cf0b2e62e8de5236bc93377dc5df67ebcf38c77 |
| /root/wardrobe3 | cjsRaccoonCity3DModels | shisan_furniture_3 / Vegetable / Rack3 | 4 | Approved / committed | [vegetable_rack3](.runtime/model-quality/agent-rolling/vegetable_rack3/REPORT.md) | 1cf0b2e62e8de5236bc93377dc5df67ebcf38c77 |
| /root/wardrobe1 | cjsRaccoonCity3DModels | shisan_furniture_3 / Navy Seals / Plane | 6 | Approved / committed | [navy_seals_plane](.runtime/model-quality/agent-rolling/navy_seals_plane/REPORT.md) | 0d1d9baca77e62e266278f0017f69f059050a28c |
| /root/wardrobe4 | cjsRaccoonCity3DModels | shisan_furniture_3 / Navy Seals / Plaque1 | 6 | Approved / committed | [navy_seals_plaque1](.runtime/model-quality/agent-rolling/navy_seals_plaque1/REPORT.md) | 0d1d9baca77e62e266278f0017f69f059050a28c |
| /root/wardrobe5 | cjsRaccoonCity3DModels | shisan_furniture_3 / Navy Seals / Plaque2 | 4 | Approved / committed | [navy_seals_plaque2](.runtime/model-quality/agent-rolling/navy_seals_plaque2/REPORT.md) | 0d1d9baca77e62e266278f0017f69f059050a28c |
| /root/indoor_bin | cjsRaccoonCity3DModels | shisan_furniture_3 / KunKun / Garage Kit | 2 | Approved / committed | [kunkun_garage_kit](.runtime/model-quality/agent-rolling/kunkun_garage_kit/REPORT.md) | 0e15c7f93be7cc4ea4daa5128fe6c34d9848145d |
| /root/luxury_bed | cjsRaccoonCity3DModels | shisan_furniture_4 / Ammo / Exhibition | 4 | Approved / committed | [ammo_exhibition](.runtime/model-quality/agent-rolling/ammo_exhibition/REPORT.md) | 0e15c7f93be7cc4ea4daa5128fe6c34d9848145d |
| /root/metal_ladder | cjsRaccoonCity3DModels | shisan_furniture_4 / Birdcage3 | 1 | Approved / committed | [birdcage3](.runtime/model-quality/agent-rolling/birdcage3/REPORT.md) | dd8b79549e8ee963b45ae810f7c1c1afaf3902f3 |
| /root/frozen_display | cjsRaccoonCity3DModels | shisan_furniture_4 / Fish Tank5 | 1 | Approved / committed | [fish_tank5](.runtime/model-quality/agent-rolling/fish_tank5/REPORT.md) | dd8b79549e8ee963b45ae810f7c1c1afaf3902f3 |
| /root/vending_machine | cjsRaccoonCity3DModels | shisan_furniture_3 / Patriot / Gun Shop Sign1 | 8 | Approved / committed | [gun_shop_sign1](.runtime/model-quality/agent-rolling/gun_shop_sign1/REPORT.md) | b8faaf24e31199a95d1835ea5224ec8df36cd55d |
| /root/wardrobe3 | cjsRaccoonCity3DModels | shisan_furniture_3 / Patriot / Gun Shop Sign2 | 8 | Approved / committed | [gun_shop_sign2](.runtime/model-quality/agent-rolling/gun_shop_sign2/REPORT.md) | b8faaf24e31199a95d1835ea5224ec8df36cd55d |
| /root/wardrobe1 | cjsRaccoonCity3DModels | shisan_furniture_4 / Tire5 | 1 | Approved / committed | [tire5](.runtime/model-quality/agent-rolling/tire5/REPORT.md) | cdc6b44c99b22bc8130b7c918942d7da90faaf23 |
| /root/wardrobe4 | cjsRaccoonCity3DModels | shisan_furniture_4 / Tire6 | 1 | Approved / committed | [tire6](.runtime/model-quality/agent-rolling/tire6/REPORT.md) | 4e14522c97531dddce7ba313cf10753497a63392 |
| /root/wardrobe5 | cjsRaccoonCity3DModels | shisan_furniture_4 / Tire7 | 1 | Approved / committed | [tire7](.runtime/model-quality/agent-rolling/tire7/REPORT.md) | fa5dc1b3573233f1c76bb3d3735ef552606875a3 |
| /root/indoor_bin | cjsRaccoonCity3DModels | shisan_furniture_4 / Tire8 | 1 | Approved / committed | [tire8](.runtime/model-quality/agent-rolling/tire8/REPORT.md) | a7171bd9fccf43c3edb3b6317121031ba9e813c8 |
| /root/luxury_bed | cjsRaccoonCity3DModels | shisan_furniture_4 / Tire9 | 1 | Approved / committed | [tire9](.runtime/model-quality/agent-rolling/tire9/REPORT.md) | 2cffbc43e8fb91ed051d8c1e08e1c634937cd0ee |
| /root/metal_ladder | cjsRaccoonCity3DModels | shisan_furniture_4 / Dilapidated / Tire Machine | 4 | Approved / committed | [tire_machine](.runtime/model-quality/agent-rolling/tire_machine/REPORT.md) | 6d019f9c7ad0d0220949e70673f8971cb3f8f262 |
| /root/frozen_display | cjsRaccoonCity3DModels | shisan_furniture_4 / Drawing Board / Car | 4 | Approved / committed | [car_drawing_board](.runtime/model-quality/agent-rolling/car_drawing_board/REPORT.md) | 65fee5332887ec8daa02083753f290fef8e1b7d1 |
| /root/vending_machine | cjsRaccoonCity3DModels | shisan_furniture_4 / Metal / Tool Box1 | 4 | Approved / committed | [metal_tool_box1](.runtime/model-quality/agent-rolling/metal_tool_box1/REPORT.md) | 339f4d447aee1ea6b312b8338d5f9ffa5c97af97 |
| /root/wardrobe3 | cjsRaccoonCity3DModels | shisan_furniture_4 / Specially / Alternator | 2 | Approved / committed | [special_alternator](.runtime/model-quality/agent-rolling/special_alternator/REPORT.md) | 743c7b907eb47df9d1f28775992c9b1eece3b2b6 |
| /root/wardrobe1 | cjsRaccoonCity3DModels | shisan_furniture_4 / Steel / Column | 2 | Approved / committed | [steel_column](.runtime/model-quality/agent-rolling/steel_column/REPORT.md) | 65fee5332887ec8daa02083753f290fef8e1b7d1 |
| /root/wardrobe4 | cjsRaccoonCity3DModels | shisan_furniture_4 / Stack / Tire1 | 1 | Approved / committed | [stack_tire1](.runtime/model-quality/agent-rolling/stack_tire1/REPORT.md) | d741a58c1397b78f8c52024a6e6ddc3fd7986461 |
| /root/wardrobe5 | cjsRaccoonCity3DModels | shisan_furniture_4 / Stack / Tire2 | 1 | Approved / committed | [stack_tire2](.runtime/model-quality/agent-rolling/stack_tire2/REPORT.md) | d5b3511232889037ee659aa24126c1a6bb22ecf6 |
| /root/indoor_bin | cjsRaccoonCity3DModels | shisan_furniture_4 / Stack / Tire3 | 1 | Approved / committed | [stack_tire3](.runtime/model-quality/agent-rolling/stack_tire3/REPORT.md) | 8e47be44d85f8dbe0aac57bca0aa53f2ceaba314 |
| /root/luxury_bed | cjsRaccoonCity3DModels | shisan_furniture_4 / Stack / Tire4 | 1 | Approved / committed | [stack_tire4](.runtime/model-quality/agent-rolling/stack_tire4/REPORT.md) | cae7139efaa54a540e7fd16f9d664ee6c70e31dd |
| /root/wardrobe1 | cjsRaccoonCity3DModels | shisan_furniture_4 / Metal / Tool Box2 | 2 | Approved / committed | [tool_box2](.runtime/model-quality/agent-rolling/tool_box2/REPORT.md) | 4f783ffe44ae331409013492b50d2b7250698b1e |
| /root/frozen_display | cjsRaccoonCity3DModels | shisan_furniture_4 / Model / Ship1 | 2 | Approved / committed | [model_ship1](.runtime/model-quality/agent-rolling/model_ship1/REPORT.md) | 6ddf43f5e7fc583f96e29761724e9eb3061351a8 |
| /root/vending_machine | cjsRaccoonCity3DModels | shisan_furniture_4 / Model / Ship2 | 2 | Approved / committed | [model_ship2](.runtime/model-quality/agent-rolling/model_ship2/REPORT.md) | 5a505486bd1b0651c575e57aff476483e6a52aff |
| /root/wardrobe3 | cjsRaccoonCity3DModels | shisan_furniture_4 / Gun / Exhibition | 4 | Approved / committed | [gun_exhibition](.runtime/model-quality/agent-rolling/gun_exhibition/REPORT.md) | 3992b0e826ddb9c2555714a5439f6731dba8aa92 |
| /root/luxury_bed | cjsRaccoonCity3DModels | shisan_furniture_4 / Solar / Panels1 | 2 | Approved / committed | [solar_panel1](.runtime/model-quality/agent-rolling/solar_panel1/REPORT.md) | d92face8293a81005eb5b84f30fc33a1a7170759 |
| /root/metal_ladder | cjsRaccoonCity3DModels | shisan_furniture_4 / Solar / Panels2 | 4 | Approved / committed | [solar_panel2](.runtime/model-quality/agent-rolling/solar_panel2/REPORT.md) | cb8e53488da4aad986b6b738630204da9d674191 |
| /root/indoor_bin | cjsRaccoonCity3DModels | shisan_furniture_4 / Bird / cage1 | 2 | Approved / committed | [bird_cage1](.runtime/model-quality/agent-rolling/bird_cage1/REPORT.md) | 11e2cc5388b834df4f71fc8ba14b6c623a895b19 |
| /root/luxury_bed | cjsRaccoonCity3DModels | shisan_furniture_4 / Luxury / Fish Tank1 | 4 | Approved / committed | [luxury_fish_tank1](.runtime/model-quality/agent-rolling/luxury_fish_tank1/REPORT.md) | 73a2628f0aaf1067027ce1a8de5c1fc6c04e11fa |
| /root/wardrobe1 | cjsRaccoonCity3DModels | shisan_furniture_4 / Fish / Tank2 | 2 | Approved / committed | [luxury_fish_tank2](.runtime/model-quality/agent-rolling/luxury_fish_tank2/REPORT.md) | 556ce6abfd574542e2d30f1b632ff21dea115759 |
| /root/metal_ladder | cjsRaccoonCity3DModels | shisan_furniture_4 / Lizard / tank | 2 | Approved / committed | [lizard_tank](.runtime/model-quality/agent-rolling/lizard_tank/REPORT.md) | 1ea42b7b37e89ea37b4282efbb7e547249f5613b |
| /root/wardrobe3 | cjsRaccoonCity3DModels | shisan_furniture_4 / Fish / Tank4 | 2 | Approved / committed | [luxury_fish_tank4](.runtime/model-quality/agent-rolling/luxury_fish_tank4/REPORT.md) | 6d8b4a87531e20694694ae61871ad17a7d073d07 |
| /root/wardrobe4 | cjsRaccoonCity3DModels | shisan_furniture_4 / Video / Shelves1 | 8 | Approved / committed | [video_shelves1](.runtime/model-quality/agent-rolling/video_shelves1/REPORT.md) | b0fd37f3eb32e78cc31cc2bb04a5d52ff930270c |
| /root/wardrobe5 | cjsRaccoonCity3DModels | shisan_furniture_4 / Specially / Tire10 | 2 | Approved / committed | [special_tire10](.runtime/model-quality/agent-rolling/special_tire10/REPORT.md) | 3673849f4d3f112256217fabd2678ca1b6b639e5 |
| /root/frozen_display | cjsRaccoonCity3DModels | shisan_furniture_4 / The / Ring | 2 | Approved / committed | [the_ring](.runtime/model-quality/agent-rolling/the_ring/REPORT.md) | 72b4b1f2d02e208dbf11fd3882e5a9e07c538ff7 |
| /root/vending_machine | cjsRaccoonCity3DModels | shisan_furniture_4 / Morgue bed / White cloth | 4 | Approved / committed | [morgue_white_cloth](.runtime/model-quality/agent-rolling/morgue_white_cloth/REPORT.md) | a58ce52ad85bcbc85f80738dab29765ac9db2522 |
| /root/indoor_bin | cjsRaccoonCity3DModels | shisan_furniture_4 / Morgue bed / Wrap Corpse Bag | 4 | Approved / committed | [morgue_corpse_bag](.runtime/model-quality/agent-rolling/morgue_corpse_bag/REPORT.md) | a2f3407dc056148424fd5fcd0a84d38af44d8212 |
| /root/wardrobe4 | cjsRaccoonCity3DModels | shisan_furniture_4 / Bin / StreetBin3 | 2 | Approved / committed | [street_bin3](.runtime/model-quality/agent-rolling/street_bin3/REPORT.md) | 9c8fa1ee2ab4f8c60c36b3e7fc8d48e55cb405a1 |
| /root/wardrobe5 | cjsRaccoonCity3DModels | shisan_furniture_4 / Bin / StreetBin4 | 2 | Approved / committed | [street_bin4](.runtime/model-quality/agent-rolling/street_bin4/REPORT.md) | 9d500470922af789dcc443379a145f0427909263 |
| /root/frozen_display | cjsRaccoonCity3DModels | shisan_furniture_4 / Bin / StreetBin5 | 2 | Approved / committed | [street_bin5](.runtime/model-quality/agent-rolling/street_bin5/REPORT.md) | a330e76be28099ee87ce37f3ba5984e6e3448aa1 |
| /root/indoor_bin | cjsRaccoonCity3DModels | shisan_furniture_4 / Fishing Guy / Chair | 4 | Approved / committed | [fishing_chair](.runtime/model-quality/agent-rolling/fishing_chair/REPORT.md) | c160c736304d9dec6a2924c84e5361601232a7ab |
| /root/wardrobe3 | cjsRaccoonCity3DModels | shisan_furniture_4 / Fishing Guy / Fishing Rod | 8 | Approved / committed | [fishing_rod](.runtime/model-quality/agent-rolling/fishing_rod/REPORT.md) | a04d4371d0f340ab2403f63b2c0c6e8f4c7db104 |
| /root/wardrobe5 | cjsRaccoonCity3DModels | shisan_furniture_4 / Fishing Guy / Shelf | 4 | Approved / committed | [fishing_shelf](.runtime/model-quality/agent-rolling/fishing_shelf/REPORT.md) | a4146db4a5d6e3c2d70ac68383da08ef840799f7 |
| /root/frozen_display | cjsRaccoonCity3DModels | shisan_furniture_4 / Humanoid / Target | 2 | Approved / committed | [humanoid_target](.runtime/model-quality/agent-rolling/humanoid_target/REPORT.md) | 3bd62758ccb00355db03110ef6f70ab9e4af6a4b |
| /root/wardrobe4 | cjsRaccoonCity3DModels | shisan_furniture_4 / Sculpture / Knight | 6 | Approved / committed | [knight_sculpture](.runtime/model-quality/agent-rolling/knight_sculpture/REPORT.md) | 822e162e4a3e7db12d87ca5cdc18607acaf2ee85 |
| /root/indoor_bin | cjsRaccoonCity3DModels | shisan_furniture_5 / Vending / Machine5 | 2 | Approved / committed | [vending_machine5](.runtime/model-quality/agent-rolling/vending_machine5/REPORT.md) | 6ff63b57875ccad11553f1063c82fa305d1f8a04 |
| /root/frozen_display | cjsRaccoonCity3DModels | shisan_furniture_5 / Vending / Machine6 | 2 | Approved / committed | [vending_machine6](.runtime/model-quality/agent-rolling/vending_machine6/REPORT.md) | b59059c54544d9ea34a9f5d86efefb334e3f7cef |
| /root/luxury_bed | cjsRaccoonCity3DModels | shisan_furniture_5 / Vending / Machine7 | 2 | Approved / committed | [vending_machine7](.runtime/model-quality/agent-rolling/vending_machine7/REPORT.md) | d70bd5069954e08ac12db88562ddcdfd6a0ecca8 |
| /root/wardrobe1 | cjsRaccoonCity3DModels | shisan_furniture_5 / Woodiness / Bookshelf3 | 4 | Approved / committed | [wood_bookshelf3](.runtime/model-quality/agent-rolling/wood_bookshelf3/REPORT.md) | 6882db291fb689b1f2e1f37482cfdc143db50575 |
| /root/metal_ladder | cjsRaccoonCity3DModels | shisan_furniture_5 / Woodiness / Bookshelf5 | 4 | Approved / committed | [wood_bookshelf5](.runtime/model-quality/agent-rolling/wood_bookshelf5/REPORT.md) | dc0f274f116857f0867cf46d7f904ecb39af5d81 |
| /root/vending_machine | cjsRaccoonCity3DModels | shisan_furniture_5 / Backpack / Shelves | 4 | Approved / committed | [backpack_shelves](.runtime/model-quality/agent-rolling/backpack_shelves/REPORT.md) | 833d7c05d000362418ef13fdd9236e333a04cb0a |
| /root/wardrobe3 | cjsRaccoonCity3DModels | shisan_furniture_5 / Colorful / Balloon1 | 2 | Approved / committed | [colorful_balloon1](.runtime/model-quality/agent-rolling/colorful_balloon1/REPORT.md) | 5c6880502e8164219bc8ec75ff19bb58b0d81044 |
| /root/wardrobe5 | cjsRaccoonCity3DModels | shisan_furniture_5 / Military / Crate8 | 4 | Approved / committed | [military_crate8](.runtime/model-quality/agent-rolling/military_crate8/REPORT.md) | 1c3f484f1b9ab278f9e95aba3e37a77ab40489c3 |
| /root/wardrobe4 | cjsRaccoonCity3DModels | shisan_furniture_5 / Bar / Stool | 4 | Approved / committed | [bar_stool](.runtime/model-quality/agent-rolling/bar_stool/REPORT.md) | 577c89fc55ba884eb403bbfd97deaf20ce750c2d |
| /root/indoor_bin | cjsRaccoonCity3DModels | shisan_furniture_5 / Woodiness / Bookshelf4 | 2 | Approved / committed | [wood_bookshelf4](.runtime/model-quality/agent-rolling/wood_bookshelf4/REPORT.md) | 2b05c40b0225894f1bbffd94020355e2d0c6a0ee |
| /root/frozen_display | cjsRaccoonCity3DModels | shisan_furniture_5 / BlackGuitar / Amplifier | 2 | Approved / committed | [guitar_amplifier](.runtime/model-quality/agent-rolling/guitar_amplifier/REPORT.md) | dbe20434df73822709d43b63d410ac4a68e9dc49 |
| /root/luxury_bed | cjsRaccoonCity3DModels | shisan_furniture_5 / Black / Drum Stool | 2 | Approved / committed | [black_drum_stool](.runtime/model-quality/agent-rolling/black_drum_stool/REPORT.md) | 15d63d7b622d01d19a9f686b0138f93eecf04bea |
| /root/wardrobe1 | cjsRaccoonCity3DModels | shisan_furniture_5 / BlackFloorTom / Drum | 2 | Approved / committed | [black_floor_tom](.runtime/model-quality/agent-rolling/black_floor_tom/REPORT.md) | 9fd5acf5ad211df88db1b0af52aa5f814c7239c2 |
| /root/metal_ladder | cjsRaccoonCity3DModels | shisan_furniture_5 / BlackHi / Hat | 2 | Approved / committed | [black_hi_hat](.runtime/model-quality/agent-rolling/black_hi_hat/REPORT.md) | 78ea5b44d5ca8a0bad07b7ff18c0075c6b0d0481 |
| /root/indoor_bin | cjsRaccoonCity3DModels | shisan_furniture_5 / BlackKick / Drum | 2 | Approved / committed | [black_kick_drum](.runtime/model-quality/agent-rolling/black_kick_drum/REPORT.md) | 601ee226037474f2f4d3236634d6bef86a6dcad9 |
| /root/vending_machine | cjsRaccoonCity3DModels | shisan_furniture_5 / BlackRide / Cymbal | 2 | Approved / committed | [black_ride_cymbal](.runtime/model-quality/agent-rolling/black_ride_cymbal/REPORT.md) | 0ff62717c10215b7b2d4e0cf6e533b1452cc135a |
| /root/wardrobe5 | cjsRaccoonCity3DModels | shisan_furniture_5 / BlackSnare / Drum | 2 | Approved / committed | [black_snare_drum](.runtime/model-quality/agent-rolling/black_snare_drum/REPORT.md) | 68a91d909511a3e15d03ba43bacb3e3d0cf21d42 |
| /root/wardrobe4 | cjsRaccoonCity3DModels | shisan_furniture_5 / Bar / Cammy White | 4 | Parent finishing / not approved | [bar_cammy_white](.runtime/model-quality/agent-rolling/bar_cammy_white/REPORT.md) | Pending |
| /root/frozen_display | cjsRaccoonCity3DModels | shisan_furniture_5 / Bar / Kitagawa | 4 | Excluded / sexualized depiction of minor; no model draft | [bar_kitagawa](.runtime/model-quality/agent-rolling/bar_kitagawa/REPORT.md) | Pending |
| /root/frozen_display | cjsRaccoonCity3DModels | shisan_furniture_5 / Arcade / Machine5 | 2 | Approved / committed | [arcade_machine5](.runtime/model-quality/agent-rolling/arcade_machine5/REPORT.md) | 4671d16b0a8962e17edf3f02dc234f6205d5937d |
| /root/luxury_bed | cjsRaccoonCity3DModels | shisan_furniture_5 / Arcade / Machine1 | 8 | Approved / committed | [arcade_machine1](.runtime/model-quality/agent-rolling/arcade_machine1/REPORT.md) | 21fd39a2dfe7e7a8cd794c6e9987bbbd61a10001 |
| /root/wardrobe1 | cjsRaccoonCity3DModels | shisan_furniture_5 / Arcade / Machine2 | 4 | Approved / committed | [arcade_machine2](.runtime/model-quality/agent-rolling/arcade_machine2/REPORT.md) | 97122e871c4d8ccc8c5be2865b9f05f7d40a60cc |
| /root/wardrobe3 | cjsRaccoonCity3DModels | shisan_furniture_5 / Arcade / Machine3 | 4 | Approved / committed | [arcade_machine3](.runtime/model-quality/agent-rolling/arcade_machine3/REPORT.md) | d883fa13fd60b693136b4138e6bded32897406d4 |
| /root/metal_ladder | cjsRaccoonCity3DModels | shisan_furniture_5 / Arcade / Machine4 | 4 | Approved / committed | [arcade_machine4](.runtime/model-quality/agent-rolling/arcade_machine4/REPORT.md) | 4a7ac3b41565e5c679c28be9846c69f9eccf4e62 |
| /root/vending_machine | cjsRaccoonCity3DModels | shisan_furniture_5 / Industrial / Plank | 4 | Approved / committed | [industrial_plank](.runtime/model-quality/agent-rolling/industrial_plank/REPORT.md) | 4a943311541874169b4792415e6bf687324bde7a |
| /root/indoor_bin | cjsRaccoonCity3DModels | shisan_furniture_5 / Industrial / Cement | 4 | Approved / committed | [industrial_cement](.runtime/model-quality/agent-rolling/industrial_cement/REPORT.md) | 9a14b1146827c75ec4151cccddd2ef9449e61fa2 |
| /root/wardrobe5 | cjsRaccoonCity3DModels | shisan_furniture_5 / Industrial / ConcreteCasing | 1 | Approved / committed | [industrial_concrete_casing](.runtime/model-quality/agent-rolling/industrial_concrete_casing/REPORT.md) | 1a149530393f19255059f11a76e26c6a3c7c9591 |
| /root/wardrobe5 | cjsRaccoonCity3DModels | shisan_furniture_5 / Industrial / WoodCore | 1 | Approved / committed | [industrial_wood_core](.runtime/model-quality/agent-rolling/industrial_wood_core/REPORT.md) | 878afff8cc0c796ed1f211fe1c86f6bb8d0a9a52 |
| /root/frozen_display | cjsRaccoonCity3DModels | shisan_furniture_5 / Industrial / Casing | 4 | Approved / committed | [industrial_casing](.runtime/model-quality/agent-rolling/industrial_casing/REPORT.md) | cb09066fef408b5ee05374bcc7d966dad333824f |
| /root/vending_machine | cjsRaccoonCity3DModels | shisan_furniture_5 / Sculpture / Knight2 | 2 | Approved / committed | [sculpture_knight2](.runtime/model-quality/agent-rolling/sculpture_knight2/REPORT.md) | c54661480fe1a6146e3aeabe99fbce52536a2950 |
| /root/indoor_bin | cjsRaccoonCity3DModels | shisan_furniture_5 / Sculpture / People1 | 2 | Approved / committed | [sculpture_people1](.runtime/model-quality/agent-rolling/sculpture_people1/REPORT.md) | 0ff3d03f5322b3c1c93b6864efeff8999a9441bc |
| /root/wardrobe5 | cjsRaccoonCity3DModels | shisan_furniture_5 / Sculpture / People2 | 2 | Approved / committed | [sculpture_people2](.runtime/model-quality/agent-rolling/sculpture_people2/REPORT.md) | a22af7416246ac6001df6b0d2acf0a6fd3b2f531 |
| /root/frozen_display | cjsRaccoonCity3DModels | shisan_furniture_3 / Wooden / Tool table | 4 | Approved / committed | [wooden_tool_table](.runtime/model-quality/agent-rolling/wooden_tool_table/REPORT.md) | aa2932f17b0b9b4af0aa1bb02c1b7d46b7c8a0f5 |
| /root/wardrobe3 | cjsRaccoonCity3DModels | shisan_bar / Bar / Table1 | 4 | Approved / committed | [bar_table1](.runtime/model-quality/agent-rolling/bar_table1/REPORT.md) | 5b6df80a0c651f05ed498b3e33ca1599f9ac85e1 |
| /root/wardrobe1 | cjsRaccoonCity3DModels | shisan_bar / Bar / Table2 | 4 | Approved / committed | [bar_table2](.runtime/model-quality/agent-rolling/bar_table2/REPORT.md) | 6e5cb1cc8eb461d2a3c4a968b36bb0e9d6dc5140 |
| /root/metal_ladder | cjsRaccoonCity3DModels | shisan_bar / Speaker / Cabinet | 2 | Approved / committed | [bar_speaker_cabinet](.runtime/model-quality/agent-rolling/bar_speaker_cabinet/REPORT.md) | 90b199287d57b02f9dd195f689da14c5d91719f3 |
| /root/wardrobe3 | cjsRaccoonCity3DModels | shisan_kfc / KFC / Chair | 4 | Approved / committed | [kfc_chair](.runtime/model-quality/agent-rolling/kfc_chair/REPORT.md) | f0cf4a8cce38a7412aa26299a68b88646572a9cc |
| /root/wardrobe1 | cjsRaccoonCity3DModels | shisan_kfc / KFC / Table1 | 4 | Approved / committed | [kfc_table1](.runtime/model-quality/agent-rolling/kfc_table1/REPORT.md) | 0c7e4f6645d04f636703ae67c944a103faf17003 |
| /root/frozen_display | cjsRaccoonCity3DModels | shisan_kfc / KFC / Table2 | 2 | Approved / committed | [kfc_table2](.runtime/model-quality/agent-rolling/kfc_table2/REPORT.md) | f896a4bddb2d7ca135de282cfe7d9864f19b2c66 |
| /root/luxury_bed | cjsRaccoonCity3DModels | shisan_livingroom / Luxury / TV Cabinet | 6 | Approved / committed | [luxury_tv_cabinet](.runtime/model-quality/agent-rolling/luxury_tv_cabinet/REPORT.md) | 12425f76c2fb9093b01b7a74f2a20facab81806c |
| /root/wardrobe3 | cjsRaccoonCity3DModels | shisan_livingroom / Luxury / Desk Lamp Holder | 2 | Approved / committed | [luxury_desk_lamp_holder](.runtime/model-quality/agent-rolling/luxury_desk_lamp_holder/REPORT.md) | ec8f320c49209210cd2c9b20bc7b964640d8c88b |
| /root/frozen_display | cjsRaccoonCity3DModels | shisan_livingroom / Luxury / Table Lamp1 | 2 | Approved / committed | [luxury_table_lamp1](.runtime/model-quality/agent-rolling/luxury_table_lamp1/REPORT.md) | ba270f543c6234cdf14b55549239ad12ed6f8db1 |
| /root/wardrobe1 | cjsRaccoonCity3DModels | shisan_livingroom / Luxury / Tea Table1 | 3 | Approved / committed | [luxury_tea_table1](.runtime/model-quality/agent-rolling/luxury_tea_table1/REPORT.md) | 08bdbcd6d6fbefe86303c300861e990807489af8 |
| /root/metal_ladder | cjsRaccoonCity3DModels | shisan_otherfurniture / Piano / Black | 12 | Approved / committed | [piano_black](.runtime/model-quality/agent-rolling/piano_black/REPORT.md) | 1e4bec9c83bdb05378a5093e46b3b8339ec9602b |
| /root/wardrobe3 | cjsRaccoonCity3DModels | shisan_otherfurniture / Piano / Chair1 | 2 | Approved / committed | [piano_chair1](.runtime/model-quality/agent-rolling/piano_chair1/REPORT.md) | 8d13623558be9d4ec076db948ac4cf68c356b7bf |
| /root/frozen_display | cjsRaccoonCity3DModels | shisan_otherfurniture / Luxury / Floor Lamp1 | 1 | Approved / committed | [luxury_floor_lamp1](.runtime/model-quality/agent-rolling/luxury_floor_lamp1/REPORT.md) | dfa72e2dadf565fa554253b24f5517188c15c576 |
| /root/wardrobe1 | cjsRaccoonCity3DModels | shisan_otherfurniture / Medical / Shelves2 | 2 | Approved / committed | [medical_shelves2](.runtime/model-quality/agent-rolling/medical_shelves2/REPORT.md) | 58a3dc30edf1d08ce10638ce3fe483fcdaf101c3 |
| /root/luxury_bed | cjsRaccoonCity3DModels | shisan_livingroom / Luxury / Couch1 | 4 | Approved / committed | [luxury_couch1](.runtime/model-quality/agent-rolling/luxury_couch1/REPORT.md) | 58a3dc30edf1d08ce10638ce3fe483fcdaf101c3 |
| /root/wardrobe3 | cjsRaccoonCity3DModels | shisan_otherfurniture / Oxygen / Tube | 2 | Approved / committed | [oxygen_tube](.runtime/model-quality/agent-rolling/oxygen_tube/REPORT.md) | 0ff3d03f5322b3c1c93b6864efeff8999a9441bc |
| /root/frozen_display | cjsRaccoonCity3DModels | shisan_otherfurniture / Tool / Box | 2 | Approved / committed | [tool_box](.runtime/model-quality/agent-rolling/tool_box/REPORT.md) | 7a418236bfb67be83f38f98b56dbe07c49dcfdc7 |
| /root/vending_machine | cjsRaccoonCity3DModels | shisan_otherfurniture / Medical / Shelves3 | 2 | Approved / committed | [medical_shelves3](.runtime/model-quality/agent-rolling/medical_shelves3/REPORT.md) | 0ff3d03f5322b3c1c93b6864efeff8999a9441bc |
| /root/frozen_display | cjsRaccoonCity3DModels | shisan_otherfurniture / Tool / Shelves | 2 | Approved / committed | [tool_shelves](.runtime/model-quality/agent-rolling/tool_shelves/REPORT.md) | 58a3dc30edf1d08ce10638ce3fe483fcdaf101c3 |
| /root/frozen_display | cjsRaccoonCity3DModels | shisan_otherfurniture / Obstacle / Construction | 2 | Approved / committed | [obstacle_construction](.runtime/model-quality/agent-rolling/obstacle_construction/REPORT.md) | a22af7416246ac6001df6b0d2acf0a6fd3b2f531 |
| /root/luxury_bed | cjsRaccoonCity3DModels | shisan_livingroom / Luxury / Couch2 | 12 | Approved / committed | [luxury_couch2](.runtime/model-quality/agent-rolling/luxury_couch2/REPORT.md) | 996ee431c79796d9433cbdd2a87de734932c4ed7 |
| /root/wardrobe1 | cjsRaccoonCity3DModels | shisan_otherfurniture / Vaccine Institute / Research Platform | 12 | Approved / committed | [research_platform](.runtime/model-quality/agent-rolling/research_platform/REPORT.md) | ab1e9ce7b52e846332794fbb56186db859167fe1 |
| /root/indoor_bin | cjsRaccoonCity3DModels | shisan_otherfurniture / Decoration / Microscope | 2 | Approved / committed | [microscope](.runtime/model-quality/agent-rolling/microscope/REPORT.md) | 9d66670a126cfb1769e31564738c1b400a6dbb61 |
| /root/vending_machine | cjsRaccoonCity3DModels | Tool / Table | 4 | Approved / committed | [tool_table](.runtime/model-quality/agent-rolling/tool_table/REPORT.md) | ab1e9ce7b52e846332794fbb56186db859167fe1 |
| /root/wardrobe3 | cjsRaccoonCity3DModels | Luxury / Wall Lamp1 | 2 | Approved / committed | [luxury_wall_lamp1](.runtime/model-quality/agent-rolling/luxury_wall_lamp1/REPORT.md) | 83845e0b95092481e563401a5f968c2d45da00d3 |
| /root/frozen_display | cjsRaccoonCity3DModels | Obstacle / Prohibit | 2 | Approved / committed | [obstacle_prohibit](.runtime/model-quality/agent-rolling/obstacle_prohibit/REPORT.md) | 996ee431c79796d9433cbdd2a87de734932c4ed7 |
| /root/wardrobe5 | cjsRaccoonCity3DModels | ResidentEvil / Easel | 2 | Approved / committed | [resident_evil_easel](.runtime/model-quality/agent-rolling/resident_evil_easel/REPORT.md) | 996ee431c79796d9433cbdd2a87de734932c4ed7 |
| /root/wardrobe4 | cjsRaccoonCity3DModels | Luxury / Pendant3 | 1 | Approved / committed | [luxury_pendant3](.runtime/model-quality/agent-rolling/luxury_pendant3/REPORT.md) | ab1e9ce7b52e846332794fbb56186db859167fe1 |
| /root/metal_ladder | cjsRaccoonCity3DModels | Piano / White | 12 | Approved / committed | [piano_white](.runtime/model-quality/agent-rolling/piano_white/REPORT.md) | fbfc794d6407b109e1004056c8a50c4462528af8 |
| /root/wardrobe5 | cjsRaccoonCity3DModels | Luxury / Pendant4 | 1 | Approved / committed | [luxury_pendant4](.runtime/model-quality/agent-rolling/luxury_pendant4/REPORT.md) | 83845e0b95092481e563401a5f968c2d45da00d3 |
| /root/luxury_bed | cjsRaccoonCity3DModels | Luxury / Couch3 | 8 | Approved / committed | [luxury_couch3](.runtime/model-quality/agent-rolling/luxury_couch3/REPORT.md) | 70d95b3244039df7a439f3f44ba3b054a264c11a |
| /root/frozen_display | cjsRaccoonCity3DModels | Obstacle / Wooden Fence1 | 2 | Approved / committed | [obstacle_wooden_fence1](.runtime/model-quality/agent-rolling/obstacle_wooden_fence1/REPORT.md) | ab1e9ce7b52e846332794fbb56186db859167fe1 |
| /root/indoor_bin | cjsRaccoonCity3DModels | Decoration / Tea | 1 | Approved / committed | [decoration_tea](.runtime/model-quality/agent-rolling/decoration_tea/REPORT.md) | 70d95b3244039df7a439f3f44ba3b054a264c11a |
| /root/wardrobe3 | cjsRaccoonCity3DModels | Luxury / Wall Lamp3 | 2 | Approved / committed | [luxury_wall_lamp3](.runtime/model-quality/agent-rolling/luxury_wall_lamp3/REPORT.md) | 70d95b3244039df7a439f3f44ba3b054a264c11a |
| /root/wardrobe5 | cjsRaccoonCity3DModels | Luxury / Pendant5 | 1 | Approved / committed | [luxury_pendant5](.runtime/model-quality/agent-rolling/luxury_pendant5/REPORT.md) | ab1e9ce7b52e846332794fbb56186db859167fe1 |
| /root/wardrobe5 | cjsRaccoonCity3DModels | Eecorate / Plant2 | 1 | Approved / committed | [decoration_plant2](.runtime/model-quality/agent-rolling/decoration_plant2/REPORT.md) | 70d95b3244039df7a439f3f44ba3b054a264c11a |
| /root/vending_machine | cjsRaccoonCity3DModels | Sword / Rack | 8 | Approved / committed | [sword_rack](.runtime/model-quality/agent-rolling/sword_rack/REPORT.md) | b6e1dcc4943e1196fa6975c9a67c729d1596d5bf |
| /root/wardrobe1 | cjsRaccoonCity3DModels | Institute / Doctor | 4 | Approved / committed | [institute_doctor](.runtime/model-quality/agent-rolling/institute_doctor/REPORT.md) | b65ba766d7be926545ecb52d1ff01fea064c56c4 |
| /root/wardrobe4 | cjsRaccoonCity3DModels | Luxury / Pendant1 | 1 | Approved / committed | [luxury_pendant1](.runtime/model-quality/agent-rolling/luxury_pendant1/REPORT.md) | 70d95b3244039df7a439f3f44ba3b054a264c11a |
| /root/frozen_display | cjsRaccoonCity3DModels | Obstacle / Wooden Fence2 | 4 | Approved / committed | [obstacle_wooden_fence2](.runtime/model-quality/agent-rolling/obstacle_wooden_fence2/REPORT.md) | b6e1dcc4943e1196fa6975c9a67c729d1596d5bf |
| /root/indoor_bin | cjsRaccoonCity3DModels | Eecorate / Plant1 | 1 | Approved / committed | [decoration_plant1](.runtime/model-quality/agent-rolling/decoration_plant1/REPORT.md) | b6e1dcc4943e1196fa6975c9a67c729d1596d5bf |
| /root/wardrobe3 | cjsRaccoonCity3DModels | Art / Painting | 2 | Approved / committed | [art_painting](.runtime/model-quality/agent-rolling/art_painting/REPORT.md) | 70d95b3244039df7a439f3f44ba3b054a264c11a |
| /root/wardrobe5 | cjsRaccoonCity3DModels | Mural / Poster | 2 | Approved / committed | [mural_poster](.runtime/model-quality/agent-rolling/mural_poster/REPORT.md) | b6e1dcc4943e1196fa6975c9a67c729d1596d5bf |
| /root/wardrobe4 | cjsRaccoonCity3DModels | Mural / Scenery | 2 | Approved / committed | [mural_scenery](.runtime/model-quality/agent-rolling/mural_scenery/REPORT.md) | b6e1dcc4943e1196fa6975c9a67c729d1596d5bf |
| /root/luxury_bed | cjsRaccoonCity3DModels | Shop / Shelves | 4 | Approved / committed | [kfc_shop_shelves](.runtime/model-quality/agent-rolling/kfc_shop_shelves/REPORT.md) | b6e1dcc4943e1196fa6975c9a67c729d1596d5bf |
| /root/wardrobe3 | cjsRaccoonCity3DModels | KFC / poster1 | 2 | Approved / committed | [kfc_poster1](.runtime/model-quality/agent-rolling/kfc_poster1/REPORT.md) | b6e1dcc4943e1196fa6975c9a67c729d1596d5bf |
| /root/wardrobe1 | cjsRaccoonCity3DModels | Institute / Nurse | 4 | Approved / committed | [institute_nurse](.runtime/model-quality/agent-rolling/institute_nurse/REPORT.md) | b65ba766d7be926545ecb52d1ff01fea064c56c4 |
| /root/metal_ladder | cjsRaccoonCity3DModels | Photo / Wall | 4 | Approved / committed | [kfc_photo_wall](.runtime/model-quality/agent-rolling/kfc_photo_wall/REPORT.md) | b6e1dcc4943e1196fa6975c9a67c729d1596d5bf |
| /root/wardrobe4 | cjsRaccoonCity3DModels | KFC / Product Display1 | 1 | Approved / committed | [kfc_product_display1](.runtime/model-quality/agent-rolling/kfc_product_display1/REPORT.md) | b65ba766d7be926545ecb52d1ff01fea064c56c4 |
| /root/wardrobe3 | cjsRaccoonCity3DModels | KFC / Poster3 | 2 | Approved / committed | [kfc_poster3](.runtime/model-quality/agent-rolling/kfc_poster3/REPORT.md) | b65ba766d7be926545ecb52d1ff01fea064c56c4 |
| /root/wardrobe5 | cjsRaccoonCity3DModels | KFC / Sign1 | 3 | Approved / committed | [kfc_sign1](.runtime/model-quality/agent-rolling/kfc_sign1/REPORT.md) | 0407d04bc0dd8374e9d24160962fe0c80d23d805 |
| /root/indoor_bin | cjsRaccoonCity3DModels | KFC / Poster2 | 2 | Approved / committed | [kfc_poster2](.runtime/model-quality/agent-rolling/kfc_poster2/REPORT.md) | b65ba766d7be926545ecb52d1ff01fea064c56c4 |
| /root/luxury_bed | cjsRaccoonCity3DModels | KFC / Sign2 | 3 | Approved / committed | [kfc_sign2](.runtime/model-quality/agent-rolling/kfc_sign2/REPORT.md) | 0407d04bc0dd8374e9d24160962fe0c80d23d805 |
| /root/frozen_display | cjsRaccoonCity3DModels | KFC / Logo | 2 | Approved / committed | [kfc_logo](.runtime/model-quality/agent-rolling/kfc_logo/REPORT.md) | b65ba766d7be926545ecb52d1ff01fea064c56c4 |
| /root/metal_ladder | cjsRaccoonCity3DModels | KFC / K | 3 | Approved / committed | [kfc_k](.runtime/model-quality/agent-rolling/kfc_k/REPORT.md) | 2462f7519e9901dfb590a22450c71e8eb37e5eec |
| /root/vending_machine | cjsRaccoonCity3DModels | KFC / Poster4 | 1 | Approved / committed | [kfc_poster4](.runtime/model-quality/agent-rolling/kfc_poster4/REPORT.md) | b65ba766d7be926545ecb52d1ff01fea064c56c4 |
| /root/wardrobe4 | cjsRaccoonCity3DModels | KFC / Product Display2 | 1 | Approved / committed | [kfc_product_display2](.runtime/model-quality/agent-rolling/kfc_product_display2/REPORT.md) | b65ba766d7be926545ecb52d1ff01fea064c56c4 |
| /root/wardrobe3 | cjsRaccoonCity3DModels | Arcade / Machine1 | 4 | Approved / committed | [bar_arcade_machine1](.runtime/model-quality/agent-rolling/bar_arcade_machine1/REPORT.md) | 2462f7519e9901dfb590a22450c71e8eb37e5eec |
| /root/wardrobe4 | cjsRaccoonCity3DModels | Bar / Counter1 | 4 | Approved / committed | [bar_counter1](.runtime/model-quality/agent-rolling/bar_counter1/REPORT.md) | 2462f7519e9901dfb590a22450c71e8eb37e5eec |
| /root/wardrobe1 | cjsRaccoonCity3DModels | Bar / Counter2 | 4 | Approved / committed | [bar_counter2](.runtime/model-quality/agent-rolling/bar_counter2/REPORT.md) | 0407d04bc0dd8374e9d24160962fe0c80d23d805 |
| /root/frozen_display | cjsRaccoonCity3DModels | Bar / Counter3 | 4 | Approved / committed | [bar_counter3](.runtime/model-quality/agent-rolling/bar_counter3/REPORT.md) | 2462f7519e9901dfb590a22450c71e8eb37e5eec |
| /root/indoor_bin | cjsRaccoonCity3DModels | Bar / Corner Counter2 | 4 | Approved / committed | [bar_corner_counter2](.runtime/model-quality/agent-rolling/bar_corner_counter2/REPORT.md) | c7ad57dabc9cfd5876cb5abe37e8cec5f33311c2 |
| /root/vending_machine | cjsRaccoonCity3DModels | Bar / Couch | 4 | Approved / committed | [bar_couch](.runtime/model-quality/agent-rolling/bar_couch/REPORT.md) | 2462f7519e9901dfb590a22450c71e8eb37e5eec |
| /root/metal_ladder | cjsRaccoonCity3DModels | Bar / Corner Counter1 | 4 | Approved / committed | [bar_corner_counter1](.runtime/model-quality/agent-rolling/bar_corner_counter1/REPORT.md) | 0407d04bc0dd8374e9d24160962fe0c80d23d805 |
| /root/frozen_display | cjsRaccoonCity3DModels | DJ / Audio1 | 2 | Approved / committed | [dj_audio1](.runtime/model-quality/agent-rolling/dj_audio1/REPORT.md) | 0407d04bc0dd8374e9d24160962fe0c80d23d805 |
| /root/wardrobe5 | cjsRaccoonCity3DModels | Crane | 2 | Approved / committed | [bar_crane](.runtime/model-quality/agent-rolling/bar_crane/REPORT.md) | 91b5ed018310a14c4546baf549004da78a571a12 |
| /root/wardrobe3 | cjsRaccoonCity3DModels | DJ / Controller | 2 | Approved / committed | [dj_controller](.runtime/model-quality/agent-rolling/dj_controller/REPORT.md) | 0407d04bc0dd8374e9d24160962fe0c80d23d805 |
| /root/vending_machine | cjsRaccoonCity3DModels | DJ / Audio2 | 2 | Approved / committed | [dj_audio2](.runtime/model-quality/agent-rolling/dj_audio2/REPORT.md) | c7ad57dabc9cfd5876cb5abe37e8cec5f33311c2 |
| /root/wardrobe4 | cjsRaccoonCity3DModels | Bar / Middle Counter E1 | 4 | Approved / committed | [bar_middle_counter_e1](.runtime/model-quality/agent-rolling/bar_middle_counter_e1/REPORT.md) | 57bc1c3883bdbd2612baf8bd444b1aab5a26d379 |
| /root/luxury_bed | cjsRaccoonCity3DModels | BarMetal / Bucket | 4 | Approved / committed | [bar_metal_bucket](.runtime/model-quality/agent-rolling/bar_metal_bucket/REPORT.md) | c7ad57dabc9cfd5876cb5abe37e8cec5f33311c2 |
| /root/metal_ladder | cjsRaccoonCity3DModels | Bar / Middle Counter N1 | 2 | Approved / committed | [bar_middle_counter_n1](.runtime/model-quality/agent-rolling/bar_middle_counter_n1/REPORT.md) | c7ad57dabc9cfd5876cb5abe37e8cec5f33311c2 |
| /root/frozen_display | cjsRaccoonCity3DModels | Bar / Middle Counter N2 | 2 | Approved / committed | [bar_middle_counter_n2](.runtime/model-quality/agent-rolling/bar_middle_counter_n2/REPORT.md) | d19ee9e4d4ebb34581d1a9fbfc4ad87bce9de80e |
| /root/wardrobe1 | cjsRaccoonCity3DModels | Bar / Middle Counter S1 | 2 | Approved / committed | [bar_middle_counter_s1](.runtime/model-quality/agent-rolling/bar_middle_counter_s1/REPORT.md) | 57bc1c3883bdbd2612baf8bd444b1aab5a26d379 |
| /root/wardrobe3 | cjsRaccoonCity3DModels | Bar / Middle Counter S2 | 2 | Approved / committed | [bar_middle_counter_s2](.runtime/model-quality/agent-rolling/bar_middle_counter_s2/REPORT.md) | 7d29a8c0600f3283ac22cc0010c595669b0ad7ff |
| /root/indoor_bin | cjsRaccoonCity3DModels | Bar / Middle Counter S3 | 2 | Approved / committed | [bar_middle_counter_s3](.runtime/model-quality/agent-rolling/bar_middle_counter_s3/REPORT.md) | 57bc1c3883bdbd2612baf8bd444b1aab5a26d379 |
| /root/metal_ladder | cjsRaccoonCity3DModels | Bar / Middle Counter W1 | 2 | Approved / committed | [bar_middle_counter_w1](.runtime/model-quality/agent-rolling/bar_middle_counter_w1/REPORT.md) | d19ee9e4d4ebb34581d1a9fbfc4ad87bce9de80e |
| /root/luxury_bed | cjsRaccoonCity3DModels | Bar / Middle Counter N3 | 1 | Approved / committed | [bar_middle_counter_n3](.runtime/model-quality/agent-rolling/bar_middle_counter_n3/REPORT.md) | 91b5ed018310a14c4546baf549004da78a571a12 |
| /root/vending_machine | cjsRaccoonCity3DModels | Bar / Middle Counter N4 | 1 | Approved / committed | [bar_middle_counter_n4](.runtime/model-quality/agent-rolling/bar_middle_counter_n4/REPORT.md) | 7d29a8c0600f3283ac22cc0010c595669b0ad7ff |
| /root/metal_ladder | cjsRaccoonCity3DModels | Bar / Middle Counter S4 | 1 | Approved / committed | [bar_middle_counter_s4](.runtime/model-quality/agent-rolling/bar_middle_counter_s4/REPORT.md) | 57bc1c3883bdbd2612baf8bd444b1aab5a26d379 |
| /root/frozen_display | cjsRaccoonCity3DModels | Bar / Middle Counter EN | 1 | Approved / committed | [bar_middle_counter_en](.runtime/model-quality/agent-rolling/bar_middle_counter_en/REPORT.md) | c49871831f42cf3ca46f3fcd89a06232102601f6 |
| /root/wardrobe1 | cjsRaccoonCity3DModels | Bar / Middle Counter ES | 1 | Approved / committed | [bar_middle_counter_es](.runtime/model-quality/agent-rolling/bar_middle_counter_es/REPORT.md) | c49871831f42cf3ca46f3fcd89a06232102601f6 |
| /root/wardrobe4 | cjsRaccoonCity3DModels | Bar / Middle Counter WN | 1 | Approved / committed | [bar_middle_counter_wn](.runtime/model-quality/agent-rolling/bar_middle_counter_wn/REPORT.md) | c49871831f42cf3ca46f3fcd89a06232102601f6 |
| /root/indoor_bin | cjsRaccoonCity3DModels | Bar / Middle Counter WS | 1 | Approved / committed | [bar_middle_counter_ws](.runtime/model-quality/agent-rolling/bar_middle_counter_ws/REPORT.md) | c49871831f42cf3ca46f3fcd89a06232102601f6 |
| /root/wardrobe5 | cjsRaccoonCity3DModels | Casino / logo | 4 | Approved / committed | [casino_logo](.runtime/model-quality/agent-rolling/casino_logo/REPORT.md) | 7d29a8c0600f3283ac22cc0010c595669b0ad7ff |
| /root/metal_ladder | cjsRaccoonCity3DModels | Bar / Robot | 1 | Approved / committed | [bar_robot](.runtime/model-quality/agent-rolling/bar_robot/REPORT.md) | 0cca8a1a2f5b0feb3bb2a75db025882750c9254b |
| /root/luxury_bed | cjsRaccoonCity3DModels | KFC / Product Display3 | 1 | Approved / committed | [kfc_product_display3](.runtime/model-quality/agent-rolling/kfc_product_display3/REPORT.md) | 7d29a8c0600f3283ac22cc0010c595669b0ad7ff |
| /root/wardrobe4 | cjsRaccoonCity3DModels | KFC / Product Display4 | 1 | Approved / committed | [kfc_product_display4](.runtime/model-quality/agent-rolling/kfc_product_display4/REPORT.md) | 7d29a8c0600f3283ac22cc0010c595669b0ad7ff |
| /root/indoor_bin | cjsRaccoonCity3DModels | KFC / Product Display5 | 1 | Approved / committed | [kfc_product_display5](.runtime/model-quality/agent-rolling/kfc_product_display5/REPORT.md) | 7d29a8c0600f3283ac22cc0010c595669b0ad7ff |
| /root/frozen_display | cjsRaccoonCity3DModels | KFC / Product Display6 | 1 | Approved / committed | [kfc_product_display6](.runtime/model-quality/agent-rolling/kfc_product_display6/REPORT.md) | 7d29a8c0600f3283ac22cc0010c595669b0ad7ff |
| /root/wardrobe1 | cjsRaccoonCity3DModels | KFC / Product Display7 | 1 | Approved / committed | [kfc_product_display7](.runtime/model-quality/agent-rolling/kfc_product_display7/REPORT.md) | 7d29a8c0600f3283ac22cc0010c595669b0ad7ff |
| /root/wardrobe4 | cjsRaccoonCity3DModels | Industrial / Searchlight | 1 | Approved / committed | [industrial_searchlight](.runtime/model-quality/agent-rolling/industrial_searchlight/REPORT.md) | fdc115f5b9228117a8759fd0c2f411cf98696818 |
| /root/wardrobe3 | cjsRaccoonCity3DModels | Decorative / Light | 2 | Approved / committed | [decorative_light](.runtime/model-quality/agent-rolling/decorative_light/REPORT.md) | 0cca8a1a2f5b0feb3bb2a75db025882750c9254b |
| /root/wardrobe5 | cjsRaccoonCity3DModels | Juke / Box | 4 | Approved / committed | [juke_box](.runtime/model-quality/agent-rolling/juke_box/REPORT.md) | 0cca8a1a2f5b0feb3bb2a75db025882750c9254b |
| /root/luxury_bed | cjsRaccoonCity3DModels | Kitchen / Rack | 4 | Approved / committed | [kitchen_rack](.runtime/model-quality/agent-rolling/kitchen_rack/REPORT.md) | 4cd950481a90279ad620c2df79380f0ce974784d |
| /root/wardrobe1 | cjsRaccoonCity3DModels | Metal / Locker | 6 | Approved / committed | [metal_locker](.runtime/model-quality/agent-rolling/metal_locker/REPORT.md) | e33f6039397f2381a8374edcd8f360198673742b |
| /root/indoor_bin | cjsRaccoonCity3DModels | Metal / LowRack | 4 | Approved / committed | [metal_low_rack](.runtime/model-quality/agent-rolling/metal_low_rack/REPORT.md) | bcf7257bd680921e225d4f129d64a414a7383686 |
| /root/vending_machine | cjsRaccoonCity3DModels | Metal / Stove1 | 2 | Approved / committed | [metal_stove1](.runtime/model-quality/agent-rolling/metal_stove1/REPORT.md) | 0cca8a1a2f5b0feb3bb2a75db025882750c9254b |
| /root/frozen_display | cjsRaccoonCity3DModels | Metal / kitchenRack | 4 | Approved / committed | [metal_kitchen_rack](.runtime/model-quality/agent-rolling/metal_kitchen_rack/REPORT.md) | 69439d651409f6cbd335b6864254d487b24c6006 |
| /root/vending_machine | cjsRaccoonCity3DModels | Pinball / Machine | 2 | Approved / committed | [pinball_machine](.runtime/model-quality/agent-rolling/pinball_machine/REPORT.md) | bcf7257bd680921e225d4f129d64a414a7383686 |
| /root/wardrobe3 | cjsRaccoonCity3DModels | Decoration / Crane | 2 | Approved / committed | [decoration_crane](.runtime/model-quality/agent-rolling/decoration_crane/REPORT.md) | bcf7257bd680921e225d4f129d64a414a7383686 |
| /root/metal_ladder | cjsRaccoonCity3DModels | Vending / Machine2 | 4 | Approved / committed | [vending_machine2](.runtime/model-quality/agent-rolling/vending_machine2/REPORT.md) | 6db9d22a32deb48268b7071cefe4b8c724a4e55e |
| /root/wardrobe4 | cjsRaccoonCity3DModels | Vending / Machine3 | 2 | Approved / committed | [vending_machine3](.runtime/model-quality/agent-rolling/vending_machine3/REPORT.md) | e33f6039397f2381a8374edcd8f360198673742b |
| /root/wardrobe5 | cjsRaccoonCity3DModels | Vending / Machine4 | 2 | Approved / committed | [vending_machine4](.runtime/model-quality/agent-rolling/vending_machine4/REPORT.md) | 69439d651409f6cbd335b6864254d487b24c6006 |
| /root/vending_machine | cjsRaccoonCity3DModels | Wire Mesh / Restricted2 | 2 | Approved / committed | [wire_mesh_restricted2](.runtime/model-quality/agent-rolling/wire_mesh_restricted2/REPORT.md) | 67017bbb4e2e4464ba7596fa570d4a5bd3a4d27f |
| /root/wardrobe3 | cjsRaccoonCity3DModels | Eecorate / Plant3 | 1 | Approved / committed | [plant3](.runtime/model-quality/agent-rolling/plant3/REPORT.md) | fdc115f5b9228117a8759fd0c2f411cf98696818 |
| /root/indoor_bin | cjsRaccoonCity3DModels | shisan_plant / Eecorate / Plant4 | 1 | Approved / committed | [plant4](.runtime/model-quality/agent-rolling/plant4/REPORT.md) | e4ee253377289a86c83f3ace4e708a90ad391f6a |
| /root/wardrobe5 | cjsRaccoonCity3DModels | shisan_plant / Eecorate / Plant5 | 1 | Approved / committed | [plant5](.runtime/model-quality/agent-rolling/plant5/REPORT.md) | e4ee253377289a86c83f3ace4e708a90ad391f6a |
| /root/frozen_display | cjsRaccoonCity3DModels | shisan_plant / Eecorate / Plant6 | 1 | Approved / committed | [plant6](.runtime/model-quality/agent-rolling/plant6/REPORT.md) | e33f6039397f2381a8374edcd8f360198673742b |
| /root/wardrobe3 | cjsRaccoonCity3DModels | shisan_plant / Eecorate / Plant7 | 1 | Approved / committed | [plant7](.runtime/model-quality/agent-rolling/plant7/REPORT.md) | e33f6039397f2381a8374edcd8f360198673742b |
| /root/vending_machine | cjsRaccoonCity3DModels | shisan_plant / Eecorate / Plant8 | 1 | Approved / committed | [plant8](.runtime/model-quality/agent-rolling/plant8/REPORT.md) | 58dd5a75415fb4fe9e4aa95ece66ca946ef80509 |
| /root/metal_ladder | cjsRaccoonCity3DModels | shisan_plant / Eecorate / Plant9 | 1 | Approved / committed | [plant9](.runtime/model-quality/agent-rolling/plant9/REPORT.md) | 4cd950481a90279ad620c2df79380f0ce974784d |
| /root/wardrobe4 | cjsRaccoonCity3DModels | shisan_plant / Eecorate / Plant10 | 1 | Approved / committed | [plant10](.runtime/model-quality/agent-rolling/plant10/REPORT.md) | 80d3ffbcf308125a96f1f57a9699596941bc89e8 |
| /root/wardrobe3 | cjsRaccoonCity3DModels | shisan_plant / Eecorate / Plant11 | 1 | Approved / committed | [plant11](.runtime/model-quality/agent-rolling/plant11/REPORT.md) | 4cd950481a90279ad620c2df79380f0ce974784d |
| /root/frozen_display | cjsRaccoonCity3DModels | shisan_plant / Eecorate / Plant12 | 1 | Approved / committed | [plant12](.runtime/model-quality/agent-rolling/plant12/REPORT.md) | 58dd5a75415fb4fe9e4aa95ece66ca946ef80509 |
| /root/wardrobe1 | cjsRaccoonCity3DModels | shisan_rpd4 / Eecorate / Plant13 | 1 | Approved / committed | [plant13](.runtime/model-quality/agent-rolling/plant13/REPORT.md) | 58dd5a75415fb4fe9e4aa95ece66ca946ef80509 |
| /root/wardrobe5 | cjsRaccoonCity3DModels | shisan_metalfence / Wire Mesh / Restricted1 | 2 | Approved / committed | [wire_mesh_restricted1](.runtime/model-quality/agent-rolling/wire_mesh_restricted1/REPORT.md) | 80d3ffbcf308125a96f1f57a9699596941bc89e8 |
| /root/metal_ladder | cjsRaccoonCity3DModels | shisan_metalfence / Wire Mesh / Restricted Corner | 1 | Approved / committed | [wire_mesh_restricted_corner](.runtime/model-quality/agent-rolling/wire_mesh_restricted_corner/REPORT.md) | 4cd950481a90279ad620c2df79380f0ce974784d |
| /root/indoor_bin | cjsRaccoonCity3DModels | shisan_metalfence / Wire Mesh / Restricted Pillar | 1 | Approved / committed | [wire_mesh_restricted_pillar](.runtime/model-quality/agent-rolling/wire_mesh_restricted_pillar/REPORT.md) | 4cd950481a90279ad620c2df79380f0ce974784d |
| /root/wardrobe3 | cjsRaccoonCity3DModels | shisan_metalfence / Ming Chu / Billboard | 4 | Approved / committed | [ming_chu_billboard](.runtime/model-quality/agent-rolling/ming_chu_billboard/REPORT.md) | f1746a7f06bc7041e44bb65f8f6d0d63f6d3ec7b |
| /root/metal_ladder | cjsRaccoonCity3DModels | shisan_otherfurniture / Obstacle / Wooden Fence3 | 8 | Parent finishing / independent review | [wooden_fence3](.runtime/model-quality/agent-rolling/wooden_fence3/REPORT.md) | Pending |
| /root/luxury_bed | cjsRaccoonCity3DModels | shisan_plant / Fallen Leaves | 14 | Approved / committed | [fallen_leaves](.runtime/model-quality/agent-rolling/fallen_leaves/REPORT.md) | 58dd5a75415fb4fe9e4aa95ece66ca946ef80509 |
| /root/wardrobe4 | cjsRaccoonCity3DModels | shisan_poster / Hospital / Sign1 | 4 | Approved / committed | [hospital_sign1](.runtime/model-quality/agent-rolling/hospital_sign1/REPORT.md) | 58dd5a75415fb4fe9e4aa95ece66ca946ef80509 |
| /root/indoor_bin | cjsRaccoonCity3DModels | shisan_poster / Hospital / Sign2 | 4 | Approved / committed | [hospital_sign2](.runtime/model-quality/agent-rolling/hospital_sign2/REPORT.md) | 58dd5a75415fb4fe9e4aa95ece66ca946ef80509 |
| /root/vending_machine | cjsRaccoonCity3DModels | shisan_poster / Seafood / Sign1 | 3 | Approved / committed | [seafood_sign1](.runtime/model-quality/agent-rolling/seafood_sign1/REPORT.md) | 778f4c61d67bee2467d3bdd11056b3ef29b8ce9a |
| /root/frozen_display | cjsRaccoonCity3DModels | shisan_poster / Seafood / Sign2 | 3 | Approved / committed | [seafood_sign2](.runtime/model-quality/agent-rolling/seafood_sign2/REPORT.md) | 778f4c61d67bee2467d3bdd11056b3ef29b8ce9a |
| /root/wardrobe4 | cjsRaccoonCity3DModels | shisan_poster / KunKun / Poster1-1 | 2 | Approved / committed | [kunkun_poster1_1](.runtime/model-quality/agent-rolling/kunkun_poster1_1/REPORT.md) | f1746a7f06bc7041e44bb65f8f6d0d63f6d3ec7b |
| /root/luxury_bed | cjsRaccoonCity3DModels | shisan_poster / KunKun / Poster2-1 | 2 | Approved / committed | [kunkun_poster2_1](.runtime/model-quality/agent-rolling/kunkun_poster2_1/REPORT.md) | f1746a7f06bc7041e44bb65f8f6d0d63f6d3ec7b |
| /root/indoor_bin | cjsRaccoonCity3DModels | shisan_poster / KunKun / Poster3-1 | 2 | Approved / committed | [kunkun_poster3_1](.runtime/model-quality/agent-rolling/kunkun_poster3_1/REPORT.md) | f1746a7f06bc7041e44bb65f8f6d0d63f6d3ec7b |
| /root/wardrobe4 | cjsRaccoonCity3DModels | shisan_poster / KunKun / Poster1-2 | 3 | Approved / committed | [kunkun_poster1_2](.runtime/model-quality/agent-rolling/kunkun_poster1_2/REPORT.md) | f1746a7f06bc7041e44bb65f8f6d0d63f6d3ec7b |
| /root/wardrobe4 | cjsRaccoonCity3DModels | shisan_poster / KunKun / Poster2-2 | 3 | Approved / committed | [kunkun_poster2_2](.runtime/model-quality/agent-rolling/kunkun_poster2_2/REPORT.md) | f1746a7f06bc7041e44bb65f8f6d0d63f6d3ec7b |
| /root/wardrobe1 | cjsRaccoonCity3DModels | shisan_poster / KunKun / Poster3-2 | 3 | Approved / committed | [kunkun_poster3_2](.runtime/model-quality/agent-rolling/kunkun_poster3_2/REPORT.md) | f1746a7f06bc7041e44bb65f8f6d0d63f6d3ec7b |
| /root/luxury_bed | cjsRaccoonCity3DModels | shisan_poster / KunKun / sign01 | 3 | Approved / committed | [kunkun_sign01](.runtime/model-quality/agent-rolling/kunkun_sign01/REPORT.md) | 80d3ffbcf308125a96f1f57a9699596941bc89e8 |
| /root/indoor_bin | cjsRaccoonCity3DModels | shisan_poster / KunKun / sign02 | 3 | Approved / committed | [kunkun_sign02](.runtime/model-quality/agent-rolling/kunkun_sign02/REPORT.md) | 80d3ffbcf308125a96f1f57a9699596941bc89e8 |
| /root/metal_ladder | cjsRaccoonCity3DModels | shisan_poster / KunKun / sign03 | 3 | Approved / committed | [kunkun_sign03](.runtime/model-quality/agent-rolling/kunkun_sign03/REPORT.md) | 80d3ffbcf308125a96f1f57a9699596941bc89e8 |
| /root/wardrobe5 | cjsRaccoonCity3DModels | shisan_rpd4 / Director's / office desk | 6 | Approved / committed | [directors_office_desk](.runtime/model-quality/agent-rolling/directors_office_desk/REPORT.md) | 56820f96850c72b7eab23bc4ec03b187c3001471 |
| /root/wardrobe4 | cjsRaccoonCity3DModels | shisan_rpd / Police / Reception desk | 4 | Approved / committed | [police_reception_desk](.runtime/model-quality/agent-rolling/police_reception_desk/REPORT.md) | ef931850126667d0dfb876104d87887f17ba53f1 |
| /root/wardrobe1 | cjsRaccoonCity3DModels | shisan_rpd4 / Director's / Office Cabinet | 1 | Approved / committed | [directors_office_cabinet](.runtime/model-quality/agent-rolling/directors_office_cabinet/REPORT.md) | f1746a7f06bc7041e44bb65f8f6d0d63f6d3ec7b |
| /root/luxury_bed | cjsRaccoonCity3DModels | shisan_rpd2 / Police / Chair | 8 | Parent finishing / independent review | [police_chair](.runtime/model-quality/agent-rolling/police_chair/REPORT.md) | Pending |
| /root/wardrobe3 | cjsRaccoonCity3DModels | shisan_poster / KunKun / sign04 | 2 | Approved / committed | [kunkun_sign04](.runtime/model-quality/agent-rolling/kunkun_sign04/REPORT.md) | 778f4c61d67bee2467d3bdd11056b3ef29b8ce9a |
| /root/indoor_bin | cjsRaccoonCity3DModels | shisan_rpd4 / Director's / Lockers1 | 2 | Approved / committed | [directors_lockers1](.runtime/model-quality/agent-rolling/directors_lockers1/REPORT.md) | 56820f96850c72b7eab23bc4ec03b187c3001471 |
| /root/metal_ladder | cjsRaccoonCity3DModels | shisan_rpd4 / Director's / Display Rack1 | 2 | Approved / committed | [directors_display_rack1](.runtime/model-quality/agent-rolling/directors_display_rack1/REPORT.md) | 56820f96850c72b7eab23bc4ec03b187c3001471 |
| /root/wardrobe1 | cjsRaccoonCity3DModels | shisan_rpd4 / Director's / Display Rack2 | 2 | Approved / committed | [directors_display_rack2](.runtime/model-quality/agent-rolling/directors_display_rack2/REPORT.md) | 56820f96850c72b7eab23bc4ec03b187c3001471 |
| /root/vending_machine | cjsRaccoonCity3DModels | shisan_rpd4 / Director's / clothes rack | 1 | Approved / committed | [directors_clothes_rack](.runtime/model-quality/agent-rolling/directors_clothes_rack/REPORT.md) | 778f4c61d67bee2467d3bdd11056b3ef29b8ce9a |
| /root/wardrobe3 | cjsRaccoonCity3DModels | shisan_rpd4 / Director's / Antique clock | 4 | Approved / committed | [directors_antique_clock](.runtime/model-quality/agent-rolling/directors_antique_clock/REPORT.md) | 778f4c61d67bee2467d3bdd11056b3ef29b8ce9a |
| /root/frozen_display | cjsRaccoonCity3DModels | shisan_rpd4 / Director's / Lockers2 | 1 | Approved / committed | [directors_lockers2](.runtime/model-quality/agent-rolling/directors_lockers2/REPORT.md) | 778f4c61d67bee2467d3bdd11056b3ef29b8ce9a |
| /root/vending_machine | cjsRaccoonCity3DModels | shisan_rpd4 / Director's / Deer | 2 | Parent finishing / independent review | [directors_deer](.runtime/model-quality/agent-rolling/directors_deer/REPORT.md) | Pending |
| /root/frozen_display | cjsRaccoonCity3DModels | shisan_rpd4 / Director's / Decorative bucket | 1 | Approved / committed | [directors_decorative_bucket](.runtime/model-quality/agent-rolling/directors_decorative_bucket/REPORT.md) | 56820f96850c72b7eab23bc4ec03b187c3001471 |
| /root/metal_ladder | cjsRaccoonCity3DModels | shisan_rpd4 / Director's / office Bookcase1 | 9 | Approved / committed | [directors_office_bookcase1](.runtime/model-quality/agent-rolling/directors_office_bookcase1/REPORT.md) | ef931850126667d0dfb876104d87887f17ba53f1 |
| /root/wardrobe3 | cjsRaccoonCity3DModels | shisan_rpd4 / Director's / Office Sculpture | 1 | Approved / committed | [directors_office_sculpture](.runtime/model-quality/agent-rolling/directors_office_sculpture/REPORT.md) | 56820f96850c72b7eab23bc4ec03b187c3001471 |
| /root/luxury_bed | cjsRaccoonCity3DModels | shisan_rpd4 / Director's / Tiger | 6 | Parent finishing / independent review | [directors_tiger](.runtime/model-quality/agent-rolling/directors_tiger/REPORT.md) | Pending |
| /root/frozen_display | cjsRaccoonCity3DModels | shisan_rpd4 / Director's / Wolf | 4 | Parent finishing / independent review | [directors_wolf](.runtime/model-quality/agent-rolling/directors_wolf/REPORT.md) | Pending |
| /root/indoor_bin | cjsRaccoonCity3DModels | shisan_rpd4 / Reception room / Lamp | 4 | Approved / committed | [reception_room_lamp](.runtime/model-quality/agent-rolling/reception_room_lamp/REPORT.md) | 9c8b7958c92dc94d6d581449bd4e45f57540f6ac |
| /root/wardrobe1 | cjsRaccoonCity3DModels | shisan_rpd4 / Reception room / Monitor | 2 | Approved / committed | [reception_room_monitor](.runtime/model-quality/agent-rolling/reception_room_monitor/REPORT.md) | 9c8b7958c92dc94d6d581449bd4e45f57540f6ac |
| /root/wardrobe3 | cjsRaccoonCity3DModels | shisan_rpd4 / Reception room / Camera | 4 | Approved / committed | [reception_room_camera](.runtime/model-quality/agent-rolling/reception_room_camera/REPORT.md) | 9c8b7958c92dc94d6d581449bd4e45f57540f6ac |
| /root/wardrobe4 | cjsRaccoonCity3DModels | shisan_rpd4 / Reception room / Carton1 | 2 | Approved / committed | [reception_room_carton1](.runtime/model-quality/agent-rolling/reception_room_carton1/REPORT.md) | 9c8b7958c92dc94d6d581449bd4e45f57540f6ac |
| /root/wardrobe5 | cjsRaccoonCity3DModels | shisan_rpd4 / Reception room / Carton2 | 1 | Approved / committed | [reception_room_carton2](.runtime/model-quality/agent-rolling/reception_room_carton2/REPORT.md) | 9c8b7958c92dc94d6d581449bd4e45f57540f6ac |
| /root/vending_machine | cjsRaccoonCity3DModels | shisan_rpd4 / Reception room / Speaker | 2 | Approved / committed | [reception_room_speaker](.runtime/model-quality/agent-rolling/reception_room_speaker/REPORT.md) | 9c8b7958c92dc94d6d581449bd4e45f57540f6ac |
| /root/frozen_display | cjsRaccoonCity3DModels | shisan_rpd4 / Reception room / Platform | 6 | Approved / committed | [reception_room_platform](.runtime/model-quality/agent-rolling/reception_room_platform/REPORT.md) | ef931850126667d0dfb876104d87887f17ba53f1 |
| /root/metal_ladder | cjsRaccoonCity3DModels | shisan_rpd4 / Reception room / Sundries | 2 | Approved / committed | [reception_room_sundries](.runtime/model-quality/agent-rolling/reception_room_sundries/REPORT.md) | ef931850126667d0dfb876104d87887f17ba53f1 |
| /root/wardrobe1 | cjsRaccoonCity3DModels | shisan_rpd4 / Reception room / curtain | 2 | Approved / committed | [reception_room_curtain](.runtime/model-quality/agent-rolling/reception_room_curtain/REPORT.md) | b2481d713bfc4293ec2898d3f3108eb1fb25d186 |
| /root/wardrobe4 | cjsRaccoonCity3DModels | shisan_rpd5 / Reception room / Table1 | 6 | Parent finishing / independent review | [reception_room_large_table1](.runtime/model-quality/agent-rolling/reception_room_large_table1/REPORT.md) | Pending |
| /root/luna_table1 | cjsRaccoonCity3DModels | shisan_rpd4 / Reception room / Table1 | 2 | Approved / committed | [reception_room_table1](.runtime/model-quality/agent-rolling/reception_room_table1/REPORT.md) | b2481d713bfc4293ec2898d3f3108eb1fb25d186 |
| /root/indoor_bin | cjsRaccoonCity3DModels | shisan_rpd4 / Reception room / Table2 | 2 | Parent finishing / independent review | [reception_room_table2](.runtime/model-quality/agent-rolling/reception_room_table2/REPORT.md) | Pending |
| /root/frozen_display | cjsRaccoonCity3DModels | shisan_rpd4 / Reception room / Table3 | 1 | Approved / committed | [reception_room_table3](.runtime/model-quality/agent-rolling/reception_room_table3/REPORT.md) | ef931850126667d0dfb876104d87887f17ba53f1 |
| /root/wardrobe5 | cjsRaccoonCity3DModels | shisan_rpd4 / Reception room / Carton3 | 1 | Approved / committed | [reception_room_carton3](.runtime/model-quality/agent-rolling/reception_room_carton3/REPORT.md) | 9c8b7958c92dc94d6d581449bd4e45f57540f6ac |
| /root/wardrobe3 | cjsRaccoonCity3DModels | shisan_rpd4 / Reception room / Table4 | 1 | Approved / committed | [reception_room_table4](.runtime/model-quality/agent-rolling/reception_room_table4/REPORT.md) | ef931850126667d0dfb876104d87887f17ba53f1 |
| /root/metal_ladder | cjsRaccoonCity3DModels | shisan_rpd4 / Police / Folding chair | 4 | Parent finishing / independent review | [police_folding_chair](.runtime/model-quality/agent-rolling/police_folding_chair/REPORT.md) | Pending |
| /root/frozen_display | cjsRaccoonCity3DModels | shisan_rpd4 / Office / sofa1 | 4 | Parent finishing / independent review | [directors_office_sofa1](.runtime/model-quality/agent-rolling/directors_office_sofa1/REPORT.md) | Pending |
| /root/luxury_bed | cjsRaccoonCity3DModels | shisan_rpd4 / Wall Decoration / Cattle1 | 2 | Parent finishing / independent review | [directors_wall_cattle1](.runtime/model-quality/agent-rolling/directors_wall_cattle1/REPORT.md) | Pending |
| /root/indoor_bin | cjsRaccoonCity3DModels | shisan_rpd4 / Wall Decoration / Cattle2 | 2 | Parent finishing / independent review | [directors_wall_cattle2](.runtime/model-quality/agent-rolling/directors_wall_cattle2/REPORT.md) | Pending |
| /root/wardrobe4 | cjsRaccoonCity3DModels | shisan_rpd4 / Wall Decoration / Sheep | 2 | Parent finishing / independent review | [directors_wall_sheep](.runtime/model-quality/agent-rolling/directors_wall_sheep/REPORT.md) | Pending |
| /root/luna_grocery_rack1 | cjsRaccoonCity3DModels | shisan_rpd4 / Grocery / Rack | 4 | Approved / committed | [reception_grocery_rack1](.runtime/model-quality/agent-rolling/reception_grocery_rack1/REPORT.md) | 789f367c9fd978fdbe471c321567b0832e4e0219 |
| /root/luna_boss_chair1 | cjsRaccoonCity3DModels | shisan_rpd4 / Boss / Chair1 | 4 | Approved / committed | [directors_boss_chair1](.runtime/model-quality/agent-rolling/directors_boss_chair1/REPORT.md) | b2481d713bfc4293ec2898d3f3108eb1fb25d186 |
| /root/luna_grocery_rack2 | cjsRaccoonCity3DModels | shisan_rpd4 / Grocery / Rack2 | 4 | Approved / committed | [reception_grocery_rack2](.runtime/model-quality/agent-rolling/reception_grocery_rack2/REPORT.md) | 3613d5a4e15329f6e26032237f6230ca9eea084e |
| /root/wardrobe1 | cjsRaccoonCity3DModels | shisan_rpd4 / Police / Billboard | 4 | Approved / committed | [police_billboard](.runtime/model-quality/agent-rolling/police_billboard/REPORT.md) | 387a28218b36b898ffefb3c4024c4528d0391562 |
| /root/luna_american_flag | cjsRaccoonCity3DModels | shisan_rpd4 / Vertical / American Flag | 1 | Approved / committed | [directors_vertical_american_flag](.runtime/model-quality/agent-rolling/directors_vertical_american_flag/REPORT.md) | b2481d713bfc4293ec2898d3f3108eb1fb25d186 |
| /root/luna_police_flag | cjsRaccoonCity3DModels | shisan_rpd4 / Vertical / PRD Police Flag | 1 | Approved / committed | [directors_vertical_police_flag](.runtime/model-quality/agent-rolling/directors_vertical_police_flag/REPORT.md) | 387a28218b36b898ffefb3c4024c4528d0391562 |
| /root/luna_device1 | cjsRaccoonCity3DModels | shisan_rpd5 / Boiler room / Device1 | 3 | Parent finishing / independent review | [boiler_room_device1](.runtime/model-quality/agent-rolling/boiler_room_device1/REPORT.md) | Pending |
| /root/luna_device2 | cjsRaccoonCity3DModels | shisan_rpd5 / Boiler room / Device2 | 4 | Parent finishing / independent review | [boiler_room_device2](.runtime/model-quality/agent-rolling/boiler_room_device2/REPORT.md) | Pending |
| /root/luna_device3 | cjsRaccoonCity3DModels | shisan_rpd5 / Boiler room / Device3 | 1 | Approved / committed | [boiler_room_device3](.runtime/model-quality/agent-rolling/boiler_room_device3/REPORT.md) | 387a28218b36b898ffefb3c4024c4528d0391562 |
| /root/luna_american_flag | cjsRaccoonCity3DModels | shisan_rpd5 / Boiler room / Device4 | 2 | Parent finishing / independent review | [boiler_room_device4](.runtime/model-quality/agent-rolling/boiler_room_device4/REPORT.md) | Pending |
| /root/luna_boss_chair1 | cjsRaccoonCity3DModels | shisan_rpd5 / Boiler room / Device5 | 2 | Approved / committed | [boiler_room_device5](.runtime/model-quality/agent-rolling/boiler_room_device5/REPORT.md) | 387a28218b36b898ffefb3c4024c4528d0391562 |
| /root/luna_table1 | cjsRaccoonCity3DModels | shisan_rpd5 / Boiler room / Device6 | 2 | Approved / committed | [boiler_room_device6](.runtime/model-quality/agent-rolling/boiler_room_device6/REPORT.md) | 46ee0fdc9a67e7e8f8108ebce25f076d3a1f4859 |
| /root/luna_grocery_rack2 | cjsRaccoonCity3DModels | shisan_rpd5 / Boiler room / Device7 | 2 | Parent finishing / independent review | [boiler_room_device7](.runtime/model-quality/agent-rolling/boiler_room_device7/REPORT.md) | Pending |
| /root/luna_device3 | cjsRaccoonCity3DModels | shisan_rpd5 / Police / Blackboard | 4 | Parent finishing / independent review | [police_blackboard](.runtime/model-quality/agent-rolling/police_blackboard/REPORT.md) | Pending |
| /root/luna_device1 | cjsRaccoonCity3DModels | shisan_rpd5 / Boiler room / Chair2 | 2 | Approved / committed | [boiler_room_chair2](.runtime/model-quality/agent-rolling/boiler_room_chair2/REPORT.md) | 789f367c9fd978fdbe471c321567b0832e4e0219 |
| /root/luna_resume_sundries1 | cjsRaccoonCity3DModels | shisan_rpd5 / Boiler room / Sundries1 | 2 | Parent finishing / independent review | [boiler_room_sundries1](.runtime/model-quality/agent-rolling/boiler_room_sundries1/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsRaccoonCity3DModels | shisan_rpd5 / Boiler room / office desk | 2 | Parent finishing / independent review | [boiler_room_office_desk](.runtime/model-quality/agent-rolling/boiler_room_office_desk/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsRaccoonCity3DModels | shisan_rpd5 / Boiler room / Table1 | 2 | Parent finishing / independent review | [boiler_room_table1](.runtime/model-quality/agent-rolling/boiler_room_table1/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsRaccoonCity3DModels | shisan_rpd5 / Boiler room / Chair1 | 1 | Parent finishing / independent review | [boiler_room_chair1](.runtime/model-quality/agent-rolling/boiler_room_chair1/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsRaccoonCity3DModels | shisan_rpd5 / Boiler room / oil tank | 1 | Approved / committed | [boiler_room_oil_tank](.runtime/model-quality/agent-rolling/boiler_room_oil_tank/REPORT.md) | 98d6aa0de3348f8b93dfe2faa136a6ed106f79c6 |
| /root/luna_resume_ladder | cjsRaccoonCity3DModels | shisan_rpd5 / Boiler room / Ladder | 1 | Approved / committed | [boiler_room_ladder](.runtime/model-quality/agent-rolling/boiler_room_ladder/REPORT.md) | 98d6aa0de3348f8b93dfe2faa136a6ed106f79c6 |
| /root/luna_resume_unicorn | cjsRaccoonCity3DModels | shisan_rpd5 / Friendship hall / Unicorn | 2 | Parent finishing / independent review | [friendship_hall_unicorn](.runtime/model-quality/agent-rolling/friendship_hall_unicorn/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsRaccoonCity3DModels | shisan_rpd5 / Friendship hall / Table1 | 1 | Parent finishing / independent review | [friendship_hall_table1](.runtime/model-quality/agent-rolling/friendship_hall_table1/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsRaccoonCity3DModels | shisan_rpd5 / Friendship hall / Table2 | 1 | Parent finishing / independent review | [friendship_hall_table2](.runtime/model-quality/agent-rolling/friendship_hall_table2/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsRaccoonCity3DModels | shisan_rpd5 / Friendship hall / Chair1 | 1 | Parent finishing / independent review | [friendship_hall_chair1](.runtime/model-quality/agent-rolling/friendship_hall_chair1/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsRaccoonCity3DModels | shisan_rpd5 / Stars office / American Flag | 2 | Parent finishing / independent review | [stars_office_american_flag](.runtime/model-quality/agent-rolling/stars_office_american_flag/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsRaccoonCity3DModels | shisan_rpd5 / Stars office / Decoration1 | 2 | Parent finishing / independent review | [stars_office_decoration1](.runtime/model-quality/agent-rolling/stars_office_decoration1/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsRaccoonCity3DModels | shisan_rpd5 / Stars office / RPD photo | 2 | Approved / committed | [stars_office_rpd_photo](.runtime/model-quality/agent-rolling/stars_office_rpd_photo/REPORT.md) | 98d6aa0de3348f8b93dfe2faa136a6ed106f79c6 |
| /root/luna_resume_sundries1 | cjsRaccoonCity3DModels | shisan_rpd5 / Stars office / Desk1 | 6 | Parent finishing / independent review | [stars_office_desk1](.runtime/model-quality/agent-rolling/stars_office_desk1/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsRaccoonCity3DModels | shisan_rpd5 / Stars office / Boss desk1 | 4 | Parent finishing / independent review | [stars_office_boss_desk1](.runtime/model-quality/agent-rolling/stars_office_boss_desk1/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsRaccoonCity3DModels | shisan_rpd5 / Stars office / Chair1 | 1 | Parent finishing / independent review | [stars_office_chair1](.runtime/model-quality/agent-rolling/stars_office_chair1/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsRaccoonCity3DModels | shisan_rpd5 / Stars office / Decoration2 | 2 | Parent finishing / independent review | [stars_office_decoration2](.runtime/model-quality/agent-rolling/stars_office_decoration2/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsRaccoonCity3DModels | shisan_rpd5 / Stars office / Cabinet1 | 4 | Parent finishing / independent review | [stars_office_cabinet1](.runtime/model-quality/agent-rolling/stars_office_cabinet1/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsRaccoonCity3DModels | shisan_rpd5 / Stars office / Lockers | 3 | Parent finishing / independent review | [stars_office_lockers](.runtime/model-quality/agent-rolling/stars_office_lockers/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsRaccoonCity3DModels | shisan_rpd5 / Stars office / Chair2 | 1 | Parent finishing / independent review | [stars_office_chair2](.runtime/model-quality/agent-rolling/stars_office_chair2/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsRaccoonCity3DModels | shisan_rpd5 / Stars office / Chair3 | 1 | Parent finishing / independent review | [stars_office_chair3](.runtime/model-quality/agent-rolling/stars_office_chair3/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsRaccoonCity3DModels | shisan_rpd5 / Stars office / Blackboard | 4 | Approved / committed | [stars_office_blackboard](.runtime/model-quality/agent-rolling/stars_office_blackboard/REPORT.md) | 46ee0fdc9a67e7e8f8108ebce25f076d3a1f4859 |
| /root/luna_resume_sundries1 | cjsRaccoonCity3DModels | shisan_rpd5 / Stars office / Blackboard1 | 4 | Parent finishing / independent review | [stars_office_blackboard1](.runtime/model-quality/agent-rolling/stars_office_blackboard1/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsRaccoonCity3DModels | shisan_rpd5 / Stars office / Lockers1 | 2 | Parent finishing / independent review | [stars_office_lockers1](.runtime/model-quality/agent-rolling/stars_office_lockers1/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsRaccoonCity3DModels | shisan_rpd5 / Stars office / RPD wallboard | 4 | Parent finishing / independent review | [stars_office_rpd_wallboard](.runtime/model-quality/agent-rolling/stars_office_rpd_wallboard/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsRaccoonCity3DModels | shisan_rpd5 / Stars office / Sundries | 1 | Parent finishing / independent review | [stars_office_sundries](.runtime/model-quality/agent-rolling/stars_office_sundries/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsRaccoonCity3DModels | shisan_rpd5 / Stars office / Table1 | 4 | Parent finishing / independent review | [stars_office_table1](.runtime/model-quality/agent-rolling/stars_office_table1/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsRaccoonCity3DModels | shisan_rpd5 / Stars office / cart | 1 | Parent finishing / independent review | [stars_office_cart](.runtime/model-quality/agent-rolling/stars_office_cart/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsRaccoonCity3DModels | shisan_rpd5 / Stars office / musical instrument1 | 1 | Parent finishing / independent review | [stars_office_musical_instrument1](.runtime/model-quality/agent-rolling/stars_office_musical_instrument1/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsRaccoonCity3DModels | shisan_rpd5 / Police station / GunLocker1 | 2 | Parent finishing / independent review | [police_station_gunlocker1](.runtime/model-quality/agent-rolling/police_station_gunlocker1/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsRaccoonCity3DModels | shisan_rpd5 / Police station / Crate1 | 4 | Approved / committed | [police_station_crate1](.runtime/model-quality/agent-rolling/police_station_crate1/REPORT.md) | 46ee0fdc9a67e7e8f8108ebce25f076d3a1f4859 |
| /root/luna_resume_boiler_chair | cjsRaccoonCity3DModels | shisan_rpd5 / Police station / GunLocker2 | 4 | Parent finishing / independent review | [police_station_gunlocker2](.runtime/model-quality/agent-rolling/police_station_gunlocker2/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsRaccoonCity3DModels | shisan_rpd6 / Conference Room / Table1 | 4 | Parent finishing / independent review | [conference_room_table1](.runtime/model-quality/agent-rolling/conference_room_table1/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsRaccoonCity3DModels | shisan_rpd6 / Conference Room / Chair1 | 1 | Parent finishing / independent review | [conference_room_chair1](.runtime/model-quality/agent-rolling/conference_room_chair1/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsRaccoonCity3DModels | shisan_rpd6 / Conference Room / Platform | 2 | Approved / committed | [conference_room_platform](.runtime/model-quality/agent-rolling/conference_room_platform/REPORT.md) | 0b091ea42c64f9359a5220d7b5b71bc0e3cb55ca |
| /root/luna_resume_sundries1 | cjsRaccoonCity3DModels | shisan_rpd6 / Conference Room / Table2 | 4 | Parent finishing / independent review | [conference_room_table2](.runtime/model-quality/agent-rolling/conference_room_table2/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsRaccoonCity3DModels | shisan_rpd6 / Conference Room / Blackboard1 | 4 | Parent finishing / independent review | [conference_room_blackboard1](.runtime/model-quality/agent-rolling/conference_room_blackboard1/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsRaccoonCity3DModels | shisan_rpd6 / Conference Room / Table3 | 4 | Parent finishing / independent review | [conference_room_table3](.runtime/model-quality/agent-rolling/conference_room_table3/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsRaccoonCity3DModels | shisan_rpd6 / Conference Room / Table4 | 4 | Parent finishing / independent review | [conference_room_table4](.runtime/model-quality/agent-rolling/conference_room_table4/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsRaccoonCity3DModels | shisan_rpd6 / Conference Room / Table5 | 6 | Parent finishing / independent review | [conference_room_table5](.runtime/model-quality/agent-rolling/conference_room_table5/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsRaccoonCity3DModels | shisan_rpd6 / Library / Small bookshelf | 2 | Parent finishing / independent review | [library_small_bookshelf](.runtime/model-quality/agent-rolling/library_small_bookshelf/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsRaccoonCity3DModels | shisan_rpd6 / Library / Slide bookshelf | 4 | Parent finishing / independent review | [library_slide_bookshelf](.runtime/model-quality/agent-rolling/library_slide_bookshelf/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsRaccoonCity3DModels | shisan_rpd6 / Library / Chair1 | 4 | Parent finishing / independent review | [library_chair1](.runtime/model-quality/agent-rolling/library_chair1/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsRaccoonCity3DModels | shisan_rpd6 / Library / High bookshelf | 6 | Parent finishing / independent review | [library_high_bookshelf](.runtime/model-quality/agent-rolling/library_high_bookshelf/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsRaccoonCity3DModels | shisan_rpd6 / Library / Short bookshelf | 6 | Parent finishing / independent review | [library_short_bookshelf](.runtime/model-quality/agent-rolling/library_short_bookshelf/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsRaccoonCity3DModels | shisan_rpd6 / Library / Table1 | 4 | Parent finishing / independent review | [library_table1](.runtime/model-quality/agent-rolling/library_table1/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsRaccoonCity3DModels | shisan_rpd6 / Library / Table2 | 8 | Parent finishing / independent review | [library_table2](.runtime/model-quality/agent-rolling/library_table2/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsRaccoonCity3DModels | shisan_rpd6 / Library / Wall Lamp1 | 4 | Parent finishing / independent review | [library_wall_lamp1](.runtime/model-quality/agent-rolling/library_wall_lamp1/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsRaccoonCity3DModels | shisan_rpd6 / Library / wall painting | 8 | Approved / committed | [library_wall_painting](.runtime/model-quality/agent-rolling/library_wall_painting/REPORT.md) | 5a2e8c3d3f9c436be8bbd3b9df02aba5799c45b0 |
| /root/luna_resume_oil_tank | cjsRaccoonCity3DModels | shisan_rpd6 / Police station / Water dispenser | 2 | Approved / committed | [police_station_water_dispenser](.runtime/model-quality/agent-rolling/police_station_water_dispenser/REPORT.md) | 5267d2d9e619d5eb3fb9fd8496fec72ece7a4338 |
| /root/luna_resume_boiler_chair | cjsRaccoonCity3DModels | shisan_rpd6 / Police station / Tool Box1 | 2 | Parent finishing / independent review | [police_station_toolbox](.runtime/model-quality/agent-rolling/police_station_toolbox/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsRaccoonCity3DModels | shisan_rpd6 / Police station / air-conditioning | 2 | Parent finishing / independent review | [police_station_air_conditioner](.runtime/model-quality/agent-rolling/police_station_air_conditioner/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsRaccoonCity3DModels | shisan_rpd6 / Police station / coat hanger | 1 | Parent finishing / independent review | [police_station_coat_hanger](.runtime/model-quality/agent-rolling/police_station_coat_hanger/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsRaccoonCity3DModels | shisan_rpd6 / Police station / sofa1 | 4 | Parent finishing / independent review | [police_station_sofa](.runtime/model-quality/agent-rolling/police_station_sofa/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsRaccoonCity3DModels | shisan_rpd6 / West District Office / Table1 | 1 | Parent finishing / independent review | [west_office_table](.runtime/model-quality/agent-rolling/west_office_table/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsRaccoonCity3DModels | shisan_rpd6 / West District Office / Boss desk2 | 4 | Parent finishing / independent review | [west_office_boss_desk2](.runtime/model-quality/agent-rolling/west_office_boss_desk2/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsRaccoonCity3DModels | shisan_rpd6 / West District Office / office desk2 | 8 | Parent finishing / independent review | [west_office_desk2](.runtime/model-quality/agent-rolling/west_office_desk2/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsRaccoonCity3DModels | shisan_rpd6 / Director's / Lockers2 | 2 | Parent finishing / independent review | [directors_rpd6_lockers2](.runtime/model-quality/agent-rolling/directors_rpd6_lockers2/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsRaccoonCity3DModels | shisan_rpd6 / Police station / vending machine1 | 4 | Parent finishing / independent review | [police_station_vending1](.runtime/model-quality/agent-rolling/police_station_vending1/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsRaccoonCity3DModels | shisan_rpd6 / West District Office / Cabinet1 | 1 | Approved / committed | [west_office_cabinet1](.runtime/model-quality/agent-rolling/west_office_cabinet1/REPORT.md) | 5267d2d9e619d5eb3fb9fd8496fec72ece7a4338 |
| /root/luna_resume_boiler_chair | cjsRaccoonCity3DModels | shisan_rpd6 / Police station / vending machine2 | 4 | Parent finishing / independent review | [police_station_vending2](.runtime/model-quality/agent-rolling/police_station_vending2/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsRaccoonCity3DModels | shisan_rpd6 / West District Office / Cabinet2 | 1 | Approved / committed | [west_office_cabinet2](.runtime/model-quality/agent-rolling/west_office_cabinet2/REPORT.md) | 5267d2d9e619d5eb3fb9fd8496fec72ece7a4338 |
| /root/luna_resume_friend_table1 | cjsRaccoonCity3DModels | shisan_rpd6 / West District Office / Cabinet3 | 1 | Approved / committed | [west_office_cabinet3](.runtime/model-quality/agent-rolling/west_office_cabinet3/REPORT.md) | 5267d2d9e619d5eb3fb9fd8496fec72ece7a4338 |
| /root/luna_resume_ladder | cjsRaccoonCity3DModels | shisan_rpd6 / West District Office / safe | 4 | Parent finishing / independent review | [west_office_safe](.runtime/model-quality/agent-rolling/west_office_safe/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsRaccoonCity3DModels | shisan_rpd6 / Toilet / cleaning cabinet | 1 | Parent finishing / independent review | [toilet_cleaning_cabinet](.runtime/model-quality/agent-rolling/toilet_cleaning_cabinet/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsRaccoonCity3DModels | shisan_rpd6 / Police station / vending machine3 | 2 | Parent finishing / independent review | [police_station_vending3](.runtime/model-quality/agent-rolling/police_station_vending3/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsRaccoonCity3DModels | shisan_rpd7 / Oxygen cylinder1 | 1 | Parent finishing / independent review | [oxygen_cylinder1](.runtime/model-quality/agent-rolling/oxygen_cylinder1/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsRaccoonCity3DModels | shisan_rpd7 / Oxygen cylinder2 | 1 | Parent finishing / independent review | [oxygen_cylinder2](.runtime/model-quality/agent-rolling/oxygen_cylinder2/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsRaccoonCity3DModels | shisan_rpd7 / Art Room / Crate1 | 4 | Approved / committed | [art_room_crate1](.runtime/model-quality/agent-rolling/art_room_crate1/REPORT.md) | f247fa096faa51a3139fea83dade97409b6a8ce8 |
| /root/luna_resume_friend_table2 | cjsRaccoonCity3DModels | shisan_rpd7 / Art Room / Crate2 | 1 | Approved / committed | [art_room_crate2](.runtime/model-quality/agent-rolling/art_room_crate2/REPORT.md) | f247fa096faa51a3139fea83dade97409b6a8ce8 |
| /root/luna_resume_friend_table1 | cjsRaccoonCity3DModels | shisan_rpd7 / Art Room / Crate3 | 1 | Approved / committed | [art_room_crate3](.runtime/model-quality/agent-rolling/art_room_crate3/REPORT.md) | 8d487787e54258fd1266e1447a0864bdbb56b68d |
| /root/luna_resume_friend_table2 | cjsRaccoonCity3DModels | shisan_rpd7 / Art Room / Crate4 | 1 | Approved / committed | [art_room_crate4](.runtime/model-quality/agent-rolling/art_room_crate4/REPORT.md) | d4e230286a68428d6b397233a564835e0a4dc7d3 |
| /root/luna_resume_sundries1 | cjsRaccoonCity3DModels | shisan_rpd7 / Art Room / Crate5 | 2 | Approved / committed | [art_room_crate5](.runtime/model-quality/agent-rolling/art_room_crate5/REPORT.md) | cb39ba9f7403c6c0a070e85200eb371bf1998d3a |
| /root/luna_resume_office_desk | cjsRaccoonCity3DModels | shisan_rpd7 / Art Room / Cabinet | 2 | Parent finishing / independent review | [art_room_cabinet](.runtime/model-quality/agent-rolling/art_room_cabinet/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsRaccoonCity3DModels | shisan_rpd7 / Art Room / Platform | 1 | Parent finishing / independent review | [art_room_platform](.runtime/model-quality/agent-rolling/art_room_platform/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsRaccoonCity3DModels | shisan_rpd7 / Art Room / photo1 | 1 | Approved / committed | [art_room_photo1](.runtime/model-quality/agent-rolling/art_room_photo1/REPORT.md) | 1a30353c926da5ec7cd12d8aba114ee771f93a03 |
| /root/luna_resume_friend_table2 | cjsRaccoonCity3DModels | shisan_rpd7 / East District Office / office desk3 | 8 | Parent finishing / independent review | [east_office_desk3](.runtime/model-quality/agent-rolling/east_office_desk3/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsRaccoonCity3DModels | shisan_rpd7 / Art Room / sculpture1 | 4 | Parent finishing / independent review | [art_room_sculpture1](.runtime/model-quality/agent-rolling/art_room_sculpture1/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsRaccoonCity3DModels | shisan_rpd7 / Art Room / photo2 | 1 | Approved / committed | [art_room_photo2](.runtime/model-quality/agent-rolling/art_room_photo2/REPORT.md) | 1a30353c926da5ec7cd12d8aba114ee771f93a03 |
| /root/luna_resume_boiler_chair | cjsRaccoonCity3DModels | shisan_rpd7 / East District Office / Bookshelf1 | 2 | Parent finishing / independent review | [east_office_bookshelf1](.runtime/model-quality/agent-rolling/east_office_bookshelf1/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsRaccoonCity3DModels | shisan_rpd7 / Art Room / sculpture2 | 2 | Parent finishing / independent review | [art_room_sculpture2](.runtime/model-quality/agent-rolling/art_room_sculpture2/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsRaccoonCity3DModels | shisan_rpd7 / Art Room / photo3 | 1 | Approved / committed | [art_room_photo3](.runtime/model-quality/agent-rolling/art_room_photo3/REPORT.md) | 1a30353c926da5ec7cd12d8aba114ee771f93a03 |
| /root/luna_resume_friend_table1 | cjsRaccoonCity3DModels | shisan_rpd7 / East District Office / Floor Lamp1 | 1 | Parent finishing / independent review | [east_office_floor_lamp1](.runtime/model-quality/agent-rolling/east_office_floor_lamp1/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsRaccoonCity3DModels | shisan_rpd7 / East District Office / printer | 1 | Approved / committed | [east_office_printer](.runtime/model-quality/agent-rolling/east_office_printer/REPORT.md) | ab9214c04677ac6930258054f688d62d50655cc1 |
| /root/luna_resume_sundries1 | cjsRaccoonCity3DModels | shisan_rpd7 / Art Room / sculpture3 | 1 | Parent finishing / independent review | [art_room_sculpture3](.runtime/model-quality/agent-rolling/art_room_sculpture3/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsRaccoonCity3DModels | shisan_rpd7 / Garage / Voltageconverter | 6 | Parent finishing / independent review | [garage_voltage_converter](.runtime/model-quality/agent-rolling/garage_voltage_converter/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsRaccoonCity3DModels | shisan_rpd7 / East District Office / Lockers2 | 1 | Approved / committed | [east_office_lockers2](.runtime/model-quality/agent-rolling/east_office_lockers2/REPORT.md) | 0366a37fe77c0aabd89d1423bcacc18d5c745971 |
| /root/luna_resume_office_desk | cjsRaccoonCity3DModels | shisan_rpd7 / Art Room / sculpture4 | 1 | Parent finishing / independent review | [art_room_sculpture4](.runtime/model-quality/agent-rolling/art_room_sculpture4/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsRaccoonCity3DModels | shisan_rpd7 / Garage / Door opener | 2 | Parent finishing / independent review | [garage_door_opener](.runtime/model-quality/agent-rolling/garage_door_opener/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsRaccoonCity3DModels | shisan_rpd7 / Trash bag1 | 1 | Parent finishing / independent review | [trash_bag1](.runtime/model-quality/agent-rolling/trash_bag1/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsRaccoonCity3DModels | shisan_rpd7 / Police / Roadblocks | 4 | Parent finishing / independent review | [police_roadblocks](.runtime/model-quality/agent-rolling/police_roadblocks/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsRaccoonCity3DModels | shisan_rpd7 / back room / Boss table | 4 | Parent finishing / independent review | [back_room_boss_table](.runtime/model-quality/agent-rolling/back_room_boss_table/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsRaccoonCity3DModels | shisan_rpd7 / back room / Bookshelf1 | 2 | Parent finishing / independent review | [back_room_bookshelf1](.runtime/model-quality/agent-rolling/back_room_bookshelf1/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsRaccoonCity3DModels | shisan_rpd7 / Garage / oil tank | 1 | Parent finishing / independent review | [garage_oil_tank](.runtime/model-quality/agent-rolling/garage_oil_tank/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsRaccoonCity3DModels | shisan_rpd7 / back room / Small bookshelf | 1 | Parent finishing / independent review | [back_room_small_bookshelf](.runtime/model-quality/agent-rolling/back_room_small_bookshelf/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsRaccoonCity3DModels | shisan_rpd7 / Trash bag2 | 1 | Parent finishing / independent review | [trash_bag2](.runtime/model-quality/agent-rolling/trash_bag2/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsRaccoonCity3DModels | shisan_rpd7 / back room / Display cabinet | 1 | Parent finishing / independent review | [back_room_display_cabinet](.runtime/model-quality/agent-rolling/back_room_display_cabinet/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsRaccoonCity3DModels | shisan_rpd7 / back room / Cabinet1 | 1 | Parent finishing / independent review | [back_room_cabinet1](.runtime/model-quality/agent-rolling/back_room_cabinet1/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsRaccoonCity3DModels | shisan_rpd7 / back room / Cabinet2 | 2 | Parent finishing / independent review | [back_room_cabinet2](.runtime/model-quality/agent-rolling/back_room_cabinet2/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsRaccoonCity3DModels | shisan_rpd7 / back room / Platform | 1 | Parent finishing / independent review | [back_room_platform](.runtime/model-quality/agent-rolling/back_room_platform/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsRaccoonCity3DModels | shisan_rpd7 / back room / flowerpot1 | 1 | Parent finishing / independent review | [back_room_flowerpot1](.runtime/model-quality/agent-rolling/back_room_flowerpot1/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsRaccoonCity3DModels | shisan_rpd7 / back room / flowerpot2 | 1 | Parent finishing / independent review | [back_room_flowerpot2](.runtime/model-quality/agent-rolling/back_room_flowerpot2/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsRaccoonCity3DModels | shisan_rpd7 / back room / sculpture1 | 1 | Parent finishing / independent review | [back_room_sculpture1](.runtime/model-quality/agent-rolling/back_room_sculpture1/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsRaccoonCity3DModels | shisan_rpd7 / back room / sculpture2 | 1 | Parent finishing / independent review | [back_room_sculpture2](.runtime/model-quality/agent-rolling/back_room_sculpture2/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsRaccoonCity3DModels | shisan_resident / Bucket | 1 | Approved / committed | [resident_bucket](.runtime/model-quality/agent-rolling/resident_bucket/REPORT.md) | ff8f4f2b61246cc347cabf23a3f27f48337eda51 |
| /root/luna_resume_oil_tank | cjsRaccoonCity3DModels | shisan_resident / Owl | 1 | Parent finishing / independent review | [resident_owl](.runtime/model-quality/agent-rolling/resident_owl/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsRaccoonCity3DModels | shisan_resident / Sign / Moreau's Clinic | 2 | Approved / committed | [resident_clinic_sign](.runtime/model-quality/agent-rolling/resident_clinic_sign/REPORT.md) | 975d2d214d63ae4cfc28fd105420643d5931e4be |
| /root/luna_resume_ladder | cjsRaccoonCity3DModels | shisan_resident / Sign / Gatehouse | 2 | Parent finishing / independent review | [resident_gatehouse_sign](.runtime/model-quality/agent-rolling/resident_gatehouse_sign/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsRaccoonCity3DModels | shisan_resident / Sign / RaccoonCity | 4 | Approved / committed | [resident_raccoon_city_sign](.runtime/model-quality/agent-rolling/resident_raccoon_city_sign/REPORT.md) | 527615ee0c21177bb1918da9815918af0ad72819 |
| /root/luna_resume_office_desk | cjsRaccoonCity3DModels | shisan_resident / Resident Evil / Knife Shelf | 4 | Parent finishing / independent review | [resident_knife_shelf](.runtime/model-quality/agent-rolling/resident_knife_shelf/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsRaccoonCity3DModels | shisan_resident / Resident Evil / Scarecrow | 4 | Parent finishing / independent review | [resident_scarecrow](.runtime/model-quality/agent-rolling/resident_scarecrow/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsRaccoonCity3DModels | shisan_resident / Resident Evil / Cage | 4 | Parent finishing / independent review | [resident_cage](.runtime/model-quality/agent-rolling/resident_cage/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsRaccoonCity3DModels | shisan_rpd2 / Medical screen | 2 | Parent finishing / independent review | [medical_screen](.runtime/model-quality/agent-rolling/medical_screen/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsRaccoonCity3DModels | shisan_resident / Shroud1 | 1 | Parent finishing / independent review | [resident_shroud1](.runtime/model-quality/agent-rolling/resident_shroud1/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsRaccoonCity3DModels | shisan_rpd2 / Weapon / Box | 2 | Parent finishing / independent review | [weapon_box](.runtime/model-quality/agent-rolling/weapon_box/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsRaccoonCity3DModels | shisan_rpd2 / Hall / Table1 | 2 | Parent finishing / independent review | [hall_table1](.runtime/model-quality/agent-rolling/hall_table1/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsRaccoonCity3DModels | shisan_resident / Resident Evil / Ship | 6 | Parent finishing / independent review | [resident_ship](.runtime/model-quality/agent-rolling/resident_ship/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsRaccoonCity3DModels | shisan_rpd / Raccoon City / RPD sign | 4 | Parent finishing / independent review | [rpd_city_sign](.runtime/model-quality/agent-rolling/rpd_city_sign/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsRaccoonCity3DModels | shisan_resident / Skeleton1 | 2 | Parent finishing / independent review | [resident_skeleton1](.runtime/model-quality/agent-rolling/resident_skeleton1/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsRaccoonCity3DModels | shisan_rpd2 / Military / GunLocker3 | 2 | Parent finishing / independent review | [military_gun_locker3](.runtime/model-quality/agent-rolling/military_gun_locker3/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsRaccoonCity3DModels | shisan_rpd / RPD Flag | 2 | Parent finishing / independent review | [rpd_flag](.runtime/model-quality/agent-rolling/rpd_flag/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsRaccoonCity3DModels | shisan_resident / Skeleton2 | 2 | Parent finishing / independent review | [resident_skeleton2](.runtime/model-quality/agent-rolling/resident_skeleton2/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsRaccoonCity3DModels | shisan_rpd2 / Badge / Box | 4 | Parent finishing / independent review | [badge_box](.runtime/model-quality/agent-rolling/badge_box/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsRaccoonCity3DModels | shisan_rpd / USA Flag | 2 | Parent finishing / independent review | [usa_flag](.runtime/model-quality/agent-rolling/usa_flag/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsRaccoonCity3DModels | shisan_rpd2 / Hall table2 | 1 | Parent finishing / independent review | [hall_table2](.runtime/model-quality/agent-rolling/hall_table2/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsRaccoonCity3DModels | shisan_rpd / RPD Flag2 | 1 | Parent finishing / independent review | [rpd_flag2](.runtime/model-quality/agent-rolling/rpd_flag2/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsRaccoonCity3DModels | shisan_rpd2 / RPD / police badge | 4 | Approved / committed | [rpd_police_badge](.runtime/model-quality/agent-rolling/rpd_police_badge/REPORT.md) | 8c4de587bdae9615a9e16eb5da902b97e10a418c |
| /root/luna_resume_oil_tank | cjsRaccoonCity3DModels | shisan_wasteland / Rock1 | 1 | Parent finishing / independent review | [wasteland_rock1](.runtime/model-quality/agent-rolling/wasteland_rock1/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsRaccoonCity3DModels | shisan_wasteland / Metal / Tool table2 | 4 | Parent finishing / independent review | [wasteland_metal_tool_table2](.runtime/model-quality/agent-rolling/wasteland_metal_tool_table2/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsRaccoonCity3DModels | shisan_rpd2 / RPD Flag3 | 1 | Parent finishing / independent review | [rpd_flag3](.runtime/model-quality/agent-rolling/rpd_flag3/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsRaccoonCity3DModels | shisan_rpd / USA Flag2 | 1 | Parent finishing / independent review | [usa_flag2](.runtime/model-quality/agent-rolling/usa_flag2/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsRaccoonCity3DModels | shisan_wasteland / Rock2 | 1 | Parent finishing / independent review | [wasteland_rock2](.runtime/model-quality/agent-rolling/wasteland_rock2/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsRaccoonCity3DModels | shisan_wasteland / Stone Column | 1 | Parent finishing / independent review | [wasteland_stone_column](.runtime/model-quality/agent-rolling/wasteland_stone_column/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsRaccoonCity3DModels | shisan_wasteland / Rock3 | 1 | Parent finishing / independent review | [wasteland_rock3](.runtime/model-quality/agent-rolling/wasteland_rock3/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsRaccoonCity3DModels | shisan_wasteland / Rock4 | 1 | Parent finishing / independent review | [wasteland_rock4](.runtime/model-quality/agent-rolling/wasteland_rock4/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsRaccoonCity3DModels | shisan_wasteland / Refueling / Pump | 4 | Parent finishing / independent review | [wasteland_refueling_pump](.runtime/model-quality/agent-rolling/wasteland_refueling_pump/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsRaccoonCity3DModels | shisan_rpd / Raccoon City / RPD sign2 | 2 | Parent finishing / independent review | [rpd_city_sign2](.runtime/model-quality/agent-rolling/rpd_city_sign2/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsRaccoonCity3DModels | shisan_rpd2 / USA Flag3 | 1 | Parent finishing / independent review | [usa_flag3](.runtime/model-quality/agent-rolling/usa_flag3/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsRaccoonCity3DModels | shisan_wasteland / Rock5 | 1 | Approved / committed | [wasteland_rock5](.runtime/model-quality/agent-rolling/wasteland_rock5/REPORT.md) | 4df0ea820dd0567684d702a27fd1e1f1fb457330 |
| /root/luna_resume_boiler_chair | cjsRaccoonCity3DModels | shisan_rpd3 / Police / Decoration5 | 4 | Parent finishing / independent review | [police_decoration5](.runtime/model-quality/agent-rolling/police_decoration5/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsRaccoonCity3DModels | shisan_wasteland / Board / Pile | 2 | Parent finishing / independent review | [wasteland_board_pile](.runtime/model-quality/agent-rolling/wasteland_board_pile/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsRaccoonCity3DModels | shisan_wasteland / Discard / Bench | 4 | Parent finishing / independent review | [wasteland_discard_bench](.runtime/model-quality/agent-rolling/wasteland_discard_bench/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsRaccoonCity3DModels | shisan_wasteland / Prison / Torch | 4 | Parent finishing / independent review | [wasteland_prison_torch](.runtime/model-quality/agent-rolling/wasteland_prison_torch/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsRaccoonCity3DModels | shisan_wasteland / Rock6 | 1 | Approved / committed | [wasteland_rock6](.runtime/model-quality/agent-rolling/wasteland_rock6/REPORT.md) | 4df0ea820dd0567684d702a27fd1e1f1fb457330 |
| /root/luna_resume_friend_table1 | cjsRaccoonCity3DModels | shisan_wasteland / Discard / Obstacle1 | 8 | Parent finishing / independent review | [wasteland_discard_obstacle1](.runtime/model-quality/agent-rolling/wasteland_discard_obstacle1/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsRaccoonCity3DModels | shisan_wasteland / Wire Mesh / Barbed1 | 2 | Parent finishing / independent review | [wasteland_wire_mesh_barbed1](.runtime/model-quality/agent-rolling/wasteland_wire_mesh_barbed1/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsRaccoonCity3DModels | shisan_wasteland / Wire Mesh / Barbed2 | 2 | Parent finishing / independent review | [wasteland_wire_mesh_barbed2](.runtime/model-quality/agent-rolling/wasteland_wire_mesh_barbed2/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsRaccoonCity3DModels | shisan_wasteland / Wire Mesh / Barbed Corner | 1 | Parent finishing / independent review | [wasteland_wire_mesh_corner](.runtime/model-quality/agent-rolling/wasteland_wire_mesh_corner/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsRaccoonCity3DModels | shisan_wasteland / Discard / Obstacle2 | 8 | Parent finishing / independent review | [wasteland_discard_obstacle2](.runtime/model-quality/agent-rolling/wasteland_discard_obstacle2/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsRaccoonCity3DModels | shisan_wasteland / Interrogation / Chair1 | 2 | Parent finishing / independent review | [wasteland_interrogation_chair1](.runtime/model-quality/agent-rolling/wasteland_interrogation_chair1/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsRaccoonCity3DModels | shisan_wasteland / Wire Mesh / Barbed Pillar | 1 | Parent finishing / independent review | [wasteland_barbed_pillar](.runtime/model-quality/agent-rolling/wasteland_barbed_pillar/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsRaccoonCity3DModels | shisan_wasteland / Discard / Tire1 | 2 | Parent finishing / independent review | [wasteland_discard_tire1](.runtime/model-quality/agent-rolling/wasteland_discard_tire1/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsRaccoonCity3DModels | shisan_wasteland / Anti Theft Wall / Barbed | 4 | Parent finishing / independent review | [wasteland_anti_theft_wall](.runtime/model-quality/agent-rolling/wasteland_anti_theft_wall/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsRaccoonCity3DModels | shisan_wasteland / Gravel / Basin | 2 | Parent finishing / independent review | [wasteland_gravel_basin](.runtime/model-quality/agent-rolling/wasteland_gravel_basin/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsRaccoonCity3DModels | shisan_wasteland / Discard / Obstacle3 | 8 | Parent finishing / independent review | [wasteland_discard_obstacle3](.runtime/model-quality/agent-rolling/wasteland_discard_obstacle3/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsRaccoonCity3DModels | shisan_wasteland / Discard / Obstacle4 | 4 | Parent finishing / independent review | [wasteland_discard_obstacle4](.runtime/model-quality/agent-rolling/wasteland_discard_obstacle4/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsRaccoonCity3DModels | shisan_wasteland / Discard / Obstacle5 | 4 | Parent finishing / independent review | [wasteland_discard_obstacle5](.runtime/model-quality/agent-rolling/wasteland_discard_obstacle5/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsRaccoonCity3DModels | shisan_wasteland / Discard / Obstacle6 | 4 | Parent finishing / independent review | [wasteland_discard_obstacle6](.runtime/model-quality/agent-rolling/wasteland_discard_obstacle6/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsRaccoonCity3DModels | shisan_wasteland / Discard / Obstacle7 | 6 | Parent finishing / independent review | [wasteland_discard_obstacle7](.runtime/model-quality/agent-rolling/wasteland_discard_obstacle7/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsRaccoonCity3DModels | shisan_wasteland / Display / Armor | 2 | Parent finishing / independent review | [wasteland_display_armor](.runtime/model-quality/agent-rolling/wasteland_display_armor/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsRaccoonCity3DModels | shisan_poster / Solar Energy / Sign1 | 3 | Approved / committed | [solar_energy_sign1](.runtime/model-quality/agent-rolling/solar_energy_sign1/REPORT.md) | a78e2c46fa5feb3049329096019ba89586d61848 |
| /root/luna_resume_ladder | cjsRaccoonCity3DModels | shisan_poster / Solar Energy / Sign2 | 3 | Approved / committed | [solar_energy_sign2](.runtime/model-quality/agent-rolling/solar_energy_sign2/REPORT.md) | a78e2c46fa5feb3049329096019ba89586d61848 |
| /root/luna_resume_oil_tank | cjsRaccoonCity3DModels | shisan_poster / God / XianBei | 2 | Approved / committed | [god_xianbei](.runtime/model-quality/agent-rolling/god_xianbei/REPORT.md) | 38fe6f7a20398f77f1532c363cccfdaa06614fb5 |
| /root/luna_resume_office_desk | cjsRaccoonCity3DModels | shisan_poster / God / YiYanDingZhen | 2 | Approved / committed | [god_yiyan_dingzhen](.runtime/model-quality/agent-rolling/god_yiyan_dingzhen/REPORT.md) | 88990abc02201a02a3af8c4e03bd6c47631dcb19 |
| /root/luna_resume_friend_table2 | cjsRaccoonCity3DModels | shisan_poster / God / AMiNuoSi | 2 | Approved / committed | [god_aminuosi](.runtime/model-quality/agent-rolling/god_aminuosi/REPORT.md) | 88990abc02201a02a3af8c4e03bd6c47631dcb19 |
| /root/luna_resume_oil_tank | cjsRaccoonCity3DModels | shisan_resident / Skeleton3 | 1 | Parent finishing / independent review | [resident_skeleton3](.runtime/model-quality/agent-rolling/resident_skeleton3/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsRaccoonCity3DModels | shisan_resident / Leon Scott Kennedy1 | 1 | Parent finishing / independent review | [resident_leon1](.runtime/model-quality/agent-rolling/resident_leon1/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsRaccoonCity3DModels | shisan_resident / Jill Valentine1 | 1 | Parent finishing / independent review | [resident_jill1](.runtime/model-quality/agent-rolling/resident_jill1/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsRaccoonCity3DModels | shisan_resident / Leon Scott Kennedy2 | 1 | Parent finishing / independent review | [resident_leon2](.runtime/model-quality/agent-rolling/resident_leon2/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsRaccoonCity3DModels | shisan_resident / Ada Wong1 | 1 | Parent finishing / independent review | [resident_ada1](.runtime/model-quality/agent-rolling/resident_ada1/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsRaccoonCity3DModels | shisan_resident / Claire Redfield1 | 1 | Parent finishing / independent review | [resident_claire1](.runtime/model-quality/agent-rolling/resident_claire1/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsRaccoonCity3DModels | shisan_resident / Ada Wong2 | 1 | Parent finishing / independent review | [resident_ada2](.runtime/model-quality/agent-rolling/resident_ada2/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsRaccoonCity3DModels | shisan_resident / Ashley Graham1 | 1 | Parent finishing / independent review | [resident_ashley1](.runtime/model-quality/agent-rolling/resident_ashley1/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsRaccoonCity3DModels | shisan_resident / Ashley Graham2 | 1 | Parent finishing / independent review | [resident_ashley2](.runtime/model-quality/agent-rolling/resident_ashley2/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsRaccoonCity3DModels | shisan_resident / Tifa Lockhart1 | 1 | Parent finishing / independent review | [resident_tifa1](.runtime/model-quality/agent-rolling/resident_tifa1/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsRaccoonCity3DModels | shisan_resident / Lady Dimitrescu1 | 1 | Parent finishing / independent review | [resident_dimitrescu1](.runtime/model-quality/agent-rolling/resident_dimitrescu1/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsRaccoonCity3DModels | shisan_resident / Lady Dimitrescu2 | 1 | Parent finishing / independent review | [resident_dimitrescu2](.runtime/model-quality/agent-rolling/resident_dimitrescu2/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsRaccoonCity3DModels | shisan_resident / Tyrant1 | 1 | Parent finishing / independent review | [resident_tyrant1](.runtime/model-quality/agent-rolling/resident_tyrant1/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsRaccoonCity3DModels | shisan_resident / Hang / Corpse1 | 2 | Parent finishing / independent review | [resident_hanging_corpse](.runtime/model-quality/agent-rolling/resident_hanging_corpse/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsRaccoonCity3DModels | shisan_furniture_5 / Bar / Yor Forger | 4 | Parent finishing / independent review | [bar_yor_forger](.runtime/model-quality/agent-rolling/bar_yor_forger/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsErikasTiles3DModels | furniture_seating_indoor_erika_03 / Black Folding / Chair | 4 | Approved / committed | [erikas_black_folding_chair](.runtime/model-quality/agent-rolling/erikas_black_folding_chair/REPORT.md) | 0aea7ea6839065a421b0d56ab36059925602afbf |
| /root/luna_resume_friend_table2 | cjsErikasTiles3DModels | furniture_seating_indoor_erika_03 / Grey Folding / Chair | 4 | Approved / committed | [erikas_grey_folding_chair](.runtime/model-quality/agent-rolling/erikas_grey_folding_chair/REPORT.md) | 0aea7ea6839065a421b0d56ab36059925602afbf |
| /root/luna_resume_boiler_table | cjsErikasTiles3DModels | furniture_shelving_erika_01 / Dark / Shelves | 4 | Approved / committed | [erikas_dark_shelves](.runtime/model-quality/agent-rolling/erikas_dark_shelves/REPORT.md) | d7f91d667eeeeb7123bbc45881d36cb14afe7e4e |
| /root/luna_resume_ladder | cjsErikasTiles3DModels | furniture_shelving_erika_01 / White / Shelves | 4 | Approved / committed | [erikas_white_shelves](.runtime/model-quality/agent-rolling/erikas_white_shelves/REPORT.md) | 8034e699177a4d03f7a9cc5d6ed5b9150cf68bae |
| /root/luna_resume_boiler_chair | cjsErikasTiles3DModels | furniture_shelving_erika_01 / Oak / Medium Shelves | 4 | Approved / committed | [erikas_oak_medium_shelves](.runtime/model-quality/agent-rolling/erikas_oak_medium_shelves/REPORT.md) | 39d28c54b7dfaa6c521cebfe4c063bec49bb4879 |
| /root/luna_resume_office_desk | cjsErikasTiles3DModels | trash_erika_01 / Trash | 56 | Approved / committed | [erikas_trash](.runtime/model-quality/agent-rolling/erikas_trash/REPORT.md) | 739177dfc0167a820e6a761cca91349b13f4cd40 |
| /root/luna_resume_boiler_table | cjsPertsPartyTiles3DModels | pert_cyberdrive_systems_1 / Barrel | 4 | Parent finishing / independent review | [perts_barrels](.runtime/model-quality/agent-rolling/perts_barrels/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsPertsPartyTiles3DModels | pert_re-phoenix_5 / Barricade / Stacked Desk | 2 | Parent finishing / independent review | [perts_stacked_desks](.runtime/model-quality/agent-rolling/perts_stacked_desks/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsPertsPartyTiles3DModels | pert_gross_stuff_01 / Body Bag / Garbage | 4 | Parent finishing / independent review | [perts_body_bags](.runtime/model-quality/agent-rolling/perts_body_bags/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsPertsPartyTiles3DModels | pert_gross_stuff_01 / Containment Bag / Biohazard | 4 | Parent finishing / independent review | [perts_containment_bags](.runtime/model-quality/agent-rolling/perts_containment_bags/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsPertsPartyTiles3DModels | pert_gross_stuff_01 / Wrapped Corpse / Sheet | 4 | Parent finishing / independent review | [perts_wrapped_sheet](.runtime/model-quality/agent-rolling/perts_wrapped_sheet/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsPertsPartyTiles3DModels | pert_halloween_02 / Ghost / Lloyd | 1 | Parent finishing / independent review | [perts_ghost_lloyd](.runtime/model-quality/agent-rolling/perts_ghost_lloyd/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsPertsPartyTiles3DModels | pert_halloween_02 / Skeleton / Abe | 2 | Parent finishing / independent review | [perts_skeleton_abe](.runtime/model-quality/agent-rolling/perts_skeleton_abe/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsPertsPartyTiles3DModels | pert_halloween_02 / Meat-man | 1 | Parent finishing / independent review | [perts_meat_man](.runtime/model-quality/agent-rolling/perts_meat_man/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsCathayaValley3DModels | cathaya_furniture_01 / Caution / sign | 1 | Parent finishing / independent review | [cathaya_caution_sign](.runtime/model-quality/agent-rolling/cathaya_caution_sign/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsCathayaValley3DModels | cathaya_furniture_01 / Groceries / box1 | 2 | Approved / committed | [cathaya_groceries_box1](.runtime/model-quality/agent-rolling/cathaya_groceries_box1/REPORT.md) | b332936913092bd62fdb9f0a1fd7184ed3ad5071 |
| /root/luna_resume_boiler_table | cjsCathayaValley3DModels | cathaya_furniture_01 / Goods / Shelves1 | 6 | Parent finishing / independent review | [cathaya_goods_shelves1](.runtime/model-quality/agent-rolling/cathaya_goods_shelves1/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsCathayaValley3DModels | cathaya_furniture_01 / Groceries / box2 | 2 | Approved / committed | [cathaya_groceries_box2](.runtime/model-quality/agent-rolling/cathaya_groceries_box2/REPORT.md) | b332936913092bd62fdb9f0a1fd7184ed3ad5071 |
| /root/luna_resume_sundries1 | cjsCathayaValley3DModels | cathaya_furniture_01 / Gunstore / locker | 4 | Parent finishing / independent review | [cathaya_gunstore_locker](.runtime/model-quality/agent-rolling/cathaya_gunstore_locker/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsCathayaValley3DModels | cathaya_furniture_01 / Double / knifes | 2 | Parent finishing / independent review | [cathaya_double_knives](.runtime/model-quality/agent-rolling/cathaya_double_knives/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsCathayaValley3DModels | cathaya_furniture_01 / Gun / Shelves1 | 4 | Parent finishing / independent review | [cathaya_gun_shelves1](.runtime/model-quality/agent-rolling/cathaya_gun_shelves1/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsCathayaValley3DModels | cathaya_furniture_01 / Gun / Shelves2 | 4 | Parent finishing / independent review | [cathaya_gun_shelves2](.runtime/model-quality/agent-rolling/cathaya_gun_shelves2/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsCathayaValley3DModels | cathaya_furniture_01 / Gun / Shelves3 | 4 | Parent finishing / independent review | [cathaya_gun_shelves3](.runtime/model-quality/agent-rolling/cathaya_gun_shelves3/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsCathayaValley3DModels | cathaya_furniture_01 / Gun / Shelves4 | 4 | Parent finishing / independent review | [cathaya_gun_shelves4](.runtime/model-quality/agent-rolling/cathaya_gun_shelves4/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsCathayaValley3DModels | cathaya_furniture_01 / Car obstruction / device1 | 4 | Parent finishing / independent review | [cathaya_car_obstruction](.runtime/model-quality/agent-rolling/cathaya_car_obstruction/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsCathayaValley3DModels | cathaya_furniture_01 / Hazardous / Bin | 4 | Approved / committed | [cathaya_hazardous_bin](.runtime/model-quality/agent-rolling/cathaya_hazardous_bin/REPORT.md) | e76720b0f84d067770bcaf3398d92dd6b45a9a4d |
| /root/luna_resume_friend_table2 | cjsCathayaValley3DModels | cathaya_furniture_01 / Kitchenwaste / Bin | 4 | Approved / committed | [cathaya_kitchenwaste_bin](.runtime/model-quality/agent-rolling/cathaya_kitchenwaste_bin/REPORT.md) | e76720b0f84d067770bcaf3398d92dd6b45a9a4d |
| /root/luna_resume_boiler_chair | cjsCathayaValley3DModels | cathaya_furniture_01 / Recyclable / Bin | 4 | Approved / committed | [cathaya_recyclable_bin](.runtime/model-quality/agent-rolling/cathaya_recyclable_bin/REPORT.md) | e76720b0f84d067770bcaf3398d92dd6b45a9a4d |
| /root/luna_resume_unicorn | cjsCathayaValley3DModels | cathaya_furniture_01 / Otherwaste / Bin | 4 | Approved / committed | [cathaya_otherwaste_bin](.runtime/model-quality/agent-rolling/cathaya_otherwaste_bin/REPORT.md) | e76720b0f84d067770bcaf3398d92dd6b45a9a4d |
| /root/luna_resume_ladder | cjsCathayaValley3DModels | cathaya_furniture_01 / Radioactive / Barrel | 2 | Approved / committed | [cathaya_radioactive_barrel](.runtime/model-quality/agent-rolling/cathaya_radioactive_barrel/REPORT.md) | 289c816ac431f382b2e32ebac87bff1daba28bf2 |
| /root/luna_resume_friend_table1 | cjsCathayaValley3DModels | cathaya_furniture_01 / umbrella / bucket | 2 | Approved / committed | [cathaya_umbrella_bucket](.runtime/model-quality/agent-rolling/cathaya_umbrella_bucket/REPORT.md) | cf74e1014c538e0b668b205085c1c5b5fa2bce56 |
| /root/luna_resume_sundries1 | cjsCathayaValley3DModels | cathaya_furniture_01 / Military / crate1 | 2 | Approved / committed | [cathaya_military_crate1](.runtime/model-quality/agent-rolling/cathaya_military_crate1/REPORT.md) | 20c9e777d19e425e600a509099f1a5bd21a8fc78 |
| /root/luna_resume_boiler_chair | cjsCathayaValley3DModels | cathaya_furniture_01 / Military / goods | 2 | Parent finishing / independent review | [cathaya_military_goods](.runtime/model-quality/agent-rolling/cathaya_military_goods/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsCathayaValley3DModels | cathaya_furniture_01 / Well / 1 | 2 | Parent finishing / independent review | [cathaya_well1](.runtime/model-quality/agent-rolling/cathaya_well1/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsCathayaValley3DModels | cathaya_furniture_01 / Strange / Fridge | 2 | Parent finishing / independent review | [cathaya_strange_fridge](.runtime/model-quality/agent-rolling/cathaya_strange_fridge/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsCathayaValley3DModels | cathaya_furniture_01 / Warning / Block1 | 2 | Parent finishing / independent review | [cathaya_warning_block1](.runtime/model-quality/agent-rolling/cathaya_warning_block1/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsCathayaValley3DModels | cathaya_furniture_01 / Small / crate | 2 | Parent finishing / independent review | [cathaya_small_crate](.runtime/model-quality/agent-rolling/cathaya_small_crate/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsCathayaValley3DModels | cathaya_furniture_01 / Wooden / box | 2 | Parent finishing / independent review | [cathaya_wooden_box](.runtime/model-quality/agent-rolling/cathaya_wooden_box/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsCathayaValley3DModels | cathaya_furniture_04 / Kitchen / Shelves | 4 | Parent finishing / independent review | [cathaya_kitchen_shelves](.runtime/model-quality/agent-rolling/cathaya_kitchen_shelves/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsCathayaValley3DModels | cathaya_furniture_04 / Chemical / Shelves | 4 | Parent finishing / independent review | [cathaya_chemical_shelves](.runtime/model-quality/agent-rolling/cathaya_chemical_shelves/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsCathayaValley3DModels | cathaya_furniture_04 / Office / Shelves | 4 | Parent finishing / independent review | [cathaya_office_shelves](.runtime/model-quality/agent-rolling/cathaya_office_shelves/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsCathayaValley3DModels | cathaya_furniture_04 / Artistic / Shelves | 4 | Parent finishing / independent review | [cathaya_artistic_shelves](.runtime/model-quality/agent-rolling/cathaya_artistic_shelves/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsCathayaValley3DModels | cathaya_furniture_04 / Garden / Shelves | 4 | Parent finishing / independent review | [cathaya_garden_shelves](.runtime/model-quality/agent-rolling/cathaya_garden_shelves/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsCathayaValley3DModels | cathaya_furniture_04 / Clothing / Shelves | 4 | Parent finishing / independent review | [cathaya_clothing_shelves](.runtime/model-quality/agent-rolling/cathaya_clothing_shelves/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsCathayaValley3DModels | cathaya_furniture_01 / Helicopter / model | 4 | Parent finishing / independent review | [cathaya_helicopter_model](.runtime/model-quality/agent-rolling/cathaya_helicopter_model/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsCathayaValley3DModels | cathaya_furniture_01 / Radioactive / Sign | 2 | Parent finishing / independent review | [cathaya_radioactive_sign](.runtime/model-quality/agent-rolling/cathaya_radioactive_sign/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsCathayaValley3DModels | cathaya_furniture_01 / Nail / pile | 2 | Parent finishing / independent review | [cathaya_nail_pile](.runtime/model-quality/agent-rolling/cathaya_nail_pile/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsCathayaValley3DModels | cathaya_furniture_01 / Gunstore / paper | 2 | Parent finishing / independent review | [cathaya_gunstore_paper](.runtime/model-quality/agent-rolling/cathaya_gunstore_paper/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsCathayaValley3DModels | cathaya_furniture_03 / Bloodly / bathtub | 4 | Parent finishing / independent review | [cathaya_bloody_bathtub](.runtime/model-quality/agent-rolling/cathaya_bloody_bathtub/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsCathayaValley3DModels | cathaya_furniture_03 / Body / bag | 4 | Parent finishing / independent review | [cathaya_body_bag](.runtime/model-quality/agent-rolling/cathaya_body_bag/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsCathayaValley3DModels | cathaya_furniture_03 / Bloodly / toilet1 | 2 | Parent finishing / independent review | [cathaya_bloody_toilet1](.runtime/model-quality/agent-rolling/cathaya_bloody_toilet1/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsCathayaValley3DModels | cathaya_furniture_03 / Bloodly / toilet2 | 2 | Parent finishing / independent review | [cathaya_bloody_toilet2](.runtime/model-quality/agent-rolling/cathaya_bloody_toilet2/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsCathayaValley3DModels | cathaya_furniture_03 / skulls / 1 | 2 | Parent finishing / independent review | [cathaya_skulls1](.runtime/model-quality/agent-rolling/cathaya_skulls1/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsCathayaValley3DModels | cathaya_furniture_03 / skulls / 2 | 2 | Parent finishing / independent review | [cathaya_skulls2](.runtime/model-quality/agent-rolling/cathaya_skulls2/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsCathayaValley3DModels | cathaya_furniture_03 / command / block | 2 | Parent finishing / independent review | [cathaya_command_block](.runtime/model-quality/agent-rolling/cathaya_command_block/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsCathayaValley3DModels | cathaya_furniture_03 / Emoji / Angry | 2 | Approved / committed | [cathaya_emoji_angry](.runtime/model-quality/agent-rolling/cathaya_emoji_angry/REPORT.md) | 9caf09c26302c2ca3844d8cadeba599353daa87e |
| /root/luna_resume_friend_table2 | cjsCathayaValley3DModels | cathaya_furniture_03 / Emoji / Bored | 2 | Approved / committed | [cathaya_emoji_bored](.runtime/model-quality/agent-rolling/cathaya_emoji_bored/REPORT.md) | 9caf09c26302c2ca3844d8cadeba599353daa87e |
| /root/luna_resume_ladder | cjsCathayaValley3DModels | cathaya_furniture_03 / Emoji / Dead | 2 | Approved / committed | [cathaya_emoji_dead](.runtime/model-quality/agent-rolling/cathaya_emoji_dead/REPORT.md) | 9caf09c26302c2ca3844d8cadeba599353daa87e |
| /root/luna_resume_boiler_table | cjsCathayaValley3DModels | cathaya_furniture_03 / Emoji / Drunk | 2 | Approved / committed | [cathaya_emoji_drunk](.runtime/model-quality/agent-rolling/cathaya_emoji_drunk/REPORT.md) | 9caf09c26302c2ca3844d8cadeba599353daa87e |
| /root/luna_resume_boiler_chair | cjsCathayaValley3DModels | cathaya_furniture_03 / Emoji / Endurance | 2 | Approved / committed | [cathaya_emoji_endurance](.runtime/model-quality/agent-rolling/cathaya_emoji_endurance/REPORT.md) | 9caf09c26302c2ca3844d8cadeba599353daa87e |
| /root/luna_resume_oil_tank | cjsCathayaValley3DModels | cathaya_furniture_03 / Emoji / Has a cold | 2 | Approved / committed | [cathaya_emoji_cold](.runtime/model-quality/agent-rolling/cathaya_emoji_cold/REPORT.md) | 9caf09c26302c2ca3844d8cadeba599353daa87e |
| /root/luna_resume_friend_table2 | cjsCathayaValley3DModels | cathaya_furniture_03 / Emoji / Heavy load | 2 | Approved / committed | [cathaya_emoji_heavy_load](.runtime/model-quality/agent-rolling/cathaya_emoji_heavy_load/REPORT.md) | 9caf09c26302c2ca3844d8cadeba599353daa87e |
| /root/luna_resume_sundries1 | cjsCathayaValley3DModels | cathaya_furniture_03 / Emoji / Hungry | 2 | Approved / committed | [cathaya_emoji_hungry](.runtime/model-quality/agent-rolling/cathaya_emoji_hungry/REPORT.md) | 9caf09c26302c2ca3844d8cadeba599353daa87e |
| /root/luna_resume_ladder | cjsCathayaValley3DModels | cathaya_furniture_03 / Emoji / Hungover | 2 | Approved / committed | [cathaya_emoji_hungover](.runtime/model-quality/agent-rolling/cathaya_emoji_hungover/REPORT.md) | 9caf09c26302c2ca3844d8cadeba599353daa87e |
| /root/luna_resume_boiler_chair | cjsCathayaValley3DModels | cathaya_furniture_03 / Emoji / Hyperthermia | 2 | Approved / committed | [cathaya_emoji_hyperthermia](.runtime/model-quality/agent-rolling/cathaya_emoji_hyperthermia/REPORT.md) | 9caf09c26302c2ca3844d8cadeba599353daa87e |
| /root/luna_resume_ladder | cjsCathayaValley3DModels | cathaya_furniture_03 / Emoji / Hypothermia | 2 | Approved / committed | [cathaya_emoji_hypothermia](.runtime/model-quality/agent-rolling/cathaya_emoji_hypothermia/REPORT.md) | 9caf09c26302c2ca3844d8cadeba599353daa87e |
| /root/luna_resume_sundries1 | cjsCathayaValley3DModels | cathaya_furniture_03 / Emoji / Injured | 2 | Approved / committed | [cathaya_emoji_injured](.runtime/model-quality/agent-rolling/cathaya_emoji_injured/REPORT.md) | 9caf09c26302c2ca3844d8cadeba599353daa87e |
| /root/luna_resume_friend_table2 | cjsCathayaValley3DModels | cathaya_furniture_03 / Emoji / Pain | 2 | Approved / committed | [cathaya_emoji_pain](.runtime/model-quality/agent-rolling/cathaya_emoji_pain/REPORT.md) | 9caf09c26302c2ca3844d8cadeba599353daa87e |
| /root/luna_resume_boiler_table | cjsCathayaValley3DModels | cathaya_furniture_03 / Emoji / Panic | 2 | Approved / committed | [cathaya_emoji_panic](.runtime/model-quality/agent-rolling/cathaya_emoji_panic/REPORT.md) | 9caf09c26302c2ca3844d8cadeba599353daa87e |
| /root/luna_resume_oil_tank | cjsCathayaValley3DModels | cathaya_furniture_03 / Emoji / Restricted movement | 2 | Approved / committed | [cathaya_emoji_restricted](.runtime/model-quality/agent-rolling/cathaya_emoji_restricted/REPORT.md) | 9caf09c26302c2ca3844d8cadeba599353daa87e |
| /root/luna_resume_friend_table1 | cjsCathayaValley3DModels | cathaya_furniture_03 / Emoji / Sick | 1 | Approved / committed | [cathaya_emoji_sick](.runtime/model-quality/agent-rolling/cathaya_emoji_sick/REPORT.md) | 9caf09c26302c2ca3844d8cadeba599353daa87e |
| /root/luna_resume_sundries1 | cjsCathayaValley3DModels | cathaya_furniture_03 / Emoji / Stressed | 2 | Approved / committed | [cathaya_emoji_stressed](.runtime/model-quality/agent-rolling/cathaya_emoji_stressed/REPORT.md) | 9caf09c26302c2ca3844d8cadeba599353daa87e |
| /root/luna_resume_ladder | cjsCathayaValley3DModels | cathaya_furniture_03 / Emoji / Thirsty | 2 | Approved / committed | [cathaya_emoji_thirsty](.runtime/model-quality/agent-rolling/cathaya_emoji_thirsty/REPORT.md) | 9caf09c26302c2ca3844d8cadeba599353daa87e |
| /root/luna_resume_friend_table2 | cjsCathayaValley3DModels | cathaya_furniture_03 / Emoji / Zombie | 2 | Approved / committed | [cathaya_emoji_zombie](.runtime/model-quality/agent-rolling/cathaya_emoji_zombie/REPORT.md) | 9caf09c26302c2ca3844d8cadeba599353daa87e |
| /root/luna_resume_sundries1 | cjsCathayaValley3DModels | cathaya_furniture_03 / corpse / 1 | 2 | Parent finishing / independent review | [cathaya_corpse1](.runtime/model-quality/agent-rolling/cathaya_corpse1/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsCathayaValley3DModels | cathaya_furniture_03 / corpse / 2 | 2 | Parent finishing / independent review | [cathaya_corpse2](.runtime/model-quality/agent-rolling/cathaya_corpse2/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsCathayaValley3DModels | cathaya_furniture_03 / corpse / 3 | 2 | Parent finishing / independent review | [cathaya_corpse3](.runtime/model-quality/agent-rolling/cathaya_corpse3/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsCathayaValley3DModels | cathaya_furniture_03 / head / 1 | 2 | Parent finishing / independent review | [cathaya_head1](.runtime/model-quality/agent-rolling/cathaya_head1/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsCathayaValley3DModels | cathaya_furniture_03 / Plastic / model2 | 2 | Parent finishing / independent review | [cathaya_plastic_skeleton](.runtime/model-quality/agent-rolling/cathaya_plastic_skeleton/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsCathayaValley3DModels | cathaya_furniture_03 / Plastic / model1 | 2 | Parent finishing / independent review | [cathaya_plastic_hazmat](.runtime/model-quality/agent-rolling/cathaya_plastic_hazmat/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsCathayaValley3DModels | cathaya_furniture_02 / Cathaya / poster1 | 4 | Approved / committed | [cathaya_poster1](.runtime/model-quality/agent-rolling/cathaya_poster1/REPORT.md) | 2424f3316397490afbedf51997021b8ebd20820c |
| /root/luna_resume_unicorn | cjsCathayaValley3DModels | cathaya_furniture_02 / Guangzhou / baihe | 4 | Approved / committed | [cathaya_baihe_frame](.runtime/model-quality/agent-rolling/cathaya_baihe_frame/REPORT.md) | 2424f3316397490afbedf51997021b8ebd20820c |
| /root/luna_resume_friend_table2 | cjsCathayaValley3DModels | cathaya_furniture_02 / Cathaya / Poster2 | 8 | Approved / committed | [cathaya_poster2](.runtime/model-quality/agent-rolling/cathaya_poster2/REPORT.md) | 2424f3316397490afbedf51997021b8ebd20820c |
| /root/luna_resume_friend_table1 | cjsCathayaValley3DModels | cathaya_furniture_02 / Cathaya / Poster3 | 2 | Approved / committed | [cathaya_poster3](.runtime/model-quality/agent-rolling/cathaya_poster3/REPORT.md) | 2424f3316397490afbedf51997021b8ebd20820c |
| /root/luna_resume_oil_tank | cjsCathayaValley3DModels | cathaya_furniture_02 / Cathaya / Poster4 | 2 | Approved / committed | [cathaya_poster4](.runtime/model-quality/agent-rolling/cathaya_poster4/REPORT.md) | 2424f3316397490afbedf51997021b8ebd20820c |
| /root/luna_resume_boiler_chair | cjsCathayaValley3DModels | cathaya_furniture_02 / Cathaya / Poster5 | 2 | Approved / committed | [cathaya_poster5](.runtime/model-quality/agent-rolling/cathaya_poster5/REPORT.md) | 2424f3316397490afbedf51997021b8ebd20820c |
| /root/luna_resume_sundries1 | cjsCathayaValley3DModels | cathaya_furniture_02 / Cathaya / Poster6 | 2 | Approved / committed | [cathaya_poster6](.runtime/model-quality/agent-rolling/cathaya_poster6/REPORT.md) | 2424f3316397490afbedf51997021b8ebd20820c |
| /root/luna_resume_ladder | cjsCathayaValley3DModels | cathaya_furniture_02 / Cathaya / Poster8 | 2 | Approved / committed | [cathaya_poster8](.runtime/model-quality/agent-rolling/cathaya_poster8/REPORT.md) | 2424f3316397490afbedf51997021b8ebd20820c |
| /root/luna_resume_boiler_chair | cjsCathayaValley3DModels | cathaya_furniture_02 / Cathaya / Poster9 | 2 | Approved / committed | [cathaya_poster9](.runtime/model-quality/agent-rolling/cathaya_poster9/REPORT.md) | 2424f3316397490afbedf51997021b8ebd20820c |
| /root/luna_resume_unicorn | cjsCathayaValley3DModels | cathaya_furniture_02 / Cathaya / Poster10 | 2 | Approved / committed | [cathaya_poster10](.runtime/model-quality/agent-rolling/cathaya_poster10/REPORT.md) | 2424f3316397490afbedf51997021b8ebd20820c |
| /root/luna_resume_friend_table1 | cjsCathayaValley3DModels | cathaya_furniture_02 / Cathaya / Poster11 | 2 | Approved / committed | [cathaya_poster11](.runtime/model-quality/agent-rolling/cathaya_poster11/REPORT.md) | 2424f3316397490afbedf51997021b8ebd20820c |
| /root/luna_resume_friend_table2 | cjsCathayaValley3DModels | cathaya_furniture_02 / Cathaya / Poster12 | 2 | Approved / committed | [cathaya_poster12](.runtime/model-quality/agent-rolling/cathaya_poster12/REPORT.md) | 2424f3316397490afbedf51997021b8ebd20820c |
| /root/luna_resume_oil_tank | cjsCathayaValley3DModels | cathaya_furniture_02 / Cathaya / Poster13 | 2 | Approved / committed | [cathaya_poster13](.runtime/model-quality/agent-rolling/cathaya_poster13/REPORT.md) | 2424f3316397490afbedf51997021b8ebd20820c |
| /root/luna_resume_friend_table1 | cjsCathayaValley3DModels | cathaya_furniture_02 / Cathaya / Poster14 | 2 | Approved / committed | [cathaya_poster14](.runtime/model-quality/agent-rolling/cathaya_poster14/REPORT.md) | 2424f3316397490afbedf51997021b8ebd20820c |
| /root/luna_resume_boiler_chair | cjsCathayaValley3DModels | cathaya_furniture_02 / Cathaya / Poster15 | 8 | Approved / committed | [cathaya_poster15](.runtime/model-quality/agent-rolling/cathaya_poster15/REPORT.md) | 2424f3316397490afbedf51997021b8ebd20820c |
| /root/luna_resume_ladder | cjsCathayaValley3DModels | cathaya_furniture_02 / Cathaya / Poster16 | 8 | Approved / committed | [cathaya_poster16](.runtime/model-quality/agent-rolling/cathaya_poster16/REPORT.md) | f36e8b3026d4bc72d4c7d4302df81081f495e558 |
| /root/luna_resume_office_desk | cjsCathayaValley3DModels | cathaya_furniture_02 / Cathaya / Poster17 | 8 | Approved / committed | [cathaya_poster17](.runtime/model-quality/agent-rolling/cathaya_poster17/REPORT.md) | f36e8b3026d4bc72d4c7d4302df81081f495e558 |
| /root/luna_resume_unicorn | cjsCathayaValley3DModels | cathaya_furniture_02 / Cathaya / Poster18 | 8 | Approved / committed | [cathaya_poster18](.runtime/model-quality/agent-rolling/cathaya_poster18/REPORT.md) | f36e8b3026d4bc72d4c7d4302df81081f495e558 |
| /root/luna_resume_friend_table1 | cjsCathayaValley3DModels | cathaya_furniture_02 / Cathaya / Poster19 | 8 | Approved / committed | [cathaya_poster19](.runtime/model-quality/agent-rolling/cathaya_poster19/REPORT.md) | f36e8b3026d4bc72d4c7d4302df81081f495e558 |
| /root/luna_resume_sundries1 | cjsCathayaValley3DModels | cathaya_furniture_03 / Emoji / Unhappy | 2 | Approved / committed | [cathaya_emoji_unhappy](.runtime/model-quality/agent-rolling/cathaya_emoji_unhappy/REPORT.md) | 9caf09c26302c2ca3844d8cadeba599353daa87e |
| /root/luna_resume_boiler_table | cjsCathayaValley3DModels | cathaya_furniture_03 / Emoji / Wet | 2 | Approved / committed | [cathaya_emoji_wet](.runtime/model-quality/agent-rolling/cathaya_emoji_wet/REPORT.md) | 9caf09c26302c2ca3844d8cadeba599353daa87e |
| /root/luna_resume_friend_table2 | cjsCathayaValley3DModels | cathaya_furniture_03 / Emoji / Windchill | 2 | Approved / committed | [cathaya_emoji_windchill](.runtime/model-quality/agent-rolling/cathaya_emoji_windchill/REPORT.md) | 9caf09c26302c2ca3844d8cadeba599353daa87e |
| /root/luna_resume_oil_tank | cjsCommunityTilePack3DModels | DylansClutter01 / Desk Lamp | 1 | Approved / committed | [community_desk_lamp](.runtime/model-quality/agent-rolling/community_desk_lamp/REPORT.md) | 5c3997869122b1e96a43cfdc91c1d320647be777 |
| /root/luna_resume_sundries1 | cjsCommunityTilePack3DModels | DylansGardenStuff01 / Spade | 2 | Approved / committed | [community_garden_spades](.runtime/model-quality/agent-rolling/community_garden_spades/REPORT.md) | ebf9430e4438a74dac4c9f2e4cd0548eebe836ea |
| /root/luna_resume_boiler_chair | cjsCommunityTilePack3DModels | DylansGardenStuff01 / Step ladder | 2 | Approved / committed | [community_garden_step_ladder](.runtime/model-quality/agent-rolling/community_garden_step_ladder/REPORT.md) | 3a8236f349eacfffeb20d65c96d795e9475f9fa6 |
| /root/luna_resume_friend_table2 | cjsCommunityTilePack3DModels | DylansGardenStuff01 / Stacked Wooden Cases | 1 | Approved / committed | [community_stacked_wooden_cases](.runtime/model-quality/agent-rolling/community_stacked_wooden_cases/REPORT.md) | 493f37fb65216e7e306ad5237cb7aca00d8492ee |
| /root/luna_resume_unicorn | cjsCommunityTilePack3DModels | DylansGardenStuff01 / Wooden containers | 2 | Approved / committed | [community_wooden_containers](.runtime/model-quality/agent-rolling/community_wooden_containers/REPORT.md) | ba1bd321cbc9678852715e10e663e55a04f0471d |
| /root/luna_resume_friend_table1 | cjsCommunityTilePack3DModels | DylansGardenStuff01 / Red / Lawnmower | 2 | Approved / committed | [community_red_lawnmower](.runtime/model-quality/agent-rolling/community_red_lawnmower/REPORT.md) | edcb9d5a9b8dbd317f199ba3e1adad17e257a40e |
| /root/luna_resume_boiler_table | cjsCommunityTilePack3DModels | DylansClutter01 / Musical Instrument | 2 | Approved / committed | [community_musical_instruments](.runtime/model-quality/agent-rolling/community_musical_instruments/REPORT.md) | f0bb0862665106037dabf4407060157724460dd1 |
| /root/luna_resume_ladder | cjsCommunityTilePack3DModels | DylansGardenStuff01 / Garden Gnome | 2 | Approved / committed | [community_garden_gnomes](.runtime/model-quality/agent-rolling/community_garden_gnomes/REPORT.md) | b3c3a44725ed4c313194505bcccb022c826ce08c |
| /root/luna_resume_friend_table1 | cjsCommunityTilePack3DModels | DylansGardenStuff01 / Wheelbarrow | 4 | Approved / committed | [community_wheelbarrows](.runtime/model-quality/agent-rolling/community_wheelbarrows/REPORT.md) | 7c5784dff3fef4873f82695864f4b8781b0a15c2 |
| /root/luna_resume_office_desk | cjsCommunityTilePack3DModels | DylansGardenStuff01 / Used Cardboard Crates | 4 | Approved / committed | [community_used_cardboard_crates](.runtime/model-quality/agent-rolling/community_used_cardboard_crates/REPORT.md) | b4b18e4b058940a76d8772190135d028d94b2545 |
| /root/luna_resume_friend_table2 | cjsCommunityTilePack3DModels | DylansGardenStuff01 / Flowers Container | 2 | Approved / committed | [community_flower_containers](.runtime/model-quality/agent-rolling/community_flower_containers/REPORT.md) | f7f4120f2388f9a775d5d6bac492fa9e84dda670 |
| /root/luna_resume_boiler_chair | cjsCommunityTilePack3DModels | DylansGardenStuff01 / Flower Barrel | 5 | Approved / committed | [community_flower_barrels](.runtime/model-quality/agent-rolling/community_flower_barrels/REPORT.md) | 8caaee6b953013fbed8c92db15319cb9d7555cd1 |
| /root/luna_resume_oil_tank | cjsCommunityTilePack3DModels | DylansGardenStuff02 / Green shelves | 2 | Approved / committed | [community_green_shelves](.runtime/model-quality/agent-rolling/community_green_shelves/REPORT.md) | 9860606782e2ae4aca3cfefaf4ac710b7f5dc70e |
| /root/luna_resume_sundries1 | cjsCommunityTilePack3DModels | DylansGardenStuff02 / Garden Fencing | 6 | Approved / committed | [community_garden_fencing](.runtime/model-quality/agent-rolling/community_garden_fencing/REPORT.md) | 063c2e8414255bb22b2c29ff084da035e5dca3de |
| /root/luna_resume_friend_table1 | cjsCommunityTilePack3DModels | DylansGardenStuff02 / Garden Art | 2 | Approved / committed | [community_garden_art](.runtime/model-quality/agent-rolling/community_garden_art/REPORT.md) | 95a145bb310c51ee2468f87c047ede65cea5c46c |
| /root/luna_resume_friend_table2 | cjsCommunityTilePack3DModels | DylansGardenStuff01 / Plant Container | 9 | Approved / committed | [community_plant_containers1](.runtime/model-quality/agent-rolling/community_plant_containers1/REPORT.md) | 380ade3c7f3399233c846f990d19bedc661fe3d2 |
| /root/luna_resume_unicorn | cjsCommunityTilePack3DModels | DylansGardenStuff02 / Plant Container | 28 | Approved / committed | [community_plant_containers2](.runtime/model-quality/agent-rolling/community_plant_containers2/REPORT.md) | bb1aa0de0b590ce87a21d7d79d76f8f81af18609 |
| /root/luna_resume_ladder | cjsCommunityTilePack3DModels | DylansGardenStuff01 / Orange / Bicycle | 4 | Approved / committed | [community_orange_bicycle](.runtime/model-quality/agent-rolling/community_orange_bicycle/REPORT.md) | bedb927eed8f6b943599e61860a4594dd3ca9f50 |
| /root/luna_resume_boiler_table | cjsCommunityTilePack3DModels | DylansRandomFurniture02 / Computer | 12 | Approved / committed | [community_computers](.runtime/model-quality/agent-rolling/community_computers/REPORT.md) | 1881e6e1e32e9cc876acc044786e0d047942eda5 |
| /root/luna_resume_office_desk | cjsCommunityTilePack3DModels | DylansRandomFurniture02 / Safe | 4 | Approved / committed | [community_safes](.runtime/model-quality/agent-rolling/community_safes/REPORT.md) | b277a8735bd435910ce60eaa3924cd2a7ba4e6e6 |
| /root/luna_resume_sundries1 | cjsCommunityTilePack3DModels | DylansJunkstacks01 / Junkpile | 64 | Approved / committed | [community_junkstacks1](.runtime/model-quality/agent-rolling/community_junkstacks1/REPORT.md) | 1298b69ba1ddc4c79ebab0801fad710278af02d8 |
| /root/luna_resume_friend_table1 | cjsCommunityTilePack3DModels | DylansRandomFurniture02 / Electronic Screens | 2 | Approved / committed | [community_electronic_screens](.runtime/model-quality/agent-rolling/community_electronic_screens/REPORT.md) | 3322df5cbac4ec6b8921981892ae70ffb5c6bbd7 |
| /root/luna_resume_oil_tank | cjsCommunityTilePack3DModels | DylansWallDeco01 / Waterbeach Hills / Painting | 32 | Approved / committed | [community_waterbeach_paintings](.runtime/model-quality/agent-rolling/community_waterbeach_paintings/REPORT.md) | 68c4a7ac2a357c1f602e71d474291259fda71076 |
| /root/luna_resume_friend_table2 | cjsCommunityTilePack3DModels | DylansRandomFurniture02 / Photocopier | 4 | Approved / committed | [community_photocopier](.runtime/model-quality/agent-rolling/community_photocopier/REPORT.md) | d4eddc3595aa45046c3b6b74f54034bf74ac0946 |
| /root/luna_resume_ladder | cjsCommunityTilePack3DModels | DylansRandomFurniture03 / Microscope | 4 | Approved / committed | [community_microscopes](.runtime/model-quality/agent-rolling/community_microscopes/REPORT.md) | 2680b39e70203cc48ffe54a573c04f6993a209c9 |
| /root/luna_resume_boiler_table | cjsCommunityTilePack3DModels | DylansRandomFurniture02 / Recording Tower | 2 | Approved / committed | [community_recording_towers](.runtime/model-quality/agent-rolling/community_recording_towers/REPORT.md) | 741b34943738aff30a7bcba3f9a77d8cd74f4d71 |
| /root/luna_resume_friend_table1 | cjsCommunityTilePack3DModels | DylansRandomFurniture02 / Electronic device | 2 | Approved / committed | [community_electronic_devices](.runtime/model-quality/agent-rolling/community_electronic_devices/REPORT.md) | 5b3c20789a7d48efe9632851b3e6c587f84f4794 |
| /root/luna_resume_oil_tank | cjsCommunityTilePack3DModels | furniture_storage_ddd_01 / Dirkies Sloped Metal / Shelf | 2 | Approved / committed | [community_sloped_metal_shelves](.runtime/model-quality/agent-rolling/community_sloped_metal_shelves/REPORT.md) | 3c0870de26a873c43632d56078ed49008a3e7fec |
| /root/luna_resume_boiler_chair | cjsCommunityTilePack3DModels | DylansGardenStuff01 / Yellow / Lawnmower | 4 | Approved / committed | [community_yellow_lawnmowers](.runtime/model-quality/agent-rolling/community_yellow_lawnmowers/REPORT.md) | 5cba3cff517c7cb833e9a4aec958dbb28a16fced |
| /root/luna_resume_ladder | cjsCommunityTilePack3DModels | DylansRandomFurniture03 / Telescopes | 4 | Approved / committed | [community_telescopes](.runtime/model-quality/agent-rolling/community_telescopes/REPORT.md) | f54eb62fd06c557bce761a8116bd33905e337e19 |
| /root/luna_resume_friend_table1 | cjsCommunityTilePack3DModels | industry_tk_02 / Fire Extinguisher / Box | 2 | Approved / committed | [community_fire_extinguisher_boxes](.runtime/model-quality/agent-rolling/community_fire_extinguisher_boxes/REPORT.md) | f67fd3624c2f59dfc5959995d4fa1faa9b20998b |
| /root/luna_resume_boiler_table | cjsCommunityTilePack3DModels | industry_tk_02 / Machine | 4 | Approved / committed | [community_industrial_machines](.runtime/model-quality/agent-rolling/community_industrial_machines/REPORT.md) | c9963bb044a49dd73c50d5788037356945ecfad0 |
| /root/luna_resume_office_desk | cjsCommunityTilePack3DModels | industry_tk_02 / Cartbox | 3 | Approved / committed | [community_industrial_cartboxes](.runtime/model-quality/agent-rolling/community_industrial_cartboxes/REPORT.md) | 9c220088d87db647093548c2be0ebb9e883c7aad |
| /root/luna_resume_friend_table2 | cjsCommunityTilePack3DModels | DylansRandomFurniture03 / Jelly Test Tubes | 1 | Approved / committed | [community_jelly_test_tube](.runtime/model-quality/agent-rolling/community_jelly_test_tube/REPORT.md) | 66ad5a04d8cafd98444029ace1d8474640d17c32 |
| /root/luna_resume_friend_table1 | cjsCommunityTilePack3DModels | DylansJunkstacks02 / Junkpile | 64 | Approved / committed | [community_junkstacks2](.runtime/model-quality/agent-rolling/community_junkstacks2/REPORT.md) | 48834d2598de32b3d7f696f4b3b8582819876f2b |
| /root/luna_resume_ladder | cjsCommunityTilePack3DModels | trash_containers_tk_01 / Large Plastic Bin | 2 | Approved / committed | [community_large_plastic_bins](.runtime/model-quality/agent-rolling/community_large_plastic_bins/REPORT.md) | 71d80596300ec1cf2bce0c3cbf449445e8e80231 |
| /root/luna_resume_boiler_chair | cjsCommunityTilePack3DModels | DylansOvergrown01 / Overgrown Object | 64 | Approved / committed | [community_overgrown_objects](.runtime/model-quality/agent-rolling/community_overgrown_objects/REPORT.md) | 0072c1b93637ea6d07971c58de1f6d35a17e7405 |
| /root/luna_resume_unicorn | cjsCommunityTilePack3DModels | DylansToppledFurniture01 / Toppled Furniture | 57 | Approved / committed | [community_toppled_furniture](.runtime/model-quality/agent-rolling/community_toppled_furniture/REPORT.md) | b749fed559fd7604520e3035ef12baeb295d01ff |
| /root/luna_resume_office_desk | cjsCommunityTilePack3DModels | trash_containers_tk_01 / Short Plastic Bin | 4 | Approved / committed | [community_short_plastic_bins](.runtime/model-quality/agent-rolling/community_short_plastic_bins/REPORT.md) | cd3ad79edc52aaa4d4562461e08086db448f0ac5 |
| /root/luna_resume_boiler_table | cjsCommunityTilePack3DModels | trash_containers_tk_01 / Open / Green Dumpster | 8 | Approved / committed | [community_open_green_dumpsters](.runtime/model-quality/agent-rolling/community_open_green_dumpsters/REPORT.md) | 165c4e7f2bfb946a3f02c626e1917340263d564a |
| /root/luna_resume_friend_table2 | cjsCommunityTilePack3DModels | trash_containers_tk_01 / Closed / Green Dumpster | 8 | Approved / committed | [community_closed_green_dumpsters](.runtime/model-quality/agent-rolling/community_closed_green_dumpsters/REPORT.md) | 6e16f569e320a75ea2ba3dd830380dec15f8c1d1 |
| /root/luna_resume_oil_tank | cjsCommunityTilePack3DModels | trash_containers_tk_01 / Closed / Brown Dumpster | 8 | Approved / committed | [community_closed_brown_dumpsters](.runtime/model-quality/agent-rolling/community_closed_brown_dumpsters/REPORT.md) | 06aea4bf2a2ce305d0122b640867994604ca0594 |
| /root/luna_resume_office_desk | cjsCommunityTilePack3DModels | trash_containers_tk_01 / Tipped Open / Brown Dumpster | 8 | Approved / committed | [community_tipped_brown_dumpsters](.runtime/model-quality/agent-rolling/community_tipped_brown_dumpsters/REPORT.md) | ce9ad99fc4e0d8d494d2b01fe64d460266bdf6b2 |
| /root/luna_resume_ladder | cjsCommunityTilePack3DModels | trash_containers_tk_01 / Tipped Open / Green Dumpster | 8 | Approved / committed | [community_tipped_green_dumpsters](.runtime/model-quality/agent-rolling/community_tipped_green_dumpsters/REPORT.md) | ce9ad99fc4e0d8d494d2b01fe64d460266bdf6b2 |
| /root/luna_resume_friend_table2 | cjsCommunityTilePack3DModels | trash_containers_tk_01 / Tall Plastic Bin | 2 | Approved / committed | [community_tall_plastic_bins](.runtime/model-quality/agent-rolling/community_tall_plastic_bins/REPORT.md) | 9d927698af6e1d7253734bee14c008ad6a5d132d |
| /root/luna_resume_boiler_table | cjsCommunityTilePack3DModels | city_deco_tk_01 / Yellow Bollard / Chain | 4 | Approved / committed | [community_bollard_chains](.runtime/model-quality/agent-rolling/community_bollard_chains/REPORT.md) | 89005454734894b7364fcd343a5dfd125a861b0d |
| /root/luna_resume_oil_tank | cjsCommunityTilePack3DModels | trash_containers_tk_01 / Domed Garbage Bin | 1 | Approved / committed | [community_domed_garbage_bin](.runtime/model-quality/agent-rolling/community_domed_garbage_bin/REPORT.md) | b968e34afe18b995b0faf64fc71d54431a1dbf27 |
| /root/luna_resume_office_desk | cjsCommunityTilePack3DModels | industry_ddd_01 / Crate | 1 | Approved / committed | [community_industrial_crate](.runtime/model-quality/agent-rolling/community_industrial_crate/REPORT.md) | 2ebc49e026478024a7fb8adf3b93819ee8f99026 |
| /root/luna_resume_ladder | cjsCommunityTilePack3DModels | city_deco_tk_01 / Yellow Bollard / Post | 1 | Approved / committed | [community_yellow_bollard_post](.runtime/model-quality/agent-rolling/community_yellow_bollard_post/REPORT.md) | b893c598cd4a8991fc6b1ff3fc31a24d800c201e |
| /root/luna_resume_boiler_chair | cjsCommunityTilePack3DModels | DylansGardenStuff02 | 2 | Approved / committed | [community_garden_objects2](.runtime/model-quality/agent-rolling/community_garden_objects2/REPORT.md) | 7c9989160ce925d643750ca55fdf2e783e97ea8f |
| /root/luna_resume_friend_table2 | cjsConstown3DModels | pineville_containers / Grey big / Safe | 4 | Parent finishing / independent review | [constown_grey_big_safe](.runtime/model-quality/agent-rolling/constown_grey_big_safe/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsConstown3DModels | pineville_containers / Steel Red / Tool Box | 4 | Parent finishing / independent review | [constown_red_steel_toolbox](.runtime/model-quality/agent-rolling/constown_red_steel_toolbox/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsConstown3DModels | pineville_containers / Grey Wall / Locker | 4 | Parent finishing / independent review | [constown_grey_wall_locker](.runtime/model-quality/agent-rolling/constown_grey_wall_locker/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsConstown3DModels | pineville_containers / White metal / Locker | 4 | Parent finishing / independent review | [constown_white_metal_locker](.runtime/model-quality/agent-rolling/constown_white_metal_locker/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsConstown3DModels | pineville_containers / Grey Wall / Locker Without door | 4 | Parent finishing / independent review | [constown_grey_open_wall_locker](.runtime/model-quality/agent-rolling/constown_grey_open_wall_locker/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsConstown3DModels | pineville_containers / Red Wall / Locker Without door | 4 | Parent finishing / independent review | [constown_red_open_wall_locker](.runtime/model-quality/agent-rolling/constown_red_open_wall_locker/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsConstown3DModels | pineville_containers / Large VHS / Shelves | 8 | Parent finishing / independent review | [constown_large_vhs_shelves](.runtime/model-quality/agent-rolling/constown_large_vhs_shelves/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsConstown3DModels | pineville_tiles_02 / Small wooden / military chest | 2 | Parent finishing / independent review | [constown_small_military_chest](.runtime/model-quality/agent-rolling/constown_small_military_chest/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsConstown3DModels | pineville_tiles_02 / Small wooden / military chest x2 | 2 | Parent finishing / independent review | [constown_stacked_military_chests](.runtime/model-quality/agent-rolling/constown_stacked_military_chests/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsConstown3DModels | pineville_tiles_03 / Ice / Fridge | 2 | Parent finishing / independent review | [constown_ice_fridge](.runtime/model-quality/agent-rolling/constown_ice_fridge/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsConstown3DModels | pineville_tiles_02 / Light gray / old shelves | 4 | Parent finishing / independent review | [constown_old_grey_shelves](.runtime/model-quality/agent-rolling/constown_old_grey_shelves/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsConstown3DModels | pineville_tiles_02 / Light gray / drawers 01 | 4 | Parent finishing / independent review | [constown_light_grey_drawers1](.runtime/model-quality/agent-rolling/constown_light_grey_drawers1/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsConstown3DModels | pineville_tiles_02 / Light gray / drawers 02 | 4 | Parent finishing / independent review | [constown_light_grey_drawers2](.runtime/model-quality/agent-rolling/constown_light_grey_drawers2/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsConstown3DModels | pineville_tiles_02 / Gray / coffee machine | 4 | Parent finishing / independent review | [constown_grey_coffee_machine](.runtime/model-quality/agent-rolling/constown_grey_coffee_machine/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsConstown3DModels | pineville_table_tiles_01 / ValuTech / vinyl player | 4 | Parent finishing / independent review | [constown_valutech_vinyl_player](.runtime/model-quality/agent-rolling/constown_valutech_vinyl_player/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsConstown3DModels | pineville_tiles_01 / VHS / camera | 4 | Parent finishing / independent review | [constown_vhs_camera](.runtime/model-quality/agent-rolling/constown_vhs_camera/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsConstown3DModels | pineville_tiles_02 / Old / Bed | 4 | Parent finishing / independent review | [constown_old_bed](.runtime/model-quality/agent-rolling/constown_old_bed/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsConstown3DModels | pineville_tiles_03 / ValuTech / MDL-13H | 4 | Parent finishing / independent review | [constown_valutech_mdl13h](.runtime/model-quality/agent-rolling/constown_valutech_mdl13h/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsConstown3DModels | pineville_tiles_02 / Black old / Couch | 8 | Parent finishing / independent review | [constown_old_black_couch](.runtime/model-quality/agent-rolling/constown_old_black_couch/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsConstown3DModels | pineville_tiles_03 / Grey / floor lamp | 4 | Parent finishing / independent review | [constown_grey_floor_lamp](.runtime/model-quality/agent-rolling/constown_grey_floor_lamp/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsConstown3DModels | pineville_tiles_02 / Black Clothes / Rack | 4 | Parent finishing / independent review | [constown_black_clothes_rack](.runtime/model-quality/agent-rolling/constown_black_clothes_rack/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsConstown3DModels | pineville_tiles_02 / Round Table | 1 | Parent finishing / independent review | [constown_round_table](.runtime/model-quality/agent-rolling/constown_round_table/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsConstown3DModels | pineville_table_tiles_01 / Microscope C13 | 1 | Parent finishing / independent review | [constown_c13_microscope](.runtime/model-quality/agent-rolling/constown_c13_microscope/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsConstown3DModels | pineville_tiles_02 / Black Table | 1 | Parent finishing / independent review | [constown_black_table](.runtime/model-quality/agent-rolling/constown_black_table/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsConstown3DModels | pineville_tiles_02 / Metal clothes / rack with containers | 2 | Parent finishing / independent review | [constown_metal_rack_containers](.runtime/model-quality/agent-rolling/constown_metal_rack_containers/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsConstown3DModels | pineville_tiles_02 / Old / wheelchair | 2 | Parent finishing / independent review | [constown_old_wheelchair](.runtime/model-quality/agent-rolling/constown_old_wheelchair/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsConstown3DModels | pineville_roofs_02 / TV / antenna | 1 | Parent finishing / independent review | [constown_tv_antenna](.runtime/model-quality/agent-rolling/constown_tv_antenna/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsConstown3DModels | pineville_tiles_02 / Crow and skull / Painting | 2 | Parent finishing / independent review | [constown_crow_skull_painting](.runtime/model-quality/agent-rolling/constown_crow_skull_painting/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsConstown3DModels | pineville_tiles_03 / Ananez / G131 | 2 | Parent finishing / independent review | [constown_ananez_g131](.runtime/model-quality/agent-rolling/constown_ananez_g131/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsConstown3DModels | pineville_tiles_02 / Hound pig / Painting | 2 | Parent finishing / independent review | [constown_hound_pig_painting](.runtime/model-quality/agent-rolling/constown_hound_pig_painting/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsConstown3DModels | pineville_tiles_02 / Keys and toy / Paintings | 2 | Parent finishing / independent review | [constown_keys_toy_paintings](.runtime/model-quality/agent-rolling/constown_keys_toy_paintings/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsConstown3DModels | pineville_tiles_02 / No Second Chance / Painting | 2 | Parent finishing / independent review | [constown_no_second_chance_painting](.runtime/model-quality/agent-rolling/constown_no_second_chance_painting/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsConstown3DModels | pineville_artworks / Cuckoo tell me when i die / Painting | 2 | Parent finishing / independent review | [constown_cuckoo_painting](.runtime/model-quality/agent-rolling/constown_cuckoo_painting/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsConstown3DModels | pineville_artworks / Deer killed deer / Painting | 2 | Parent finishing / independent review | [constown_deer_killed_deer_painting](.runtime/model-quality/agent-rolling/constown_deer_killed_deer_painting/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsConstown3DModels | pineville_artworks / Gas mask 666 / Painting | 2 | Parent finishing / independent review | [constown_gas_mask_painting](.runtime/model-quality/agent-rolling/constown_gas_mask_painting/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsConstown3DModels | pineville_artworks / Gas mask 666 / small painting | 2 | Parent finishing / independent review | [constown_small_gas_mask_painting](.runtime/model-quality/agent-rolling/constown_small_gas_mask_painting/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsConstown3DModels | pineville_artworks / Goat god / Painting | 2 | Parent finishing / independent review | [constown_goat_god_painting](.runtime/model-quality/agent-rolling/constown_goat_god_painting/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsConstown3DModels | pineville_artworks / Hypocrite mask / Painting | 2 | Parent finishing / independent review | [constown_hypocrite_mask_painting](.runtime/model-quality/agent-rolling/constown_hypocrite_mask_painting/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsConstown3DModels | pineville_artworks / IWBS / Painting | 2 | Parent finishing / independent review | [constown_iwbs_painting](.runtime/model-quality/agent-rolling/constown_iwbs_painting/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsConstown3DModels | pineville_artworks / IWBS / shirt | 2 | Parent finishing / independent review | [constown_iwbs_shirt](.runtime/model-quality/agent-rolling/constown_iwbs_shirt/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsConstown3DModels | pineville_artworks / Ohne finger / Painting | 2 | Parent finishing / independent review | [constown_ohne_finger_painting](.runtime/model-quality/agent-rolling/constown_ohne_finger_painting/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsConstown3DModels | pineville_artworks / One century and six years / Painting | 2 | Parent finishing / independent review | [constown_one_century_painting](.runtime/model-quality/agent-rolling/constown_one_century_painting/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsConstown3DModels | pineville_artworks / Rise and shine / Painting | 2 | Parent finishing / independent review | [constown_rise_shine_painting](.runtime/model-quality/agent-rolling/constown_rise_shine_painting/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsConstown3DModels | pineville_signs_01 / Carhartt / Sign | 2 | Parent finishing / independent review | [constown_carhartt_sign](.runtime/model-quality/agent-rolling/constown_carhartt_sign/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsConstown3DModels | pineville_tiles_03 / Ananez / G130 | 2 | Parent finishing / independent review | [constown_ananez_g130](.runtime/model-quality/agent-rolling/constown_ananez_g130/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsConstown3DModels | pineville_signs_02 / KEEP OUT / Sign | 2 | Parent finishing / independent review | [constown_keep_out_sign](.runtime/model-quality/agent-rolling/constown_keep_out_sign/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsConstown3DModels | pineville_signs_01 / Support Your Local Monkey Business / Sign | 1 | Parent finishing / independent review | [constown_monkey_business_sign](.runtime/model-quality/agent-rolling/constown_monkey_business_sign/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsConstown3DModels | pineville_signs_01 / Open / Sign | 2 | Parent finishing / independent review | [constown_open_sign](.runtime/model-quality/agent-rolling/constown_open_sign/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsConstown3DModels | pineville_signs_03 / Constown medical / Sign | 2 | Parent finishing / independent review | [constown_medical_sign](.runtime/model-quality/agent-rolling/constown_medical_sign/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsConstown3DModels | pineville_signs_03 / Flaming fingers / Sign | 4 | Parent finishing / independent review | [constown_flaming_fingers_sign](.runtime/model-quality/agent-rolling/constown_flaming_fingers_sign/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsConstown3DModels | pineville_signs_03 / Old Tire / Sign | 4 | Parent finishing / independent review | [constown_old_tire_sign](.runtime/model-quality/agent-rolling/constown_old_tire_sign/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsConstown3DModels | pineville_tiles_03 / Shoping / cart | 4 | Parent finishing / independent review | [constown_shopping_cart](.runtime/model-quality/agent-rolling/constown_shopping_cart/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsConstown3DModels | pineville_tiles_01 / Black / Canopy | 2 | Parent finishing / independent review | [constown_black_canopy](.runtime/model-quality/agent-rolling/constown_black_canopy/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsConstown3DModels | pineville_tiles_03 / Ananez / S666 | 2 | Parent finishing / independent review | [constown_ananez_s666](.runtime/model-quality/agent-rolling/constown_ananez_s666/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsConstown3DModels | pineville_signs_03 / Post office / Sign | 4 | Parent finishing / independent review | [constown_post_office_sign](.runtime/model-quality/agent-rolling/constown_post_office_sign/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsConstown3DModels | pineville_tiles_03 / Red / floor lamp | 4 | Parent finishing / independent review | [constown_red_floor_lamp](.runtime/model-quality/agent-rolling/constown_red_floor_lamp/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsConstown3DModels | pineville_tiles_01 / Colt Python / moulage | 2 | Parent finishing / independent review | [constown_colt_python_moulage](.runtime/model-quality/agent-rolling/constown_colt_python_moulage/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsConstown3DModels | pineville_tiles_01 / Grey / Canopy | 2 | Parent finishing / independent review | [constown_grey_canopy](.runtime/model-quality/agent-rolling/constown_grey_canopy/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsConstown3DModels | pineville_tiles_01 / Low / Toilet | 4 | Parent finishing / independent review | [constown_low_toilet](.runtime/model-quality/agent-rolling/constown_low_toilet/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsConstown3DModels | pineville_tiles_03 / Portable / barrier | 4 | Parent finishing / independent review | [constown_portable_barrier](.runtime/model-quality/agent-rolling/constown_portable_barrier/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsConstown3DModels | pineville_tiles_01 / Stacked Hay / Chair | 2 | Parent finishing / independent review | [constown_stacked_hay_chair](.runtime/model-quality/agent-rolling/constown_stacked_hay_chair/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsConstown3DModels | pineville_signs_03 / Minimarket / Sign | 4 | Parent finishing / independent review | [constown_minimarket_sign](.runtime/model-quality/agent-rolling/constown_minimarket_sign/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsConstown3DModels | pineville_tiles_03 / Blue / Canopy with stripes | 2 | Parent finishing / independent review | [constown_blue_striped_canopy](.runtime/model-quality/agent-rolling/constown_blue_striped_canopy/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsConstown3DModels | pineville_tiles_03 / Red / Canopy with stripes | 2 | Parent finishing / independent review | [constown_red_striped_canopy](.runtime/model-quality/agent-rolling/constown_red_striped_canopy/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsConstown3DModels | pineville_tiles_03 / Yellow / Canopy with stripes | 2 | Parent finishing / independent review | [constown_yellow_striped_canopy](.runtime/model-quality/agent-rolling/constown_yellow_striped_canopy/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsConstown3DModels | pineville_signs_03 / Summer tree / Sign | 4 | Parent finishing / independent review | [constown_summer_tree_sign](.runtime/model-quality/agent-rolling/constown_summer_tree_sign/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsConstown3DModels | pineville_tiles_01 / AK / moulage | 2 | Parent finishing / independent review | [constown_ak_moulage](.runtime/model-quality/agent-rolling/constown_ak_moulage/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsConstown3DModels | pineville_signs_03 / Liquor market / Sign | 2 | Parent finishing / independent review | [constown_liquor_market_sign](.runtime/model-quality/agent-rolling/constown_liquor_market_sign/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsConstown3DModels | pineville_signs_03 / The basement bar / Sign | 3 | Parent finishing / independent review | [constown_basement_bar_sign](.runtime/model-quality/agent-rolling/constown_basement_bar_sign/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsConstown3DModels | pineville_signs_03 / Hardware / Sign | 3 | Parent finishing / independent review | [constown_hardware_sign](.runtime/model-quality/agent-rolling/constown_hardware_sign/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsConstown3DModels | pineville_signs_03 / Rogers / Sign | 3 | Parent finishing / independent review | [constown_rogers_sign](.runtime/model-quality/agent-rolling/constown_rogers_sign/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsConstown3DModels | pineville_tiles_01 / UZI / moulage | 2 | Parent finishing / independent review | [constown_uzi_moulage](.runtime/model-quality/agent-rolling/constown_uzi_moulage/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsConstown3DModels | pineville_signs_03 / Starshine VHS store / Sign | 3 | Parent finishing / independent review | [constown_starshine_vhs_sign](.runtime/model-quality/agent-rolling/constown_starshine_vhs_sign/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsConstown3DModels | pineville_signs_03 / Red thread / Sign | 3 | Parent finishing / independent review | [constown_red_thread_sign](.runtime/model-quality/agent-rolling/constown_red_thread_sign/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsConstown3DModels | pineville_signs_04 / Constown / roadsign | 2 | Parent finishing / independent review | [constown_constown_road_sign](.runtime/model-quality/agent-rolling/constown_constown_road_sign/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsConstown3DModels | pineville_tiles_01 / Double barrel / moulage | 2 | Parent finishing / independent review | [constown_double_barrel_moulage](.runtime/model-quality/agent-rolling/constown_double_barrel_moulage/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsConstown3DModels | pineville_signs_03 / Hardware store / Sign | 1 | Parent finishing / independent review | [constown_hardware_store_sign](.runtime/model-quality/agent-rolling/constown_hardware_store_sign/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsConstown3DModels | pineville_tiles_02 / Two / skateboards | 2 | Parent finishing / independent review | [constown_two_skateboards](.runtime/model-quality/agent-rolling/constown_two_skateboards/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsConstown3DModels | pineville_tiles_01 / Metal / handcuffs | 1 | Parent finishing / independent review | [constown_metal_handcuffs](.runtime/model-quality/agent-rolling/constown_metal_handcuffs/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsConstown3DModels | pineville_tiles_01 / Purple / snake | 1 | Parent finishing / independent review | [constown_purple_snake](.runtime/model-quality/agent-rolling/constown_purple_snake/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsConstown3DModels | pineville_tiles_02 / Two / skateboards 02 | 1 | Parent finishing / independent review | [constown_two_skateboards_02](.runtime/model-quality/agent-rolling/constown_two_skateboards_02/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsConstown3DModels | pineville_tiles_02 / Target / artwork | 1 | Parent finishing / independent review | [constown_target_artwork](.runtime/model-quality/agent-rolling/constown_target_artwork/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsConstown3DModels | pineville_signs_03 / M / Sign | 1 | Parent finishing / independent review | [constown_m_sign](.runtime/model-quality/agent-rolling/constown_m_sign/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsConstown3DModels | pineville_signs_03 / E / Sign | 1 | Parent finishing / independent review | [constown_e_sign](.runtime/model-quality/agent-rolling/constown_e_sign/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsConstown3DModels | pineville_signs_03 / L / Sign | 1 | Parent finishing / independent review | [constown_l_sign](.runtime/model-quality/agent-rolling/constown_l_sign/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsConstown3DModels | pineville_signs_03 / O / Sign | 1 | Parent finishing / independent review | [constown_o_sign](.runtime/model-quality/agent-rolling/constown_o_sign/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsConstown3DModels | pineville_signs_03 / T / Sign | 1 | Parent finishing / independent review | [constown_t_sign](.runtime/model-quality/agent-rolling/constown_t_sign/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsConstown3DModels | pineville_industry | 1 | Parent finishing / independent review | [constown_industry_fixture](.runtime/model-quality/agent-rolling/constown_industry_fixture/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsConstown3DModels | pineville_tiles_03 / Strip stand | 1 | Parent finishing / independent review | [constown_strip_stand](.runtime/model-quality/agent-rolling/constown_strip_stand/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsConstown3DModels | pineville_tiles_01 / Orgy today! / poster | 2 | Parent finishing / independent review | [constown_party_poster](.runtime/model-quality/agent-rolling/constown_party_poster/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsConstown3DModels | pineville_tiles_03 / Strip stand with stairs | 1 | Parent finishing / independent review | [constown_strip_stand_stairs](.runtime/model-quality/agent-rolling/constown_strip_stand_stairs/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsEstate393DModels | robin_cooking01 / Ro-Miku Lab-CC / Counter | 4 | Parent finishing / independent review | [estate_lab_corner_counter](.runtime/model-quality/agent-rolling/estate_lab_corner_counter/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsEstate393DModels | robin_cooking01 / Ro-Miku Lab-CM / Counter | 4 | Parent finishing / independent review | [estate_lab_middle_counter](.runtime/model-quality/agent-rolling/estate_lab_middle_counter/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsEstate393DModels | robin_cooking01 / Ro-Miku Lab-CS / Sink | 2 | Parent finishing / independent review | [estate_lab_sink](.runtime/model-quality/agent-rolling/estate_lab_sink/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsEstate393DModels | robin_cooking01 / Ro-Miku MK-BCC / Counter | 4 | Parent finishing / independent review | [estate_black_corner_counter](.runtime/model-quality/agent-rolling/estate_black_corner_counter/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsEstate393DModels | robin_cooking01 / Ro-Miku MK-BCM / Counter | 4 | Parent finishing / independent review | [estate_black_middle_counter](.runtime/model-quality/agent-rolling/estate_black_middle_counter/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsEstate393DModels | robin_cooking01 / Ro-Miku MK-WCC / Counter | 4 | Parent finishing / independent review | [estate_white_corner_counter](.runtime/model-quality/agent-rolling/estate_white_corner_counter/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsEstate393DModels | robin_cooking01 / Ro-Miku MK-WCM / Counter | 4 | Parent finishing / independent review | [estate_white_middle_counter](.runtime/model-quality/agent-rolling/estate_white_middle_counter/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsEstate393DModels | robin_cooking01 / Ro-Miku MK-WCS / Sink | 4 | Parent finishing / independent review | [estate_white_sink_counter](.runtime/model-quality/agent-rolling/estate_white_sink_counter/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsEstate393DModels | robin_cooking01 / Ro-Miku MK-WCH / Counter | 2 | Parent finishing / independent review | [estate_white_wall_counter](.runtime/model-quality/agent-rolling/estate_white_wall_counter/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsEstate393DModels | robin_cooking01 / Ro-Miku Pub-BC / Counter | 4 | Parent finishing / independent review | [estate_pub_corner_counter](.runtime/model-quality/agent-rolling/estate_pub_corner_counter/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsEstate393DModels | robin_cooking01 / Ro-Miku Pub-BM / Counter | 4 | Parent finishing / independent review | [estate_pub_middle_counter](.runtime/model-quality/agent-rolling/estate_pub_middle_counter/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsEstate393DModels | robin_cooking01 / Ro-Miku Pub-HC / Chair | 4 | Parent finishing / independent review | [estate_pub_chair](.runtime/model-quality/agent-rolling/estate_pub_chair/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsEstate393DModels | robin_decoration01 / Ro-Miku Longyue / Record Box | 2 | Parent finishing / independent review | [estate_longyue_record_box](.runtime/model-quality/agent-rolling/estate_longyue_record_box/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsEstate393DModels | robin_decoration01 / Ro-Miku Sakura / Record Box | 2 | Parent finishing / independent review | [estate_sakura_record_box](.runtime/model-quality/agent-rolling/estate_sakura_record_box/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsEstate393DModels | robin_decoration01 / Ro-Miku WFM / Locker | 2 | Parent finishing / independent review | [estate_wfm_locker](.runtime/model-quality/agent-rolling/estate_wfm_locker/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsEstate393DModels | robin_decoration01 / Ro-Miku WSN / Locker | 2 | Parent finishing / independent review | [estate_wsn_locker](.runtime/model-quality/agent-rolling/estate_wsn_locker/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsEstate393DModels | robin_decoration01 / Miku Billiards | 1 | Parent finishing / independent review | [estate_billiards](.runtime/model-quality/agent-rolling/estate_billiards/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsEstate393DModels | robin_garden01 / Ro-Pottery | 4 | Parent finishing / independent review | [estate_garden_pottery](.runtime/model-quality/agent-rolling/estate_garden_pottery/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsEstate393DModels | robin_garden01 / P01 / Ro-Pottery | 4 | Parent finishing / independent review | [estate_garden_pottery_p01](.runtime/model-quality/agent-rolling/estate_garden_pottery_p01/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsEstate393DModels | robin_garden01 / Ro-Garden TT-BW / Table | 4 | Parent finishing / independent review | [estate_garden_table](.runtime/model-quality/agent-rolling/estate_garden_table/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsEstate393DModels | robin_garden01 / Ro-Floriculture | 13 | Parent finishing / independent review | [estate_garden_floriculture](.runtime/model-quality/agent-rolling/estate_garden_floriculture/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsEstate393DModels | robin_garden01 / Ro-Pergola | 10 | Parent finishing / independent review | [estate_garden_pergolas](.runtime/model-quality/agent-rolling/estate_garden_pergolas/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsEstate393DModels | robin_garden02 / Ro-Floriculture | 7 | Parent finishing / independent review | [estate_garden_floriculture2](.runtime/model-quality/agent-rolling/estate_garden_floriculture2/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsEstate393DModels | robin_garden02 / Ro-JRG | 22 | Parent finishing / independent review | [estate_japanese_rock_garden](.runtime/model-quality/agent-rolling/estate_japanese_rock_garden/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsEstate393DModels | robin_garden02 / Ro-Pergola | 5 | Parent finishing / independent review | [estate_garden_pergolas2](.runtime/model-quality/agent-rolling/estate_garden_pergolas2/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsEstate393DModels | robin_garden02 / Ro-Pottery | 3 | Parent finishing / independent review | [estate_garden_pottery2](.runtime/model-quality/agent-rolling/estate_garden_pottery2/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsEstate393DModels | robin_garden01 / FS-01 / Ro-Pergola | 2 | Parent finishing / independent review | [estate_garden_pergola_fs01](.runtime/model-quality/agent-rolling/estate_garden_pergola_fs01/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsEstate393DModels | robin_garden01 / FV-01 / Ro-Floriculture | 2 | Parent finishing / independent review | [estate_garden_floriculture_fv01](.runtime/model-quality/agent-rolling/estate_garden_floriculture_fv01/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsEstate393DModels | robin_garden01 / FV-02 / Ro-Floriculture | 2 | Parent finishing / independent review | [estate_garden_floriculture_fv02](.runtime/model-quality/agent-rolling/estate_garden_floriculture_fv02/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsEstate393DModels | robin_garden01 / FS-02 / Ro-Pergola | 2 | Parent finishing / independent review | [estate_garden_pergola_fs02](.runtime/model-quality/agent-rolling/estate_garden_pergola_fs02/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsEstate393DModels | robin_garden01 / FS-03 / Ro-Pergola | 2 | Parent finishing / independent review | [estate_garden_pergola_fs03](.runtime/model-quality/agent-rolling/estate_garden_pergola_fs03/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsEstate393DModels | robin_garden01 / FS-04 / Ro-Pergola | 2 | Parent finishing / independent review | [estate_garden_pergola_fs04](.runtime/model-quality/agent-rolling/estate_garden_pergola_fs04/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsEstate393DModels | robin_garden01 / FS-05 / Ro-Pergola | 2 | Parent finishing / independent review | [estate_garden_pergola_fs05](.runtime/model-quality/agent-rolling/estate_garden_pergola_fs05/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsEstate393DModels | robin_garden01 / FS-06 / Ro-Pergola | 2 | Parent finishing / independent review | [estate_garden_pergola_fs06](.runtime/model-quality/agent-rolling/estate_garden_pergola_fs06/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsEstate393DModels | robin_garden01 / FS-07 / Ro-Pergola | 2 | Parent finishing / independent review | [estate_garden_pergola_fs07](.runtime/model-quality/agent-rolling/estate_garden_pergola_fs07/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsEstate393DModels | robin_garden01 / FS-08 / Ro-Pergola | 2 | Parent finishing / independent review | [estate_garden_pergola_fs08](.runtime/model-quality/agent-rolling/estate_garden_pergola_fs08/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsEstate393DModels | robin_garden02 / FS-09 / Ro-Pergola | 2 | Parent finishing / independent review | [estate_garden_pergola_fs09](.runtime/model-quality/agent-rolling/estate_garden_pergola_fs09/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsEstate393DModels | robin_garden02 / FS-10 / Ro-Pergola | 2 | Parent finishing / independent review | [estate_garden_pergola_fs10](.runtime/model-quality/agent-rolling/estate_garden_pergola_fs10/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsEstate393DModels | robin_garden01 / FV-03 / Ro-Floriculture | 2 | Parent finishing / independent review | [estate_garden_floriculture_fv03](.runtime/model-quality/agent-rolling/estate_garden_floriculture_fv03/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsEstate393DModels | robin_garden02 / FV-05 / Ro-Floriculture | 2 | Parent finishing / independent review | [estate_garden_floriculture_fv05](.runtime/model-quality/agent-rolling/estate_garden_floriculture_fv05/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsEstate393DModels | robin_garden02 / FV-06 / Ro-Floriculture | 2 | Parent finishing / independent review | [estate_garden_floriculture_fv06](.runtime/model-quality/agent-rolling/estate_garden_floriculture_fv06/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsEstate393DModels | robin_garden02 / FV-07 / Ro-Floriculture | 2 | Parent finishing / independent review | [estate_garden_floriculture_fv07](.runtime/model-quality/agent-rolling/estate_garden_floriculture_fv07/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsEstate393DModels | robin_garden02 / Ro-TableFlower | 1 | Parent finishing / independent review | [estate_table_flower](.runtime/model-quality/agent-rolling/estate_table_flower/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsEstate393DModels | robin_furniture01 / Ro-Miku Pub-BT / Table | 4 | Parent finishing / independent review | [estate_pub_bar_table](.runtime/model-quality/agent-rolling/estate_pub_bar_table/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsEstate393DModels | robin_furniture04 / Ro-Miku SPA-LT / Bench | 4 | Parent finishing / independent review | [estate_spa_bench](.runtime/model-quality/agent-rolling/estate_spa_bench/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsEstate393DModels | robin_furniture_light01 / Miku CSL / Cabinet | 2 | Parent finishing / independent review | [estate_light_csl_cabinet](.runtime/model-quality/agent-rolling/estate_light_csl_cabinet/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsEstate393DModels | robin_furniture_light01 / Miku MSL / Cabinet | 2 | Parent finishing / independent review | [estate_light_msl_cabinet](.runtime/model-quality/agent-rolling/estate_light_msl_cabinet/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsEstate393DModels | robin_furniture_light01 / Miku VAX-1 / Cabinet | 2 | Parent finishing / independent review | [estate_light_vax_cabinet](.runtime/model-quality/agent-rolling/estate_light_vax_cabinet/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsEstate393DModels | robin_furniture02 / Ro-Miku MB-WS / Shelves | 2 | Parent finishing / independent review | [estate_bath_wall_shelves](.runtime/model-quality/agent-rolling/estate_bath_wall_shelves/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsEstate393DModels | robin_furniture_light01 / Ro-Miku AMX / Speaker Cabinet | 2 | Parent finishing / independent review | [estate_light_speaker_cabinet](.runtime/model-quality/agent-rolling/estate_light_speaker_cabinet/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsEstate393DModels | robin_furniture02 / Ro-Miku MB-SS / Shower | 2 | Parent finishing / independent review | [estate_bath_wall_shower](.runtime/model-quality/agent-rolling/estate_bath_wall_shower/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsEstate393DModels | robin_furniture_light01 / Ro-Miku MA-DDR1 / Fridge | 2 | Parent finishing / independent review | [estate_light_fridge_ddr1](.runtime/model-quality/agent-rolling/estate_light_fridge_ddr1/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsEstate393DModels | robin_furniture_light01 / Miku M1-T1 / Jukebox | 2 | Parent finishing / independent review | [estate_light_jukebox_m1t1](.runtime/model-quality/agent-rolling/estate_light_jukebox_m1t1/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsEstate393DModels | robin_furniture_light01 / Miku M1-T2 / Jukebox | 2 | Parent finishing / independent review | [estate_light_jukebox_m1t2](.runtime/model-quality/agent-rolling/estate_light_jukebox_m1t2/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsEstate393DModels | robin_furniture_light01 / Ro-Miku MA-DDR2 / Fridge | 2 | Parent finishing / independent review | [estate_light_fridge_ddr2](.runtime/model-quality/agent-rolling/estate_light_fridge_ddr2/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsEstate393DModels | robin_furniture_light01 / Ro-MG ASS / Shelves | 2 | Parent finishing / independent review | [estate_light_arsenal_shelves](.runtime/model-quality/agent-rolling/estate_light_arsenal_shelves/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsEstate393DModels | robin_furniture_light01 / Ro-Miku MA-VM01 / Machine | 2 | Parent finishing / independent review | [estate_light_vending_vm01](.runtime/model-quality/agent-rolling/estate_light_vending_vm01/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsEstate393DModels | robin_furniture01 / Ro-Miku VSW / Wardrobe | 2 | Parent finishing / independent review | [estate_wardrobe_vsw](.runtime/model-quality/agent-rolling/estate_wardrobe_vsw/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsEstate393DModels | robin_furniture_light01 / Ro-Miku MA-DT / Table | 4 | Parent finishing / independent review | [estate_light_table_madt](.runtime/model-quality/agent-rolling/estate_light_table_madt/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsEstate393DModels | robin_furniture01 / Ro-Miku MEC / Wardrobe | 2 | Parent finishing / independent review | [estate_wardrobe_mec](.runtime/model-quality/agent-rolling/estate_wardrobe_mec/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsEstate393DModels | robin_furniture01 / Ro-Miku MF-LCT / Counter | 8 | Parent finishing / independent review | [estate_counter_lct](.runtime/model-quality/agent-rolling/estate_counter_lct/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsEstate393DModels | robin_furniture_light01 / Ro-MG ASR-S / Counter | 2 | Parent finishing / independent review | [estate_light_arsenal_counter_s](.runtime/model-quality/agent-rolling/estate_light_arsenal_counter_s/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsEstate393DModels | robin_furniture_light01 / Ro-MG ASR-R / Counter | 2 | Parent finishing / independent review | [estate_light_arsenal_counter_r](.runtime/model-quality/agent-rolling/estate_light_arsenal_counter_r/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsEstate393DModels | robin_furniture01 / Ro-Miku MF-WE / Cabinet | 2 | Parent finishing / independent review | [estate_cabinet_mfwe](.runtime/model-quality/agent-rolling/estate_cabinet_mfwe/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsEstate393DModels | robin_furniture01 / Ro-Miku MF-MCT / Counter | 8 | Parent finishing / independent review | [estate_counter_mct](.runtime/model-quality/agent-rolling/estate_counter_mct/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsEstate393DModels | robin_furniture01 / Ro-Miku MF-WB / Bed | 8 | Parent finishing / independent review | [estate_miku_bed_mfwb](.runtime/model-quality/agent-rolling/estate_miku_bed_mfwb/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsEstate393DModels | robin_furniture02 / Ro-Miku CP-W / Shelves | 6 | Parent finishing / independent review | [estate_shelves_cpw](.runtime/model-quality/agent-rolling/estate_shelves_cpw/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsEstate393DModels | robin_furniture02 / Ro-Miku M3-T2 / Desk | 6 | Parent finishing / independent review | [estate_desk_m3t2](.runtime/model-quality/agent-rolling/estate_desk_m3t2/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsEstate393DModels | robin_furniture_light01 / Ro-MG ASR-H / Counter | 2 | Parent finishing / independent review | [estate_light_arsenal_counter_h](.runtime/model-quality/agent-rolling/estate_light_arsenal_counter_h/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsEstate393DModels | robin_furniture01 / Ro-Miku MF-D01 / Drawers | 2 | Parent finishing / independent review | [estate_drawers_mfd01](.runtime/model-quality/agent-rolling/estate_drawers_mfd01/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsEstate393DModels | robin_furniture01 / Ro-Miku MF-D02 / Drawers | 2 | Parent finishing / independent review | [estate_drawers_mfd02](.runtime/model-quality/agent-rolling/estate_drawers_mfd02/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsEstate393DModels | robin_furniture02 / Ro-Miku AGM / Desk | 4 | Parent finishing / independent review | [estate_desk_agm](.runtime/model-quality/agent-rolling/estate_desk_agm/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsEstate393DModels | robin_furniture03 / Ro-Miku FS-BL / Shelves | 6 | Parent finishing / independent review | [estate_shelves_fsbl](.runtime/model-quality/agent-rolling/estate_shelves_fsbl/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsEstate393DModels | robin_furniture02 / Ro-Miku MB-CM / Counter | 4 | Parent finishing / independent review | [estate_bath_counter_mbcm](.runtime/model-quality/agent-rolling/estate_bath_counter_mbcm/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsEstate393DModels | robin_furniture02 / Ro-Miku MB-CS / Sink | 4 | Parent finishing / independent review | [estate_bath_sink_mbcs](.runtime/model-quality/agent-rolling/estate_bath_sink_mbcs/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsEstate393DModels | robin_furniture02 / Curtain | 8 | Parent finishing / independent review | [estate_curtain_furniture02](.runtime/model-quality/agent-rolling/estate_curtain_furniture02/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsEstate393DModels | robin_furniture02 / Ro-Miku GLC-01 / Box | 2 | Parent finishing / independent review | [estate_box_glc01](.runtime/model-quality/agent-rolling/estate_box_glc01/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsEstate393DModels | robin_furniture02 / Ro-Miku GLC-02 / Box | 2 | Parent finishing / independent review | [estate_box_glc02](.runtime/model-quality/agent-rolling/estate_box_glc02/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsEstate393DModels | robin_furniture01 / Ro-MG GL-DD / Locker | 4 | Parent finishing / independent review | [estate_drawers_roca](.runtime/model-quality/agent-rolling/estate_drawers_roca/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsEstate393DModels | robin_furniture02 | 4 | Parent finishing / independent review | [estate_bed_m3n2](.runtime/model-quality/agent-rolling/estate_bed_m3n2/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsEstate393DModels | robin_furniture03 / Ro-Miku RR-CM / Locker | 2 | Parent finishing / independent review | [estate_shelves_fsbr](.runtime/model-quality/agent-rolling/estate_shelves_fsbr/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsEstate393DModels | robin_furniture02 / Ro-Miku MD-BWP / Dec | 4 | Parent finishing / independent review | [estate_bath_mbc](.runtime/model-quality/agent-rolling/estate_bath_mbc/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsEstate393DModels | robin_furniture02 / Ro-Miku MF-Mail / Box | 2 | Parent finishing / independent review | [estate_pallet_glpg](.runtime/model-quality/agent-rolling/estate_pallet_glpg/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsEstate393DModels | robin_furniture02 / Ro-Miku WB / Bin | 2 | Parent finishing / independent review | [estate_furniture02_30](.runtime/model-quality/agent-rolling/estate_furniture02_30/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsEstate393DModels | robin_furniture03 / Ro-Miku SGT-BCM / Counter | 2 | Parent finishing / independent review | [estate_furniture03_46](.runtime/model-quality/agent-rolling/estate_furniture03_46/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsEstate393DModels | robin_furniture03 / Ro-Miku SGT-MT / Counter | 2 | Parent finishing / independent review | [estate_furniture03_54](.runtime/model-quality/agent-rolling/estate_furniture03_54/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsEstate393DModels | robin_furniture03 / Ro-Miku RR-SingerCM / Locker | 2 | Parent finishing / independent review | [estate_furniture03_56](.runtime/model-quality/agent-rolling/estate_furniture03_56/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsEstate393DModels | robin_furniture03 / Ro-Miku RR-RacerCM / Locker | 2 | Parent finishing / independent review | [estate_furniture03_60](.runtime/model-quality/agent-rolling/estate_furniture03_60/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsEstate393DModels | robin_furniture03 / Ro-Miku SGT-RS / Wardrobe | 2 | Parent finishing / independent review | [estate_furniture03_08](.runtime/model-quality/agent-rolling/estate_furniture03_08/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsEstate393DModels | robin_furniture03 / Miku MB-LT / Counter | 4 | Parent finishing / independent review | [estate_furniture03_32](.runtime/model-quality/agent-rolling/estate_furniture03_32/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsEstate393DModels | robin_furniture03 / Ro-Miku MGB / Bin | 4 | Parent finishing / independent review | [estate_furniture03_12](.runtime/model-quality/agent-rolling/estate_furniture03_12/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsEstate393DModels | robin_furniture03 / Ro-Miku SGT-CC / Counter | 4 | Parent finishing / independent review | [estate_furniture03_00](.runtime/model-quality/agent-rolling/estate_furniture03_00/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsEstate393DModels | robin_furniture03 / Ro-Miku SGT-CM / Counter | 4 | Parent finishing / independent review | [estate_furniture03_01](.runtime/model-quality/agent-rolling/estate_furniture03_01/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsEstate393DModels | robin_furniture03 / Ro-Miku SGT-WR / Shelves | 4 | Parent finishing / independent review | [estate_furniture03_16](.runtime/model-quality/agent-rolling/estate_furniture03_16/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsEstate393DModels | robin_furniture03 / Ro-Miku SGT-TR / Counter | 4 | Parent finishing / independent review | [estate_furniture03_24](.runtime/model-quality/agent-rolling/estate_furniture03_24/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsEstate393DModels | robin_furniture01 / Ro-Miku MGS / Bust | 2 | Parent finishing / independent review | [estate_furniture01_46](.runtime/model-quality/agent-rolling/estate_furniture01_46/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsEstate393DModels | robin_furniture01 / Ro-PZ RF-BE01 / Shelves | 1 | Parent finishing / independent review | [estate_furniture01_48](.runtime/model-quality/agent-rolling/estate_furniture01_48/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsEstate393DModels | robin_furniture01 / Ro-PZ RF-BE02 / Shelves | 1 | Parent finishing / independent review | [estate_furniture01_50](.runtime/model-quality/agent-rolling/estate_furniture01_50/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsEstate393DModels | robin_furniture01 / Ro-PZ RF-BS01 / Shelves | 1 | Parent finishing / independent review | [estate_furniture01_52](.runtime/model-quality/agent-rolling/estate_furniture01_52/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsEstate393DModels | robin_furniture01 / Ro-PZ RF-BS02 / Shelves | 1 | Parent finishing / independent review | [estate_furniture01_54](.runtime/model-quality/agent-rolling/estate_furniture01_54/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsEstate393DModels | robin_furniture04 / Ro-MG AC-01 / Crate | 3 | Parent finishing / independent review | [estate_furniture04_00](.runtime/model-quality/agent-rolling/estate_furniture04_00/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsEstate393DModels | robin_furniture04 / Ro-MG AC-02 / Crate | 3 | Parent finishing / independent review | [estate_furniture04_08](.runtime/model-quality/agent-rolling/estate_furniture04_08/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsEstate393DModels | robin_furniture04 / Ro-MG AC-03 / Chest | 4 | Parent finishing / independent review | [estate_furniture04_16](.runtime/model-quality/agent-rolling/estate_furniture04_16/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsEstate393DModels | robin_furniture04 / Ro-MG AC-04 / Chest | 4 | Parent finishing / independent review | [estate_furniture04_24](.runtime/model-quality/agent-rolling/estate_furniture04_24/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsEstate393DModels | robin_furniture04 / Ro-Miku Lab-MT / Bench | 4 | Parent finishing / independent review | [estate_furniture04_32](.runtime/model-quality/agent-rolling/estate_furniture04_32/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsEstate393DModels | robin_furniture04 / Ro-Miku MD-LD / Record Box | 2 | Parent finishing / independent review | [estate_furniture04_22](.runtime/model-quality/agent-rolling/estate_furniture04_22/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsEstate393DModels | robin_furniture04 / Ro-Miku MD-PHP / Dec | 4 | Parent finishing / independent review | [estate_furniture04_28](.runtime/model-quality/agent-rolling/estate_furniture04_28/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsEstate393DModels | robin_furniture04 / Ro-Miku SPA-MBT / Dec | 2 | Parent finishing / independent review | [estate_furniture04_40](.runtime/model-quality/agent-rolling/estate_furniture04_40/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsEstate393DModels | robin_furniture04 / Ro-Miku SPA-MB / Bed | 4 | Parent finishing / independent review | [estate_furniture04_42](.runtime/model-quality/agent-rolling/estate_furniture04_42/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsEstate393DModels | robin_furniture04 / Ro-Miku MD-BR / Record Box | 1 | Parent finishing / independent review | [estate_furniture04_46](.runtime/model-quality/agent-rolling/estate_furniture04_46/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsEstate393DModels | robin_furniture04 / Ro-Miku VAX-M / Dec | 2 | Parent finishing / independent review | [estate_furniture04_48](.runtime/model-quality/agent-rolling/estate_furniture04_48/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsEstate393DModels | robin_furniture04 / Ro-Miku Matrix / Painting | 2 | Parent finishing / independent review | [estate_furniture04_56](.runtime/model-quality/agent-rolling/estate_furniture04_56/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsEstate393DModels | robin_furniture04 / Ro-Miku VAX-MB / Record Box | 1 | Parent finishing / independent review | [estate_furniture04_47](.runtime/model-quality/agent-rolling/estate_furniture04_47/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsEstate393DModels | robin / Rella-Miku / Painting | 4 | Parent finishing / independent review | [estate_robin_0](.runtime/model-quality/agent-rolling/estate_robin_0/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsEstate393DModels | robin / Ro-2B / Painting | 2 | Parent finishing / independent review | [estate_robin_22](.runtime/model-quality/agent-rolling/estate_robin_22/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsEstate393DModels | robin / Ro-Aladin / Painting | 2 | Parent finishing / independent review | [estate_robin_14](.runtime/model-quality/agent-rolling/estate_robin_14/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsEstate393DModels | robin / Ro-Bath AP01 / Painting | 2 | Parent finishing / independent review | [estate_robin_20](.runtime/model-quality/agent-rolling/estate_robin_20/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsEstate393DModels | robin / Ro-Bath AP02 / Painting | 2 | Parent finishing / independent review | [estate_robin_52](.runtime/model-quality/agent-rolling/estate_robin_52/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsEstate393DModels | robin / Ro-Bath AP03 / Painting | 2 | Parent finishing / independent review | [estate_robin_54](.runtime/model-quality/agent-rolling/estate_robin_54/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsEstate393DModels | robin / Ro-Bunny Girl / Painting | 2 | Parent finishing / independent review | [estate_robin_38](.runtime/model-quality/agent-rolling/estate_robin_38/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsEstate393DModels | robin / Ro-Madame Curie / Painting | 2 | Parent finishing / independent review | [estate_robin_34](.runtime/model-quality/agent-rolling/estate_robin_34/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsEstate393DModels | robin / Ro-Miku AP / Painting | 4 | Parent finishing / independent review | [estate_robin_56](.runtime/model-quality/agent-rolling/estate_robin_56/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsEstate393DModels | robin / Ro-Miku Cheongsam / Painting | 2 | Parent finishing / independent review | [estate_robin_36](.runtime/model-quality/agent-rolling/estate_robin_36/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsEstate393DModels | robin / Ro-Miku Dancer / Painting | 2 | Parent finishing / independent review | [estate_robin_40](.runtime/model-quality/agent-rolling/estate_robin_40/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsEstate393DModels | robin / Ro-Miku PorscheCGT / Painting | 4 | Parent finishing / independent review | [estate_robin_44](.runtime/model-quality/agent-rolling/estate_robin_44/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsEstate393DModels | robin / Ro-Miku Singer / Painting | 6 | Parent finishing / independent review | [estate_robin_8](.runtime/model-quality/agent-rolling/estate_robin_8/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsEstate393DModels | robin / Ro-Miku TAB / Painting | 4 | Parent finishing / independent review | [estate_robin_48](.runtime/model-quality/agent-rolling/estate_robin_48/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsEstate393DModels | robin / Ro-Periodic Table / Painting | 4 | Parent finishing / independent review | [estate_robin_16](.runtime/model-quality/agent-rolling/estate_robin_16/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsEstate393DModels | robin / Ro-Quiet / Painting | 2 | Parent finishing / independent review | [estate_robin_32](.runtime/model-quality/agent-rolling/estate_robin_32/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsEstate393DModels | robin / Ro-Zhenyue / Painting | 4 | Parent finishing / independent review | [estate_robin_4](.runtime/model-quality/agent-rolling/estate_robin_4/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsEstate393DModels | robin / Ro01 / Painting | 2 | Parent finishing / independent review | [estate_robin_24](.runtime/model-quality/agent-rolling/estate_robin_24/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsEstate393DModels | robin / Ro02 / Painting | 2 | Parent finishing / independent review | [estate_robin_26](.runtime/model-quality/agent-rolling/estate_robin_26/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsEstate393DModels | robin / Ro03 / Painting | 2 | Parent finishing / independent review | [estate_robin_28](.runtime/model-quality/agent-rolling/estate_robin_28/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsEstate393DModels | robin / Ro04 / Painting | 2 | Parent finishing / independent review | [estate_robin_30](.runtime/model-quality/agent-rolling/estate_robin_30/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsEstate393DModels | robin_decoration01 / MK2 | 1 | Parent finishing / independent review | [estate_decoration01_23](.runtime/model-quality/agent-rolling/estate_decoration01_23/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsEstate393DModels | robin_decoration01 / Ro-Miku CD-V3 / Dec | 4 | Parent finishing / independent review | [estate_decoration01_18](.runtime/model-quality/agent-rolling/estate_decoration01_18/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsEstate393DModels | robin_decoration01 / Ro-Miku HP-V3 / Dec | 2 | Parent finishing / independent review | [estate_decoration01_28](.runtime/model-quality/agent-rolling/estate_decoration01_28/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsEstate393DModels | robin_decoration01 / Ro-Miku KB-M3 / Dec | 2 | Parent finishing / independent review | [estate_decoration01_24](.runtime/model-quality/agent-rolling/estate_decoration01_24/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsEstate393DModels | robin_decoration01 / Ro-Miku MBB / Deluxe | 2 | Parent finishing / independent review | [estate_decoration01_30](.runtime/model-quality/agent-rolling/estate_decoration01_30/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsEstate393DModels | robin_decoration01 / Ro-Miku MCM / Deluxe | 2 | Parent finishing / independent review | [estate_decoration01_16](.runtime/model-quality/agent-rolling/estate_decoration01_16/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsEstate393DModels | robin_decoration01 / Ro-Miku MD-FP / Dec | 4 | Parent finishing / independent review | [estate_decoration01_40](.runtime/model-quality/agent-rolling/estate_decoration01_40/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsEstate393DModels | robin_decoration01 / Ro-Miku MD-MCB / Dec | 2 | Parent finishing / independent review | [estate_decoration01_46](.runtime/model-quality/agent-rolling/estate_decoration01_46/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsEstate393DModels | robin_decoration01 / Ro-Miku MD-SKS / Dec | 4 | Parent finishing / independent review | [estate_decoration01_0](.runtime/model-quality/agent-rolling/estate_decoration01_0/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsEstate393DModels | robin_decoration01 / Ro-Miku MD-WSP / Dec | 4 | Parent finishing / independent review | [estate_decoration01_4](.runtime/model-quality/agent-rolling/estate_decoration01_4/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsEstate393DModels | robin_decoration01 / Ro-Miku MD-WTP / Dec | 4 | Parent finishing / independent review | [estate_decoration01_48](.runtime/model-quality/agent-rolling/estate_decoration01_48/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsEstate393DModels | robin_decoration01 / Ro-Miku POW / Dec | 2 | Parent finishing / independent review | [estate_decoration01_10](.runtime/model-quality/agent-rolling/estate_decoration01_10/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsEstate393DModels | robin_decoration01 / Ro-Miku RM-T2 / Dec | 2 | Parent finishing / independent review | [estate_decoration01_26](.runtime/model-quality/agent-rolling/estate_decoration01_26/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsEstate393DModels | robin_decoration01 / Sakura Curtain / Door Curtain | 4 | Parent finishing / independent review | [estate_decoration01_36](.runtime/model-quality/agent-rolling/estate_decoration01_36/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsEstate393DModels | robin_furniture04 / Ro-Miku SPA-HS / Bath | 6 | Parent finishing / independent review | [estate_furniture04_53](.runtime/model-quality/agent-rolling/estate_furniture04_53/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsEstate393DModels | robin_furniture_light01 / Ro-MG ASD / Desk | 6 | Parent finishing / independent review | [estate_light01_16](.runtime/model-quality/agent-rolling/estate_light01_16/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsEstate393DModels | robin_furniture_light01 / Ro-Miku GLC / Counter | 2 | Parent finishing / independent review | [estate_light01_46](.runtime/model-quality/agent-rolling/estate_light01_46/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsEstate393DModels | robin_furniture_light01 / Ro-Miku MA-VM02 / Machine | 2 | Parent finishing / independent review | [estate_light01_12](.runtime/model-quality/agent-rolling/estate_light01_12/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsEstate393DModels | robin_furniture_light01 / Ro-Miku MA-VT / Wardrobe | 4 | Parent finishing / independent review | [estate_light01_24](.runtime/model-quality/agent-rolling/estate_light01_24/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsEstate393DModels | robin_furniture_light01 / Ro-Miku SLT / table | 4 | Parent finishing / independent review | [estate_light01_28](.runtime/model-quality/agent-rolling/estate_light01_28/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsEstate393DModels | robin_furniture_light01 / Ro-Miku VAX-A / Dec | 2 | Parent finishing / independent review | [estate_light01_56](.runtime/model-quality/agent-rolling/estate_light01_56/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsEstate393DModels | robin_furniture_light01 / Ro-Miku VAX-G / Dec | 2 | Parent finishing / independent review | [estate_light01_62](.runtime/model-quality/agent-rolling/estate_light01_62/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsEstate393DModels | robin_furniture_light01 / Ro-Miku VAX-P / Dec | 2 | Parent finishing / independent review | [estate_light01_58](.runtime/model-quality/agent-rolling/estate_light01_58/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsEstate393DModels | robin_furniture_light01 / Ro-Miku VAX-R / Dec | 2 | Parent finishing / independent review | [estate_light01_60](.runtime/model-quality/agent-rolling/estate_light01_60/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsEstate393DModels | robin_light / Chinese Style / Wall Lamp | 4 | Parent finishing / independent review | [estate_robin_light_40](.runtime/model-quality/agent-rolling/estate_robin_light_40/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsEstate393DModels | robin_light / Live Music / Sign | 2 | Parent finishing / independent review | [estate_robin_light_14](.runtime/model-quality/agent-rolling/estate_robin_light_14/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsEstate393DModels | robin_light / Org-Dec Light01 / Wall Lamp | 4 | Parent finishing / independent review | [estate_robin_light_0](.runtime/model-quality/agent-rolling/estate_robin_light_0/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsEstate393DModels | robin_light / Org-Dec Light02 / Wall Lamp | 4 | Parent finishing / independent review | [estate_robin_light_4](.runtime/model-quality/agent-rolling/estate_robin_light_4/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsEstate393DModels | robin_light / Org-Dec Light03 / Wall Lamp | 4 | Parent finishing / independent review | [estate_robin_light_8](.runtime/model-quality/agent-rolling/estate_robin_light_8/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsEstate393DModels | robin_light / Ro-Miku Arsenal-L / Wall Lamp | 1 | Parent finishing / independent review | [estate_robin_light_46](.runtime/model-quality/agent-rolling/estate_robin_light_46/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsEstate393DModels | robin_light / Ro-Miku LKM / Shelves | 1 | Parent finishing / independent review | [estate_robin_light_21](.runtime/model-quality/agent-rolling/estate_robin_light_21/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsEstate393DModels | robin_light / Ro-Miku LKP / Shelves | 1 | Parent finishing / independent review | [estate_robin_light_20](.runtime/model-quality/agent-rolling/estate_robin_light_20/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsEstate393DModels | robin_light / Ro-Miku LSGT / Sign | 4 | Parent finishing / independent review | [estate_robin_light_16](.runtime/model-quality/agent-rolling/estate_robin_light_16/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsEstate393DModels | robin_light / Ro-Miku LSH / Shelves | 1 | Parent finishing / independent review | [estate_robin_light_22](.runtime/model-quality/agent-rolling/estate_robin_light_22/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsEstate393DModels | robin_light / Ro-Miku Lab-L / Wall Lamp | 1 | Parent finishing / independent review | [estate_robin_light_45](.runtime/model-quality/agent-rolling/estate_robin_light_45/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsEstate393DModels | robin_light / Ro-Miku Main-L / Wall Lamp | 1 | Parent finishing / independent review | [estate_robin_light_44](.runtime/model-quality/agent-rolling/estate_robin_light_44/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsEstate393DModels | robin_light / Ro-Miku Pub-L / Wall Lamp | 1 | Parent finishing / independent review | [estate_robin_light_47](.runtime/model-quality/agent-rolling/estate_robin_light_47/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsEstate393DModels | robin_light / Ro-Miku RMSGT / Sign | 4 | Parent finishing / independent review | [estate_robin_light_32](.runtime/model-quality/agent-rolling/estate_robin_light_32/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsEstate393DModels | robin_light / Ro-Miku SPA-LG01 / Lights | 4 | Parent finishing / independent review | [estate_robin_light_24](.runtime/model-quality/agent-rolling/estate_robin_light_24/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsEstate393DModels | robin_light / Rusty Rifle / Sign | 2 | Parent finishing / independent review | [estate_robin_light_12](.runtime/model-quality/agent-rolling/estate_robin_light_12/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsEstate393DModels | robin_light / Track Light Lab / Wall Lamp | 2 | Parent finishing / independent review | [estate_robin_light_28](.runtime/model-quality/agent-rolling/estate_robin_light_28/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsEstate393DModels | robin_light / Track Light M / Wall Lamp | 2 | Parent finishing / independent review | [estate_robin_light_36](.runtime/model-quality/agent-rolling/estate_robin_light_36/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsEstate393DModels | robin_light / Track Light W / Wall Lamp | 2 | Parent finishing / independent review | [estate_robin_light_38](.runtime/model-quality/agent-rolling/estate_robin_light_38/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsEstate393DModels | robin_rugs01 / Ro-Miku 6B-Rug | 6 | Parent finishing / independent review | [estate_robin_rugs01_0](.runtime/model-quality/agent-rolling/estate_robin_rugs01_0/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsEstate393DModels | robin_rugs01 / Ro-Miku 6GL-Rug | 6 | Parent finishing / independent review | [estate_robin_rugs01_32](.runtime/model-quality/agent-rolling/estate_robin_rugs01_32/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsEstate393DModels | robin_rugs01 / Ro-Miku 6GR-Rug | 6 | Parent finishing / independent review | [estate_robin_rugs01_40](.runtime/model-quality/agent-rolling/estate_robin_rugs01_40/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsEstate393DModels | robin_rugs01 / Ro-Miku BR-Rug01 | 4 | Parent finishing / independent review | [estate_robin_rugs01_8](.runtime/model-quality/agent-rolling/estate_robin_rugs01_8/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsEstate393DModels | robin_rugs01 / Ro-Miku BR-Rug02 | 4 | Parent finishing / independent review | [estate_robin_rugs01_12](.runtime/model-quality/agent-rolling/estate_robin_rugs01_12/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsEstate393DModels | robin_rugs01 / Ro-Miku SP-Rug01 | 4 | Parent finishing / independent review | [estate_robin_rugs01_24](.runtime/model-quality/agent-rolling/estate_robin_rugs01_24/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsEstate393DModels | robin_rugs01 / Ro-Miku SP-Rug02 | 4 | Parent finishing / independent review | [estate_robin_rugs01_28](.runtime/model-quality/agent-rolling/estate_robin_rugs01_28/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsEstate393DModels | robin_rugs01 / Ro-Miku SPA-Rug01 | 4 | Parent finishing / independent review | [estate_robin_rugs01_16](.runtime/model-quality/agent-rolling/estate_robin_rugs01_16/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsEstate393DModels | robin_rugs01 / Ro-Miku SPA-Rug02 | 4 | Parent finishing / independent review | [estate_robin_rugs01_20](.runtime/model-quality/agent-rolling/estate_robin_rugs01_20/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsEstate393DModels | robin_rugs01 / Ro-Miku SPA-Rug03 | 4 | Parent finishing / independent review | [estate_robin_rugs01_48](.runtime/model-quality/agent-rolling/estate_robin_rugs01_48/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsEstate393DModels | robin_stair01 / Railing | 20 | Parent finishing / independent review | [estate_robin_stair01_16](.runtime/model-quality/agent-rolling/estate_robin_stair01_16/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsHavenFall3DModels | HavenFall-Storage-01 / ESHF_Vegetable fall 01 | 8 | Approved / committed | [havenfall_storage01_48](.runtime/model-quality/agent-rolling/havenfall_storage01_48/REPORT.md) | e1c01cbab360f2a268fe1cdd0becf07020c9d244 |
| /root/luna_resume_sundries1 | cjsHavenFall3DModels | HavenFall-Storage-01 / ESHF_Vegetable fall 02 | 2 | Approved / committed | [havenfall_storage01_56](.runtime/model-quality/agent-rolling/havenfall_storage01_56/REPORT.md) | e1c01cbab360f2a268fe1cdd0becf07020c9d244 |
| /root/luna_resume_friend_table2 | cjsHavenFall3DModels | HavenFall-Storage-01 / ESHF_Vegetable_Crate01 | 1 | Approved / committed | [havenfall_storage01_32](.runtime/model-quality/agent-rolling/havenfall_storage01_32/REPORT.md) | e1c01cbab360f2a268fe1cdd0becf07020c9d244 |
| /root/luna_resume_oil_tank | cjsHavenFall3DModels | HavenFall-Storage-01 / ESHF_recordCrate01 | 1 | Approved / committed | [havenfall_storage01_80](.runtime/model-quality/agent-rolling/havenfall_storage01_80/REPORT.md) | e1c01cbab360f2a268fe1cdd0becf07020c9d244 |
| /root/luna_resume_office_desk | cjsHavenFall3DModels | HavenFall-Storage-01 / ESHF_recordDEC01 | 3 | Approved / committed | [havenfall_storage01_82](.runtime/model-quality/agent-rolling/havenfall_storage01_82/REPORT.md) | e1c01cbab360f2a268fe1cdd0becf07020c9d244 |
| /root/luna_resume_boiler_chair | cjsHavenFall3DModels | HavenFall-Storage-01 / ESHF_toycar01 | 1 | Approved / committed | [havenfall_storage01_85](.runtime/model-quality/agent-rolling/havenfall_storage01_85/REPORT.md) | e1c01cbab360f2a268fe1cdd0becf07020c9d244 |
| /root/luna_resume_friend_table1 | cjsHavenFall3DModels | HavenFall-Storage-01 / ESHF_Vegetable basket / GB01 | 1 | Approved / committed | [havenfall_storage01_34](.runtime/model-quality/agent-rolling/havenfall_storage01_34/REPORT.md) | acd0557e4f6553f0d7a26cabe2346523e33e8cd2 |
| /root/luna_resume_ladder | cjsHavenFall3DModels | HavenFall-Storage-01 / ESHF_Vegetable basket / GB02 | 1 | Approved / committed | [havenfall_storage01_35](.runtime/model-quality/agent-rolling/havenfall_storage01_35/REPORT.md) | acd0557e4f6553f0d7a26cabe2346523e33e8cd2 |
| /root/luna_resume_friend_table2 | cjsHavenFall3DModels | HavenFall-Storage-01 / ESHF_Vegetable basket / GB03 | 1 | Approved / committed | [havenfall_storage01_36](.runtime/model-quality/agent-rolling/havenfall_storage01_36/REPORT.md) | acd0557e4f6553f0d7a26cabe2346523e33e8cd2 |
| /root/luna_resume_friend_table1 | cjsHavenFall3DModels | HavenFall-Storage-01 / ESHF_Vegetable basket / GB04 | 1 | Approved / committed | [havenfall_storage01_37](.runtime/model-quality/agent-rolling/havenfall_storage01_37/REPORT.md) | acd0557e4f6553f0d7a26cabe2346523e33e8cd2 |
| /root/luna_resume_oil_tank | cjsHavenFall3DModels | HavenFall-Storage-01 / ESHF_Vegetable basket / GB05 | 1 | Approved / committed | [havenfall_storage01_38](.runtime/model-quality/agent-rolling/havenfall_storage01_38/REPORT.md) | acd0557e4f6553f0d7a26cabe2346523e33e8cd2 |
| /root/luna_resume_sundries1 | cjsHavenFall3DModels | HavenFall-Storage-01 / ESHF_Vegetable basket / GB06 | 1 | Approved / committed | [havenfall_storage01_39](.runtime/model-quality/agent-rolling/havenfall_storage01_39/REPORT.md) | acd0557e4f6553f0d7a26cabe2346523e33e8cd2 |
| /root/luna_resume_friend_table1 | cjsHavenFall3DModels | HavenFall-Storage-01 / ESHF_bookcase01 / Shelves | 4 | Parent finishing / independent review | [havenfall_storage01_96](.runtime/model-quality/agent-rolling/havenfall_storage01_96/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsHavenFall3DModels | HavenFall-Storage-01 / ESHF_bookcase02 / Shelves | 4 | Parent finishing / independent review | [havenfall_storage01_104](.runtime/model-quality/agent-rolling/havenfall_storage01_104/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsHavenFall3DModels | HavenFall-Storage-01 / ESHF_bookcase03 / Shelves | 2 | Parent finishing / independent review | [havenfall_storage01_106](.runtime/model-quality/agent-rolling/havenfall_storage01_106/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsHavenFall3DModels | HavenFall-Storage-01 / ESHF_bookcase04 / Shelves | 2 | Parent finishing / independent review | [havenfall_storage01_108](.runtime/model-quality/agent-rolling/havenfall_storage01_108/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsHavenFall3DModels | HavenFall-Storage-01 / ESHF_bookcase05 / Shelves | 4 | Parent finishing / independent review | [havenfall_storage01_110](.runtime/model-quality/agent-rolling/havenfall_storage01_110/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsHavenFall3DModels | HavenFall-Storage-01 / ESHF_clothes hanger01 / rope | 4 | Parent finishing / independent review | [havenfall_storage01_58](.runtime/model-quality/agent-rolling/havenfall_storage01_58/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsHavenFall3DModels | HavenFall-Storage-01 / ESHF_green_01 / Counter | 4 | Parent finishing / independent review | [havenfall_storage01_8](.runtime/model-quality/agent-rolling/havenfall_storage01_8/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsHavenFall3DModels | HavenFall-Storage-01 / ESHF_green_02 / Counter | 4 | Parent finishing / independent review | [havenfall_storage01_12](.runtime/model-quality/agent-rolling/havenfall_storage01_12/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsHavenFall3DModels | HavenFall-Storage-01 / ESHF_gunbox01 / Crate | 4 | Parent finishing / independent review | [havenfall_storage01_88](.runtime/model-quality/agent-rolling/havenfall_storage01_88/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsHavenFall3DModels | HavenFall-Storage-01 / ESHF_gunbox02 / Crate | 4 | Parent finishing / independent review | [havenfall_storage01_0](.runtime/model-quality/agent-rolling/havenfall_storage01_0/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsHavenFall3DModels | HavenFall-Storage-01 / ESHF_teapotcase01 / Shelves | 8 | Parent finishing / independent review | [havenfall_storage01_72](.runtime/model-quality/agent-rolling/havenfall_storage01_72/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsHavenFall3DModels | HavenFall-Storage-01 / ESHF_toy machine01 / Shelves | 2 | Parent finishing / independent review | [havenfall_storage01_64](.runtime/model-quality/agent-rolling/havenfall_storage01_64/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsHavenFall3DModels | HavenFall-Storage-02 / ESHF_Metal01 / Shelves | 4 | Approved / committed | [havenfall_storage02_56](.runtime/model-quality/agent-rolling/havenfall_storage02_56/REPORT.md) | 0588f44128dbb64655d699515bb218ae77044164 |
| /root/luna_resume_friend_table2 | cjsHavenFall3DModels | HavenFall-Storage-02 / ESHF_Metal02 / Shelves | 2 | Approved / committed | [havenfall_storage02_48](.runtime/model-quality/agent-rolling/havenfall_storage02_48/REPORT.md) | 0588f44128dbb64655d699515bb218ae77044164 |
| /root/luna_resume_ladder | cjsHavenFall3DModels | HavenFall-Storage-02 / ESHF_Metal03 / Shelves | 4 | Approved / committed | [havenfall_storage02_64](.runtime/model-quality/agent-rolling/havenfall_storage02_64/REPORT.md) | 0588f44128dbb64655d699515bb218ae77044164 |
| /root/luna_resume_boiler_table | cjsHavenFall3DModels | HavenFall-Storage-02 / ESHF_Metal04 / Shelves | 4 | Approved / committed | [havenfall_storage02_72](.runtime/model-quality/agent-rolling/havenfall_storage02_72/REPORT.md) | 0588f44128dbb64655d699515bb218ae77044164 |
| /root/luna_resume_friend_table1 | cjsHavenFall3DModels | HavenFall-Storage-02 / ESHF_Metal05 / Shelves | 2 | Approved / committed | [havenfall_storage02_80](.runtime/model-quality/agent-rolling/havenfall_storage02_80/REPORT.md) | 0588f44128dbb64655d699515bb218ae77044164 |
| /root/luna_resume_sundries1 | cjsHavenFall3DModels | HavenFall-Storage-02 / ESHF_bike01 / Shelves | 8 | Approved / committed | [havenfall_storage02_8](.runtime/model-quality/agent-rolling/havenfall_storage02_8/REPORT.md) | 502c0ce33adcf88d8c85383c42e836ebe15d8fa0 |
| /root/luna_resume_boiler_chair | cjsHavenFall3DModels | HavenFall-Storage-02 / ESHF_bookcase05 / Shelves | 2 | Approved / committed | [havenfall_storage02_104](.runtime/model-quality/agent-rolling/havenfall_storage02_104/REPORT.md) | d337661f0d1d38863ffabff4ec588c23872aec3a |
| /root/luna_resume_friend_table2 | cjsHavenFall3DModels | HavenFall-Storage-02 / ESHF_bookcase06 / Shelves | 2 | Approved / committed | [havenfall_storage02_105](.runtime/model-quality/agent-rolling/havenfall_storage02_105/REPORT.md) | d337661f0d1d38863ffabff4ec588c23872aec3a |
| /root/luna_resume_friend_table1 | cjsHavenFall3DModels | HavenFall-Storage-02 / ESHF_bookcase07 / Fireplace | 3 | Approved / committed | [havenfall_storage02_120](.runtime/model-quality/agent-rolling/havenfall_storage02_120/REPORT.md) | d059673dec9f8ae9ddf58e2222d4e40f04a51c1e |
| /root/luna_resume_oil_tank | cjsHavenFall3DModels | HavenFall-Storage-02 / ESHF_fish01 / box | 1 | Approved / committed | [havenfall_storage02_24](.runtime/model-quality/agent-rolling/havenfall_storage02_24/REPORT.md) | bf0bd998f2bad485927aeb0a51a1db0cd607ad73 |
| /root/luna_resume_ladder | cjsHavenFall3DModels | HavenFall-Storage-02 / ESHF_fruit01 / box | 1 | Approved / committed | [havenfall_storage02_26](.runtime/model-quality/agent-rolling/havenfall_storage02_26/REPORT.md) | bf0bd998f2bad485927aeb0a51a1db0cd607ad73 |
| /root/luna_resume_office_desk | cjsHavenFall3DModels | HavenFall-Storage-02 / ESHF_gunny01 / bag | 2 | Approved / committed | [havenfall_storage02_37](.runtime/model-quality/agent-rolling/havenfall_storage02_37/REPORT.md) | bf0bd998f2bad485927aeb0a51a1db0cd607ad73 |
| /root/luna_resume_boiler_table | cjsHavenFall3DModels | HavenFall-Storage-02 / ESHF_hole / blackcat | 1 | Approved / committed | [havenfall_storage02_96](.runtime/model-quality/agent-rolling/havenfall_storage02_96/REPORT.md) | a15b86d23491a168ba137f0620c89c816f23740b |
| /root/luna_resume_sundries1 | cjsHavenFall3DModels | HavenFall-Storage-02 / ESHF_hole / monkey | 1 | Approved / committed | [havenfall_storage02_90](.runtime/model-quality/agent-rolling/havenfall_storage02_90/REPORT.md) | a15b86d23491a168ba137f0620c89c816f23740b |
| /root/luna_resume_unicorn | cjsHavenFall3DModels | HavenFall-Storage-02 / ESHF_hole / rabbit | 1 | Approved / committed | [havenfall_storage02_100](.runtime/model-quality/agent-rolling/havenfall_storage02_100/REPORT.md) | a15b86d23491a168ba137f0620c89c816f23740b |
| /root/luna_resume_friend_table2 | cjsHavenFall3DModels | HavenFall-Storage-02 / ESHF_hole / sheep | 1 | Approved / committed | [havenfall_storage02_88](.runtime/model-quality/agent-rolling/havenfall_storage02_88/REPORT.md) | a15b86d23491a168ba137f0620c89c816f23740b |
| /root/luna_resume_boiler_chair | cjsHavenFall3DModels | HavenFall-Storage-02 / ESHF_miltool01 / box | 4 | Approved / committed | [havenfall_storage02_40](.runtime/model-quality/agent-rolling/havenfall_storage02_40/REPORT.md) | bf0bd998f2bad485927aeb0a51a1db0cd607ad73 |
| /root/luna_resume_oil_tank | cjsHavenFall3DModels | HavenFall-Storage-02 / ESHF_milwooden01 / box | 4 | Approved / committed | [havenfall_storage02_33](.runtime/model-quality/agent-rolling/havenfall_storage02_33/REPORT.md) | bf0bd998f2bad485927aeb0a51a1db0cd607ad73 |
| /root/luna_resume_ladder | cjsHavenFall3DModels | HavenFall-Storage-02 / ESHF_milwooden02 / box | 1 | Approved / committed | [havenfall_storage02_32](.runtime/model-quality/agent-rolling/havenfall_storage02_32/REPORT.md) | bf0bd998f2bad485927aeb0a51a1db0cd607ad73 |
| /root/luna_resume_office_desk | cjsHavenFall3DModels | HavenFall-Storage-02 / ESHF_milwooden03 / box | 2 | Approved / committed | [havenfall_storage02_52](.runtime/model-quality/agent-rolling/havenfall_storage02_52/REPORT.md) | f1e9bd57ae1bf4d331a39ac563da7aee3f502639 |
| /root/luna_resume_sundries1 | cjsHavenFall3DModels | HavenFall-Storage-02 / ESHF_rice01 / box | 1 | Approved / committed | [havenfall_storage02_30](.runtime/model-quality/agent-rolling/havenfall_storage02_30/REPORT.md) | bf0bd998f2bad485927aeb0a51a1db0cd607ad73 |
| /root/luna_resume_friend_table1 | cjsHavenFall3DModels | HavenFall-bathroom-01 / ESHF_Medicine / Cabinet | 4 | Parent finishing / independent review | [havenfall_bathroom01_20](.runtime/model-quality/agent-rolling/havenfall_bathroom01_20/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsHavenFall3DModels | HavenFall-bathroom-01 / ESHF_flower_Standing / Sink | 4 | Parent finishing / independent review | [havenfall_bathroom01_40](.runtime/model-quality/agent-rolling/havenfall_bathroom01_40/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsHavenFall3DModels | HavenFall-bathroom-01 / ESHF_flower_ad / Toilet | 4 | Parent finishing / independent review | [havenfall_bathroom01_8](.runtime/model-quality/agent-rolling/havenfall_bathroom01_8/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsHavenFall3DModels | HavenFall-bathroom-01 / ESHF_flower_hanging / Toilet | 4 | Parent finishing / independent review | [havenfall_bathroom01_16](.runtime/model-quality/agent-rolling/havenfall_bathroom01_16/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsHavenFall3DModels | HavenFall-bathroom-01 / ESHF_flower_hanging2 / Sink | 4 | Parent finishing / independent review | [havenfall_bathroom01_42](.runtime/model-quality/agent-rolling/havenfall_bathroom01_42/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsHavenFall3DModels | HavenFall-bathroom-01 / ESHF_flower_lo / Toilet | 4 | Parent finishing / independent review | [havenfall_bathroom01_12](.runtime/model-quality/agent-rolling/havenfall_bathroom01_12/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsHavenFall3DModels | HavenFall-bathroom-01 / ESHF_trash_Deluxe / Shower | 2 | Parent finishing / independent review | [havenfall_bathroom01_30](.runtime/model-quality/agent-rolling/havenfall_bathroom01_30/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsHavenFall3DModels | HavenFall-bathroom-01 / ESHF_trash_Large Deluxe / Bath | 8 | Parent finishing / independent review | [havenfall_bathroom01_24](.runtime/model-quality/agent-rolling/havenfall_bathroom01_24/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsHavenFall3DModels | HavenFall-canopy-01 / ESHF_dark blue01 / Canopy | 10 | Parent finishing / independent review | [havenfall_canopy01_8](.runtime/model-quality/agent-rolling/havenfall_canopy01_8/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsHavenFall3DModels | HavenFall-canopy-01 / ESHF_dark blue02 / Canopy | 10 | Parent finishing / independent review | [havenfall_canopy01_9](.runtime/model-quality/agent-rolling/havenfall_canopy01_9/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsHavenFall3DModels | HavenFall-canopy-01 / ESHF_dark blue03 / Canopy | 10 | Parent finishing / independent review | [havenfall_canopy01_10](.runtime/model-quality/agent-rolling/havenfall_canopy01_10/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsHavenFall3DModels | HavenFall-canopy-01 / ESHF_dark blue04 / Canopy | 10 | Parent finishing / independent review | [havenfall_canopy01_11](.runtime/model-quality/agent-rolling/havenfall_canopy01_11/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsHavenFall3DModels | HavenFall-canopy-01 / ESHF_dark blue05 / Canopy | 10 | Parent finishing / independent review | [havenfall_canopy01_12](.runtime/model-quality/agent-rolling/havenfall_canopy01_12/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsHavenFall3DModels | HavenFall-conuters-01 / ESHF_messy 01 / Counter | 4 | Parent finishing / independent review | [havenfall_conuters01_9](.runtime/model-quality/agent-rolling/havenfall_conuters01_9/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsHavenFall3DModels | HavenFall-conuters-01 / ESHF_messy 02 / Counter | 4 | Parent finishing / independent review | [havenfall_conuters01_17](.runtime/model-quality/agent-rolling/havenfall_conuters01_17/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsHavenFall3DModels | HavenFall-conuters-01 / ESHF_messy 03 / Counter | 4 | Parent finishing / independent review | [havenfall_conuters01_25](.runtime/model-quality/agent-rolling/havenfall_conuters01_25/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsHavenFall3DModels | HavenFall-conuters-01 / ESHF_messy 04 / Counter | 2 | Parent finishing / independent review | [havenfall_conuters01_48](.runtime/model-quality/agent-rolling/havenfall_conuters01_48/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsHavenFall3DModels | HavenFall-conuters-01 / ESHF_messy 05 / Counter | 2 | Parent finishing / independent review | [havenfall_conuters01_52](.runtime/model-quality/agent-rolling/havenfall_conuters01_52/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsHavenFall3DModels | HavenFall-conuters-01 / ESHF_messy 06 / Counter | 2 | Parent finishing / independent review | [havenfall_conuters01_56](.runtime/model-quality/agent-rolling/havenfall_conuters01_56/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsHavenFall3DModels | HavenFall-conuters-01 / ESHF_messy 07 / Counter | 4 | Parent finishing / independent review | [havenfall_conuters01_72](.runtime/model-quality/agent-rolling/havenfall_conuters01_72/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsHavenFall3DModels | HavenFall-conuters-01 / ESHF_messy corner01 / Counter | 4 | Parent finishing / independent review | [havenfall_conuters01_8](.runtime/model-quality/agent-rolling/havenfall_conuters01_8/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsHavenFall3DModels | HavenFall-conuters-01 / ESHF_messy corner02 / Counter | 4 | Parent finishing / independent review | [havenfall_conuters01_16](.runtime/model-quality/agent-rolling/havenfall_conuters01_16/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsHavenFall3DModels | HavenFall-conuters-01 / ESHF_messy corner03 / Counter | 4 | Parent finishing / independent review | [havenfall_conuters01_24](.runtime/model-quality/agent-rolling/havenfall_conuters01_24/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsHavenFall3DModels | HavenFall-conuters-01 / ESHF_messy hanging 01 / Counter | 3 | Parent finishing / independent review | [havenfall_conuters01_32](.runtime/model-quality/agent-rolling/havenfall_conuters01_32/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsHavenFall3DModels | HavenFall-conuters-01 / ESHF_messy hanging 02 / Counter | 3 | Parent finishing / independent review | [havenfall_conuters01_35](.runtime/model-quality/agent-rolling/havenfall_conuters01_35/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsHavenFall3DModels | HavenFall-conuters-01 / ESHF_messy hanging 03 / Counter | 3 | Parent finishing / independent review | [havenfall_conuters01_40](.runtime/model-quality/agent-rolling/havenfall_conuters01_40/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsHavenFall3DModels | HavenFall-conuters-01 / ESHF_messy hanging 05 / Counter | 2 | Parent finishing / independent review | [havenfall_conuters01_60](.runtime/model-quality/agent-rolling/havenfall_conuters01_60/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsHavenFall3DModels | HavenFall-conuters-01 / ESHF_messy hanging 06 / Counter | 2 | Parent finishing / independent review | [havenfall_conuters01_64](.runtime/model-quality/agent-rolling/havenfall_conuters01_64/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsHavenFall3DModels | HavenFall-conuters-01 / ESHF_messy hanging 07 / Counter | 2 | Parent finishing / independent review | [havenfall_conuters01_68](.runtime/model-quality/agent-rolling/havenfall_conuters01_68/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsHavenFall3DModels | HavenFall-decorate-01 / ESHF_books sculpture | 1 | Parent finishing / independent review | [havenfall_decorate01_80](.runtime/model-quality/agent-rolling/havenfall_decorate01_80/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsHavenFall3DModels | HavenFall-decorate-01 / ESHF_dressing model01 | 13 | Parent finishing / independent review | [havenfall_decorate01_88](.runtime/model-quality/agent-rolling/havenfall_decorate01_88/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsHavenFall3DModels | HavenFall-decorate-01 / ESHF_flower vase | 2 | Parent finishing / independent review | [havenfall_decorate01_117](.runtime/model-quality/agent-rolling/havenfall_decorate01_117/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsHavenFall3DModels | HavenFall-decorate-01 / ESHF_golden sculpture | 2 | Parent finishing / independent review | [havenfall_decorate01_69](.runtime/model-quality/agent-rolling/havenfall_decorate01_69/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsHavenFall3DModels | HavenFall-decorate-01 / ESHF_electronic game01 / Machine | 5 | Parent finishing / independent review | [havenfall_decorate01_104](.runtime/model-quality/agent-rolling/havenfall_decorate01_104/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsHavenFall3DModels | HavenFall-decorate-01 / ESHF_electronic game02 / Machine | 3 | Parent finishing / independent review | [havenfall_decorate01_108](.runtime/model-quality/agent-rolling/havenfall_decorate01_108/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsHavenFall3DModels | HavenFall-decorate-01 / ESHF_electronic game03 / Machine | 4 | Parent finishing / independent review | [havenfall_decorate01_112](.runtime/model-quality/agent-rolling/havenfall_decorate01_112/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsHavenFall3DModels | HavenFall-decorate-01 / ESHF_farming box01 / case | 3 | Parent finishing / independent review | [havenfall_decorate01_48](.runtime/model-quality/agent-rolling/havenfall_decorate01_48/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsHavenFall3DModels | HavenFall-decorate-01 / ESHF_farming box02 / case | 3 | Parent finishing / independent review | [havenfall_decorate01_51](.runtime/model-quality/agent-rolling/havenfall_decorate01_51/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsHavenFall3DModels | HavenFall-decorate-01 / ESHF_farming box03 / case | 3 | Parent finishing / independent review | [havenfall_decorate01_46](.runtime/model-quality/agent-rolling/havenfall_decorate01_46/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsHavenFall3DModels | HavenFall-decorate-01 / ESHF_farming box04 / case | 3 | Parent finishing / independent review | [havenfall_decorate01_56](.runtime/model-quality/agent-rolling/havenfall_decorate01_56/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsHavenFall3DModels | HavenFall-decorate-01 / ESHF_farming box05 / case | 3 | Parent finishing / independent review | [havenfall_decorate01_59](.runtime/model-quality/agent-rolling/havenfall_decorate01_59/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsHavenFall3DModels | HavenFall-decorate-01 / ESHF_farming box06 / case | 3 | Parent finishing / independent review | [havenfall_decorate01_47](.runtime/model-quality/agent-rolling/havenfall_decorate01_47/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsHavenFall3DModels | HavenFall-decorate-01 / ESHF_photography 02 / equipment | 2 | Parent finishing / independent review | [havenfall_decorate01_83](.runtime/model-quality/agent-rolling/havenfall_decorate01_83/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsHavenFall3DModels | HavenFall-decorate-01 / ESHF_photography 03 / equipment | 2 | Parent finishing / independent review | [havenfall_decorate01_85](.runtime/model-quality/agent-rolling/havenfall_decorate01_85/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsHavenFall3DModels | HavenFall-decorate-01 / ESHF_photography 04 / equipment | 2 | Parent finishing / independent review | [havenfall_decorate01_87](.runtime/model-quality/agent-rolling/havenfall_decorate01_87/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsHavenFall3DModels | HavenFall-decorate-01 / ESHF_toy doll / Lolita | 2 | Parent finishing / independent review | [havenfall_decorate01_102](.runtime/model-quality/agent-rolling/havenfall_decorate01_102/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsHavenFall3DModels | HavenFall-decorate-02 / ESHF_cardeve01 / Painting | 2 | Parent finishing / independent review | [havenfall_decorate02_80](.runtime/model-quality/agent-rolling/havenfall_decorate02_80/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsHavenFall3DModels | HavenFall-decorate-02 / ESHF_cardeve02 / Painting | 2 | Parent finishing / independent review | [havenfall_decorate02_82](.runtime/model-quality/agent-rolling/havenfall_decorate02_82/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsHavenFall3DModels | HavenFall-decorate-02 / ESHF_cardeve03 / Painting | 2 | Parent finishing / independent review | [havenfall_decorate02_84](.runtime/model-quality/agent-rolling/havenfall_decorate02_84/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsHavenFall3DModels | HavenFall-decorate-02 / ESHF_cardeve04 / Painting | 2 | Parent finishing / independent review | [havenfall_decorate02_86](.runtime/model-quality/agent-rolling/havenfall_decorate02_86/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsHavenFall3DModels | HavenFall-decorate-02 / ESHF_flower01 / Painting | 2 | Parent finishing / independent review | [havenfall_decorate02_72](.runtime/model-quality/agent-rolling/havenfall_decorate02_72/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsHavenFall3DModels | HavenFall-decorate-02 / ESHF_lady01 / Painting | 2 | Parent finishing / independent review | [havenfall_decorate02_76](.runtime/model-quality/agent-rolling/havenfall_decorate02_76/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsHavenFall3DModels | HavenFall-decorate-02 / ESHF_lady02 / Painting | 2 | Parent finishing / independent review | [havenfall_decorate02_78](.runtime/model-quality/agent-rolling/havenfall_decorate02_78/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsHavenFall3DModels | HavenFall-decorate-02 / ESHF_mona01 / Painting | 2 | Parent finishing / independent review | [havenfall_decorate02_74](.runtime/model-quality/agent-rolling/havenfall_decorate02_74/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsHavenFall3DModels | HavenFall-decorate-02 / ESHF_movie01 / Painting | 2 | Parent finishing / independent review | [havenfall_decorate02_8](.runtime/model-quality/agent-rolling/havenfall_decorate02_8/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsHavenFall3DModels | HavenFall-decorate-02 / ESHF_movie02 / Painting | 2 | Parent finishing / independent review | [havenfall_decorate02_10](.runtime/model-quality/agent-rolling/havenfall_decorate02_10/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsHavenFall3DModels | HavenFall-decorate-02 / ESHF_movie03 / Painting | 2 | Parent finishing / independent review | [havenfall_decorate02_12](.runtime/model-quality/agent-rolling/havenfall_decorate02_12/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsHavenFall3DModels | HavenFall-decorate-02 / ESHF_movie04 / Painting | 2 | Parent finishing / independent review | [havenfall_decorate02_14](.runtime/model-quality/agent-rolling/havenfall_decorate02_14/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsHavenFall3DModels | HavenFall-decorate-02 / ESHF_movie05 / Painting | 2 | Parent finishing / independent review | [havenfall_decorate02_16](.runtime/model-quality/agent-rolling/havenfall_decorate02_16/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsHavenFall3DModels | HavenFall-decorate-02 / ESHF_movie06 / Painting | 2 | Parent finishing / independent review | [havenfall_decorate02_18](.runtime/model-quality/agent-rolling/havenfall_decorate02_18/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsHavenFall3DModels | HavenFall-decorate-02 / ESHF_movie07 / Painting | 2 | Parent finishing / independent review | [havenfall_decorate02_20](.runtime/model-quality/agent-rolling/havenfall_decorate02_20/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsHavenFall3DModels | HavenFall-decorate-02 / ESHF_movie08 / Painting | 2 | Parent finishing / independent review | [havenfall_decorate02_22](.runtime/model-quality/agent-rolling/havenfall_decorate02_22/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsHavenFall3DModels | HavenFall-decorate-02 / ESHF_movie09 / Painting | 2 | Parent finishing / independent review | [havenfall_decorate02_24](.runtime/model-quality/agent-rolling/havenfall_decorate02_24/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsHavenFall3DModels | HavenFall-decorate-02 / ESHF_movie10 / Painting | 2 | Parent finishing / independent review | [havenfall_decorate02_26](.runtime/model-quality/agent-rolling/havenfall_decorate02_26/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsHavenFall3DModels | HavenFall-decorate-02 / ESHF_movie11 / Painting | 2 | Parent finishing / independent review | [havenfall_decorate02_28](.runtime/model-quality/agent-rolling/havenfall_decorate02_28/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsHavenFall3DModels | HavenFall-decorate-02 / ESHF_movie12 / Painting | 2 | Parent finishing / independent review | [havenfall_decorate02_30](.runtime/model-quality/agent-rolling/havenfall_decorate02_30/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsHavenFall3DModels | HavenFall-decorate-02 / ESHF_movie13 / Painting | 2 | Parent finishing / independent review | [havenfall_decorate02_32](.runtime/model-quality/agent-rolling/havenfall_decorate02_32/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsHavenFall3DModels | HavenFall-decorate-02 / ESHF_movie14 / Painting | 2 | Parent finishing / independent review | [havenfall_decorate02_34](.runtime/model-quality/agent-rolling/havenfall_decorate02_34/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsHavenFall3DModels | HavenFall-decorate-02 / ESHF_movie15 / Painting | 2 | Parent finishing / independent review | [havenfall_decorate02_36](.runtime/model-quality/agent-rolling/havenfall_decorate02_36/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsHavenFall3DModels | HavenFall-decorate-02 / ESHF_movie16 / Painting | 2 | Parent finishing / independent review | [havenfall_decorate02_38](.runtime/model-quality/agent-rolling/havenfall_decorate02_38/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsHavenFall3DModels | HavenFall-decorate-02 / ESHF_movie17 / Painting | 2 | Parent finishing / independent review | [havenfall_decorate02_40](.runtime/model-quality/agent-rolling/havenfall_decorate02_40/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsHavenFall3DModels | HavenFall-decorate-02 / ESHF_oldmap01 / Painting | 4 | Parent finishing / independent review | [havenfall_decorate02_42](.runtime/model-quality/agent-rolling/havenfall_decorate02_42/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsHavenFall3DModels | HavenFall-decorate-02 / ESHF_oldmap02 / Painting | 6 | Parent finishing / independent review | [havenfall_decorate02_56](.runtime/model-quality/agent-rolling/havenfall_decorate02_56/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsHavenFall3DModels | HavenFall-decorate-02 / ESHF_walladver01 / Painting01 | 2 | Parent finishing / independent review | [havenfall_decorate02_48](.runtime/model-quality/agent-rolling/havenfall_decorate02_48/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsHavenFall3DModels | HavenFall-decorate-02 / ESHF_walladver01 / Painting02 | 2 | Parent finishing / independent review | [havenfall_decorate02_49](.runtime/model-quality/agent-rolling/havenfall_decorate02_49/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsHavenFall3DModels | HavenFall-decorate-02 / ESHF_walladver01 / Painting03 | 2 | Parent finishing / independent review | [havenfall_decorate02_50](.runtime/model-quality/agent-rolling/havenfall_decorate02_50/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsHavenFall3DModels | HavenFall-decorate-02 / ESHF_walladver01 / Painting04 | 2 | Parent finishing / independent review | [havenfall_decorate02_46](.runtime/model-quality/agent-rolling/havenfall_decorate02_46/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsHavenFall3DModels | HavenFall-decorate-02 / ESHF_walladver01 / Painting05 | 2 | Parent finishing / independent review | [havenfall_decorate02_47](.runtime/model-quality/agent-rolling/havenfall_decorate02_47/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsHavenFall3DModels | HavenFall-decorate-02 / ESHF_walladver02 / Painting01 | 2 | Parent finishing / independent review | [havenfall_decorate02_64](.runtime/model-quality/agent-rolling/havenfall_decorate02_64/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsHavenFall3DModels | HavenFall-decorate-02 / ESHF_walladver02 / Painting02 | 2 | Parent finishing / independent review | [havenfall_decorate02_65](.runtime/model-quality/agent-rolling/havenfall_decorate02_65/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsHavenFall3DModels | HavenFall-decorate-02 / ESHF_walladver02 / Painting03 | 2 | Parent finishing / independent review | [havenfall_decorate02_66](.runtime/model-quality/agent-rolling/havenfall_decorate02_66/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsHavenFall3DModels | HavenFall-decorate-02 / ESHF_walladver02 / Painting04 | 2 | Parent finishing / independent review | [havenfall_decorate02_62](.runtime/model-quality/agent-rolling/havenfall_decorate02_62/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsHavenFall3DModels | HavenFall-decorate-02 / ESHF_walladver02 / Painting05 | 2 | Parent finishing / independent review | [havenfall_decorate02_63](.runtime/model-quality/agent-rolling/havenfall_decorate02_63/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsHavenFall3DModels | HavenFall-decorate-02 / ESHF_walladver03 / Painting01 | 1 | Parent finishing / independent review | [havenfall_decorate02_88](.runtime/model-quality/agent-rolling/havenfall_decorate02_88/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsHavenFall3DModels | HavenFall-decorate-02 / ESHF_walladver03 / Painting02 | 1 | Parent finishing / independent review | [havenfall_decorate02_89](.runtime/model-quality/agent-rolling/havenfall_decorate02_89/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsHavenFall3DModels | HavenFall-decorate-02 / ESHF_walladver03 / Painting03 | 1 | Parent finishing / independent review | [havenfall_decorate02_90](.runtime/model-quality/agent-rolling/havenfall_decorate02_90/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsHavenFall3DModels | HavenFall-decorate-02 / ESHF_walladver03 / Painting04 | 1 | Parent finishing / independent review | [havenfall_decorate02_91](.runtime/model-quality/agent-rolling/havenfall_decorate02_91/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsHavenFall3DModels | HavenFall-decorate-02 / ESHF_walladver03 / Painting05 | 1 | Parent finishing / independent review | [havenfall_decorate02_92](.runtime/model-quality/agent-rolling/havenfall_decorate02_92/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsHavenFall3DModels | HavenFall-decorate-02 / ESHF_walladver03 / Painting06 | 1 | Parent finishing / independent review | [havenfall_decorate02_93](.runtime/model-quality/agent-rolling/havenfall_decorate02_93/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsHavenFall3DModels | HavenFall-decorate-02 / ESHF_walladver04 / Painting01 | 1 | Parent finishing / independent review | [havenfall_decorate02_96](.runtime/model-quality/agent-rolling/havenfall_decorate02_96/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsHavenFall3DModels | HavenFall-decorate-02 / ESHF_walladver04 / Painting02 | 1 | Parent finishing / independent review | [havenfall_decorate02_97](.runtime/model-quality/agent-rolling/havenfall_decorate02_97/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsHavenFall3DModels | HavenFall-decorate-02 / ESHF_walladver04 / Painting03 | 1 | Parent finishing / independent review | [havenfall_decorate02_98](.runtime/model-quality/agent-rolling/havenfall_decorate02_98/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsHavenFall3DModels | HavenFall-decorate-02 / ESHF_walladver04 / Painting04 | 1 | Parent finishing / independent review | [havenfall_decorate02_99](.runtime/model-quality/agent-rolling/havenfall_decorate02_99/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsHavenFall3DModels | HavenFall-decorate-03 / ESHF_decoration | 8 | Parent finishing / independent review | [havenfall_decorate03_41](.runtime/model-quality/agent-rolling/havenfall_decorate03_41/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsHavenFall3DModels | HavenFall-decorate-03 / ESHF_furrack0 / case | 4 | Parent finishing / independent review | [havenfall_decorate03_36](.runtime/model-quality/agent-rolling/havenfall_decorate03_36/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsHavenFall3DModels | HavenFall-decorate-03 / ESHF_furrack01 / Crate | 2 | Parent finishing / independent review | [havenfall_decorate03_20](.runtime/model-quality/agent-rolling/havenfall_decorate03_20/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsHavenFall3DModels | HavenFall-decorate-03 / ESHF_furrack02 / case | 4 | Parent finishing / independent review | [havenfall_decorate03_8](.runtime/model-quality/agent-rolling/havenfall_decorate03_8/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsHavenFall3DModels | HavenFall-decorate-03 / ESHF_furrack03 / case | 4 | Parent finishing / independent review | [havenfall_decorate03_12](.runtime/model-quality/agent-rolling/havenfall_decorate03_12/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsHavenFall3DModels | HavenFall-decorate-03 / ESHF_furrack04 / case | 4 | Parent finishing / independent review | [havenfall_decorate03_24](.runtime/model-quality/agent-rolling/havenfall_decorate03_24/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsHavenFall3DModels | HavenFall-decorate-03 / ESHF_furrack05 / case | 4 | Parent finishing / independent review | [havenfall_decorate03_28](.runtime/model-quality/agent-rolling/havenfall_decorate03_28/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsHavenFall3DModels | HavenFall-decorate-03 / ESHF_furrack06 / case | 4 | Parent finishing / independent review | [havenfall_decorate03_32](.runtime/model-quality/agent-rolling/havenfall_decorate03_32/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsHavenFall3DModels | HavenFall-decorate-03 / ESHF_sculpture01 / angle | 2 | Parent finishing / independent review | [havenfall_decorate03_46](.runtime/model-quality/agent-rolling/havenfall_decorate03_46/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsHavenFall3DModels | HavenFall-decorate-03 / ESHF_sculpture02 / case | 2 | Parent finishing / independent review | [havenfall_decorate03_48](.runtime/model-quality/agent-rolling/havenfall_decorate03_48/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsHavenFall3DModels | HavenFall-doors-01 / ESHF_Door | 4 | Parent finishing / independent review | [havenfall_doors01_116](.runtime/model-quality/agent-rolling/havenfall_doors01_116/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsHavenFall3DModels | HavenFall-f_wallvines-01 / ESHF_flower floor | 7 | Parent finishing / independent review | [havenfall_f_wallvines01_75](.runtime/model-quality/agent-rolling/havenfall_f_wallvines01_75/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsHavenFall3DModels | HavenFall-f_wallvines-01 / ESHF_flower wall | 19 | Parent finishing / independent review | [havenfall_f_wallvines01_72](.runtime/model-quality/agent-rolling/havenfall_f_wallvines01_72/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsHavenFall3DModels | HavenFall-f_wallvines-02 / ESHF_flower bad03 | 1 | Parent finishing / independent review | [havenfall_f_wallvines02_32](.runtime/model-quality/agent-rolling/havenfall_f_wallvines02_32/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsHavenFall3DModels | HavenFall-f_wallvines-02 / ESHF_flower wall | 41 | Parent finishing / independent review | [havenfall_f_wallvines02_0](.runtime/model-quality/agent-rolling/havenfall_f_wallvines02_0/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsHavenFall3DModels | HavenFall-f_wallvines-02 / ESHF_flowers | 8 | Parent finishing / independent review | [havenfall_f_wallvines02_92](.runtime/model-quality/agent-rolling/havenfall_f_wallvines02_92/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsHavenFall3DModels | HavenFall-f_wallvines-02 / ESHF_flowershop | 6 | Parent finishing / independent review | [havenfall_f_wallvines02_93](.runtime/model-quality/agent-rolling/havenfall_f_wallvines02_93/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsHavenFall3DModels | HavenFall-f_wallvines-02 / ESHF_nest | 1 | Parent finishing / independent review | [havenfall_f_wallvines02_113](.runtime/model-quality/agent-rolling/havenfall_f_wallvines02_113/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsHavenFall3DModels | HavenFall-f_wallvines-02 / ESHF_flower bad01 / case | 4 | Parent finishing / independent review | [havenfall_f_wallvines02_24](.runtime/model-quality/agent-rolling/havenfall_f_wallvines02_24/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsHavenFall3DModels | HavenFall-f_wallvines-02 / ESHF_flower bad02 / case | 4 | Parent finishing / independent review | [havenfall_f_wallvines02_28](.runtime/model-quality/agent-rolling/havenfall_f_wallvines02_28/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsHavenFall3DModels | HavenFall-f_wallvines-02 / ESHF_flower bad03 / case | 4 | Parent finishing / independent review | [havenfall_f_wallvines02_64](.runtime/model-quality/agent-rolling/havenfall_f_wallvines02_64/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsHavenFall3DModels | HavenFall-f_wallvines-02 / ESHF_flower bad04 / case | 4 | Parent finishing / independent review | [havenfall_f_wallvines02_104](.runtime/model-quality/agent-rolling/havenfall_f_wallvines02_104/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsHavenFall3DModels | HavenFall-f_wallvines-02 / ESHF_flower bad05 / case | 2 | Parent finishing / independent review | [havenfall_f_wallvines02_72](.runtime/model-quality/agent-rolling/havenfall_f_wallvines02_72/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsHavenFall3DModels | HavenFall-f_wallvines-02 / ESHF_flower bad06 / case | 2 | Parent finishing / independent review | [havenfall_f_wallvines02_74](.runtime/model-quality/agent-rolling/havenfall_f_wallvines02_74/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsHavenFall3DModels | HavenFall-f_wallvines-02 / ESHF_flower bad07 / case | 2 | Parent finishing / independent review | [havenfall_f_wallvines02_94](.runtime/model-quality/agent-rolling/havenfall_f_wallvines02_94/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsHavenFall3DModels | HavenFall-f_wallvines-02 / ESHF_flower bad08 / case | 2 | Parent finishing / independent review | [havenfall_f_wallvines02_108](.runtime/model-quality/agent-rolling/havenfall_f_wallvines02_108/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsHavenFall3DModels | HavenFall-f_wallvines-02 / ESHF_flowershop01 / flowers | 2 | Parent finishing / independent review | [havenfall_f_wallvines02_86](.runtime/model-quality/agent-rolling/havenfall_f_wallvines02_86/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsHavenFall3DModels | HavenFall-f_wallvines-02 / ESHF_flowershop02 / flowers | 4 | Parent finishing / independent review | [havenfall_f_wallvines02_98](.runtime/model-quality/agent-rolling/havenfall_f_wallvines02_98/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsHavenFall3DModels | HavenFall-f_wallvines-02 / ESHF_flowershopwooden01 / table | 2 | Parent finishing / independent review | [havenfall_f_wallvines02_80](.runtime/model-quality/agent-rolling/havenfall_f_wallvines02_80/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsHavenFall3DModels | HavenFall-f_wallvines-02 / ESHF_flowershopwooden02 / table | 4 | Parent finishing / independent review | [havenfall_f_wallvines02_82](.runtime/model-quality/agent-rolling/havenfall_f_wallvines02_82/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsHavenFall3DModels | HavenFall-f_wallvines-02 / ESHF_flowershopwooden2 / seat | 2 | Parent finishing / independent review | [havenfall_f_wallvines02_62](.runtime/model-quality/agent-rolling/havenfall_f_wallvines02_62/REPORT.md) | Pending |
| /root/luna_resume_boiler_table | cjsHavenFall3DModels | HavenFall-f_wallvines-02 / ESHF_gardentools01 / Shelves | 4 | Refining / reference matching | [havenfall_f_wallvines02_68](.runtime/model-quality/agent-rolling/havenfall_f_wallvines02_68/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsHavenFall3DModels | HavenFall-f_wallvines-02 / ESHF_gardentools02 / Shelves | 2 | Parent finishing / independent review | [havenfall_f_wallvines02_88](.runtime/model-quality/agent-rolling/havenfall_f_wallvines02_88/REPORT.md) | Pending |
| /root/luna_resume_boiler_chair | cjsHavenFall3DModels | HavenFall-f_wallvines-03 / ESHF_fanzong / Painting01-1 | 1 | Approved / committed | [havenfall_f_wallvines03_40](.runtime/model-quality/agent-rolling/havenfall_f_wallvines03_40/REPORT.md) | e9db6169c72c64fa08589c82bfbd7d28ecba4147 |
| /root/luna_resume_office_desk | cjsHavenFall3DModels | HavenFall-f_wallvines-03 / ESHF_fanzong / Painting01-2 | 1 | Approved / committed | [havenfall_f_wallvines03_41](.runtime/model-quality/agent-rolling/havenfall_f_wallvines03_41/REPORT.md) | e9db6169c72c64fa08589c82bfbd7d28ecba4147 |
| /root/luna_resume_friend_table1 | cjsHavenFall3DModels | HavenFall-f_wallvines-03 / ESHF_fanzong / Painting01-3 | 1 | Approved / committed | [havenfall_f_wallvines03_42](.runtime/model-quality/agent-rolling/havenfall_f_wallvines03_42/REPORT.md) | e9db6169c72c64fa08589c82bfbd7d28ecba4147 |
| /root/luna_resume_unicorn | cjsHavenFall3DModels | HavenFall-f_wallvines-03 / ESHF_fanzong / Painting01-4 | 1 | Approved / committed | [havenfall_f_wallvines03_43](.runtime/model-quality/agent-rolling/havenfall_f_wallvines03_43/REPORT.md) | e9db6169c72c64fa08589c82bfbd7d28ecba4147 |
| /root/luna_resume_boiler_chair | cjsHavenFall3DModels | HavenFall-f_wallvines-03 / ESHF_fanzong / Painting01-5 | 1 | Approved / committed | [havenfall_f_wallvines03_44](.runtime/model-quality/agent-rolling/havenfall_f_wallvines03_44/REPORT.md) | e9db6169c72c64fa08589c82bfbd7d28ecba4147 |
| /root/luna_resume_friend_table2 | cjsHavenFall3DModels | HavenFall-f_wallvines-03 / ESHF_fanzong / Painting01-6 | 1 | Approved / committed | [havenfall_f_wallvines03_45](.runtime/model-quality/agent-rolling/havenfall_f_wallvines03_45/REPORT.md) | e9db6169c72c64fa08589c82bfbd7d28ecba4147 |
| /root/luna_resume_oil_tank | cjsHavenFall3DModels | HavenFall-f_wallvines-03 / ESHF_fanzong / Painting02-1 | 1 | Approved / committed | [havenfall_f_wallvines03_32](.runtime/model-quality/agent-rolling/havenfall_f_wallvines03_32/REPORT.md) | e9db6169c72c64fa08589c82bfbd7d28ecba4147 |
| /root/luna_resume_office_desk | cjsHavenFall3DModels | HavenFall-f_wallvines-03 / ESHF_fanzong / Painting02-2 | 1 | Approved / committed | [havenfall_f_wallvines03_33](.runtime/model-quality/agent-rolling/havenfall_f_wallvines03_33/REPORT.md) | e9db6169c72c64fa08589c82bfbd7d28ecba4147 |
| /root/luna_resume_boiler_chair | cjsHavenFall3DModels | HavenFall-f_wallvines-03 / ESHF_fanzong / Painting02-3 | 1 | Approved / committed | [havenfall_f_wallvines03_34](.runtime/model-quality/agent-rolling/havenfall_f_wallvines03_34/REPORT.md) | e9db6169c72c64fa08589c82bfbd7d28ecba4147 |
| /root/luna_resume_ladder | cjsHavenFall3DModels | HavenFall-f_wallvines-03 / ESHF_fanzong / Painting02-4 | 1 | Approved / committed | [havenfall_f_wallvines03_35](.runtime/model-quality/agent-rolling/havenfall_f_wallvines03_35/REPORT.md) | e9db6169c72c64fa08589c82bfbd7d28ecba4147 |
| /root/luna_resume_unicorn | cjsHavenFall3DModels | HavenFall-f_wallvines-03 / ESHF_fanzong / Painting02-5 | 1 | Approved / committed | [havenfall_f_wallvines03_36](.runtime/model-quality/agent-rolling/havenfall_f_wallvines03_36/REPORT.md) | e9db6169c72c64fa08589c82bfbd7d28ecba4147 |
| /root/luna_resume_boiler_chair | cjsHavenFall3DModels | HavenFall-f_wallvines-03 / ESHF_fanzong / Painting02-6 | 1 | Approved / committed | [havenfall_f_wallvines03_37](.runtime/model-quality/agent-rolling/havenfall_f_wallvines03_37/REPORT.md) | e9db6169c72c64fa08589c82bfbd7d28ecba4147 |
| /root/luna_resume_office_desk | cjsHavenFall3DModels | HavenFall-f_wallvines-03 / ESHF_fanzong / Painting03-1 | 1 | Approved / committed | [havenfall_f_wallvines03_24](.runtime/model-quality/agent-rolling/havenfall_f_wallvines03_24/REPORT.md) | e9db6169c72c64fa08589c82bfbd7d28ecba4147 |
| /root/luna_resume_unicorn | cjsHavenFall3DModels | HavenFall-f_wallvines-03 / ESHF_fanzong / Painting03-2 | 1 | Approved / committed | [havenfall_f_wallvines03_25](.runtime/model-quality/agent-rolling/havenfall_f_wallvines03_25/REPORT.md) | e9db6169c72c64fa08589c82bfbd7d28ecba4147 |
| /root/luna_resume_boiler_chair | cjsHavenFall3DModels | HavenFall-f_wallvines-03 / ESHF_fanzong / Painting03-3 | 1 | Approved / committed | [havenfall_f_wallvines03_26](.runtime/model-quality/agent-rolling/havenfall_f_wallvines03_26/REPORT.md) | e9db6169c72c64fa08589c82bfbd7d28ecba4147 |
| /root/luna_resume_unicorn | cjsHavenFall3DModels | HavenFall-f_wallvines-03 / ESHF_fanzong / Painting03-4 | 1 | Approved / committed | [havenfall_f_wallvines03_27](.runtime/model-quality/agent-rolling/havenfall_f_wallvines03_27/REPORT.md) | e9db6169c72c64fa08589c82bfbd7d28ecba4147 |
| /root/luna_resume_office_desk | cjsHavenFall3DModels | HavenFall-f_wallvines-03 / ESHF_fanzong / Painting03-5 | 1 | Approved / committed | [havenfall_f_wallvines03_28](.runtime/model-quality/agent-rolling/havenfall_f_wallvines03_28/REPORT.md) | e9db6169c72c64fa08589c82bfbd7d28ecba4147 |
| /root/luna_resume_boiler_chair | cjsHavenFall3DModels | HavenFall-f_wallvines-03 / ESHF_fanzong / Painting03-6 | 1 | Approved / committed | [havenfall_f_wallvines03_29](.runtime/model-quality/agent-rolling/havenfall_f_wallvines03_29/REPORT.md) | e9db6169c72c64fa08589c82bfbd7d28ecba4147 |
| /root/luna_resume_unicorn | cjsHavenFall3DModels | HavenFall-f_wallvines-03 / ESHF_fanzong / Painting04-1 | 1 | Approved / committed | [havenfall_f_wallvines03_16](.runtime/model-quality/agent-rolling/havenfall_f_wallvines03_16/REPORT.md) | f30b1477b54a07e4b92a8b647a9be8bcf8346c43 |
| /root/luna_resume_friend_table2 | cjsHavenFall3DModels | HavenFall-f_wallvines-03 / ESHF_fanzong / Painting04-2 | 1 | Approved / committed | [havenfall_f_wallvines03_17](.runtime/model-quality/agent-rolling/havenfall_f_wallvines03_17/REPORT.md) | f30b1477b54a07e4b92a8b647a9be8bcf8346c43 |
| /root/luna_resume_oil_tank | cjsHavenFall3DModels | HavenFall-f_wallvines-03 / ESHF_fanzong / Painting04-3 | 1 | Approved / committed | [havenfall_f_wallvines03_18](.runtime/model-quality/agent-rolling/havenfall_f_wallvines03_18/REPORT.md) | f30b1477b54a07e4b92a8b647a9be8bcf8346c43 |
| /root/luna_resume_ladder | cjsHavenFall3DModels | HavenFall-f_wallvines-03 / ESHF_fanzong / Painting04-4 | 1 | Approved / committed | [havenfall_f_wallvines03_19](.runtime/model-quality/agent-rolling/havenfall_f_wallvines03_19/REPORT.md) | f30b1477b54a07e4b92a8b647a9be8bcf8346c43 |
| /root/luna_resume_boiler_chair | cjsHavenFall3DModels | HavenFall-f_wallvines-03 / ESHF_fanzong / Painting04-5 | 1 | Approved / committed | [havenfall_f_wallvines03_20](.runtime/model-quality/agent-rolling/havenfall_f_wallvines03_20/REPORT.md) | e9db6169c72c64fa08589c82bfbd7d28ecba4147 |
| /root/luna_resume_office_desk | cjsHavenFall3DModels | HavenFall-f_wallvines-03 / ESHF_fanzong / Painting04-6 | 1 | Approved / committed | [havenfall_f_wallvines03_21](.runtime/model-quality/agent-rolling/havenfall_f_wallvines03_21/REPORT.md) | f30b1477b54a07e4b92a8b647a9be8bcf8346c43 |
| /root/luna_resume_boiler_chair | cjsHavenFall3DModels | HavenFall-f_wallvines-03 / ESHF_flowerwall / case | 4 | Refining / reference matching | [havenfall_f_wallvines03_8](.runtime/model-quality/agent-rolling/havenfall_f_wallvines03_8/REPORT.md) | Pending |
| /root/luna_resume_friend_table1 | cjsHavenFall3DModels | HavenFall-fences-01 | 4 | Refining / reference matching | [havenfall_fences01_8](.runtime/model-quality/agent-rolling/havenfall_fences01_8/REPORT.md) | Pending |
| /root/luna_resume_friend_table2 | cjsHavenFall3DModels | HavenFall-fences-01 / ESHF_escape well | 3 | Refining / reference matching | [havenfall_fences01_16](.runtime/model-quality/agent-rolling/havenfall_fences01_16/REPORT.md) | Pending |
| /root/luna_resume_oil_tank | cjsHavenFall3DModels | HavenFall-fences-01 / ESHF_Metal / Wall01 | 4 | Refining / reference matching | [havenfall_fences01_32](.runtime/model-quality/agent-rolling/havenfall_fences01_32/REPORT.md) | Pending |
| /root/luna_resume_unicorn | cjsHavenFall3DModels | HavenFall-fences-01 / ESHF_Metal / Wall02 | 3 | Refining / reference matching | [havenfall_fences01_33](.runtime/model-quality/agent-rolling/havenfall_fences01_33/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsHavenFall3DModels | HavenFall-fences-01 / ESHF_Metalpillar / Wall03 | 1 | Parent finishing / independent review | [havenfall_fences01_36](.runtime/model-quality/agent-rolling/havenfall_fences01_36/REPORT.md) | Pending |
| /root/luna_resume_ladder | cjsHavenFall3DModels | HavenFall-fences-01 / ESHF_fence01 / line | 4 | Refining / reference matching | [havenfall_fences01_2](.runtime/model-quality/agent-rolling/havenfall_fences01_2/REPORT.md) | Pending |
| /root/luna_resume_sundries1 | cjsHavenFall3DModels | HavenFall-fences-01 / ESHF_fence02 / line | 4 | Refining / reference matching | [havenfall_fences01_25](.runtime/model-quality/agent-rolling/havenfall_fences01_25/REPORT.md) | Pending |
| /root/luna_resume_office_desk | cjsHavenFall3DModels | HavenFall-fences-01 / ESHF_line / shape | 2 | Refining / reference matching | [havenfall_fences01_30](.runtime/model-quality/agent-rolling/havenfall_fences01_30/REPORT.md) | Pending |

## Pending parent findings

- **bar_cammy_white**: Native/source gates pass, but parent actual views show inflated merged lap contours and unresolved color segmentation. Parent owns all fixes; no completion credit.
- **wooden_fence3**: Parent current hidden-bark-v12: all8 native5088, four whole18 positive parts/all intended floor-connected support graphs/80empty+80wood rays/sourcecachelocalUV/exclusivecells pass. Real fitted3D profiles and hidden crossing-depth fixes preserve raw anchors. Actual source IoU .787/.770/.737/.727 versus child .668/.672/.615/.629; source fit improved. NOT APPROVED: pale sampled bark/cap bleed and weak inferred reverse finish still need parent material correction. No production module/credit.
- **friendship_hall_unicorn**: Builder handed off unfinished fixable source/geometry ghost mismatch; parent owns refinement and must not approve current candidate.
- **friendship_hall_table1**: UNAPPROVED: independent fixed-source review finds final XY*0.5/Z*0.63 scaling and (-0.20,+0.20) translation do not preserve the original source footprint; source board/feet require physical recalibration, the pedestal has an observed open carved core absent from the solid taper, and the pale backing was replaced by oversized dark panel rails. Parent owns all fixes.
- **art_room_sculpture1**: Independently verify view-specific rotations: both S/E showing the front does not alone justify S/E=0; standard S0/E270 also shows two front quadrants. Check actual source pose/geometry, not a material-only silhouette fit.
- **garage_voltage_converter**: Frozen initial candidate v20 still has N/E shell silhouette overrun and aggregate closure/contact unproved. Parent must personally resolve before approval; plane-only source overlays/native loads are insufficient.
- **back_room_cabinet2**: Frozen v18 sprite77 has22px upper horn/case overrun and source-camera IoU.625; parent must personally reconstruct/finish those measured source shapes before approval. Sprite78.881 and total2672tri native pass do not waive this.
- **resident_gatehouse_sign**: Frozen sign has a projected alpha art plane and negative image-plane bounds; parent must replace with actual source board/post geometry and correct floor/anchor rather than approve native loading alone.
- **resident_knife_shelf**: Frozen simplified8weapon silhouettes have whole source IoU.61 and local.57-.59; parent must recover actual weapon shapes/source corners and true support before approval.
- **resident_scarecrow**: Frozen source-camera IoUs.20-.35 require independent parent diagnosis of anchor/grid/body shape and actual source alpha/shadow footprint; do not accept omitted-shadows explanation without measuring source object separately.
- **hall_table1**: Frozen draft has clipped whole source QA, wrong84support/paper-holder proportions and palette-block finishes; parent must reconstruct original-corner assembly and own-source paint before approval.
- **resident_skeleton1**: Frozen draft has extended/regular pose against compact curled source; fixed-source serialized alignment, closure and actual floor/support proofs missing. Parent must reconstruct pose and validate before approval.
- **resident_skeleton2**: Frozen skeleton2 has source IoU.2065/.1540, large E placement/pose mismatch,24 skull opening edges, and onlytoe tips nearZ0(.000095), not finite floor contact. Parent must rebuild pose/closed visible skull/support and prove native floor.
- **rpd_flag2**: Frozen support arms useinferredwallX0; parent must independently prove true tile-centered native wall contact (normallysourceX/Y-.5,native+.5), actual wall interpretation and placement, not accept source proxy fit.
- **rpd_flag3**: Frozen wallbracketatX0andcardinalfacinginferred; parent must verify actual tile-centered native wall plane/contact and original source orientation before approval. Source-fit andpolygonX0are insufficient environmental support proof.
- **usa_flag2**: Frozen wall interpretation usedX0frombaseline depth; parent must independently verify true tile-centered wall plane (established±.5) and actual native support, not approve half-tile placement from source fit or baseline proxy.
- **wasteland_discard_obstacle4**: Frozen final draft is not promotable: builder reports obvious sack/pallet/sign/pose mismatch, S/E whole IoU .573/.641; parent owns all remaining corrections. Native topology alone does not establish source match.
- **resident_jill1**: Frozen draft minimumZ.000156 does not prove exact finite floor contact; parent must inspect real support/cap and native Cooker grounding, as well as pose/finish.
- **resident_dimitrescu1**: Frozen draft has invalid ground cap: 38 +Z and76 -Z floor triangles. Flipping isolated faces breaks directed edges; parent must rebuild actual skirt hem/cap topology and fix arm/hat fidelity. Not promotable.
- **resident_dimitrescu2**: Frozen native-passing draft source IoU .5692; anatomy/pose and oversized shape need parent fixes. Actual source has an updo and no hat.
- **bar_yor_forger**: Frozen draft requires final material repair: builder reports oblique rear/side texture distortion despite closer fixed source views; preserve all4 facing/content references and repair personally.
- **perts_stacked_desks**: Frozen draft has major shape/material mismatch; source-camera, directed closure and physical contact proofs incomplete. Parent must rebuild; native load alone is not approval.
- **perts_containment_bags**: Frozen native-passing draft still projects isometric art onto hidden rear/sides. Parent must replace those fields with surface-owned finishes and independently inspect actual rounded support/zipper geometry.
- **perts_wrapped_sheet**: Frozen draft fails native winding audit; source-scale comparisons/support/whole seam proofs incomplete. Parent must rebuild before promotion.
- **perts_skeleton_abe**: Frozen native-passing draft fixed-source IoU .526/.531; limb/clothing/pose/source-shape mismatch needs parent refinement before promotion.
- **perts_meat_man**: Frozen native-passing draft source IoU approximately .54; 55 closed shells do not establish physical joint support. Parent must verify actual anatomy/contacts and fix source shape.
- **cathaya_gunstore_locker**: Frozen draft has four valence-four rail/frame edges per section and substantial source alignment/printed-side coverage errors; parent must resolve topology and physical source fit.
- **cathaya_car_obstruction**: Frozen draft aggregate shared-seam directed-edge audit still reports52 cases; parent must rebuild actual seam topology and inspect physical six-hoop/base ownership.
- **estate_wardrobe_vsw**: Old scratch generator/report changed after freeze; immutable parent snapshots remain authoritative. HANDOFF_DRIFT.json records both hash sets. Later old-lane work not adopted; builder redirected to current Desk M3T2 task.
- **havenfall_storage01_12**: Frozen generator includes a pre-freeze W gain1.40 trial; reported review-final-v4 used1.34 and has lower RGB error18.43 vs20.57. Parent must restore/review v4 exposure and revalidate; do not ask builder to fix frozen work.
- **havenfall_decorate01_104**: Mixed-family assembly: Game01-labelled decorate01_110 is the mirrored display matching Game02 _109 and combines with Game02 _111 control/seat. Preserve per-lane sprite ownership; parent must independently review110+111 geometry/contacts together before approving either family.
- **havenfall_decorate01_108**: Mixed-family assembly: Game01-labelled decorate01_110 is the mirrored display matching Game02 _109 and combines with Game02 _111 control/seat. Preserve per-lane sprite ownership; parent must independently review110+111 geometry/contacts together before approving either family.
- **havenfall_decorate02_34**: Frozen builder tilted front normals toward the preview light. Parent will restore geometric normals and quantify exposure clipping.
- **havenfall_decorate03_36**: Review the horizontal-versus-upright interpretation using the exact source and tabletop fields. Neutral whole overlap about 0.31 E/S, especially frame and section silhouettes. Candidate remains unapproved.
- **havenfall_decorate03_8**: Whole E/S 0.865/0.861. Ten cord components in each facing remain disconnected. Recheck the exact rope contacts before integration.
- **havenfall_decorate03_12**: Frozen candidate requires substantial parent correction. Whole-source overlap 0.407 S and 0.376 E. Inspect original panel structure and grid placement before accepting its orientation, lacing depth or join.
- **havenfall_decorate03_28**: Whole E/S silhouette overlap 0.252/0.208 and hide-shell seams remain open. Rebuild a single source-fitted global assembly and partition it after closure.
- **havenfall_f_wallvines02_0**: Textured alpha high but opaque neutral mean 0.598. Inspect leaf profiles and source gap ownership before accepting the wall mounting and texture mask.

## Parent finishing queue

- **Four refrigeration families** — Approved / committed; `.tools/pz-model-packs/raccoon_refrigeration.py`.
- **Woodiness / Bookshelf2 (Luna trial)** — Approved / committed; `.runtime/model-quality/luna-ornate-bookcase-trial-20261116-202044/`.
- **Bar / Cammy White** — Parent finishing / not approved: lap anatomy and material segmentation; `.runtime/model-quality/bar-cammy-white-parent/`.
- **institute_doctor** — Approved / committed; `.runtime/model-quality/institute-doctor-parent`.
- **piano_white** — Approved / committed; `.runtime/model-quality/piano-white-parent`.
- **institute_nurse** — Approved / committed; `.runtime/model-quality/institute-nurse-parent`.
- **kfc_sign1** — Approved / committed; `.runtime/model-quality/kfc-sign1-parent`.
- **bar_crane** — Approved / committed; `.runtime/model-quality/bar-crane-parent`.
- **kfc_product_display7** — Approved / committed; `.runtime/model-quality/kfc-product-display7-parent`.
- **kfc_product_display6** — Approved / committed; `.runtime/model-quality/kfc-product-display6-parent`.
- **industrial_searchlight** — Approved / committed; `.runtime/model-quality/industrial-searchlight-parent`.
- **metal_low_rack** — Approved / committed; `.runtime/model-quality/metal-low-rack-parent`.
- **vending_machine4** — Approved / committed; `.runtime/model-quality/vending-machine4-parent`.
- **metal_kitchen_rack** — Approved / committed; `.runtime/model-quality/metal-kitchen-rack-parent`.
- **plant3** — Approved / committed; `.runtime/model-quality/plant3-parent`.
- **wire_mesh_restricted2** — Approved / committed; `.runtime/model-quality/wire-mesh-restricted2-parent`.
- **vending_machine2** — Approved / committed; `.runtime/model-quality/vending-machine2-parent`.
- **vending_machine3** — Approved / committed; `.runtime/model-quality/vending-machine3-parent`.
- **plant7** — Approved / committed; `.runtime/model-quality/plant7-parent`.
- **plant6** — Approved / committed; `.runtime/model-quality/plant6-parent`.
- **metal_locker** — Approved / committed; `.runtime/model-quality/metal-locker-parent`.
- **plant5** — Approved / committed; `.runtime/model-quality/plant5-parent`.
- **plant9** — Approved / committed; `.runtime/model-quality/plant9-parent`.
- **plant4** — Approved / committed; `.runtime/model-quality/plant4-parent`.
- **plant11** — Approved / committed; `.runtime/model-quality/plant11-parent`.
- **wire_mesh_restricted_corner** — Approved / committed; `.runtime/model-quality/wire-mesh-restricted-corner-parent`.
- **kitchen_rack** — Approved / committed; `.runtime/model-quality/kitchen-rack-parent`.
- **plant10** — Approved / committed; `.runtime/model-quality/plant10-parent`.
- **wire_mesh_restricted_pillar** — Approved / committed; `.runtime/model-quality/wire-mesh-restricted-pillar-parent`.
- **plant8** — Approved / committed; `.runtime/model-quality/plant8-parent`.
- **plant12** — Approved / committed; `.runtime/model-quality/plant12-parent`.
- **hospital_sign1** — Approved / committed; `.runtime/model-quality/hospital-sign1-parent`.
- **fallen_leaves** — Approved / committed; `.runtime/model-quality/fallen-leaves-parent`.
- **hospital_sign2** — Approved / committed; `.runtime/model-quality/hospital-sign2-parent`.
- **kunkun_poster1_1** — Approved / committed; `.runtime/model-quality/kunkun-poster1-1-parent`.
- **kunkun_poster1_2** — Approved / committed; `.runtime/model-quality/kunkun-poster1-2-parent`.
- **plant13** — Approved / committed; `.runtime/model-quality/plant13-parent`.
- **kunkun_poster2_1** — Approved / committed; `.runtime/model-quality/kunkun-poster2-1-parent`.
- **kunkun_poster3_1** — Approved / committed; `.runtime/model-quality/kunkun-poster3-1-parent`.
- **wooden_fence3** — Parent finishing / independent review; `.runtime/model-quality/wooden-fence3-parent`.
- **wire_mesh_restricted1** — Approved / committed; `.runtime/model-quality/wire-mesh-restricted1-parent`.
- **kunkun_poster2_2** — Approved / committed; `.runtime/model-quality/kunkun-poster2-2-parent`.
- **kunkun_poster3_2** — Approved / committed; `.runtime/model-quality/kunkun-poster3-2-parent`.
- **kunkun_sign01** — Approved / committed; `.runtime/model-quality/kunkun-sign01-parent`.
- **ming_chu_billboard** — Approved / committed; `.runtime/model-quality/ming-chu-billboard-parent`.
- **kunkun_sign02** — Approved / committed; `.runtime/model-quality/kunkun-sign02-parent`.
- **kunkun_sign03** — Approved / committed; `.runtime/model-quality/kunkun-sign03-parent`.
- **directors_office_cabinet** — Approved / committed; `.runtime/model-quality/directors-office-cabinet-parent`.
- **seafood_sign1** — Approved / committed; `.runtime/model-quality/seafood-sign1-parent`.
- **kunkun_sign04** — Approved / committed; `.runtime/model-quality/kunkun-sign04-parent`.
- **seafood_sign2** — Approved / committed; `.runtime/model-quality/seafood-sign2-parent`.
- **directors_clothes_rack** — Approved / committed; `.runtime/model-quality/directors-clothes-rack-parent`.
- **directors_lockers2** — Approved / committed; `.runtime/model-quality/directors-lockers2-parent`.
- **directors_display_rack1** — Approved / committed; `.runtime/model-quality/directors-display-rack1-parent`.
- **directors_antique_clock** — Approved / committed; `.runtime/model-quality/directors-antique-clock-parent`.
- **police_chair** — Parent finishing / independent review; `.runtime/model-quality/police-chair-parent`.
- **directors_decorative_bucket** — Approved / committed; `.runtime/model-quality/directors-decorative-bucket-parent`.
- **directors_lockers1** — Approved / committed; `.runtime/model-quality/directors-lockers1-parent`.
- **directors_display_rack2** — Approved / committed; `.runtime/model-quality/directors-display-rack2-parent`.
- **directors_office_sculpture** — Approved / committed; `.runtime/model-quality/directors-office-sculpture-parent`.
- **police_reception_desk** — Approved / committed; `.runtime/model-quality/police-reception-desk-parent`.
- **directors_office_desk** — Approved / committed; `.runtime/model-quality/directors-office-desk-parent`.
- **directors_deer** — Parent finishing / independent review; `.runtime/model-quality/directors-deer-parent`.
- **directors_wolf** — Parent finishing / independent review; `.runtime/model-quality/directors-wolf-parent`.
- **directors_office_bookcase1** — Approved / committed; `.runtime/model-quality/directors-office-bookcase1-parent`.
- **reception_room_monitor** — Approved / committed; `.runtime/model-quality/reception-room-monitor-parent`.
- **reception_room_carton1** — Approved / committed; `.runtime/model-quality/reception-room-carton1-parent`.
- **reception_room_speaker** — Approved / committed; `.runtime/model-quality/reception-room-speaker-parent`.
- **reception_room_lamp** — Approved / committed; `.runtime/model-quality/reception-room-lamp-parent`.
- **reception_room_platform** — Approved / committed; `.runtime/model-quality/reception-room-platform-parent`.
- **reception_room_carton2** — Approved / committed; `.runtime/model-quality/reception-room-carton2-parent`.
- **reception_room_camera** — Approved / committed; `.runtime/model-quality/reception-room-camera-parent`.
- **reception_room_sundries** — Approved / committed; `.runtime/model-quality/reception-room-sundries-parent`.
- **reception_room_table3** — Approved / committed; `.runtime/model-quality/reception-room-table3-parent`.
- **directors_tiger** — Parent finishing / independent review; `.runtime/model-quality/directors-tiger-parent`.
- **reception_room_table2** — Parent finishing / independent review; `.runtime/model-quality/reception-room-table2-parent`.
- **reception_room_large_table1** — Parent finishing / independent review; `.runtime/model-quality/reception-room-large-table1-parent`.
- **reception_room_carton3** — Approved / committed; `.runtime/model-quality/reception-room-carton3-parent`.
- **police_folding_chair** — Parent finishing / independent review; `.runtime/model-quality/police-folding-chair-parent`.
- **directors_wall_cattle1** — Parent finishing / independent review; `.runtime/model-quality/directors-wall-cattle1-parent`.
- **reception_room_curtain** — Approved / committed; `.runtime/model-quality/reception-room-curtain-parent`.
- **directors_wall_cattle2** — Parent finishing / independent review; `.runtime/model-quality/directors-wall-cattle2-parent`.
- **reception_room_table4** — Approved / committed; `.runtime/model-quality/reception-room-table4-parent`.
- **directors_office_sofa1** — Parent finishing / independent review; `.runtime/model-quality/directors-office-sofa1-parent`.
- **police_billboard** — Approved / committed; `.runtime/model-quality/police-billboard-parent`.
- **directors_wall_sheep** — Parent finishing / independent review; `.runtime/model-quality/directors-wall-sheep-parent`.
- **directors_vertical_american_flag** — Approved / committed; `.runtime/model-quality/directors-vertical-american-flag-parent`.
- **directors_boss_chair1** — Approved / committed; `.runtime/model-quality/directors-boss-chair1-parent`.
- **reception_room_table1** — Approved / committed; `.runtime/model-quality/reception-room-table1-parent`.
- **reception_grocery_rack2** — Approved / committed; `.runtime/model-quality/reception-grocery-rack2-parent`.
- **boiler_room_device3** — Approved / committed; `.runtime/model-quality/boiler-room-device3-parent`.
- **boiler_room_device1** — Parent finishing / independent review; `.runtime/model-quality/boiler-room-device1-parent`.
- **reception_grocery_rack1** — Approved / committed; `.runtime/model-quality/reception-grocery-rack1-parent`.
- **directors_vertical_police_flag** — Approved / committed; `.runtime/model-quality/directors-vertical-police-flag-parent`.
- **boiler_room_device5** — Approved / committed; `.runtime/model-quality/boiler-room-device5-parent`.
- **boiler_room_chair2** — Approved / committed; `.runtime/model-quality/boiler-room-chair2-parent`.
- **boiler_room_device4** — Parent finishing / independent review; `.runtime/model-quality/boiler-room-device4-parent`.
- **boiler_room_device6** — Approved / committed; `.runtime/model-quality/boiler-room-device6-parent`.
- **police_blackboard** — Parent finishing / independent review; `.runtime/model-quality/police-blackboard-parent`.
- **boiler_room_device7** — Parent finishing / independent review; `.runtime/model-quality/boiler-room-device7-parent`.
- **boiler_room_device2** — Parent finishing / independent review; `.runtime/model-quality/boiler-room-device2-parent`.
- **boiler_room_table1** — Parent finishing / independent review; `.runtime/model-quality/boiler-room-table1-parent`.
- **boiler_room_oil_tank** — Approved / committed; `.runtime/model-quality/boiler-room-oil-tank-parent`.
- **friendship_hall_unicorn** — Parent finishing / independent review; `.runtime/model-quality/friendship-hall-unicorn-parent`.
- **friendship_hall_chair1** — Parent finishing / independent review; `.runtime/model-quality/friendship-hall-chair1-parent`.
- **boiler_room_sundries1** — Parent finishing / independent review; `.runtime/model-quality/boiler-room-sundries1-parent`.
- **boiler_room_office_desk** — Parent finishing / independent review; `.runtime/model-quality/boiler-room-office-desk-parent`.
- **boiler_room_chair1** — Parent finishing / independent review; `.runtime/model-quality/boiler-room-chair1-parent`.
- **stars_office_decoration1** — Parent finishing / independent review; `.runtime/model-quality/stars-office-decoration1-parent`.
- **friendship_hall_table1** — Parent finishing / independent review; `.runtime/model-quality/friendship-hall-table1-parent`.
- **stars_office_rpd_photo** — Approved / committed; `.runtime/model-quality/stars-office-rpd-photo-parent`.
- **stars_office_american_flag** — Parent finishing / independent review; `.runtime/model-quality/stars-office-american-flag-parent`.
- **boiler_room_ladder** — Approved / committed; `.runtime/model-quality/boiler-room-ladder-parent`.
- **friendship_hall_table2** — Parent finishing / independent review; `.runtime/model-quality/friendship-hall-table2-parent`.
- **stars_office_desk1** — Parent finishing / independent review; `.runtime/model-quality/stars-office-desk1-parent`.
- **stars_office_boss_desk1** — Parent finishing / independent review; `.runtime/model-quality/stars-office-boss-desk1-parent`.
- **stars_office_chair1** — Parent finishing / independent review; `.runtime/model-quality/stars-office-chair1-parent`.
- **stars_office_decoration2** — Parent finishing / independent review; `.runtime/model-quality/stars-office-decoration2-parent`.
- **stars_office_cabinet1** — Parent finishing / independent review; `.runtime/model-quality/stars-office-cabinet1-parent`.
- **stars_office_lockers** — Parent finishing / independent review; `.runtime/model-quality/stars-office-lockers-parent`.
- **stars_office_chair2** — Parent finishing / independent review; `.runtime/model-quality/stars-office-chair2-parent`.
- **stars_office_chair3** — Parent finishing / independent review; `.runtime/model-quality/stars-office-chair3-parent`.
- **stars_office_cart** — Parent finishing / independent review; `.runtime/model-quality/stars-office-cart-parent`.
- **stars_office_rpd_wallboard** — Parent finishing / independent review; `.runtime/model-quality/stars-office-rpd-wallboard-parent`.
- **stars_office_table1** — Parent finishing / independent review; `.runtime/model-quality/stars-office-table1-parent`.
- **stars_office_sundries** — Parent finishing / independent review; `.runtime/model-quality/stars-office-sundries-parent`.
- **stars_office_musical_instrument1** — Parent finishing / independent review; `.runtime/model-quality/stars-office-musical-instrument1-parent`.
- **stars_office_blackboard1** — Parent finishing / independent review; `.runtime/model-quality/stars-office-blackboard1-parent`.
- **police_station_crate1** — Approved / committed; `.runtime/model-quality/police-station-crate1-parent`.
- **stars_office_lockers1** — Parent finishing / independent review; `.runtime/model-quality/stars-office-lockers1-parent`.
- **stars_office_blackboard** — Approved / committed; `.runtime/model-quality/stars-office-blackboard-parent`.
- **police_station_gunlocker1** — Parent finishing / independent review; `.runtime/model-quality/police-station-gunlocker1-parent`.
- **conference_room_chair1** — Parent finishing / independent review; `.runtime/model-quality/conference-room-chair1-parent`.
- **conference_room_blackboard1** — Parent finishing / independent review; `.runtime/model-quality/conference-room-blackboard1-parent`.
- **conference_room_table3** — Parent finishing / independent review; `.runtime/model-quality/conference-room-table3-parent`.
- **library_small_bookshelf** — Parent finishing / independent review; `.runtime/model-quality/library-small-bookshelf-parent`.
- **police_station_gunlocker2** — Parent finishing / independent review; `.runtime/model-quality/police-station-gunlocker2-parent`.
- **conference_room_table1** — Parent finishing / independent review; `.runtime/model-quality/conference-room-table1-parent`.
- **conference_room_table4** — Parent finishing / independent review; `.runtime/model-quality/conference-room-table4-parent`.
- **conference_room_table5** — Parent finishing / independent review; `.runtime/model-quality/conference-room-table5-parent`.
- **conference_room_table2** — Parent finishing / independent review; `.runtime/model-quality/conference-room-table2-parent`.
- **conference_room_platform** — Approved / committed; `.runtime/model-quality/conference-room-platform-parent`.
- **library_short_bookshelf** — Parent finishing / independent review; `.runtime/model-quality/library-short-bookshelf-parent`.
- **library_wall_lamp1** — Parent finishing / independent review; `.runtime/model-quality/library-wall-lamp1-parent`.
- **library_slide_bookshelf** — Parent finishing / independent review; `.runtime/model-quality/library-slide-bookshelf-parent`.
- **library_table1** — Parent finishing / independent review; `.runtime/model-quality/library-table1-parent`.
- **library_chair1** — Parent finishing / independent review; `.runtime/model-quality/library-chair1-parent`.
- **library_table2** — Parent finishing / independent review; `.runtime/model-quality/library-table2-parent`.
- **library_high_bookshelf** — Parent finishing / independent review; `.runtime/model-quality/library-high-bookshelf-parent`.
- **police_station_coat_hanger** — Parent finishing / independent review; `.runtime/model-quality/police-station-coat-hanger-parent`.
- **library_wall_painting** — Approved / committed; `.runtime/model-quality/library-wall-painting-parent`.
- **west_office_table** — Parent finishing / independent review; `.runtime/model-quality/west-office-table-parent`.
- **police_station_toolbox** — Parent finishing / independent review; `.runtime/model-quality/police-station-toolbox-parent`.
- **west_office_boss_desk2** — Parent finishing / independent review; `.runtime/model-quality/west-office-boss-desk2-parent`.
- **police_station_sofa** — Parent finishing / independent review; `.runtime/model-quality/police-station-sofa-parent`.
- **police_station_air_conditioner** — Parent finishing / independent review; `.runtime/model-quality/police-station-air-conditioner-parent`.
- **west_office_cabinet1** — Approved / committed; `.runtime/model-quality/west-office-cabinet1-parent`.
- **police_station_water_dispenser** — Approved / committed; `.runtime/model-quality/police-station-water-dispenser-parent`.
- **west_office_cabinet2** — Approved / committed; `.runtime/model-quality/west-office-cabinet2-parent`.
- **directors_rpd6_lockers2** — Parent finishing / independent review; `.runtime/model-quality/directors-rpd6-lockers2-parent`.
- **police_station_vending1** — Parent finishing / independent review; `.runtime/model-quality/police-station-vending1-parent`.
- **oxygen_cylinder1** — Parent finishing / independent review; `.runtime/model-quality/oxygen-cylinder1-parent`.
- **west_office_cabinet3** — Approved / committed; `.runtime/model-quality/west-office-cabinet3-parent`.
- **art_room_crate2** — Approved / committed; `.runtime/model-quality/art-room-crate2-parent`.
- **art_room_crate1** — Approved / committed; `.runtime/model-quality/art-room-crate1-parent`.
- **toilet_cleaning_cabinet** — Parent finishing / independent review; `.runtime/model-quality/toilet-cleaning-cabinet-parent`.
- **oxygen_cylinder2** — Parent finishing / independent review; `.runtime/model-quality/oxygen-cylinder2-parent`.
- **west_office_safe** — Parent finishing / independent review; `.runtime/model-quality/west-office-safe-parent`.
- **art_room_crate4** — Approved / committed; `.runtime/model-quality/art-room-crate4-parent`.
- **west_office_desk2** — Parent finishing / independent review; `.runtime/model-quality/west-office-desk2-parent`.
- **art_room_crate3** — Approved / committed; `.runtime/model-quality/art-room-crate3-parent`.
- **police_station_vending2** — Parent finishing / independent review; `.runtime/model-quality/police-station-vending2-parent`.
- **art_room_cabinet** — Parent finishing / independent review; `.runtime/model-quality/art-room-cabinet-parent`.
- **police_station_vending3** — Parent finishing / independent review; `.runtime/model-quality/police-station-vending3-parent`.
- **art_room_photo2** — Approved / committed; `.runtime/model-quality/art-room-photo2-parent`.
- **art_room_photo1** — Approved / committed; `.runtime/model-quality/art-room-photo1-parent`.
- **art_room_crate5** — Approved / committed; `.runtime/model-quality/art-room-crate5-parent`.
- **art_room_platform** — Parent finishing / independent review; `.runtime/model-quality/art-room-platform-parent`.
- **east_office_floor_lamp1** — Parent finishing / independent review; `.runtime/model-quality/east-office-floor-lamp1-parent`.
- **art_room_sculpture2** — Parent finishing / independent review; `.runtime/model-quality/art-room-sculpture2-parent`.
- **east_office_bookshelf1** — Parent finishing / independent review; `.runtime/model-quality/east-office-bookshelf1-parent`.
- **art_room_photo3** — Approved / committed; `.runtime/model-quality/art-room-photo3-parent`.
- **east_office_desk3** — Parent finishing / independent review; `.runtime/model-quality/east-office-desk3-parent`.
- **art_room_sculpture1** — Parent finishing / independent review; `.runtime/model-quality/art-room-sculpture1-parent`.
- **art_room_sculpture4** — Parent finishing / independent review; `.runtime/model-quality/art-room-sculpture4-parent`.
- **art_room_sculpture3** — Parent finishing / independent review; `.runtime/model-quality/art-room-sculpture3-parent`.
- **east_office_lockers2** — Approved / committed; `.runtime/model-quality/east-office-lockers2-parent`.
- **trash_bag1** — Parent finishing / independent review; `.runtime/model-quality/trash-bag1-parent`.
- **east_office_printer** — Approved / committed; `.runtime/model-quality/east-office-printer-parent`.
- **garage_oil_tank** — Parent finishing / independent review; `.runtime/model-quality/garage-oil-tank-parent`.
- **garage_voltage_converter** — Parent finishing / independent review; `.runtime/model-quality/garage-voltage-converter-parent`.
- **police_roadblocks** — Parent finishing / independent review; `.runtime/model-quality/police-roadblocks-parent`.
- **trash_bag2** — Parent finishing / independent review; `.runtime/model-quality/trash-bag2-parent`.
- **garage_door_opener** — Parent finishing / independent review; `.runtime/model-quality/garage-door-opener-parent`.
- **back_room_bookshelf1** — Parent finishing / independent review; `.runtime/model-quality/back-room-bookshelf1-parent`.
- **back_room_small_bookshelf** — Parent finishing / independent review; `.runtime/model-quality/back-room-small-bookshelf-parent`.
- **back_room_flowerpot1** — Parent finishing / independent review; `.runtime/model-quality/back-room-flowerpot1-parent`.
- **resident_bucket** — Approved / committed; `.runtime/model-quality/resident-bucket-parent`.
- **back_room_platform** — Parent finishing / independent review; `.runtime/model-quality/back-room-platform-parent`.
- **back_room_display_cabinet** — Parent finishing / independent review; `.runtime/model-quality/back-room-display-cabinet-parent`.
- **back_room_boss_table** — Parent finishing / independent review; `.runtime/model-quality/back-room-boss-table-parent`.
- **back_room_sculpture1** — Parent finishing / independent review; `.runtime/model-quality/back-room-sculpture1-parent`.
- **resident_owl** — Parent finishing / independent review; `.runtime/model-quality/resident-owl-parent`.
- **back_room_cabinet1** — Parent finishing / independent review; `.runtime/model-quality/back-room-cabinet1-parent`.
- **resident_gatehouse_sign** — Parent finishing / independent review; `.runtime/model-quality/resident-gatehouse-sign-parent`.
- **back_room_flowerpot2** — Parent finishing / independent review; `.runtime/model-quality/back-room-flowerpot2-parent`.
- **medical_screen** — Parent finishing / independent review; `.runtime/model-quality/medical-screen-parent`.
- **back_room_cabinet2** — Parent finishing / independent review; `.runtime/model-quality/back-room-cabinet2-parent`.
- **back_room_sculpture2** — Parent finishing / independent review; `.runtime/model-quality/back-room-sculpture2-parent`.
- **resident_raccoon_city_sign** — Approved / committed; `.runtime/model-quality/resident-raccoon-city-sign-parent`.
- **resident_scarecrow** — Parent finishing / independent review; `.runtime/model-quality/resident-scarecrow-parent`.
- **weapon_box** — Parent finishing / independent review; `.runtime/model-quality/weapon-box-parent`.
- **resident_clinic_sign** — Approved / committed; `.runtime/model-quality/resident-clinic-sign-parent`.
- **resident_skeleton1** — Parent finishing / independent review; `.runtime/model-quality/resident-skeleton1-parent`.
- **resident_knife_shelf** — Parent finishing / independent review; `.runtime/model-quality/resident-knife-shelf-parent`.
- **resident_cage** — Parent finishing / independent review; `.runtime/model-quality/resident-cage-parent`.
- **hall_table1** — Parent finishing / independent review; `.runtime/model-quality/hall-table1-parent`.
- **resident_shroud1** — Parent finishing / independent review; `.runtime/model-quality/resident-shroud1-parent`.
- **military_gun_locker3** — Parent finishing / independent review; `.runtime/model-quality/military-gun-locker3-parent`.
- **resident_skeleton2** — Parent finishing / independent review; `.runtime/model-quality/resident-skeleton2-parent`.
- **badge_box** — Parent finishing / independent review; `.runtime/model-quality/badge-box-parent`.
- **rpd_flag** — Parent finishing / independent review; `.runtime/model-quality/rpd-flag-parent`.
- **hall_table2** — Parent finishing / independent review; `.runtime/model-quality/hall-table2-parent`.
- **wasteland_rock1** — Parent finishing / independent review; `.runtime/model-quality/wasteland-rock1-parent`.
- **wasteland_metal_tool_table2** — Parent finishing / independent review; `.runtime/model-quality/wasteland-metal-tool-table2-parent`.
- **wasteland_rock2** — Parent finishing / independent review; `.runtime/model-quality/wasteland-rock2-parent`.
- **wasteland_rock3** — Parent finishing / independent review; `.runtime/model-quality/wasteland-rock3-parent`.
- **wasteland_stone_column** — Parent finishing / independent review; `.runtime/model-quality/wasteland-stone-column-parent`.
- **rpd_city_sign** — Parent finishing / independent review; `.runtime/model-quality/rpd-city-sign-parent`.
- **usa_flag2** — Parent finishing / independent review; `.runtime/model-quality/usa-flag2-parent`.
- **wasteland_rock4** — Parent finishing / independent review; `.runtime/model-quality/wasteland-rock4-parent`.
- **rpd_flag2** — Parent finishing / independent review; `.runtime/model-quality/rpd-flag2-parent`.
- **rpd_flag3** — Parent finishing / independent review; `.runtime/model-quality/rpd-flag3-parent`.
- **rpd_police_badge** — Approved / committed; `.runtime/model-quality/rpd-police-badge-parent`.
- **wasteland_refueling_pump** — Parent finishing / independent review; `.runtime/model-quality/wasteland-refueling-pump-parent`.
- **wasteland_rock5** — Approved / committed; `.runtime/model-quality/wasteland-rock5-parent`.
- **resident_ship** — Parent finishing / independent review; `.runtime/model-quality/resident-ship-parent`.
- **wasteland_rock6** — Approved / committed; `.runtime/model-quality/wasteland-rock6-parent`.
- **usa_flag** — Parent finishing / independent review; `.runtime/model-quality/usa-flag-parent`.
- **rpd_city_sign2** — Parent finishing / independent review; `.runtime/model-quality/rpd-city-sign2-parent`.
- **wasteland_board_pile** — Parent finishing / independent review; `.runtime/model-quality/wasteland-board-pile-parent`.
- **usa_flag3** — Parent finishing / independent review; `.runtime/model-quality/usa-flag3-parent`.
- **wasteland_wire_mesh_barbed1** — Parent finishing / independent review; `.runtime/model-quality/wasteland-wire-mesh-barbed1-parent`.
- **wasteland_prison_torch** — Parent finishing / independent review; `.runtime/model-quality/wasteland-prison-torch-parent`.
- **wasteland_barbed_pillar** — Parent finishing / independent review; `.runtime/model-quality/wasteland-barbed-pillar-parent`.
- **wasteland_discard_tire1** — Parent finishing / independent review; `.runtime/model-quality/wasteland-discard-tire1-parent`.
- **wasteland_wire_mesh_barbed2** — Parent finishing / independent review; `.runtime/model-quality/wasteland-wire-mesh-barbed2-parent`.
- **wasteland_interrogation_chair1** — Parent finishing / independent review; `.runtime/model-quality/wasteland-interrogation-chair1-parent`.
- **wasteland_discard_obstacle2** — Parent finishing / independent review; `.runtime/model-quality/wasteland-discard-obstacle2-parent`.
- **wasteland_discard_obstacle1** — Parent finishing / independent review; `.runtime/model-quality/wasteland-discard-obstacle1-parent`.
- **police_decoration5** — Parent finishing / independent review; `.runtime/model-quality/police-decoration5-parent`.
- **wasteland_gravel_basin** — Parent finishing / independent review; `.runtime/model-quality/wasteland-gravel-basin-parent`.
- **wasteland_wire_mesh_corner** — Parent finishing / independent review; `.runtime/model-quality/wasteland-wire-mesh-corner-parent`.
- **wasteland_discard_bench** — Parent finishing / independent review; `.runtime/model-quality/wasteland-discard-bench-parent`.
- **wasteland_anti_theft_wall** — Parent finishing / independent review; `.runtime/model-quality/wasteland-anti-theft-wall-parent`.
- **wasteland_display_armor** — Parent finishing / independent review; `.runtime/model-quality/wasteland-display-armor-parent`.
- **wasteland_discard_obstacle5** — Parent finishing / independent review; `.runtime/model-quality/wasteland-discard-obstacle5-parent`.
- **god_xianbei** — Approved / committed; `.runtime/model-quality/god-xianbei-parent`.
- **god_yiyan_dingzhen** — Approved / committed; `.runtime/model-quality/god-yiyan-dingzhen-parent`.
- **wasteland_discard_obstacle7** — Parent finishing / independent review; `.runtime/model-quality/wasteland-discard-obstacle7-parent`.
- **wasteland_discard_obstacle3** — Parent finishing / independent review; `.runtime/model-quality/wasteland-discard-obstacle3-parent`.
- **wasteland_discard_obstacle6** — Parent finishing / independent review; `.runtime/model-quality/wasteland-discard-obstacle6-parent`.
- **god_aminuosi** — Approved / committed; `.runtime/model-quality/god-aminuosi-parent`.
- **resident_skeleton3** — Parent finishing / independent review; `.runtime/model-quality/resident-skeleton3-parent`.
- **resident_leon1** — Parent finishing / independent review; `.runtime/model-quality/resident-leon1-parent`.
- **wasteland_discard_obstacle4** — Parent finishing / independent review; `.runtime/model-quality/wasteland-discard-obstacle4-parent`.
- **solar_energy_sign2** — Approved / committed; `.runtime/model-quality/solar-energy-sign2-parent`.
- **resident_jill1** — Parent finishing / independent review; `.runtime/model-quality/resident-jill1-parent`.
- **solar_energy_sign1** — Approved / committed; `.runtime/model-quality/solar-energy-sign1-parent`.
- **resident_ashley1** — Parent finishing / independent review; `.runtime/model-quality/resident-ashley1-parent`.
- **resident_leon2** — Parent finishing / independent review; `.runtime/model-quality/resident-leon2-parent`.
- **resident_ada1** — Parent finishing / independent review; `.runtime/model-quality/resident-ada1-parent`.
- **resident_ada2** — Parent finishing / independent review; `.runtime/model-quality/resident-ada2-parent`.
- **resident_claire1** — Parent finishing / independent review; `.runtime/model-quality/resident-claire1-parent`.
- **resident_ashley2** — Parent finishing / independent review; `.runtime/model-quality/resident-ashley2-parent`.
- **resident_tifa1** — Parent finishing / independent review; `.runtime/model-quality/resident-tifa1-parent`.
- **resident_dimitrescu1** — Parent finishing / independent review; `.runtime/model-quality/resident-dimitrescu1-parent`.
- **resident_tyrant1** — Parent finishing / independent review; `.runtime/model-quality/resident-tyrant1-parent`.
- **erikas_dark_shelves** — Approved / committed; `.runtime/model-quality/erikas-dark-shelves-parent`.
- **erikas_white_shelves** — Approved / committed; `.runtime/model-quality/erikas-white-shelves-parent`.
- **erikas_black_folding_chair** — Approved / committed; `.runtime/model-quality/erikas-black-folding-chair-parent`.
- **bar_yor_forger** — Parent finishing / independent review; `.runtime/model-quality/bar-yor-forger-parent`.
- **perts_stacked_desks** — Parent finishing / independent review; `.runtime/model-quality/perts-stacked-desks-parent`.
- **resident_hanging_corpse** — Parent finishing / independent review; `.runtime/model-quality/resident-hanging-corpse-parent`.
- **perts_wrapped_sheet** — Parent finishing / independent review; `.runtime/model-quality/perts-wrapped-sheet-parent`.
- **erikas_trash** — Approved / committed; `.runtime/model-quality/erikas-trash-parent`.
- **erikas_grey_folding_chair** — Approved / committed; `.runtime/model-quality/erikas-grey-folding-chair-parent`.
- **erikas_oak_medium_shelves** — Approved / committed; `.runtime/model-quality/erikas-oak-medium-shelves-parent`.
- **perts_barrels** — Parent finishing / independent review; `.runtime/model-quality/perts-barrels-parent`.
- **cathaya_caution_sign** — Parent finishing / independent review; `.runtime/model-quality/cathaya-caution-sign-parent`.
- **perts_ghost_lloyd** — Parent finishing / independent review; `.runtime/model-quality/perts-ghost-lloyd-parent`.
- **perts_containment_bags** — Parent finishing / independent review; `.runtime/model-quality/perts-containment-bags-parent`.
- **resident_dimitrescu2** — Parent finishing / independent review; `.runtime/model-quality/resident-dimitrescu2-parent`.
- **perts_skeleton_abe** — Parent finishing / independent review; `.runtime/model-quality/perts-skeleton-abe-parent`.
- **perts_meat_man** — Parent finishing / independent review; `.runtime/model-quality/perts-meat-man-parent`.
- **cathaya_double_knives** — Parent finishing / independent review; `.runtime/model-quality/cathaya-double-knives-parent`.
- **perts_body_bags** — Parent finishing / independent review; `.runtime/model-quality/perts-body-bags-parent`.
- **cathaya_goods_shelves1** — Parent finishing / independent review; `.runtime/model-quality/cathaya-goods-shelves1-parent`.
- **cathaya_groceries_box2** — Approved / committed; `.runtime/model-quality/cathaya-groceries-box2-parent`.
- **cathaya_groceries_box1** — Approved / committed; `.runtime/model-quality/cathaya-groceries-box1-parent`.
- **cathaya_gun_shelves1** — Parent finishing / independent review; `.runtime/model-quality/cathaya-gun-shelves1-parent`.
- **cathaya_gun_shelves2** — Parent finishing / independent review; `.runtime/model-quality/cathaya-gun-shelves2-parent`.
- **cathaya_gun_shelves4** — Parent finishing / independent review; `.runtime/model-quality/cathaya-gun-shelves4-parent`.
- **cathaya_gunstore_locker** — Parent finishing / independent review; `.runtime/model-quality/cathaya-gunstore-locker-parent`.
- **cathaya_recyclable_bin** — Approved / committed; `.runtime/model-quality/cathaya-recyclable-bin-parent`.
- **cathaya_kitchenwaste_bin** — Approved / committed; `.runtime/model-quality/cathaya-kitchenwaste-bin-parent`.
- **cathaya_hazardous_bin** — Approved / committed; `.runtime/model-quality/cathaya-hazardous-bin-parent`.
- **cathaya_car_obstruction** — Parent finishing / independent review; `.runtime/model-quality/cathaya-car-obstruction-parent`.
- **cathaya_umbrella_bucket** — Approved / committed; `.runtime/model-quality/cathaya-umbrella-bucket-parent`.
- **cathaya_radioactive_barrel** — Approved / committed; `.runtime/model-quality/cathaya-radioactive-barrel-parent`.
- **cathaya_otherwaste_bin** — Approved / committed; `.runtime/model-quality/cathaya-otherwaste-bin-parent`.
- **cathaya_military_goods** — Parent finishing / independent review; `.runtime/model-quality/cathaya-military-goods-parent`.
- **cathaya_gun_shelves3** — Parent finishing / independent review; `.runtime/model-quality/cathaya-gun-shelves3-parent`.
- **cathaya_military_crate1** — Approved / committed; `.runtime/model-quality/cathaya-military-crate1-parent`.
- **cathaya_small_crate** — Parent finishing / independent review; `.runtime/model-quality/cathaya-small-crate-parent`.
- **cathaya_strange_fridge** — Parent finishing / independent review; `.runtime/model-quality/cathaya-strange-fridge-parent`.
- **cathaya_warning_block1** — Parent finishing / independent review; `.runtime/model-quality/cathaya-warning-block1-parent`.
- **cathaya_well1** — Parent finishing / independent review; `.runtime/model-quality/cathaya-well1-parent`.
- **cathaya_kitchen_shelves** — Parent finishing / independent review; `.runtime/model-quality/cathaya-kitchen-shelves-parent`.
- **cathaya_office_shelves** — Parent finishing / independent review; `.runtime/model-quality/cathaya-office-shelves-parent`.
- **cathaya_wooden_box** — Parent finishing / independent review; `.runtime/model-quality/cathaya-wooden-box-parent`.
- **cathaya_chemical_shelves** — Parent finishing / independent review; `.runtime/model-quality/cathaya-chemical-shelves-parent`.
- **cathaya_artistic_shelves** — Parent finishing / independent review; `.runtime/model-quality/cathaya-artistic-shelves-parent`.
- **cathaya_radioactive_sign** — Parent finishing / independent review; `.runtime/model-quality/cathaya-radioactive-sign-parent`.
- **cathaya_gunstore_paper** — Parent finishing / independent review; `.runtime/model-quality/cathaya-gunstore-paper-parent`.
- **cathaya_garden_shelves** — Parent finishing / independent review; `.runtime/model-quality/cathaya-garden-shelves-parent`.
- **cathaya_clothing_shelves** — Parent finishing / independent review; `.runtime/model-quality/cathaya-clothing-shelves-parent`.
- **cathaya_nail_pile** — Parent finishing / independent review; `.runtime/model-quality/cathaya-nail-pile-parent`.
- **cathaya_bloody_toilet2** — Parent finishing / independent review; `.runtime/model-quality/cathaya-bloody-toilet2-parent`.
- **cathaya_bloody_bathtub** — Parent finishing / independent review; `.runtime/model-quality/cathaya-bloody-bathtub-parent`.
- **cathaya_command_block** — Parent finishing / independent review; `.runtime/model-quality/cathaya-command-block-parent`.
- **cathaya_body_bag** — Parent finishing / independent review; `.runtime/model-quality/cathaya-body-bag-parent`.
- **cathaya_helicopter_model** — Parent finishing / independent review; `.runtime/model-quality/cathaya-helicopter-model-parent`.
- **cathaya_emoji_bored** — Approved / committed; `.runtime/model-quality/cathaya-emoji-bored-parent`.
- **cathaya_bloody_toilet1** — Parent finishing / independent review; `.runtime/model-quality/cathaya-bloody-toilet1-parent`.
- **cathaya_emoji_dead** — Approved / committed; `.runtime/model-quality/cathaya-emoji-dead-parent`.
- **cathaya_emoji_endurance** — Approved / committed; `.runtime/model-quality/cathaya-emoji-endurance-parent`.
- **cathaya_emoji_hungover** — Approved / committed; `.runtime/model-quality/cathaya-emoji-hungover-parent`.
- **cathaya_emoji_hungry** — Approved / committed; `.runtime/model-quality/cathaya-emoji-hungry-parent`.
- **cathaya_emoji_heavy_load** — Approved / committed; `.runtime/model-quality/cathaya-emoji-heavy-load-parent`.
- **cathaya_emoji_drunk** — Approved / committed; `.runtime/model-quality/cathaya-emoji-drunk-parent`.
- **cathaya_emoji_cold** — Approved / committed; `.runtime/model-quality/cathaya-emoji-cold-parent`.
- **cathaya_skulls2** — Parent finishing / independent review; `.runtime/model-quality/cathaya-skulls2-parent`.
- **cathaya_emoji_injured** — Approved / committed; `.runtime/model-quality/cathaya-emoji-injured-parent`.
- **cathaya_emoji_hypothermia** — Approved / committed; `.runtime/model-quality/cathaya-emoji-hypothermia-parent`.
- **cathaya_emoji_pain** — Approved / committed; `.runtime/model-quality/cathaya-emoji-pain-parent`.
- **cathaya_emoji_stressed** — Approved / committed; `.runtime/model-quality/cathaya-emoji-stressed-parent`.
- **cathaya_emoji_zombie** — Approved / committed; `.runtime/model-quality/cathaya-emoji-zombie-parent`.
- **cathaya_emoji_thirsty** — Approved / committed; `.runtime/model-quality/cathaya-emoji-thirsty-parent`.
- **cathaya_emoji_panic** — Approved / committed; `.runtime/model-quality/cathaya-emoji-panic-parent`.
- **cathaya_emoji_sick** — Approved / committed; `.runtime/model-quality/cathaya-emoji-sick-parent`.
- **cathaya_skulls1** — Parent finishing / independent review; `.runtime/model-quality/cathaya-skulls1-parent`.
- **cathaya_emoji_hyperthermia** — Approved / committed; `.runtime/model-quality/cathaya-emoji-hyperthermia-parent`.
- **cathaya_emoji_angry** — Approved / committed; `.runtime/model-quality/cathaya-emoji-angry-parent`.
- **cathaya_corpse2** — Parent finishing / independent review; `.runtime/model-quality/cathaya-corpse2-parent`.
- **cathaya_plastic_skeleton** — Parent finishing / independent review; `.runtime/model-quality/cathaya-plastic-skeleton-parent`.
- **cathaya_emoji_restricted** — Approved / committed; `.runtime/model-quality/cathaya-emoji-restricted-parent`.
- **cathaya_poster1** — Approved / committed; `.runtime/model-quality/cathaya-poster1-parent`.
- **cathaya_corpse1** — Parent finishing / independent review; `.runtime/model-quality/cathaya-corpse1-parent`.
- **cathaya_corpse3** — Parent finishing / independent review; `.runtime/model-quality/cathaya-corpse3-parent`.
- **cathaya_poster5** — Approved / committed; `.runtime/model-quality/cathaya-poster5-parent`.
- **cathaya_baihe_frame** — Approved / committed; `.runtime/model-quality/cathaya-baihe-frame-parent`.
- **cathaya_poster3** — Approved / committed; `.runtime/model-quality/cathaya-poster3-parent`.
- **cathaya_poster2** — Approved / committed; `.runtime/model-quality/cathaya-poster2-parent`.
- **cathaya_poster4** — Approved / committed; `.runtime/model-quality/cathaya-poster4-parent`.
- **cathaya_poster11** — Approved / committed; `.runtime/model-quality/cathaya-poster11-parent`.
- **cathaya_poster9** — Approved / committed; `.runtime/model-quality/cathaya-poster9-parent`.
- **cathaya_poster8** — Approved / committed; `.runtime/model-quality/cathaya-poster8-parent`.
- **cathaya_plastic_hazmat** — Parent finishing / independent review; `.runtime/model-quality/cathaya-plastic-hazmat-parent`.
- **cathaya_poster10** — Approved / committed; `.runtime/model-quality/cathaya-poster10-parent`.
- **cathaya_poster14** — Approved / committed; `.runtime/model-quality/cathaya-poster14-parent`.
- **cathaya_poster6** — Approved / committed; `.runtime/model-quality/cathaya-poster6-parent`.
- **cathaya_head1** — Parent finishing / independent review; `.runtime/model-quality/cathaya-head1-parent`.
- **cathaya_poster12** — Approved / committed; `.runtime/model-quality/cathaya-poster12-parent`.
- **cathaya_poster13** — Approved / committed; `.runtime/model-quality/cathaya-poster13-parent`.
- **cathaya_emoji_unhappy** — Approved / committed; `.runtime/model-quality/cathaya-emoji-unhappy-parent`.
- **cathaya_poster15** — Approved / committed; `.runtime/model-quality/cathaya-poster15-parent`.
- **cathaya_emoji_windchill** — Approved / committed; `.runtime/model-quality/cathaya-emoji-windchill-parent`.
- **cathaya_poster18** — Approved / committed; `.runtime/model-quality/cathaya-poster18-parent`.
- **cathaya_poster19** — Approved / committed; `.runtime/model-quality/cathaya-poster19-parent`.
- **cathaya_emoji_wet** — Approved / committed; `.runtime/model-quality/cathaya-emoji-wet-parent`.
- **cathaya_poster16** — Approved / committed; `.runtime/model-quality/cathaya-poster16-parent`.
- **community_red_lawnmower** — Approved / committed; `.runtime/model-quality/community-red-lawnmower-parent`.
- **cathaya_poster17** — Approved / committed; `.runtime/model-quality/cathaya-poster17-parent`.
- **community_stacked_wooden_cases** — Approved / committed; `.runtime/model-quality/community-stacked-wooden-cases-parent`.
- **community_garden_step_ladder** — Approved / committed; `.runtime/model-quality/community-garden-step-ladder-parent`.
- **community_desk_lamp** — Approved / committed; `.runtime/model-quality/community-desk-lamp-parent`.
- **community_garden_spades** — Approved / committed; `.runtime/model-quality/community-garden-spades-parent`.
- **community_wheelbarrows** — Approved / committed; `.runtime/model-quality/community-wheelbarrows-parent`.
- **community_flower_containers** — Approved / committed; `.runtime/model-quality/community-flower-containers-parent`.
- **community_wooden_containers** — Approved / committed; `.runtime/model-quality/community-wooden-containers-parent`.
- **community_garden_gnomes** — Approved / committed; `.runtime/model-quality/community-garden-gnomes-parent`.
- **community_musical_instruments** — Approved / committed; `.runtime/model-quality/community-musical-instruments-parent`.
- **community_used_cardboard_crates** — Approved / committed; `.runtime/model-quality/community-used-cardboard-crates-parent`.
- **community_garden_fencing** — Approved / committed; `.runtime/model-quality/community-garden-fencing-parent`.
- **community_garden_art** — Approved / committed; `.runtime/model-quality/community-garden-art-parent`.
- **community_green_shelves** — Approved / committed; `.runtime/model-quality/community-green-shelves-parent`.
- **community_plant_containers1** — Approved / committed; `.runtime/model-quality/community-plant-containers1-parent`.
- **community_orange_bicycle** — Approved / committed; `.runtime/model-quality/community-orange-bicycle-parent`.
- **community_computers** — Approved / committed; `.runtime/model-quality/community-computers-parent`.
- **community_electronic_screens** — Approved / committed; `.runtime/model-quality/community-electronic-screens-parent`.
- **community_waterbeach_paintings** — Approved / committed; `.runtime/model-quality/community-waterbeach-paintings-parent`.
- **community_flower_barrels** — Approved / committed; `.runtime/model-quality/community-flower-barrels-parent`.
- **community_microscopes** — Approved / committed; `.runtime/model-quality/community-microscopes-parent`.
- **community_electronic_devices** — Approved / committed; `.runtime/model-quality/community-electronic-devices-parent`.
- **community_recording_towers** — Approved / committed; `.runtime/model-quality/community-recording-towers-parent`.
- **community_safes** — Approved / committed; `.runtime/model-quality/community-safes-parent`.
- **community_photocopier** — Approved / committed; `.runtime/model-quality/community-photocopier-parent`.
- **community_fire_extinguisher_boxes** — Approved / committed; `.runtime/model-quality/community-fire-extinguisher-boxes-parent`.
- **community_telescopes** — Approved / committed; `.runtime/model-quality/community-telescopes-parent`.
- **community_yellow_lawnmowers** — Approved / committed; `.runtime/model-quality/community-yellow-lawnmowers-parent`.
- **community_plant_containers2** — Approved / committed; `.runtime/model-quality/community-plant-containers2-parent`.
- **community_industrial_cartboxes** — Approved / committed; `.runtime/model-quality/community-industrial-cartboxes-parent`.
- **community_industrial_machines** — Approved / committed; `.runtime/model-quality/community-industrial-machines-parent`.
- **community_jelly_test_tube** — Approved / committed; `.runtime/model-quality/community-jelly-test-tube-parent`.
- **community_sloped_metal_shelves** — Approved / committed; `.runtime/model-quality/community-sloped-metal-shelves-parent`.
- **community_short_plastic_bins** — Approved / committed; `.runtime/model-quality/community-short-plastic-bins-parent`.
- **community_large_plastic_bins** — Approved / committed; `.runtime/model-quality/community-large-plastic-bins-parent`.
- **community_closed_green_dumpsters** — Approved / committed; `.runtime/model-quality/community-closed-green-dumpsters-parent`.
- **community_open_green_dumpsters** — Approved / committed; `.runtime/model-quality/community-open-green-dumpsters-parent`.
- **community_closed_brown_dumpsters** — Approved / committed; `.runtime/model-quality/community-closed-brown-dumpsters-parent`.
- **community_tipped_brown_dumpsters** — Approved / committed; `.runtime/model-quality/community-tipped-brown-dumpsters-parent`.
- **community_tipped_green_dumpsters** — Approved / committed; `.runtime/model-quality/community-tipped-green-dumpsters-parent`.
- **community_overgrown_objects** — Approved / committed; `.runtime/model-quality/community-overgrown-objects-parent`.
- **community_tall_plastic_bins** — Approved / committed; `.runtime/model-quality/community-tall-plastic-bins-parent`.
- **community_industrial_crate** — Approved / committed; `.runtime/model-quality/community-industrial-crate-parent`.
- **community_bollard_chains** — Approved / committed; `.runtime/model-quality/community-bollard-chains-parent`.
- **community_yellow_bollard_post** — Approved / committed; `.runtime/model-quality/community-yellow-bollard-post-parent`.
- **constown_grey_big_safe** — Parent finishing / independent review; `.runtime/model-quality/constown-grey-big-safe-parent`.
- **constown_red_steel_toolbox** — Parent finishing / independent review; `.runtime/model-quality/constown-red-steel-toolbox-parent`.
- **community_garden_objects2** — Approved / committed; `.runtime/model-quality/community-garden-objects2-parent`.
- **community_junkstacks2** — Approved / committed; `.runtime/model-quality/community-junkstacks2-parent`.
- **constown_grey_wall_locker** — Parent finishing / independent review; `.runtime/model-quality/constown-grey-wall-locker-parent`.
- **community_domed_garbage_bin** — Approved / committed; `.runtime/model-quality/community-domed-garbage-bin-parent`.
- **constown_grey_open_wall_locker** — Parent finishing / independent review; `.runtime/model-quality/constown-grey-open-wall-locker-parent`.
- **constown_white_metal_locker** — Parent finishing / independent review; `.runtime/model-quality/constown-white-metal-locker-parent`.
- **constown_stacked_military_chests** — Parent finishing / independent review; `.runtime/model-quality/constown-stacked-military-chests-parent`.
- **constown_large_vhs_shelves** — Parent finishing / independent review; `.runtime/model-quality/constown-large-vhs-shelves-parent`.
- **community_junkstacks1** — Approved / committed; `.runtime/model-quality/community-junkstacks1-parent`.
- **constown_small_military_chest** — Parent finishing / independent review; `.runtime/model-quality/constown-small-military-chest-parent`.
- **constown_red_open_wall_locker** — Parent finishing / independent review; `.runtime/model-quality/constown-red-open-wall-locker-parent`.
- **constown_ice_fridge** — Parent finishing / independent review; `.runtime/model-quality/constown-ice-fridge-parent`.
- **community_toppled_furniture** — Approved / committed; `.runtime/model-quality/community-toppled-furniture-parent`.
- **constown_grey_coffee_machine** — Parent finishing / independent review; `.runtime/model-quality/constown-grey-coffee-machine-parent`.
- **constown_old_grey_shelves** — Parent finishing / independent review; `.runtime/model-quality/constown-old-grey-shelves-parent`.
- **constown_light_grey_drawers1** — Parent finishing / independent review; `.runtime/model-quality/constown-light-grey-drawers1-parent`.
- **constown_vhs_camera** — Parent finishing / independent review; `.runtime/model-quality/constown-vhs-camera-parent`.
- **constown_light_grey_drawers2** — Parent finishing / independent review; `.runtime/model-quality/constown-light-grey-drawers2-parent`.
- **constown_black_clothes_rack** — Parent finishing / independent review; `.runtime/model-quality/constown-black-clothes-rack-parent`.
- **constown_old_bed** — Parent finishing / independent review; `.runtime/model-quality/constown-old-bed-parent`.
- **constown_valutech_vinyl_player** — Parent finishing / independent review; `.runtime/model-quality/constown-valutech-vinyl-player-parent`.
- **constown_black_table** — Parent finishing / independent review; `.runtime/model-quality/constown-black-table-parent`.
- **constown_valutech_mdl13h** — Parent finishing / independent review; `.runtime/model-quality/constown-valutech-mdl13h-parent`.
- **constown_round_table** — Parent finishing / independent review; `.runtime/model-quality/constown-round-table-parent`.
- **constown_grey_floor_lamp** — Parent finishing / independent review; `.runtime/model-quality/constown-grey-floor-lamp-parent`.
- **constown_old_wheelchair** — Parent finishing / independent review; `.runtime/model-quality/constown-old-wheelchair-parent`.
- **constown_crow_skull_painting** — Parent finishing / independent review; `.runtime/model-quality/constown-crow-skull-painting-parent`.
- **constown_old_black_couch** — Parent finishing / independent review; `.runtime/model-quality/constown-old-black-couch-parent`.
- **constown_metal_rack_containers** — Parent finishing / independent review; `.runtime/model-quality/constown-metal-rack-containers-parent`.
- **constown_ananez_g131** — Parent finishing / independent review; `.runtime/model-quality/constown-ananez-g131-parent`.
- **constown_tv_antenna** — Parent finishing / independent review; `.runtime/model-quality/constown-tv-antenna-parent`.
- **constown_cuckoo_painting** — Parent finishing / independent review; `.runtime/model-quality/constown-cuckoo-painting-parent`.
- **constown_keys_toy_paintings** — Parent finishing / independent review; `.runtime/model-quality/constown-keys-toy-paintings-parent`.
- **constown_c13_microscope** — Parent finishing / independent review; `.runtime/model-quality/constown-c13-microscope-parent`.
- **constown_gas_mask_painting** — Parent finishing / independent review; `.runtime/model-quality/constown-gas-mask-painting-parent`.
- **constown_deer_killed_deer_painting** — Parent finishing / independent review; `.runtime/model-quality/constown-deer-killed-deer-painting-parent`.
- **constown_iwbs_painting** — Parent finishing / independent review; `.runtime/model-quality/constown-iwbs-painting-parent`.
- **constown_hound_pig_painting** — Parent finishing / independent review; `.runtime/model-quality/constown-hound-pig-painting-parent`.
- **constown_small_gas_mask_painting** — Parent finishing / independent review; `.runtime/model-quality/constown-small-gas-mask-painting-parent`.
- **constown_ohne_finger_painting** — Parent finishing / independent review; `.runtime/model-quality/constown-ohne-finger-painting-parent`.
- **constown_rise_shine_painting** — Parent finishing / independent review; `.runtime/model-quality/constown-rise-shine-painting-parent`.
- **constown_hypocrite_mask_painting** — Parent finishing / independent review; `.runtime/model-quality/constown-hypocrite-mask-painting-parent`.
- **constown_goat_god_painting** — Parent finishing / independent review; `.runtime/model-quality/constown-goat-god-painting-parent`.
- **constown_no_second_chance_painting** — Parent finishing / independent review; `.runtime/model-quality/constown-no-second-chance-painting-parent`.
- **constown_one_century_painting** — Parent finishing / independent review; `.runtime/model-quality/constown-one-century-painting-parent`.
- **constown_keep_out_sign** — Parent finishing / independent review; `.runtime/model-quality/constown-keep-out-sign-parent`.
- **constown_medical_sign** — Parent finishing / independent review; `.runtime/model-quality/constown-medical-sign-parent`.
- **constown_ananez_g130** — Parent finishing / independent review; `.runtime/model-quality/constown-ananez-g130-parent`.
- **constown_open_sign** — Parent finishing / independent review; `.runtime/model-quality/constown-open-sign-parent`.
- **constown_iwbs_shirt** — Parent finishing / independent review; `.runtime/model-quality/constown-iwbs-shirt-parent`.
- **constown_ananez_s666** — Parent finishing / independent review; `.runtime/model-quality/constown-ananez-s666-parent`.
- **constown_monkey_business_sign** — Parent finishing / independent review; `.runtime/model-quality/constown-monkey-business-sign-parent`.
- **constown_post_office_sign** — Parent finishing / independent review; `.runtime/model-quality/constown-post-office-sign-parent`.
- **constown_carhartt_sign** — Parent finishing / independent review; `.runtime/model-quality/constown-carhartt-sign-parent`.
- **constown_flaming_fingers_sign** — Parent finishing / independent review; `.runtime/model-quality/constown-flaming-fingers-sign-parent`.
- **constown_shopping_cart** — Parent finishing / independent review; `.runtime/model-quality/constown-shopping-cart-parent`.
- **constown_black_canopy** — Parent finishing / independent review; `.runtime/model-quality/constown-black-canopy-parent`.
- **constown_red_floor_lamp** — Parent finishing / independent review; `.runtime/model-quality/constown-red-floor-lamp-parent`.
- **constown_grey_canopy** — Parent finishing / independent review; `.runtime/model-quality/constown-grey-canopy-parent`.
- **constown_minimarket_sign** — Parent finishing / independent review; `.runtime/model-quality/constown-minimarket-sign-parent`.
- **constown_stacked_hay_chair** — Parent finishing / independent review; `.runtime/model-quality/constown-stacked-hay-chair-parent`.
- **constown_low_toilet** — Parent finishing / independent review; `.runtime/model-quality/constown-low-toilet-parent`.
- **constown_portable_barrier** — Parent finishing / independent review; `.runtime/model-quality/constown-portable-barrier-parent`.
- **constown_old_tire_sign** — Parent finishing / independent review; `.runtime/model-quality/constown-old-tire-sign-parent`.
- **constown_red_striped_canopy** — Parent finishing / independent review; `.runtime/model-quality/constown-red-striped-canopy-parent`.
- **constown_colt_python_moulage** — Parent finishing / independent review; `.runtime/model-quality/constown-colt-python-moulage-parent`.
- **constown_yellow_striped_canopy** — Parent finishing / independent review; `.runtime/model-quality/constown-yellow-striped-canopy-parent`.
- **constown_blue_striped_canopy** — Parent finishing / independent review; `.runtime/model-quality/constown-blue-striped-canopy-parent`.
- **constown_liquor_market_sign** — Parent finishing / independent review; `.runtime/model-quality/constown-liquor-market-sign-parent`.
- **constown_ak_moulage** — Parent finishing / independent review; `.runtime/model-quality/constown-ak-moulage-parent`.
- **constown_hardware_sign** — Parent finishing / independent review; `.runtime/model-quality/constown-hardware-sign-parent`.
- **constown_starshine_vhs_sign** — Parent finishing / independent review; `.runtime/model-quality/constown-starshine-vhs-sign-parent`.
- **constown_summer_tree_sign** — Parent finishing / independent review; `.runtime/model-quality/constown-summer-tree-sign-parent`.
- **constown_rogers_sign** — Parent finishing / independent review; `.runtime/model-quality/constown-rogers-sign-parent`.
- **constown_uzi_moulage** — Parent finishing / independent review; `.runtime/model-quality/constown-uzi-moulage-parent`.
- **constown_red_thread_sign** — Parent finishing / independent review; `.runtime/model-quality/constown-red-thread-sign-parent`.
- **constown_constown_road_sign** — Parent finishing / independent review; `.runtime/model-quality/constown-constown-road-sign-parent`.
- **constown_two_skateboards** — Parent finishing / independent review; `.runtime/model-quality/constown-two-skateboards-parent`.
- **constown_hardware_store_sign** — Parent finishing / independent review; `.runtime/model-quality/constown-hardware-store-sign-parent`.
- **constown_basement_bar_sign** — Parent finishing / independent review; `.runtime/model-quality/constown-basement-bar-sign-parent`.
- **constown_two_skateboards_02** — Parent finishing / independent review; `.runtime/model-quality/constown-two-skateboards-02-parent`.
- **constown_purple_snake** — Parent finishing / independent review; `.runtime/model-quality/constown-purple-snake-parent`.
- **constown_target_artwork** — Parent finishing / independent review; `.runtime/model-quality/constown-target-artwork-parent`.
- **constown_l_sign** — Parent finishing / independent review; `.runtime/model-quality/constown-l-sign-parent`.
- **constown_metal_handcuffs** — Parent finishing / independent review; `.runtime/model-quality/constown-metal-handcuffs-parent`.
- **constown_m_sign** — Parent finishing / independent review; `.runtime/model-quality/constown-m-sign-parent`.
- **constown_double_barrel_moulage** — Parent finishing / independent review; `.runtime/model-quality/constown-double-barrel-moulage-parent`.
- **constown_o_sign** — Parent finishing / independent review; `.runtime/model-quality/constown-o-sign-parent`.
- **constown_e_sign** — Parent finishing / independent review; `.runtime/model-quality/constown-e-sign-parent`.
- **constown_strip_stand** — Parent finishing / independent review; `.runtime/model-quality/constown-strip-stand-parent`.
- **constown_t_sign** — Parent finishing / independent review; `.runtime/model-quality/constown-t-sign-parent`.
- **constown_party_poster** — Parent finishing / independent review; `.runtime/model-quality/constown-party-poster-parent`.
- **constown_industry_fixture** — Parent finishing / independent review; `.runtime/model-quality/constown-industry-fixture-parent`.
- **constown_strip_stand_stairs** — Parent finishing / independent review; `.runtime/model-quality/constown-strip-stand-stairs-parent`.
- **estate_black_middle_counter** — Parent finishing / independent review; `.runtime/model-quality/estate-black-middle-counter-parent`.
- **estate_lab_middle_counter** — Parent finishing / independent review; `.runtime/model-quality/estate-lab-middle-counter-parent`.
- **estate_black_corner_counter** — Parent finishing / independent review; `.runtime/model-quality/estate-black-corner-counter-parent`.
- **estate_lab_sink** — Parent finishing / independent review; `.runtime/model-quality/estate-lab-sink-parent`.
- **estate_white_middle_counter** — Parent finishing / independent review; `.runtime/model-quality/estate-white-middle-counter-parent`.
- **estate_white_corner_counter** — Parent finishing / independent review; `.runtime/model-quality/estate-white-corner-counter-parent`.
- **estate_white_wall_counter** — Parent finishing / independent review; `.runtime/model-quality/estate-white-wall-counter-parent`.
- **estate_lab_corner_counter** — Parent finishing / independent review; `.runtime/model-quality/estate-lab-corner-counter-parent`.
- **estate_pub_chair** — Parent finishing / independent review; `.runtime/model-quality/estate-pub-chair-parent`.
- **estate_pub_corner_counter** — Parent finishing / independent review; `.runtime/model-quality/estate-pub-corner-counter-parent`.
- **estate_pub_middle_counter** — Parent finishing / independent review; `.runtime/model-quality/estate-pub-middle-counter-parent`.
- **estate_white_sink_counter** — Parent finishing / independent review; `.runtime/model-quality/estate-white-sink-counter-parent`.
- **estate_longyue_record_box** — Parent finishing / independent review; `.runtime/model-quality/estate-longyue-record-box-parent`.
- **estate_garden_pottery_p01** — Parent finishing / independent review; `.runtime/model-quality/estate-garden-pottery-p01-parent`.
- **estate_wfm_locker** — Parent finishing / independent review; `.runtime/model-quality/estate-wfm-locker-parent`.
- **estate_wsn_locker** — Parent finishing / independent review; `.runtime/model-quality/estate-wsn-locker-parent`.
- **estate_garden_pottery** — Parent finishing / independent review; `.runtime/model-quality/estate-garden-pottery-parent`.
- **estate_sakura_record_box** — Parent finishing / independent review; `.runtime/model-quality/estate-sakura-record-box-parent`.
- **estate_billiards** — Parent finishing / independent review; `.runtime/model-quality/estate-billiards-parent`.
- **estate_garden_table** — Parent finishing / independent review; `.runtime/model-quality/estate-garden-table-parent`.
- **estate_garden_pottery2** — Parent finishing / independent review; `.runtime/model-quality/estate-garden-pottery2-parent`.
- **estate_garden_pergolas** — Parent finishing / independent review; `.runtime/model-quality/estate-garden-pergolas-parent`.
- **estate_garden_floriculture2** — Parent finishing / independent review; `.runtime/model-quality/estate-garden-floriculture2-parent`.
- **estate_garden_pergola_fs01** — Parent finishing / independent review; `.runtime/model-quality/estate-garden-pergola-fs01-parent`.
- **estate_garden_floriculture** — Parent finishing / independent review; `.runtime/model-quality/estate-garden-floriculture-parent`.
- **estate_garden_pergola_fs02** — Parent finishing / independent review; `.runtime/model-quality/estate-garden-pergola-fs02-parent`.
- **estate_garden_floriculture_fv02** — Parent finishing / independent review; `.runtime/model-quality/estate-garden-floriculture-fv02-parent`.
- **estate_japanese_rock_garden** — Parent finishing / independent review; `.runtime/model-quality/estate-japanese-rock-garden-parent`.
- **estate_garden_pergola_fs04** — Parent finishing / independent review; `.runtime/model-quality/estate-garden-pergola-fs04-parent`.
- **estate_garden_pergola_fs03** — Parent finishing / independent review; `.runtime/model-quality/estate-garden-pergola-fs03-parent`.
- **estate_garden_pergola_fs05** — Parent finishing / independent review; `.runtime/model-quality/estate-garden-pergola-fs05-parent`.
- **estate_garden_floriculture_fv01** — Parent finishing / independent review; `.runtime/model-quality/estate-garden-floriculture-fv01-parent`.
- **estate_garden_pergola_fs10** — Parent finishing / independent review; `.runtime/model-quality/estate-garden-pergola-fs10-parent`.
- **estate_garden_pergola_fs08** — Parent finishing / independent review; `.runtime/model-quality/estate-garden-pergola-fs08-parent`.
- **estate_garden_pergola_fs06** — Parent finishing / independent review; `.runtime/model-quality/estate-garden-pergola-fs06-parent`.
- **estate_garden_pergolas2** — Parent finishing / independent review; `.runtime/model-quality/estate-garden-pergolas2-parent`.
- **estate_garden_pergola_fs09** — Parent finishing / independent review; `.runtime/model-quality/estate-garden-pergola-fs09-parent`.
- **estate_garden_floriculture_fv03** — Parent finishing / independent review; `.runtime/model-quality/estate-garden-floriculture-fv03-parent`.
- **estate_garden_floriculture_fv07** — Parent finishing / independent review; `.runtime/model-quality/estate-garden-floriculture-fv07-parent`.
- **estate_garden_pergola_fs07** — Parent finishing / independent review; `.runtime/model-quality/estate-garden-pergola-fs07-parent`.
- **estate_garden_floriculture_fv06** — Parent finishing / independent review; `.runtime/model-quality/estate-garden-floriculture-fv06-parent`.
- **estate_garden_floriculture_fv05** — Parent finishing / independent review; `.runtime/model-quality/estate-garden-floriculture-fv05-parent`.
- **estate_light_vax_cabinet** — Parent finishing / independent review; `.runtime/model-quality/estate-light-vax-cabinet-parent`.
- **estate_pub_bar_table** — Parent finishing / independent review; `.runtime/model-quality/estate-pub-bar-table-parent`.
- **estate_spa_bench** — Parent finishing / independent review; `.runtime/model-quality/estate-spa-bench-parent`.
- **estate_light_csl_cabinet** — Parent finishing / independent review; `.runtime/model-quality/estate-light-csl-cabinet-parent`.
- **estate_bath_wall_shelves** — Parent finishing / independent review; `.runtime/model-quality/estate-bath-wall-shelves-parent`.
- **estate_light_jukebox_m1t1** — Parent finishing / independent review; `.runtime/model-quality/estate-light-jukebox-m1t1-parent`.
- **estate_light_fridge_ddr1** — Parent finishing / independent review; `.runtime/model-quality/estate-light-fridge-ddr1-parent`.
- **estate_table_flower** — Parent finishing / independent review; `.runtime/model-quality/estate-table-flower-parent`.
- **estate_bath_wall_shower** — Parent finishing / independent review; `.runtime/model-quality/estate-bath-wall-shower-parent`.
- **estate_light_speaker_cabinet** — Parent finishing / independent review; `.runtime/model-quality/estate-light-speaker-cabinet-parent`.
- **estate_light_fridge_ddr2** — Parent finishing / independent review; `.runtime/model-quality/estate-light-fridge-ddr2-parent`.
- **estate_light_msl_cabinet** — Parent finishing / independent review; `.runtime/model-quality/estate-light-msl-cabinet-parent`.
- **estate_light_vending_vm01** — Parent finishing / independent review; `.runtime/model-quality/estate-light-vending-vm01-parent`.
- **estate_light_jukebox_m1t2** — Parent finishing / independent review; `.runtime/model-quality/estate-light-jukebox-m1t2-parent`.
- **estate_cabinet_mfwe** — Parent finishing / independent review; `.runtime/model-quality/estate-cabinet-mfwe-parent`.
- **estate_light_arsenal_shelves** — Parent finishing / independent review; `.runtime/model-quality/estate-light-arsenal-shelves-parent`.
- **estate_wardrobe_vsw** — Parent finishing / independent review; `.runtime/model-quality/estate-wardrobe-vsw-parent`.
- **estate_light_table_madt** — Parent finishing / independent review; `.runtime/model-quality/estate-light-table-madt-parent`.
- **estate_wardrobe_mec** — Parent finishing / independent review; `.runtime/model-quality/estate-wardrobe-mec-parent`.
- **estate_counter_lct** — Parent finishing / independent review; `.runtime/model-quality/estate-counter-lct-parent`.
- **estate_drawers_mfd01** — Parent finishing / independent review; `.runtime/model-quality/estate-drawers-mfd01-parent`.
- **estate_counter_mct** — Parent finishing / independent review; `.runtime/model-quality/estate-counter-mct-parent`.
- **estate_light_arsenal_counter_r** — Parent finishing / independent review; `.runtime/model-quality/estate-light-arsenal-counter-r-parent`.
- **estate_miku_bed_mfwb** — Parent finishing / independent review; `.runtime/model-quality/estate-miku-bed-mfwb-parent`.
- **estate_shelves_cpw** — Parent finishing / independent review; `.runtime/model-quality/estate-shelves-cpw-parent`.
- **estate_light_arsenal_counter_h** — Parent finishing / independent review; `.runtime/model-quality/estate-light-arsenal-counter-h-parent`.
- **estate_light_arsenal_counter_s** — Parent finishing / independent review; `.runtime/model-quality/estate-light-arsenal-counter-s-parent`.
- **estate_desk_m3t2** — Parent finishing / independent review; `.runtime/model-quality/estate-desk-m3t2-parent`.
- **estate_shelves_fsbl** — Parent finishing / independent review; `.runtime/model-quality/estate-shelves-fsbl-parent`.
- **estate_drawers_mfd02** — Parent finishing / independent review; `.runtime/model-quality/estate-drawers-mfd02-parent`.
- **estate_bath_counter_mbcm** — Parent finishing / independent review; `.runtime/model-quality/estate-bath-counter-mbcm-parent`.
- **estate_desk_agm** — Parent finishing / independent review; `.runtime/model-quality/estate-desk-agm-parent`.
- **estate_bath_sink_mbcs** — Parent finishing / independent review; `.runtime/model-quality/estate-bath-sink-mbcs-parent`.
- **estate_drawers_roca** — Parent finishing / independent review; `.runtime/model-quality/estate-drawers-roca-parent`.
- **estate_bed_m3n2** — Parent finishing / independent review; `.runtime/model-quality/estate-bed-m3n2-parent`.
- **estate_box_glc01** — Parent finishing / independent review; `.runtime/model-quality/estate-box-glc01-parent`.
- **estate_curtain_furniture02** — Parent finishing / independent review; `.runtime/model-quality/estate-curtain-furniture02-parent`.
- **estate_shelves_fsbr** — Parent finishing / independent review; `.runtime/model-quality/estate-shelves-fsbr-parent`.
- **estate_bath_mbc** — Parent finishing / independent review; `.runtime/model-quality/estate-bath-mbc-parent`.
- **estate_furniture03_46** — Parent finishing / independent review; `.runtime/model-quality/estate-furniture03-46-parent`.
- **estate_furniture03_56** — Parent finishing / independent review; `.runtime/model-quality/estate-furniture03-56-parent`.
- **estate_box_glc02** — Parent finishing / independent review; `.runtime/model-quality/estate-box-glc02-parent`.
- **estate_furniture02_30** — Parent finishing / independent review; `.runtime/model-quality/estate-furniture02-30-parent`.
- **estate_furniture03_54** — Parent finishing / independent review; `.runtime/model-quality/estate-furniture03-54-parent`.
- **estate_pallet_glpg** — Parent finishing / independent review; `.runtime/model-quality/estate-pallet-glpg-parent`.
- **estate_furniture03_60** — Parent finishing / independent review; `.runtime/model-quality/estate-furniture03-60-parent`.
- **estate_furniture03_08** — Parent finishing / independent review; `.runtime/model-quality/estate-furniture03-08-parent`.
- **estate_furniture03_12** — Parent finishing / independent review; `.runtime/model-quality/estate-furniture03-12-parent`.
- **estate_furniture03_00** — Parent finishing / independent review; `.runtime/model-quality/estate-furniture03-00-parent`.
- **estate_furniture03_32** — Parent finishing / independent review; `.runtime/model-quality/estate-furniture03-32-parent`.
- **estate_furniture03_01** — Parent finishing / independent review; `.runtime/model-quality/estate-furniture03-01-parent`.
- **estate_furniture01_48** — Parent finishing / independent review; `.runtime/model-quality/estate-furniture01-48-parent`.
- **estate_furniture01_50** — Parent finishing / independent review; `.runtime/model-quality/estate-furniture01-50-parent`.
- **estate_furniture01_52** — Parent finishing / independent review; `.runtime/model-quality/estate-furniture01-52-parent`.
- **estate_furniture01_46** — Parent finishing / independent review; `.runtime/model-quality/estate-furniture01-46-parent`.
- **estate_furniture01_54** — Parent finishing / independent review; `.runtime/model-quality/estate-furniture01-54-parent`.
- **estate_furniture04_08** — Parent finishing / independent review; `.runtime/model-quality/estate-furniture04-08-parent`.
- **estate_furniture03_16** — Parent finishing / independent review; `.runtime/model-quality/estate-furniture03-16-parent`.
- **estate_furniture04_00** — Parent finishing / independent review; `.runtime/model-quality/estate-furniture04-00-parent`.
- **estate_furniture03_24** — Parent finishing / independent review; `.runtime/model-quality/estate-furniture03-24-parent`.
- **estate_furniture04_24** — Parent finishing / independent review; `.runtime/model-quality/estate-furniture04-24-parent`.
- **estate_furniture04_22** — Parent finishing / independent review; `.runtime/model-quality/estate-furniture04-22-parent`.
- **estate_furniture04_16** — Parent finishing / independent review; `.runtime/model-quality/estate-furniture04-16-parent`.
- **estate_furniture04_56** — Parent finishing / independent review; `.runtime/model-quality/estate-furniture04-56-parent`.
- **estate_furniture04_42** — Parent finishing / independent review; `.runtime/model-quality/estate-furniture04-42-parent`.
- **estate_furniture04_48** — Parent finishing / independent review; `.runtime/model-quality/estate-furniture04-48-parent`.
- **estate_robin_22** — Parent finishing / independent review; `.runtime/model-quality/estate-robin-22-parent`.
- **estate_furniture04_47** — Parent finishing / independent review; `.runtime/model-quality/estate-furniture04-47-parent`.
- **estate_robin_14** — Parent finishing / independent review; `.runtime/model-quality/estate-robin-14-parent`.
- **estate_robin_52** — Parent finishing / independent review; `.runtime/model-quality/estate-robin-52-parent`.
- **estate_robin_38** — Parent finishing / independent review; `.runtime/model-quality/estate-robin-38-parent`.
- **estate_robin_20** — Parent finishing / independent review; `.runtime/model-quality/estate-robin-20-parent`.
- **estate_furniture04_32** — Parent finishing / independent review; `.runtime/model-quality/estate-furniture04-32-parent`.
- **estate_robin_0** — Parent finishing / independent review; `.runtime/model-quality/estate-robin-0-parent`.
- **estate_furniture04_46** — Parent finishing / independent review; `.runtime/model-quality/estate-furniture04-46-parent`.
- **estate_furniture04_40** — Parent finishing / independent review; `.runtime/model-quality/estate-furniture04-40-parent`.
- **estate_robin_34** — Parent finishing / independent review; `.runtime/model-quality/estate-robin-34-parent`.
- **estate_furniture04_28** — Parent finishing / independent review; `.runtime/model-quality/estate-furniture04-28-parent`.
- **estate_robin_44** — Parent finishing / independent review; `.runtime/model-quality/estate-robin-44-parent`.
- **estate_robin_16** — Parent finishing / independent review; `.runtime/model-quality/estate-robin-16-parent`.
- **estate_robin_36** — Parent finishing / independent review; `.runtime/model-quality/estate-robin-36-parent`.
- **estate_robin_40** — Parent finishing / independent review; `.runtime/model-quality/estate-robin-40-parent`.
- **estate_robin_48** — Parent finishing / independent review; `.runtime/model-quality/estate-robin-48-parent`.
- **estate_robin_54** — Parent finishing / independent review; `.runtime/model-quality/estate-robin-54-parent`.
- **estate_robin_24** — Parent finishing / independent review; `.runtime/model-quality/estate-robin-24-parent`.
- **estate_robin_4** — Parent finishing / independent review; `.runtime/model-quality/estate-robin-4-parent`.
- **estate_robin_30** — Parent finishing / independent review; `.runtime/model-quality/estate-robin-30-parent`.
- **estate_robin_26** — Parent finishing / independent review; `.runtime/model-quality/estate-robin-26-parent`.
- **estate_robin_8** — Parent finishing / independent review; `.runtime/model-quality/estate-robin-8-parent`.
- **estate_robin_56** — Parent finishing / independent review; `.runtime/model-quality/estate-robin-56-parent`.
- **estate_robin_28** — Parent finishing / independent review; `.runtime/model-quality/estate-robin-28-parent`.
- **estate_robin_32** — Parent finishing / independent review; `.runtime/model-quality/estate-robin-32-parent`.
- **estate_decoration01_24** — Parent finishing / independent review; `.runtime/model-quality/estate-decoration01-24-parent`.
- **estate_decoration01_18** — Parent finishing / independent review; `.runtime/model-quality/estate-decoration01-18-parent`.
- **estate_decoration01_28** — Parent finishing / independent review; `.runtime/model-quality/estate-decoration01-28-parent`.
- **estate_decoration01_46** — Parent finishing / independent review; `.runtime/model-quality/estate-decoration01-46-parent`.
- **estate_decoration01_23** — Parent finishing / independent review; `.runtime/model-quality/estate-decoration01-23-parent`.
- **estate_decoration01_30** — Parent finishing / independent review; `.runtime/model-quality/estate-decoration01-30-parent`.
- **estate_decoration01_26** — Parent finishing / independent review; `.runtime/model-quality/estate-decoration01-26-parent`.
- **estate_decoration01_0** — Parent finishing / independent review; `.runtime/model-quality/estate-decoration01-0-parent`.
- **estate_decoration01_40** — Parent finishing / independent review; `.runtime/model-quality/estate-decoration01-40-parent`.
- **estate_decoration01_48** — Parent finishing / independent review; `.runtime/model-quality/estate-decoration01-48-parent`.
- **estate_decoration01_16** — Parent finishing / independent review; `.runtime/model-quality/estate-decoration01-16-parent`.
- **estate_decoration01_10** — Parent finishing / independent review; `.runtime/model-quality/estate-decoration01-10-parent`.
- **estate_decoration01_4** — Parent finishing / independent review; `.runtime/model-quality/estate-decoration01-4-parent`.
- **estate_furniture04_53** — Parent finishing / independent review; `.runtime/model-quality/estate-furniture04-53-parent`.
- **estate_decoration01_36** — Parent finishing / independent review; `.runtime/model-quality/estate-decoration01-36-parent`.
- **estate_light01_62** — Parent finishing / independent review; `.runtime/model-quality/estate-light01-62-parent`.
- **estate_light01_46** — Parent finishing / independent review; `.runtime/model-quality/estate-light01-46-parent`.
- **estate_light01_56** — Parent finishing / independent review; `.runtime/model-quality/estate-light01-56-parent`.
- **estate_light01_12** — Parent finishing / independent review; `.runtime/model-quality/estate-light01-12-parent`.
- **estate_light01_16** — Parent finishing / independent review; `.runtime/model-quality/estate-light01-16-parent`.
- **estate_light01_24** — Parent finishing / independent review; `.runtime/model-quality/estate-light01-24-parent`.
- **estate_robin_light_14** — Parent finishing / independent review; `.runtime/model-quality/estate-robin-light-14-parent`.
- **estate_light01_58** — Parent finishing / independent review; `.runtime/model-quality/estate-light01-58-parent`.
- **estate_robin_light_46** — Parent finishing / independent review; `.runtime/model-quality/estate-robin-light-46-parent`.
- **estate_robin_light_40** — Parent finishing / independent review; `.runtime/model-quality/estate-robin-light-40-parent`.
- **estate_robin_light_8** — Parent finishing / independent review; `.runtime/model-quality/estate-robin-light-8-parent`.
- **estate_light01_28** — Parent finishing / independent review; `.runtime/model-quality/estate-light01-28-parent`.
- **estate_robin_light_16** — Parent finishing / independent review; `.runtime/model-quality/estate-robin-light-16-parent`.
- **estate_light01_60** — Parent finishing / independent review; `.runtime/model-quality/estate-light01-60-parent`.
- **estate_robin_light_44** — Parent finishing / independent review; `.runtime/model-quality/estate-robin-light-44-parent`.
- **estate_robin_light_20** — Parent finishing / independent review; `.runtime/model-quality/estate-robin-light-20-parent`.
- **estate_robin_light_32** — Parent finishing / independent review; `.runtime/model-quality/estate-robin-light-32-parent`.
- **estate_robin_light_4** — Parent finishing / independent review; `.runtime/model-quality/estate-robin-light-4-parent`.
- **estate_robin_light_22** — Parent finishing / independent review; `.runtime/model-quality/estate-robin-light-22-parent`.
- **estate_robin_light_45** — Parent finishing / independent review; `.runtime/model-quality/estate-robin-light-45-parent`.
- **estate_robin_light_47** — Parent finishing / independent review; `.runtime/model-quality/estate-robin-light-47-parent`.
- **estate_robin_light_21** — Parent finishing / independent review; `.runtime/model-quality/estate-robin-light-21-parent`.
- **estate_robin_rugs01_0** — Parent finishing / independent review; `.runtime/model-quality/estate-robin-rugs01-0-parent`.
- **estate_robin_light_28** — Parent finishing / independent review; `.runtime/model-quality/estate-robin-light-28-parent`.
- **estate_robin_light_12** — Parent finishing / independent review; `.runtime/model-quality/estate-robin-light-12-parent`.
- **estate_robin_rugs01_8** — Parent finishing / independent review; `.runtime/model-quality/estate-robin-rugs01-8-parent`.
- **estate_robin_light_38** — Parent finishing / independent review; `.runtime/model-quality/estate-robin-light-38-parent`.
- **estate_robin_rugs01_12** — Parent finishing / independent review; `.runtime/model-quality/estate-robin-rugs01-12-parent`.
- **estate_robin_rugs01_40** — Parent finishing / independent review; `.runtime/model-quality/estate-robin-rugs01-40-parent`.
- **estate_robin_rugs01_32** — Parent finishing / independent review; `.runtime/model-quality/estate-robin-rugs01-32-parent`.
- **estate_robin_rugs01_20** — Parent finishing / independent review; `.runtime/model-quality/estate-robin-rugs01-20-parent`.
- **estate_robin_rugs01_28** — Parent finishing / independent review; `.runtime/model-quality/estate-robin-rugs01-28-parent`.
- **estate_robin_rugs01_24** — Parent finishing / independent review; `.runtime/model-quality/estate-robin-rugs01-24-parent`.
- **estate_robin_rugs01_16** — Parent finishing / independent review; `.runtime/model-quality/estate-robin-rugs01-16-parent`.
- **estate_robin_rugs01_48** — Parent finishing / independent review; `.runtime/model-quality/estate-robin-rugs01-48-parent`.
- **estate_robin_light_0** — Parent finishing / independent review; `.runtime/model-quality/estate-robin-light-0-parent`.
- **estate_robin_light_36** — Parent finishing / independent review; `.runtime/model-quality/estate-robin-light-36-parent`.
- **estate_robin_light_24** — Parent finishing / independent review; `.runtime/model-quality/estate-robin-light-24-parent`.
- **havenfall_storage01_32** — Approved / committed; `.runtime/model-quality/havenfall-storage01-32-parent`.
- **havenfall_storage01_34** — Approved / committed; `.runtime/model-quality/havenfall-storage01-34-parent`.
- **havenfall_storage01_80** — Approved / committed; `.runtime/model-quality/havenfall-storage01-80-parent`.
- **havenfall_storage01_56** — Approved / committed; `.runtime/model-quality/havenfall-storage01-56-parent`.
- **havenfall_storage01_37** — Approved / committed; `.runtime/model-quality/havenfall-storage01-37-parent`.
- **estate_robin_stair01_16** — Parent finishing / independent review; `.runtime/model-quality/estate-robin-stair01-16-parent`.
- **havenfall_storage01_82** — Approved / committed; `.runtime/model-quality/havenfall-storage01-82-parent`.
- **havenfall_storage01_85** — Approved / committed; `.runtime/model-quality/havenfall-storage01-85-parent`.
- **havenfall_storage01_35** — Approved / committed; `.runtime/model-quality/havenfall-storage01-35-parent`.
- **havenfall_storage01_39** — Approved / committed; `.runtime/model-quality/havenfall-storage01-39-parent`.
- **havenfall_storage01_96** — Parent finishing / independent review; `.runtime/model-quality/havenfall-storage01-96-parent`.
- **havenfall_storage01_48** — Approved / committed; `.runtime/model-quality/havenfall-storage01-48-parent`.
- **havenfall_storage01_36** — Approved / committed; `.runtime/model-quality/havenfall-storage01-36-parent`.
- **havenfall_storage01_108** — Parent finishing / independent review; `.runtime/model-quality/havenfall-storage01-108-parent`.
- **havenfall_storage01_106** — Parent finishing / independent review; `.runtime/model-quality/havenfall-storage01-106-parent`.
- **havenfall_storage01_38** — Approved / committed; `.runtime/model-quality/havenfall-storage01-38-parent`.
- **havenfall_storage01_12** — Parent finishing / independent review; `.runtime/model-quality/havenfall-storage01-12-parent`.
- **havenfall_storage01_88** — Parent finishing / independent review; `.runtime/model-quality/havenfall-storage01-88-parent`.
- **havenfall_storage01_110** — Parent finishing / independent review; `.runtime/model-quality/havenfall-storage01-110-parent`.
- **havenfall_storage01_104** — Parent finishing / independent review; `.runtime/model-quality/havenfall-storage01-104-parent`.
- **havenfall_storage01_8** — Parent finishing / independent review; `.runtime/model-quality/havenfall-storage01-8-parent`.
- **havenfall_storage01_58** — Parent finishing / independent review; `.runtime/model-quality/havenfall-storage01-58-parent`.
- **havenfall_storage01_0** — Parent finishing / independent review; `.runtime/model-quality/havenfall-storage01-0-parent`.
- **havenfall_storage02_48** — Approved / committed; `.runtime/model-quality/havenfall-storage02-48-parent`.
- **havenfall_storage02_80** — Approved / committed; `.runtime/model-quality/havenfall-storage02-80-parent`.
- **havenfall_storage01_64** — Parent finishing / independent review; `.runtime/model-quality/havenfall-storage01-64-parent`.
- **havenfall_storage02_64** — Approved / committed; `.runtime/model-quality/havenfall-storage02-64-parent`.
- **havenfall_storage01_72** — Parent finishing / independent review; `.runtime/model-quality/havenfall-storage01-72-parent`.
- **havenfall_storage02_72** — Approved / committed; `.runtime/model-quality/havenfall-storage02-72-parent`.
- **havenfall_storage02_8** — Approved / committed; `.runtime/model-quality/havenfall-storage02-8-parent`.
- **havenfall_storage02_56** — Approved / committed; `.runtime/model-quality/havenfall-storage02-56-parent`.
- **havenfall_storage02_105** — Approved / committed; `.runtime/model-quality/havenfall-storage02-105-parent`.
- **havenfall_storage02_104** — Approved / committed; `.runtime/model-quality/havenfall-storage02-104-parent`.
- **havenfall_storage02_24** — Approved / committed; `.runtime/model-quality/havenfall-storage02-24-parent`.
- **havenfall_storage02_26** — Approved / committed; `.runtime/model-quality/havenfall-storage02-26-parent`.
- **havenfall_storage02_37** — Approved / committed; `.runtime/model-quality/havenfall-storage02-37-parent`.
- **havenfall_storage02_90** — Approved / committed; `.runtime/model-quality/havenfall-storage02-90-parent`.
- **havenfall_storage02_120** — Approved / committed; `.runtime/model-quality/havenfall-storage02-120-parent`.
- **havenfall_storage02_96** — Approved / committed; `.runtime/model-quality/havenfall-storage02-96-parent`.
- **havenfall_storage02_40** — Approved / committed; `.runtime/model-quality/havenfall-storage02-40-parent`.
- **havenfall_storage02_88** — Approved / committed; `.runtime/model-quality/havenfall-storage02-88-parent`.
- **havenfall_storage02_52** — Approved / committed; `.runtime/model-quality/havenfall-storage02-52-parent`.
- **havenfall_storage02_32** — Approved / committed; `.runtime/model-quality/havenfall-storage02-32-parent`.
- **havenfall_storage02_100** — Approved / committed; `.runtime/model-quality/havenfall-storage02-100-parent`.
- **havenfall_storage02_30** — Approved / committed; `.runtime/model-quality/havenfall-storage02-30-parent`.
- **havenfall_storage02_33** — Approved / committed; `.runtime/model-quality/havenfall-storage02-33-parent`.
- **havenfall_bathroom01_8** — Parent finishing / independent review; `.runtime/model-quality/havenfall-bathroom01-8-parent`.
- **havenfall_bathroom01_40** — Parent finishing / independent review; `.runtime/model-quality/havenfall-bathroom01-40-parent`.
- **havenfall_bathroom01_12** — Parent finishing / independent review; `.runtime/model-quality/havenfall-bathroom01-12-parent`.
- **havenfall_bathroom01_20** — Parent finishing / independent review; `.runtime/model-quality/havenfall-bathroom01-20-parent`.
- **havenfall_canopy01_8** — Parent finishing / independent review; `.runtime/model-quality/havenfall-canopy01-8-parent`.
- **havenfall_canopy01_9** — Parent finishing / independent review; `.runtime/model-quality/havenfall-canopy01-9-parent`.
- **havenfall_bathroom01_30** — Parent finishing / independent review; `.runtime/model-quality/havenfall-bathroom01-30-parent`.
- **havenfall_canopy01_10** — Parent finishing / independent review; `.runtime/model-quality/havenfall-canopy01-10-parent`.
- **havenfall_bathroom01_16** — Parent finishing / independent review; `.runtime/model-quality/havenfall-bathroom01-16-parent`.
- **havenfall_canopy01_12** — Parent finishing / independent review; `.runtime/model-quality/havenfall-canopy01-12-parent`.
- **havenfall_conuters01_25** — Parent finishing / independent review; `.runtime/model-quality/havenfall-conuters01-25-parent`.
- **havenfall_conuters01_9** — Parent finishing / independent review; `.runtime/model-quality/havenfall-conuters01-9-parent`.
- **havenfall_bathroom01_42** — Parent finishing / independent review; `.runtime/model-quality/havenfall-bathroom01-42-parent`.
- **havenfall_conuters01_17** — Parent finishing / independent review; `.runtime/model-quality/havenfall-conuters01-17-parent`.
- **havenfall_canopy01_11** — Parent finishing / independent review; `.runtime/model-quality/havenfall-canopy01-11-parent`.
- **havenfall_conuters01_8** — Parent finishing / independent review; `.runtime/model-quality/havenfall-conuters01-8-parent`.
- **havenfall_conuters01_16** — Parent finishing / independent review; `.runtime/model-quality/havenfall-conuters01-16-parent`.
- **havenfall_conuters01_48** — Parent finishing / independent review; `.runtime/model-quality/havenfall-conuters01-48-parent`.
- **havenfall_bathroom01_24** — Parent finishing / independent review; `.runtime/model-quality/havenfall-bathroom01-24-parent`.
- **havenfall_conuters01_52** — Parent finishing / independent review; `.runtime/model-quality/havenfall-conuters01-52-parent`.
- **havenfall_conuters01_24** — Parent finishing / independent review; `.runtime/model-quality/havenfall-conuters01-24-parent`.
- **havenfall_conuters01_35** — Parent finishing / independent review; `.runtime/model-quality/havenfall-conuters01-35-parent`.
- **havenfall_conuters01_56** — Parent finishing / independent review; `.runtime/model-quality/havenfall-conuters01-56-parent`.
- **havenfall_conuters01_32** — Parent finishing / independent review; `.runtime/model-quality/havenfall-conuters01-32-parent`.
- **havenfall_conuters01_60** — Parent finishing / independent review; `.runtime/model-quality/havenfall-conuters01-60-parent`.
- **havenfall_conuters01_40** — Parent finishing / independent review; `.runtime/model-quality/havenfall-conuters01-40-parent`.
- **havenfall_conuters01_72** — Parent finishing / independent review; `.runtime/model-quality/havenfall-conuters01-72-parent`.
- **havenfall_conuters01_68** — Parent finishing / independent review; `.runtime/model-quality/havenfall-conuters01-68-parent`.
- **havenfall_conuters01_64** — Parent finishing / independent review; `.runtime/model-quality/havenfall-conuters01-64-parent`.
- **havenfall_decorate01_80** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate01-80-parent`.
- **havenfall_decorate01_117** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate01-117-parent`.
- **havenfall_decorate01_69** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate01-69-parent`.
- **havenfall_decorate01_108** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate01-108-parent`.
- **havenfall_decorate01_51** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate01-51-parent`.
- **havenfall_decorate01_88** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate01-88-parent`.
- **havenfall_decorate01_112** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate01-112-parent`.
- **havenfall_decorate01_46** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate01-46-parent`.
- **havenfall_decorate01_47** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate01-47-parent`.
- **havenfall_decorate01_104** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate01-104-parent`.
- **havenfall_decorate01_48** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate01-48-parent`.
- **havenfall_decorate01_56** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate01-56-parent`.
- **havenfall_decorate01_83** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate01-83-parent`.
- **havenfall_decorate01_59** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate01-59-parent`.
- **havenfall_decorate01_87** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate01-87-parent`.
- **havenfall_decorate01_85** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate01-85-parent`.
- **havenfall_decorate02_80** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate02-80-parent`.
- **havenfall_decorate02_82** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate02-82-parent`.
- **havenfall_decorate01_102** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate01-102-parent`.
- **havenfall_decorate02_10** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate02-10-parent`.
- **havenfall_decorate02_72** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate02-72-parent`.
- **havenfall_decorate02_84** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate02-84-parent`.
- **havenfall_decorate02_14** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate02-14-parent`.
- **havenfall_decorate02_74** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate02-74-parent`.
- **havenfall_decorate02_86** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate02-86-parent`.
- **havenfall_decorate02_8** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate02-8-parent`.
- **havenfall_decorate02_16** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate02-16-parent`.
- **havenfall_decorate02_12** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate02-12-parent`.
- **havenfall_decorate02_18** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate02-18-parent`.
- **havenfall_decorate02_24** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate02-24-parent`.
- **havenfall_decorate02_28** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate02-28-parent`.
- **havenfall_decorate02_76** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate02-76-parent`.
- **havenfall_decorate02_26** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate02-26-parent`.
- **havenfall_decorate02_22** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate02-22-parent`.
- **havenfall_decorate02_20** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate02-20-parent`.
- **havenfall_decorate02_32** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate02-32-parent`.
- **havenfall_decorate02_78** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate02-78-parent`.
- **havenfall_decorate02_34** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate02-34-parent`.
- **havenfall_decorate02_40** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate02-40-parent`.
- **havenfall_decorate02_36** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate02-36-parent`.
- **havenfall_decorate02_30** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate02-30-parent`.
- **havenfall_decorate02_38** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate02-38-parent`.
- **havenfall_decorate02_56** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate02-56-parent`.
- **havenfall_decorate02_42** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate02-42-parent`.
- **havenfall_decorate02_64** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate02-64-parent`.
- **havenfall_decorate02_50** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate02-50-parent`.
- **havenfall_decorate02_48** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate02-48-parent`.
- **havenfall_decorate02_88** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate02-88-parent`.
- **havenfall_decorate02_46** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate02-46-parent`.
- **havenfall_decorate02_62** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate02-62-parent`.
- **havenfall_decorate02_49** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate02-49-parent`.
- **havenfall_decorate02_63** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate02-63-parent`.
- **havenfall_decorate02_65** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate02-65-parent`.
- **havenfall_decorate02_47** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate02-47-parent`.
- **havenfall_decorate02_66** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate02-66-parent`.
- **havenfall_decorate02_89** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate02-89-parent`.
- **havenfall_decorate02_90** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate02-90-parent`.
- **havenfall_decorate02_92** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate02-92-parent`.
- **havenfall_decorate02_91** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate02-91-parent`.
- **havenfall_decorate02_93** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate02-93-parent`.
- **havenfall_decorate02_99** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate02-99-parent`.
- **havenfall_decorate02_97** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate02-97-parent`.
- **havenfall_decorate02_96** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate02-96-parent`.
- **havenfall_decorate02_98** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate02-98-parent`.
- **havenfall_decorate03_41** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate03-41-parent`.
- **havenfall_decorate03_32** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate03-32-parent`.
- **havenfall_decorate03_20** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate03-20-parent`.
- **havenfall_decorate03_46** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate03-46-parent`.
- **havenfall_decorate03_48** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate03-48-parent`.
- **havenfall_doors01_116** — Parent finishing / independent review; `.runtime/model-quality/havenfall-doors01-116-parent`.
- **havenfall_decorate03_12** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate03-12-parent`.
- **havenfall_decorate03_36** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate03-36-parent`.
- **havenfall_decorate03_24** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate03-24-parent`.
- **havenfall_decorate03_28** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate03-28-parent`.
- **havenfall_decorate03_8** — Parent finishing / independent review; `.runtime/model-quality/havenfall-decorate03-8-parent`.
- **havenfall_f_wallvines01_75** — Parent finishing / independent review; `.runtime/model-quality/havenfall-f-wallvines01-75-parent`.
- **havenfall_f_wallvines02_0** — Parent finishing / independent review; `.runtime/model-quality/havenfall-f-wallvines02-0-parent`.
- **havenfall_f_wallvines02_113** — Parent finishing / independent review; `.runtime/model-quality/havenfall-f-wallvines02-113-parent`.
- **havenfall_f_wallvines02_32** — Parent finishing / independent review; `.runtime/model-quality/havenfall-f-wallvines02-32-parent`.
- **havenfall_f_wallvines02_24** — Parent finishing / independent review; `.runtime/model-quality/havenfall-f-wallvines02-24-parent`.
- **havenfall_f_wallvines02_64** — Parent finishing / independent review; `.runtime/model-quality/havenfall-f-wallvines02-64-parent`.
- **havenfall_f_wallvines01_72** — Parent finishing / independent review; `.runtime/model-quality/havenfall-f-wallvines01-72-parent`.
- **havenfall_f_wallvines02_93** — Parent finishing / independent review; `.runtime/model-quality/havenfall-f-wallvines02-93-parent`.
- **havenfall_f_wallvines02_104** — Parent finishing / independent review; `.runtime/model-quality/havenfall-f-wallvines02-104-parent`.
- **havenfall_f_wallvines02_74** — Parent finishing / independent review; `.runtime/model-quality/havenfall-f-wallvines02-74-parent`.
- **havenfall_f_wallvines02_28** — Parent finishing / independent review; `.runtime/model-quality/havenfall-f-wallvines02-28-parent`.
- **havenfall_f_wallvines02_72** — Parent finishing / independent review; `.runtime/model-quality/havenfall-f-wallvines02-72-parent`.
- **havenfall_f_wallvines02_82** — Parent finishing / independent review; `.runtime/model-quality/havenfall-f-wallvines02-82-parent`.
- **havenfall_f_wallvines02_80** — Parent finishing / independent review; `.runtime/model-quality/havenfall-f-wallvines02-80-parent`.
- **havenfall_f_wallvines02_62** — Parent finishing / independent review; `.runtime/model-quality/havenfall-f-wallvines02-62-parent`.
- **havenfall_f_wallvines02_98** — Parent finishing / independent review; `.runtime/model-quality/havenfall-f-wallvines02-98-parent`.
- **havenfall_f_wallvines02_92** — Parent finishing / independent review; `.runtime/model-quality/havenfall-f-wallvines02-92-parent`.
- **havenfall_f_wallvines03_40** — Approved / committed; `.runtime/model-quality/havenfall-f-wallvines03-40-parent`.
- **havenfall_f_wallvines02_88** — Parent finishing / independent review; `.runtime/model-quality/havenfall-f-wallvines02-88-parent`.
- **havenfall_f_wallvines02_108** — Parent finishing / independent review; `.runtime/model-quality/havenfall-f-wallvines02-108-parent`.
- **havenfall_f_wallvines03_41** — Approved / committed; `.runtime/model-quality/havenfall-f-wallvines03-41-parent`.
- **havenfall_f_wallvines03_44** — Approved / committed; `.runtime/model-quality/havenfall-f-wallvines03-44-parent`.
- **havenfall_f_wallvines02_94** — Parent finishing / independent review; `.runtime/model-quality/havenfall-f-wallvines02-94-parent`.
- **havenfall_f_wallvines03_43** — Approved / committed; `.runtime/model-quality/havenfall-f-wallvines03-43-parent`.
- **havenfall_f_wallvines03_34** — Approved / committed; `.runtime/model-quality/havenfall-f-wallvines03-34-parent`.
- **havenfall_f_wallvines03_33** — Approved / committed; `.runtime/model-quality/havenfall-f-wallvines03-33-parent`.
- **havenfall_f_wallvines03_36** — Approved / committed; `.runtime/model-quality/havenfall-f-wallvines03-36-parent`.
- **havenfall_f_wallvines03_37** — Approved / committed; `.runtime/model-quality/havenfall-f-wallvines03-37-parent`.
- **havenfall_f_wallvines03_25** — Approved / committed; `.runtime/model-quality/havenfall-f-wallvines03-25-parent`.
- **havenfall_f_wallvines03_24** — Approved / committed; `.runtime/model-quality/havenfall-f-wallvines03-24-parent`.
- **havenfall_f_wallvines03_26** — Approved / committed; `.runtime/model-quality/havenfall-f-wallvines03-26-parent`.
- **havenfall_f_wallvines03_27** — Approved / committed; `.runtime/model-quality/havenfall-f-wallvines03-27-parent`.
- **havenfall_f_wallvines03_45** — Approved / committed; `.runtime/model-quality/havenfall-f-wallvines03-45-parent`.
- **havenfall_f_wallvines03_32** — Approved / committed; `.runtime/model-quality/havenfall-f-wallvines03-32-parent`.
- **havenfall_f_wallvines03_35** — Approved / committed; `.runtime/model-quality/havenfall-f-wallvines03-35-parent`.
- **havenfall_f_wallvines03_29** — Approved / committed; `.runtime/model-quality/havenfall-f-wallvines03-29-parent`.
- **havenfall_f_wallvines03_28** — Approved / committed; `.runtime/model-quality/havenfall-f-wallvines03-28-parent`.
- **havenfall_f_wallvines03_20** — Approved / committed; `.runtime/model-quality/havenfall-f-wallvines03-20-parent`.
- **havenfall_f_wallvines03_42** — Approved / committed; `.runtime/model-quality/havenfall-f-wallvines03-42-parent`.
- **havenfall_f_wallvines03_17** — Approved / committed; `.runtime/model-quality/havenfall-f-wallvines03-17-parent`.
- **havenfall_f_wallvines03_18** — Approved / committed; `.runtime/model-quality/havenfall-f-wallvines03-18-parent`.
- **havenfall_f_wallvines03_16** — Approved / committed; `.runtime/model-quality/havenfall-f-wallvines03-16-parent`.
- **havenfall_f_wallvines03_21** — Approved / committed; `.runtime/model-quality/havenfall-f-wallvines03-21-parent`.
- **havenfall_f_wallvines03_19** — Approved / committed; `.runtime/model-quality/havenfall-f-wallvines03-19-parent`.
- **havenfall_f_wallvines02_86** — Parent finishing / independent review; `.runtime/model-quality/havenfall-f-wallvines02-86-parent`.
- **havenfall_fences01_36** — Parent finishing / independent review; `.runtime/model-quality/havenfall-fences01-36-parent`.

## Gate before immediate reassignment

- Builders must iterate actual-export/source comparisons and resolve visible mismatches before handoff.
- Compare all supplied art variants and assembled source/before/exported front, rear and side views.
- Fix source fidelity, geometry, UVs, winding, floor/grid alignment, overlapping faces and budgets inline.
- Run family-only native loading and relevant offline probes; record remaining in-game checks separately.
- Immediately give that builder a DIFFERENT family after parent approval; do not wait for other handoffs or a shared pack rebuild.
- Integration is separate: validate the full shared pack and exported atlas views, commit approved assets/generators, then credit exact sprite coverage. Install only a complete reviewed pack with the game closed and fresh verified rollback.

Starting checkpoint: Raccoon City 58/568 families, 198/1,621 variants; 3/14 packs complete.
The approved Raccoon asset worktree begins at `10cd8f5`; live remains at `23726e0`.

The structured assignment record is `.model-quality/agent-work.json`; only the parent updates it.
Each builder owns only its isolated artifact directory. No builder edits production code or the shared ledger.
