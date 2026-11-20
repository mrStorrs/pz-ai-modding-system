"""Create an unlinked model project from audited native source geometry."""

from pathlib import Path
from functools import partial
import argparse, collections, hashlib, json, math, re, shutil, subprocess, tempfile
from validate_pack import validate
from model_geometry import Atlas, Mesh
from source_assets import texturepack
from PIL import Image
from furniture_templates import make as furniture_template
from furniture_templates import sampled_material
from authored_models import make as authored_model
from authored_models import pole_base
from inspected_furniture import make as inspected_furniture
from plants import make as plant_model
from extra_furniture import make as extra_furniture
from figures import make as figure_model
from mesh_surfaces import planar_triangles
from match_semantics import art_hash
from pianos import make as piano_model
from mesh_clip import world_geometry_key, partition
from bags import make as bag_model
from begonia_furniture import make as begonia_model
from liuding_props import make as liuding_model
from rocco_cabinets import make as rocco_cabinet_model
from rocco_crates import make as rocco_crate_model
from rocco_bathroom import make as rocco_bathroom_model
from rocco_planters import make as rocco_planter_model
from rocco_windowboxes import make as rocco_windowbox_model
from rocco_fixtures import make as rocco_fixture_model
from rocco_displays import make as rocco_display_model
from rocco_special_props import make as rocco_special_model
from rocco_special_planters import make as rocco_special_planter_model
from raccoon_bathroom import make as raccoon_bathroom_model
from raccoon_bedroom import make as raccoon_bedroom_model
from raccoon_bedroom_props import make as raccoon_bedroom_prop_model
from raccoon_bass import make as raccoon_bass_model
from raccoon_trophies import make as raccoon_trophy_model
from raccoon_kitchen import make as raccoon_kitchen_model
from raccoon_kitchen_tables import make as raccoon_kitchen_table_model
from raccoon_seafood import make as raccoon_seafood_model
from raccoon_freezer import make as raccoon_freezer_model
from raccoon_place_settings import make as raccoon_place_settings_model
from raccoon_hanging_meat import make as raccoon_hanging_meat_model
from raccoon_tv import make as raccoon_tv_model
from raccoon_timber_supports import make as raccoon_timber_support_model
from raccoon_covered_bodies import make as raccoon_covered_body_model
from raccoon_coffee_cart import make as raccoon_coffee_cart_model
from raccoon_grinder_table import make as raccoon_grinder_table_model
from raccoon_ranges import make as raccoon_range_model
from raccoon_flipcover import make as raccoon_flipcover_model
from raccoon_camping import make as raccoon_camping_model
from raccoon_shelves import make as raccoon_shelves_model
from raccoon_barriers import make as raccoon_barrier_model
from raccoon_gurney import make as raccoon_gurney_model
from raccoon_wooden_bookcase import make as raccoon_wooden_bookcase_model
from raccoon_camp_pot import make as raccoon_camp_pot_model
from raccoon_refrigeration import make as raccoon_refrigeration_model
from raccoon_ornate_bookcase import make as raccoon_ornate_bookcase_model
from raccoon_indoor_bin import make as raccoon_indoor_bin_model
from raccoon_metal_ladder import make as raccoon_metal_ladder_model
from raccoon_frozen_display import make as raccoon_frozen_display_model
from raccoon_vending_machine import make as raccoon_vending_machine_model
from raccoon_luxury_bed import make as raccoon_luxury_bed_model
from raccoon_wardrobe1 import make as raccoon_wardrobe1_model
from raccoon_wardrobe3 import make as raccoon_wardrobe3_model
from raccoon_wardrobe4 import make as raccoon_wardrobe4_model
from raccoon_wardrobe5 import make as raccoon_wardrobe5_model
from raccoon_street_bin import make as raccoon_street_bin_model
from raccoon_slums_bin import make as raccoon_slums_bin_model
from raccoon_fire_cabinet import make as raccoon_fire_cabinet_model
from raccoon_fuel_new import make as raccoon_fuel_new_model
from raccoon_metal_bookshelf import make as raccoon_metal_bookshelf_model
from raccoon_military_crate1 import make as raccoon_military_crate1_model
from raccoon_military_crate2 import make as raccoon_military_crate2_model
from raccoon_gun_locker1 import make as raccoon_gun_locker1_model
from raccoon_fuel_old import make as raccoon_fuel_old_model
from raccoon_magazine_entertainment import make as raccoon_magazine_entertainment_model
from raccoon_newspaper_shelf import make as raccoon_newspaper_shelf_model
from raccoon_gun_locker2 import make as raccoon_gun_locker2_model
from raccoon_magazine_sexy import make as raccoon_magazine_sexy_model
from raccoon_military_crate3 import make as raccoon_military_crate3_model
from raccoon_cyber_crate4 import make as raccoon_cyber_crate4_model
from raccoon_cyber_crate5 import make as raccoon_cyber_crate5_model
from raccoon_supermarket_shelves1 import make as raccoon_supermarket_shelves1_model
from raccoon_supermarket_shelves2 import make as raccoon_supermarket_shelves2_model
from raccoon_supermarket_shelves3 import make as raccoon_supermarket_shelves3_model
from raccoon_supermarket_shelves5 import make as raccoon_supermarket_shelves5_model
from raccoon_shelving_aliases import make as raccoon_shelving_aliases_model
from raccoon_office_filing_cabinet import make as raccoon_office_filing_cabinet_model
from raccoon_solid_wood_crate7 import make as raccoon_solid_wood_crate7_model
from raccoon_military_searchlight import make as raccoon_military_searchlight_model
from raccoon_medicine_cabinet import make as raccoon_medicine_cabinet_model
from raccoon_wood_treasure_box import make as raccoon_wood_treasure_box_model
from raccoon_bookstore_bookshelf import make as raccoon_bookstore_bookshelf_model
from raccoon_hazard_case import make as raccoon_hazard_case_model
from raccoon_hazard_case_aliases import make as raccoon_hazard_case_alias_model
from raccoon_metal_drum import make as raccoon_metal_drum_model
from raccoon_metal_tool_table import make as raccoon_metal_tool_table_model
from raccoon_vegetable_rack1 import make as raccoon_vegetable_rack1_model
from raccoon_vegetable_rack2 import make as raccoon_vegetable_rack2_model
from raccoon_vegetable_rack3 import make as raccoon_vegetable_rack3_model
from raccoon_navy_insignia import make as raccoon_navy_insignia_model
from raccoon_navy_plaque1 import make as raccoon_navy_plaque1_model
from raccoon_navy_plaque2 import make as raccoon_navy_plaque2_model
from raccoon_kunkun_figure import make as raccoon_kunkun_figure_model
from raccoon_ammo_exhibition import make as raccoon_ammo_exhibition_model
from raccoon_birdcage3 import make as raccoon_birdcage3_model
from raccoon_fish_tank5 import make as raccoon_fish_tank5_model
from raccoon_gun_shop_sign1 import make as raccoon_gun_shop_sign1_model
from raccoon_gun_shop_sign2 import make as raccoon_gun_shop_sign2_model
from raccoon_offroad_tire5 import make as raccoon_offroad_tire5_model
from raccoon_offroad_tire6 import make as raccoon_offroad_tire6_model
from raccoon_offroad_tire7 import make as raccoon_offroad_tire7_model
from raccoon_offroad_tire8 import make as raccoon_offroad_tire8_model
from raccoon_offroad_tire9 import make as raccoon_offroad_tire9_model
from raccoon_steel_column import make as raccoon_steel_column_model
from raccoon_car_board import make as raccoon_car_board_model
from raccoon_metal_tool_box1 import make as raccoon_metal_tool_box1_model
from raccoon_portable_generator import make as raccoon_portable_generator_model
from raccoon_stack_tire4 import make as raccoon_stack_tire4_model
from raccoon_tire_machine import make as raccoon_tire_machine_model
from raccoon_stack_tire3 import make as raccoon_stack_tire3_model
from raccoon_solar_panel1 import make as raccoon_solar_panel1_model
from raccoon_tool_box2 import make as raccoon_tool_box2_model
from raccoon_solar_panel2 import make as raccoon_solar_panel2_model
from raccoon_gun_exhibition import make as raccoon_gun_exhibition_model
from raccoon_stack_tire1 import make as raccoon_stack_tire1_model
from raccoon_stack_tire2 import make as raccoon_stack_tire2_model
from raccoon_model_ship1 import make as raccoon_model_ship1_model
from raccoon_model_ship2 import make as raccoon_model_ship2_model
from raccoon_bird_cage1 import make as raccoon_bird_cage1_model
from raccoon_video_shelves1 import make as raccoon_video_shelves1_model
from raccoon_special_tire10 import make as raccoon_special_tire10_model
from raccoon_the_ring import make as raccoon_the_ring_model
from raccoon_morgue_bag import make as raccoon_morgue_bag_model
from raccoon_luxury_tank4 import make as raccoon_luxury_tank4_model
from raccoon_street_bin4 import make as raccoon_street_bin4_model
from raccoon_street_bin5 import make as raccoon_street_bin5_model
from raccoon_street_bin3 import make as raccoon_street_bin3_model
from raccoon_fishing_chair import make as raccoon_fishing_chair_model
from raccoon_humanoid_target import make as raccoon_humanoid_target_model
from raccoon_luxury_tank1 import make as raccoon_luxury_tank1_model
from raccoon_luxury_tank2 import make as raccoon_luxury_tank2_model
from raccoon_lizard_tank import make as raccoon_lizard_tank_model
from raccoon_morgue_white import make as raccoon_morgue_white_model
from raccoon_fishing_rod import make as raccoon_fishing_rod_model
from raccoon_fishing_shelf import make as raccoon_fishing_shelf_model
from raccoon_vending5 import make as raccoon_vending5_model
from raccoon_vending6 import make as raccoon_vending6_model
from raccoon_vending7 import make as raccoon_vending7_model
from raccoon_wood_bookshelf3 import make as raccoon_wood_bookshelf3_model
from raccoon_wood_bookshelf5 import make as raccoon_wood_bookshelf5_model
from raccoon_wood_bookshelf4 import make as raccoon_wood_bookshelf4_model
from raccoon_backpack_shelves import make as raccoon_backpack_shelves_model
from raccoon_military_crate8 import make as raccoon_military_crate8_model
from raccoon_bar_stool import make as raccoon_bar_stool_model
from raccoon_guitar_amplifier import make as raccoon_guitar_amplifier_model
from raccoon_black_drum_stool import make as raccoon_black_drum_stool_model
from raccoon_black_floor_tom import make as raccoon_black_floor_tom_model
from raccoon_colorful_balloon1 import make as raccoon_colorful_balloon1_model
from raccoon_black_hi_hat import make as raccoon_black_hi_hat_model
from raccoon_black_ride_cymbal import make as raccoon_black_ride_cymbal_model
from raccoon_black_kick_drum import make as raccoon_black_kick_drum_model
from raccoon_black_snare_drum import make as raccoon_black_snare_drum_model
from raccoon_industrial_concrete_casing import (
    make as raccoon_industrial_concrete_casing_model,
)
from raccoon_arcade_machine5 import make as raccoon_arcade_machine5_model
from raccoon_industrial_plank import make as raccoon_industrial_plank_model
from raccoon_industrial_cement import make as raccoon_industrial_cement_model
from raccoon_industrial_wood_core import make as raccoon_industrial_wood_core_model
from raccoon_industrial_casing import make as raccoon_industrial_casing_model
from raccoon_arcade_machine3 import make as raccoon_arcade_machine3_model
from raccoon_arcade_machine2 import make as raccoon_arcade_machine2_model
from raccoon_arcade_machine4 import make as raccoon_arcade_machine4_model
from raccoon_bar_table1 import make as raccoon_bar_table1_model
from raccoon_bar_table2 import make as raccoon_bar_table2_model
from raccoon_wooden_tool_table import make as raccoon_wooden_tool_table_model
from raccoon_arcade_machine1 import make as raccoon_arcade_machine1_model
from raccoon_kfc_chair import make as raccoon_kfc_chair_model
from raccoon_kfc_table2 import make as raccoon_kfc_table2_model
from raccoon_kfc_table1 import make as raccoon_kfc_table1_model
from raccoon_bar_speaker_cabinet import make as raccoon_bar_speaker_cabinet_model
from raccoon_luxury_table_lamp1 import make as raccoon_luxury_table_lamp1_model
from raccoon_luxury_desk_lamp_holder import (
    make as raccoon_luxury_desk_lamp_holder_model,
)
from raccoon_knight_sculpture import (
    make as raccoon_knight_sculpture_model,
    ATTRIBUTION_FILES as raccoon_knight_attributions,
)
from haven_furniture import make as haven_model
from workshop_furniture import make as workshop_model
from raccoon_luxury_tea_table1 import make as raccoon_luxury_tea_table1_model
from raccoon_luxury_tv_cabinet import make as raccoon_luxury_tv_cabinet_model
from raccoon_piano_chair1 import make as raccoon_piano_chair1_model
from raccoon_luxury_floor_lamp1 import make as raccoon_luxury_floor_lamp1_model
from raccoon_sculpture_knight2 import make as raccoon_sculpture_knight2_model
from raccoon_tool_box import make as raccoon_tool_box_model
from raccoon_tool_shelves import make as raccoon_tool_shelves_model
from raccoon_luxury_couch1 import make as raccoon_luxury_couch1_model
from raccoon_medical_shelves2 import make as raccoon_medical_shelves2_model
from raccoon_sculpture_people1 import make as raccoon_sculpture_people1_model
from raccoon_medical_shelves3 import make as raccoon_medical_shelves3_model
from raccoon_oxygen_tube import make as raccoon_oxygen_tube_model
from raccoon_sculpture_people2 import make as raccoon_sculpture_people2_model
from raccoon_obstacle_construction import make as raccoon_obstacle_construction_model
from raccoon_piano_black import make as raccoon_piano_black_model
from raccoon_luxury_couch2 import make as raccoon_luxury_couch2_model
from raccoon_resident_evil_easel import make as raccoon_resident_evil_easel_model
from raccoon_obstacle_prohibit import make as raccoon_obstacle_prohibit_model
from raccoon_microscope import make as raccoon_microscope_model
from raccoon_luxury_wall_lamp1 import make as raccoon_luxury_wall_lamp1_model
from raccoon_luxury_pendant4 import make as raccoon_luxury_pendant4_model
from raccoon_tool_table import make as raccoon_tool_table_model
from raccoon_research_platform import make as raccoon_research_platform_model
from raccoon_luxury_pendant3 import make as raccoon_luxury_pendant3_model
from raccoon_obstacle_wooden_fence1 import make as raccoon_obstacle_wooden_fence1_model
from raccoon_luxury_couch3 import make as raccoon_luxury_couch3_model
from raccoon_art_painting import make as raccoon_art_painting_model
from raccoon_decoration_plant2 import make as raccoon_decoration_plant2_model
from raccoon_decoration_tea import make as raccoon_decoration_tea_model
from raccoon_luxury_wall_lamp3 import make as raccoon_luxury_wall_lamp3_model
from raccoon_luxury_pendant1 import make as raccoon_luxury_pendant1_model
from raccoon_mural_scenery import make as raccoon_mural_scenery_model
from raccoon_mural_poster import make as raccoon_mural_poster_model
from raccoon_kfc_poster1 import make as raccoon_kfc_poster1_model
from raccoon_decoration_plant1 import make as raccoon_decoration_plant1_model
from raccoon_kfc_shop_shelves import make as raccoon_kfc_shop_shelves_model
from raccoon_obstacle_wooden_fence2 import make as raccoon_obstacle_wooden_fence2_model
from raccoon_kfc_photo_wall import make as raccoon_kfc_photo_wall_model
from raccoon_sword_rack import make as raccoon_sword_rack_model
from raccoon_kfc_product_display1 import make as raccoon_kfc_product_display1_model
from raccoon_kfc_product_display2 import make as raccoon_kfc_product_display2_model
from raccoon_kfc_poster2 import make as raccoon_kfc_poster2_model
from raccoon_kfc_poster3 import make as raccoon_kfc_poster3_model
from raccoon_kfc_poster4 import make as raccoon_kfc_poster4_model
from raccoon_kfc_logo import make as raccoon_kfc_logo_model
from raccoon_institute_doctor import make as raccoon_institute_doctor_model
from raccoon_institute_nurse import make as raccoon_institute_nurse_model
from raccoon_piano_white import make as raccoon_piano_white_model
from raccoon_kfc_k import make as raccoon_kfc_k_model
from raccoon_bar_counter1 import make as raccoon_bar_counter1_model
from raccoon_bar_counter3 import make as raccoon_bar_counter3_model
from raccoon_bar_arcade_machine1 import make as raccoon_bar_arcade_machine1_model
from raccoon_bar_couch import make as raccoon_bar_couch_model
from raccoon_kfc_sign1 import make as raccoon_kfc_sign1_model
from raccoon_kfc_sign2 import make as raccoon_kfc_sign2_model
from raccoon_bar_corner_counter1 import make as raccoon_bar_corner_counter1_model
from raccoon_bar_counter2 import make as raccoon_bar_counter2_model
from raccoon_dj_audio1 import make as raccoon_dj_audio1_model
from raccoon_dj_controller import make as raccoon_dj_controller_model
from raccoon_bar_corner_counter2 import make as raccoon_bar_corner_counter2_model
from raccoon_bar_middle_counter_n1 import make as raccoon_bar_middle_counter_n1_model
from raccoon_bar_metal_bucket import make as raccoon_bar_metal_bucket_model
from raccoon_dj_audio2 import make as raccoon_dj_audio2_model
from raccoon_bar_middle_counter_n2 import make as raccoon_bar_middle_counter_n2_model
from raccoon_bar_middle_counter_w1 import make as raccoon_bar_middle_counter_w1_model
from raccoon_bar_middle_counter_s1 import make as raccoon_bar_middle_counter_s1_model
from raccoon_bar_middle_counter_e1 import make as raccoon_bar_middle_counter_e1_model
from raccoon_bar_middle_counter_s3 import make as raccoon_bar_middle_counter_s3_model
from raccoon_bar_middle_counter_s4 import make as raccoon_bar_middle_counter_s4_model
from raccoon_bar_crane import make as raccoon_bar_crane_model
from raccoon_bar_middle_counter_n3 import make as raccoon_bar_middle_counter_n3_model
from raccoon_bar_middle_counter_wn import make as raccoon_bar_middle_counter_wn_model
from raccoon_bar_middle_counter_ws import make as raccoon_bar_middle_counter_ws_model
from raccoon_bar_middle_counter_en import make as raccoon_bar_middle_counter_en_model
from raccoon_bar_middle_counter_es import make as raccoon_bar_middle_counter_es_model
from raccoon_bar_middle_counter_s2 import make as raccoon_bar_middle_counter_s2_model
from raccoon_casino_logo import make as raccoon_casino_logo_model
from raccoon_bar_middle_counter_n4 import make as raccoon_bar_middle_counter_n4_model
from raccoon_kfc_product_display3 import make as raccoon_kfc_product_display3_model
from raccoon_kfc_product_display4 import make as raccoon_kfc_product_display4_model
from raccoon_kfc_product_display5 import make as raccoon_kfc_product_display5_model
from raccoon_kfc_product_display6 import make as raccoon_kfc_product_display6_model
from raccoon_kfc_product_display7 import make as raccoon_kfc_product_display7_model
from raccoon_decorative_light import make as raccoon_decorative_light_model
from raccoon_metal_stove1 import make as raccoon_metal_stove1_model
from raccoon_bar_robot import make as raccoon_bar_robot_model
from raccoon_juke_box import make as raccoon_juke_box_model
from raccoon_metal_low_rack import make as raccoon_metal_low_rack_model
from raccoon_decoration_crane import make as raccoon_decoration_crane_model
from raccoon_pinball_machine import make as raccoon_pinball_machine_model
from raccoon_metal_kitchen_rack import make as raccoon_metal_kitchen_rack_model
from raccoon_vending_machine4 import make as raccoon_vending_machine4_model
from raccoon_industrial_searchlight import make as raccoon_industrial_searchlight_model
from raccoon_wire_mesh_restricted2 import make as raccoon_wire_mesh_restricted2_model
from raccoon_vending_machine2 import make as raccoon_vending_machine2_model
from raccoon_plant7 import make as raccoon_plant7_model
from raccoon_plant5 import make as raccoon_plant5_model
from raccoon_kitchen_rack import make as raccoon_kitchen_rack_model
from raccoon_wire_mesh_restricted_pillar import (
    make as raccoon_wire_mesh_restricted_pillar_model,
)
from raccoon_wire_mesh_restricted_corner import (
    make as raccoon_wire_mesh_restricted_corner_model,
)
from raccoon_plant11 import make as raccoon_plant11_model
from raccoon_plant9 import make as raccoon_plant9_model
from raccoon_plant10 import make as raccoon_plant10_model
from raccoon_kunkun_sign01 import make as raccoon_kunkun_sign01_model
from raccoon_kunkun_sign02 import make as raccoon_kunkun_sign02_model
from raccoon_kunkun_sign03 import make as raccoon_kunkun_sign03_model
from raccoon_wire_mesh_restricted1 import make as raccoon_wire_mesh_restricted1_model
from raccoon_plant8 import make as raccoon_plant8_model
from raccoon_plant12 import make as raccoon_plant12_model
from raccoon_plant13 import make as raccoon_plant13_model
from raccoon_fallen_leaves import make as raccoon_fallen_leaves_model
from raccoon_hospital_sign1 import make as raccoon_hospital_sign1_model
from raccoon_hospital_sign2 import make as raccoon_hospital_sign2_model
from raccoon_directors_decorative_bucket import (
    make as raccoon_directors_decorative_bucket_model,
)
from raccoon_directors_display_rack1 import (
    make as raccoon_directors_display_rack1_model,
)
from raccoon_directors_display_rack2 import (
    make as raccoon_directors_display_rack2_model,
)
from raccoon_directors_office_sculpture import (
    make as raccoon_directors_office_sculpture_model,
)
from raccoon_directors_lockers1 import make as raccoon_directors_lockers1_model
from raccoon_directors_office_desk import make as raccoon_directors_office_desk_model
from raccoon_directors_vertical_american_flag import (
    make as raccoon_directors_vertical_american_flag_model,
)
from raccoon_reception_room_curtain import make as raccoon_reception_room_curtain_model
from raccoon_directors_boss_chair1 import make as raccoon_directors_boss_chair1_model
from raccoon_reception_room_table1 import make as raccoon_reception_room_table1_model
from raccoon_police_billboard import make as raccoon_police_billboard_model
from raccoon_boiler_room_device3 import make as raccoon_boiler_room_device3_model
from raccoon_directors_vertical_police_flag import (
    make as raccoon_directors_vertical_police_flag_model,
)
from raccoon_boiler_room_device5 import make as raccoon_boiler_room_device5_model
from raccoon_reception_grocery_rack1 import (
    make as raccoon_reception_grocery_rack1_model,
)
from raccoon_reception_grocery_rack2 import (
    make as raccoon_reception_grocery_rack2_model,
)
from raccoon_god_xianbei import make as raccoon_god_xianbei_model
from raccoon_god_portrait_frames import make as raccoon_god_portrait_frames_model
from raccoon_resident_clinic_sign import make as raccoon_resident_clinic_sign_model
from raccoon_solar_energy_logo import make as raccoon_solar_energy_logo_model
from erikas_white_shelves import make as erikas_white_shelves_model
from erikas_dark_shelves import make as erikas_dark_shelves_model
from erikas_oak_medium_shelves import make as erikas_oak_medium_shelves_model
from erikas_folding_chairs import make as erikas_folding_chairs_model
from erikas_litter import make as erikas_litter_model
from cathaya_poster1 import make as cathaya_poster1_model
from cathaya_baihe_frame import make as cathaya_baihe_frame_model
from cathaya_poster2 import make as cathaya_poster2_model
from cathaya_poster3 import make as cathaya_poster3_model
from cathaya_poster4 import make as cathaya_poster4_model
from cathaya_poster5 import make as cathaya_poster5_model
from cathaya_poster6 import make as cathaya_poster6_model
from cathaya_poster8 import make as cathaya_poster8_model
from cathaya_poster9 import make as cathaya_poster9_model
from cathaya_poster10 import make as cathaya_poster10_model
from cathaya_poster11 import make as cathaya_poster11_model
from cathaya_poster12 import make as cathaya_poster12_model
from cathaya_poster13 import make as cathaya_poster13_model
from cathaya_poster14 import make as cathaya_poster14_model
from cathaya_poster15 import make as cathaya_poster15_model
from cathaya_emoji_angry import make as cathaya_emoji_angry_model
from cathaya_emoji_bored import make as cathaya_emoji_bored_model
from cathaya_emoji_dead import make as cathaya_emoji_dead_model
from cathaya_emoji_drunk import make as cathaya_emoji_drunk_model
from cathaya_emoji_endurance import make as cathaya_emoji_endurance_model
from cathaya_emoji_cold import make as cathaya_emoji_cold_model
from cathaya_emoji_heavy_load import make as cathaya_emoji_heavy_load_model
from cathaya_emoji_hungry import make as cathaya_emoji_hungry_model
from cathaya_emoji_hungover import make as cathaya_emoji_hungover_model
from cathaya_emoji_hyperthermia import make as cathaya_emoji_hyperthermia_model
from cathaya_emoji_hypothermia import make as cathaya_emoji_hypothermia_model
from cathaya_emoji_injured import make as cathaya_emoji_injured_model
from cathaya_emoji_pain import make as cathaya_emoji_pain_model
from cathaya_emoji_panic import make as cathaya_emoji_panic_model
from cathaya_emoji_restricted import make as cathaya_emoji_restricted_model
from cathaya_emoji_sick import make as cathaya_emoji_sick_model
from cathaya_emoji_stressed import make as cathaya_emoji_stressed_model
from cathaya_emoji_thirsty import make as cathaya_emoji_thirsty_model
from cathaya_emoji_zombie import make as cathaya_emoji_zombie_model
from cathaya_emoji_unhappy import make as cathaya_emoji_unhappy_model
from cathaya_emoji_wet import make as cathaya_emoji_wet_model
from cathaya_emoji_windchill import make as cathaya_emoji_windchill_model
from cathaya_poster16 import make as cathaya_poster16_model
from cathaya_poster18 import make as cathaya_poster18_model
from cathaya_poster19 import make as cathaya_poster19_model
from cathaya_radioactive_barrel import make as cathaya_radioactive_barrel_model
from cathaya_umbrella_bucket import make as cathaya_umbrella_bucket_model
from cathaya_military_crate1 import make as cathaya_military_crate1_model
from cathaya_grocery_cages import make as cathaya_grocery_cages_model
from cathaya_wheelie_bins import make as cathaya_wheelie_bins_model
from community_waterbeach_paintings import make as community_waterbeach_paintings_model
from community_electronic_devices import make as community_electronic_devices_model
from community_electronic_screens import make as community_electronic_screens_model
from community_yellow_bollard_post import make as community_yellow_bollard_post_model
from community_domed_garbage_bin import make as community_domed_garbage_bin_model
from community_large_plastic_bins import make as community_large_plastic_bins_model
from community_recording_towers import make as community_recording_towers_model
from community_industrial_cartboxes import make as community_industrial_cartboxes_model
from community_garden_spades import make as community_garden_spades_model
from community_industrial_machines import make as community_industrial_machines_model
from community_safes import make as community_safes_model
from community_desk_lamp import make as community_desk_lamp_model
from community_stacked_wooden_cases import make as community_stacked_wooden_cases_model
from community_garden_gnomes import make as community_garden_gnomes_model
from community_musical_instruments import make as community_musical_instruments_model
from community_garden_step_ladder import make as community_garden_step_ladder_model
from community_red_lawnmower import make as community_red_lawnmower_model
from community_used_cardboard_crates import (
    make as community_used_cardboard_crates_model,
)
from constown_containers import make as constown_containers_model
from constown_exterior import make as constown_exterior_model
from constown_fixtures import make as constown_fixtures_model
from constown_household import make as constown_household_model
from constown_seating import make as constown_seating_model
from constown_store_signs import make as constown_store_signs_model
from constown_wall_displays import make as constown_wall_displays_model
from estate_counters import make as estate_counters_model
from estate_furnishings import make as estate_furnishings_model
from estate_crate_planters import make as estate_crate_planters_model
from estate_trellises import make as estate_trellises_model
from estate_garden_shelves import make as estate_garden_shelves_model
from estate_planted_pairs import make as estate_planted_pairs_model
from estate_potting_stations import make as estate_potting_stations_model
from estate_signage import make as estate_signage_model
from estate_small_displays import make as estate_small_displays_model
from estate_showcase_casework import make as estate_showcase_casework_model
from estate_utility_casework import make as estate_utility_casework_model
from estate_powered_furniture import make as estate_powered_furniture_model
from melos_printed_signs import make as melos_printed_signs_model
from melos_hung_curtains import make as melos_hung_curtains_model
from melos_wall_fixtures import make as melos_wall_fixtures_model
from melos_climbing_ivy import make as melos_climbing_ivy_model
from melos_potted_plants import make as melos_potted_plants_model
from melos_garden_furnishings import make as melos_garden_furnishings_model
from melos_interior_furnishings import make as melos_interior_furnishings_model
from melos_records_debris import make as melos_records_debris_model
from estate_garden_vessels import make as estate_garden_vessels_model
from estate_service_cabinets import make as estate_service_cabinets_model
from estate_surfaces import make as estate_surfaces_model
from estate_tabletop import make as estate_tabletop_model
from community_wooden_containers import make as community_wooden_containers_model
from community_green_shelves import make as community_green_shelves_model
from community_garden_fencing import make as community_garden_fencing_model
from community_sloped_metal_shelves import make as community_sloped_metal_shelves_model
from community_microscopes import make as community_microscopes_model
from community_jelly_test_tube import make as community_jelly_test_tube_model
from community_yellow_lawnmowers import make as community_yellow_lawnmowers_model
from community_flower_containers import make as community_flower_containers_model
from community_flower_barrels import make as community_flower_barrels_model
from community_bollard_chains import make as community_bollard_chains_model
from community_photocopier import make as community_photocopier_model
from community_telescopes import make as community_telescopes_model
from community_computers import make as community_computers_model
from community_garden_art import make as community_garden_art_model
from community_wheelbarrows import make as community_wheelbarrows_model
from community_garden_objects2 import make as community_garden_objects2_model
from community_orange_bicycle import make as community_orange_bicycle_model
from community_plant_containers1 import make as community_plant_containers1_model
from community_plant_containers2 import make as community_plant_containers2_model
from community_closed_dumpsters import make as community_closed_dumpsters_model
from community_open_dumpsters import make as community_open_dumpsters_model
from community_junkstacks1 import make as community_junkstacks1_model
from community_junkstacks2 import make as community_junkstacks2_model
from community_overgrown_objects import make as community_overgrown_objects_model
from community_toppled_furniture import make as community_toppled_furniture_model
from havenfall_storage02_crate_stacks import make as havenfall_storage02_crate_stacks_model
from havenfall_storage02_recessed_bookcases import make as havenfall_storage02_recessed_bookcases_model
from havenfall_storage02_fireplace import make as havenfall_storage02_fireplace_model
from havenfall_storage02_steel_racks import make as havenfall_storage02_steel_racks_model
from havenfall_storage02_containers import make as havenfall_storage02_containers_model
from havenfall_floor_fractures import make as havenfall_floor_fractures_model
from havenfall_bicycle_rack import make as havenfall_bicycle_rack_model
from havenfall_fanzong_wall_art import make as havenfall_fanzong_wall_art_model
from havenfall_green_produce_baskets import make as havenfall_green_produce_baskets_model
from havenfall_storage01_market_props import make as havenfall_storage01_market_props_model
from havenfall_storage01_furniture import make as havenfall_storage01_furniture_model
from havenfall_counters import make as havenfall_counters_model
from havenfall_tables import make as havenfall_tables_model
from havenfall_tables_debris import make as havenfall_tables_debris_model
from havenfall_bathroom import make as havenfall_bathroom_model
from havenfall_decorations import make as havenfall_decorations_model
from havenfall_windows import make as havenfall_window_model
from havenfall_paintings import make as havenfall_paintings_model
from havenfall_shop_fixtures import make as havenfall_shop_fixtures_model
from havenfall_awnings_and_door import make as havenfall_awnings_and_door_model
from havenfall_lighting_and_fences import make as havenfall_lighting_and_fences_model
from havenfall_wall_foliage import make as havenfall_wall_foliage_model
from havenfall_garden import make as havenfall_garden_model
from havenfall_final_placeables import make as havenfall_final_placeables_model
from perts_party_models import make as perts_party_model
from cathaya_steel_shelves import make as cathaya_steel_shelves_model
from cathaya_fixtures import make as cathaya_fixtures_model
from cathaya_final_furniture import make as cathaya_final_furniture_model
from community_short_plastic_bins import make as community_short_plastic_bins_model
from community_tall_plastic_bins import make as community_tall_plastic_bins_model
from community_industrial_crate import make as community_industrial_crate_model
from community_fire_extinguisher_boxes import (
    make as community_fire_extinguisher_boxes_model,
)
from cathaya_poster17 import make as cathaya_poster17_model
from raccoon_east_office_lockers2 import make as raccoon_east_office_lockers2_model
from raccoon_east_office_printer import make as raccoon_east_office_printer_model
from raccoon_wasteland_boulders import make as raccoon_wasteland_boulders_model
from raccoon_rpd_police_badge import make as raccoon_rpd_police_badge_model
from raccoon_resident_raccoon_city_sign import (
    make as raccoon_resident_raccoon_city_sign_model,
)
from raccoon_resident_bucket import make as raccoon_resident_bucket_model
from raccoon_art_room_crate5 import make as raccoon_art_room_crate5_model
from raccoon_art_room_crate4 import make as raccoon_art_room_crate4_model
from raccoon_art_room_crate3 import make as raccoon_art_room_crate3_model
from raccoon_art_room_crate2 import make as raccoon_art_room_crate2_model
from raccoon_art_room_crate1 import make as raccoon_art_room_crate1_model
from raccoon_art_room_photos import make as raccoon_art_room_photos_model
from raccoon_police_station_water_dispenser import (
    make as raccoon_police_station_water_dispenser_model,
)
from raccoon_west_office_cabinet1 import make as raccoon_west_office_cabinet1_model
from raccoon_west_office_cabinet2 import make as raccoon_west_office_cabinet2_model
from raccoon_west_office_cabinet3 import make as raccoon_west_office_cabinet3_model
from raccoon_library_wall_painting import make as raccoon_library_wall_painting_model
from raccoon_conference_room_platform import (
    make as raccoon_conference_room_platform_model,
)
from raccoon_boiler_room_device6 import make as raccoon_boiler_room_device6_model
from raccoon_police_station_crate1 import make as raccoon_police_station_crate1_model
from raccoon_stars_office_blackboard import (
    make as raccoon_stars_office_blackboard_model,
)
from raccoon_stars_office_rpd_photo import make as raccoon_stars_office_rpd_photo_model
from raccoon_boiler_room_ladder import make as raccoon_boiler_room_ladder_model
from raccoon_boiler_room_oil_tank import make as raccoon_boiler_room_oil_tank_model
from raccoon_boiler_room_chair2 import make as raccoon_boiler_room_chair2_model
from raccoon_reception_room_platform import (
    make as raccoon_reception_room_platform_model,
)
from raccoon_police_reception_desk import make as raccoon_police_reception_desk_model
from raccoon_directors_office_bookcase1 import (
    make as raccoon_directors_office_bookcase1_model,
)
from raccoon_reception_room_table4 import make as raccoon_reception_room_table4_model
from raccoon_reception_room_table3 import make as raccoon_reception_room_table3_model
from raccoon_reception_room_sundries import (
    make as raccoon_reception_room_sundries_model,
)
from raccoon_reception_room_carton1 import make as raccoon_reception_room_carton1_model
from raccoon_reception_room_carton2 import make as raccoon_reception_room_carton2_model
from raccoon_reception_room_carton3 import make as raccoon_reception_room_carton3_model
from raccoon_reception_room_speaker import make as raccoon_reception_room_speaker_model
from raccoon_reception_room_monitor import make as raccoon_reception_room_monitor_model
from raccoon_reception_room_camera import make as raccoon_reception_room_camera_model
from raccoon_reception_room_lamp import make as raccoon_reception_room_lamp_model
from raccoon_kunkun_sign04 import make as raccoon_kunkun_sign04_model
from raccoon_seafood_sign1 import make as raccoon_seafood_sign1_model
from raccoon_seafood_sign2 import make as raccoon_seafood_sign2_model
from raccoon_directors_antique_clock import (
    make as raccoon_directors_antique_clock_model,
)
from raccoon_directors_clothes_rack import make as raccoon_directors_clothes_rack_model
from raccoon_directors_lockers2 import make as raccoon_directors_lockers2_model
from raccoon_kunkun_poster1_1 import make as raccoon_kunkun_poster1_1_model
from raccoon_kunkun_poster1_2 import make as raccoon_kunkun_poster1_2_model
from raccoon_kunkun_poster2_1 import make as raccoon_kunkun_poster2_1_model
from raccoon_kunkun_poster2_2 import make as raccoon_kunkun_poster2_2_model
from raccoon_kunkun_poster3_1 import make as raccoon_kunkun_poster3_1_model
from raccoon_kunkun_poster3_2 import make as raccoon_kunkun_poster3_2_model
from raccoon_ming_chu_billboard import make as raccoon_ming_chu_billboard_model
from raccoon_directors_office_cabinet import (
    make as raccoon_directors_office_cabinet_model,
)
from raccoon_plant4 import make as raccoon_plant4_model
from raccoon_plant6 import make as raccoon_plant6_model
from raccoon_vending_machine3 import make as raccoon_vending_machine3_model
from raccoon_metal_locker import make as raccoon_metal_locker_model
from raccoon_plant3 import make as raccoon_plant3_model
from furniture_scope import reason as scope_reason
from display_props import make as display_model
from clutter_hulls import make as clutter_model
from common_props import make as common_model
from inspected_labels import apply as inspected_labels
from ornaments import make as ornament_model
from raccoon_furniture import make as raccoon_model

WORKSPACE = Path(__file__).resolve().parents[2]
AUDIT = WORKSPACE / ".runtime/model-map-audit"


def mesh_from_native(
    data, name, values, image=None, solid_images=None, fill_backs=False
):
    _, _, width, height, ox, oy, ow, oh = values
    scale = 1 if (ow, oh) == (64, 128) else 2
    mesh = Mesh()
    discarded = 0
    thin_panels = planar_triangles(data)
    # A volumetric prop needs solid backs where single-view art has no pixels.
    first = data[:3]
    normal = (0, 0, 0)
    for start in range(0, len(data), 24):
        a = [data[start + 8 + j] - data[start + j] for j in range(3)]
        b = [data[start + 16 + j] - data[start + j] for j in range(3)]
        normal = (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
        length = math.sqrt(sum(n * n for n in normal))
        if length > 1e-9:
            first = data[start : start + 3]
            normal = tuple(n / length for n in normal)
            break
    volumetric = any(
        abs(sum((data[i + j] - first[j]) * normal[j] for j in range(3))) > 1e-4
        for i in range(0, len(data), 8)
    )
    front_texture = name
    if fill_backs and volumetric and image is not None:
        body = sampled_material(image, solid_images, 0.8)
        opaque = solid_images[body].resize(image.size)
        opaque.alpha_composite(image)
        front_texture = name + "_opaque"
        solid_images[front_texture] = opaque

    for start in range(0, len(data), 24):
        raw = [data[i : i + 8] for i in (start, start + 8, start + 16)]
        points = [(p[0], p[2], p[1]) for p in raw]
        uv = [
            (
                max(0, min(1, (p[3] * scale - ox) / width)),
                max(0, min(1, (p[4] * scale - oy) / height)),
            )
            for p in raw
        ]
        u = [points[1][i] - points[0][i] for i in range(3)]
        v = [points[2][i] - points[0][i] for i in range(3)]
        cross = (
            u[1] * v[2] - u[2] * v[1],
            u[2] * v[0] - u[0] * v[2],
            u[0] * v[1] - u[1] * v[0],
        )
        if sum(n * n for n in cross) <= 1e-18:
            discarded += 1
            continue
        normal = (raw[0][5], raw[0][7], raw[0][6])
        if sum(a * b for a, b in zip(cross, normal)) < 0:
            points.reverse()
            uv.reverse()
        material = front_texture
        if (
            fill_backs
            and volumetric
            and image is not None
            and sum(
                raw[0][i + 5] * direction
                for i, direction in enumerate((1, 0.8164966, 1))
            )
            < 0
        ):
            material = sampled_material(image, solid_images, 0.8)
            uv = [(0.1, 0.1), (0.9, 0.1), (0.5, 0.9)]
        mesh.face(points, material, uv)
        if start // 24 in thin_panels:
            mesh.face(points[::-1], material, uv[::-1])
    return mesh, discarded


def family(name, props):
    return (
        name.rsplit("_", 1)[0],
        props.get("GroupName", ""),
        props.get("CustomName", ""),
    )


def build(owner, update=False, output=None):
    report = json.loads((AUDIT / "audit.json").read_text())
    for entry in report["tilefiles"]:
        if (
            entry["mod"] == owner
            and hashlib.sha256(Path(entry["path"]).read_bytes()).hexdigest()
            != entry["sha256"]
        ):
            raise ValueError(
                "Source tile definitions changed; rerun source audit: " + entry["path"]
            )
    display, modid = json.loads((Path(__file__).parent / "owners.json").read_text())[
        owner
    ]
    root = (output or WORKSPACE / modid).resolve()
    if root.exists():
        if not update:
            raise ValueError("Refusing to overwrite existing project: " + str(root))
        live = (
            Path(
                "/home/cjstorrs/games/Project Zomboid Linux 42.20.0/user-data/Zomboid/mods"
            )
            / modid
        )
        if (live.exists() or live.is_symlink()) and live.resolve() == root:
            raise ValueError(
                "Update only an unlinked source project or isolated worktree"
            )
        prior = json.loads((root / "coverage.json").read_text())
        if prior["source_owner"] != owner or any(
            "native_source" not in entry for entry in prior["sprites"].values()
        ):
            raise ValueError("Preserve hand-authored source models")
    version = "0.1.0"
    descriptor = root / "42.22/mod.info"
    if descriptor.exists():
        for line in descriptor.read_text().splitlines():
            if line.startswith("modversion="):
                version = line.split("=", 1)[1]
    root.mkdir(exist_ok=True)
    if not (root / ".git").exists():
        subprocess.run(["git", "init", "-q", "-b", "main"], cwd=root, check=True)
    census = json.loads((AUDIT / "geometry/census.json").read_text())
    needed = {name for name, value in census.items() if value["owner"] == owner}
    if update:
        needed.update(prior["requested_candidates"])
    wanted_families = {
        family(name, report["custom_moveables"][name]["properties"]) for name in needed
    }
    # Include source rotation/grid partners within the same named tileset family.
    needed |= {
        name
        for name, value in report["custom_moveables"].items()
        if value["owner"] == owner
        and family(name, value["properties"]) in wanted_families
        and any(family(name, value["properties"])[1:])
    }
    geometry = {}
    aliases = {}
    for entry in json.loads((AUDIT / "geometry/index.json").read_text()):
        if (
            entry["ok"]
            and "source_sha256" in entry
            and hashlib.sha256(Path(entry["source"]).read_bytes()).hexdigest()
            != entry["source_sha256"]
        ):
            raise ValueError(
                "Native geometry changed; rerun export: " + entry["source"]
            )
        if entry["ok"]:
            geometry.setdefault(entry["owner"], {}).update(
                json.loads(Path(entry["output"]).read_text())["meshes"]
            )
    roots = {key: value["roots"] for key, value in report["active_mods"].items()}
    roots["game"] = [
        "/home/cjstorrs/games/Project Zomboid Linux 42.20.0/game/projectzomboid"
    ]
    for key, paths in roots.items():
        for path in paths:
            p = Path(path) / "media/tileDepthTextureAssignments.txt"
            if p.exists():
                aliases.setdefault(key, {}).update(
                    re.findall(
                        r"^\s*([\w.-]+)\s*=\s*([\w.-]+)\s*,",
                        p.read_text(errors="replace"),
                        re.M,
                    )
                )

    def resolve(key, name, seen=None):
        seen = set() if seen is None else set(seen)
        if (key, name) in seen:
            return None
        seen.add((key, name))
        if name in geometry.get(key, {}):
            return key, name
        target = aliases.get(key, {}).get(name)
        if target:
            result = resolve(key, target, seen) or resolve("game", target, seen)
            if result:
                return result
        if key != "game" and name in geometry.get("game", {}):
            return "game", name
        return None

    matches = (
        json.loads((AUDIT / "geometry/silhouette-matches.json").read_text())
        if (AUDIT / "geometry/silhouette-matches.json").exists()
        else {}
    )
    direct = {name: resolve(owner, name) for name in needed}
    resolved = dict(direct)
    for name, source in resolved.items():
        if source is None and name in matches and matches[name]["owner"] == owner:
            resolved[name] = tuple(matches[name]["source"])
    unresolved = {
        n: "No authored geometry or resolved depth alias"
        for n, v in resolved.items()
        if v is None
    }
    art = {}
    art_needed = set(needed)
    if owner == "Roccos_Tiles":
        art_needed.update(
            "Roccos_Tiles_Plants_03_" + str(i) for i in (0, 1, 4, 5, 8, 9, 12, 13)
        )
    sources = []
    for path in roots[owner]:
        media = Path(path) / "media"
        for stem in dict.fromkeys(report["active_mods"][owner]["meta"].get("pack", [])):
            pack = media / "texturepacks" / (stem + ".pack")
            if pack.exists():
                entries = texturepack(pack, art_needed)
                art.update({n: entries[n] for n in art_needed if n in entries})
                sources.append(
                    {
                        "path": str(pack),
                        "sha256": hashlib.sha256(pack.read_bytes()).hexdigest(),
                    }
                )
    semantic_file = AUDIT / "semantic-matches.json"
    semantic_candidates = (
        json.loads(semantic_file.read_text()) if semantic_file.exists() else {}
    )
    semantics = {}
    visual_properties = {}
    provider_hashes = {}
    for name in needed:
        p = report["custom_moveables"][name]["properties"]
        visual_properties[name] = dict(p)
        entry = semantic_candidates.get(name)
        if not entry or name not in art:
            continue
        if art_hash(*art[name]) != entry["target_art_sha256"]:
            raise ValueError(
                "Renamed source artwork changed; rerun semantic matching: " + name
            )
        path = entry["tiledef"]
        if path not in provider_hashes:
            provider_hashes[path] = hashlib.sha256(Path(path).read_bytes()).hexdigest()
        if provider_hashes[path] != entry["tiledef_sha256"]:
            raise ValueError(
                "Provider tile definitions changed; rerun semantic matching: " + path
            )
        semantics[name] = entry
        for key in ("CustomName", "GroupName"):
            if entry["properties"].get(key):
                visual_properties[name][key] = entry["properties"][key]
        if not p.get("Facing") and entry["properties"].get("Facing"):
            visual_properties[name]["Facing"] = entry["properties"]["Facing"]
        if not p.get("SpriteGridPos") and entry["properties"].get("SpriteGridPos"):
            visual_properties[name]["SpriteGridPos"] = entry["properties"][
                "SpriteGridPos"
            ]
        provider = resolve(entry["source_owner"], entry["source_sprite"])
        if not direct[name] and provider:
            resolved[name] = provider
            unresolved.pop(name, None)
    visual_properties = {
        n: inspected_labels(owner, n, p) for n, p in visual_properties.items()
    }
    grid_groups = collections.defaultdict(list)
    standing_planes = {}
    for n in sorted(needed):
        p = visual_properties[n]
        if "SpriteGridPos" in p:
            grid_groups[(*family(n, p), p.get("Facing"))].append(
                tuple(map(int, p["SpriteGridPos"].split(",")))
            )
        if (
            owner == "Constown42"
            and n in art
            and (
                p.get("GroupName") == "Summer tree"
                or p.get("CustomName", "").lower() == "roadsign"
            )
        ):
            base = pole_base(art[n][0], art[n][1])
            if base:
                gx, gy = map(int, p.get("SpriteGridPos", "0,0").split(","))
                west = p.get("Facing") in ("E", "W")
                standing_planes.setdefault(
                    (*family(n, p), p.get("Facing")),
                    base[0 if west else 1] + (gx if west else gy),
                )

    def with_grid(name, props):
        grid = grid_groups.get((*family(name, props), props.get("Facing")), [(0, 0)])
        result = dict(
            props,
            _GridCells=tuple(sorted(set(grid))),
            _GridBounds=(
                min(x for x, y in grid),
                max(x for x, y in grid),
                min(y for x, y in grid),
                max(y for x, y in grid),
            ),
        )
        fixed = standing_planes.get((*family(name, props), props.get("Facing")))
        if fixed is not None:
            gx, gy = map(int, props.get("SpriteGridPos", "0,0").split(","))
            result["_StandingPlaneFixed"] = fixed - (
                gx if props.get("Facing") in ("E", "W") else gy
            )
        return result

    meshes = {}
    conversion = {}
    records = {}
    solid_images = {}
    supported = {}
    out_of_scope = {}
    shared_geometry = collections.defaultdict(list)
    for name, source in resolved.items():
        p = visual_properties[name]
        if source and "SpriteGridPos" in p:
            position = tuple(map(int, p["SpriteGridPos"].split(",")))
            key = world_geometry_key(geometry[source[0]][source[1]], position)
            if key:
                shared_geometry[(*family(name, p), p.get("Facing"), key)].append(
                    (name, position)
                )
    repeated = {
        name
        for group in shared_geometry.values()
        if len({position for name, position in group}) > 1
        for name, position in group
    }
    for name, source in sorted(resolved.items()):
        source_properties = report["custom_moveables"][name]["properties"]
        props = visual_properties[name]
        prefer_profile = (
            source is None or len(geometry[source[0]][source[1]]) // 24 <= 36
        )
        excluded = scope_reason(owner, name, props, name in census)
        if excluded:
            out_of_scope[name] = excluded
            unresolved.pop(name, None)
            continue
        if "solidfloor" in props:
            supported[name] = "Viewpoint native floor rendering"
            unresolved.pop(name, None)
            continue
        if name not in art:
            unresolved[name] = "Missing packed source artwork"
            continue
        if art[name][1].getbbox() is None:
            unresolved[name] = "Fully transparent source artwork"
            continue
        authored = None
        for reference_model in (
            partial(estate_counters_model, source_art=art),
            partial(estate_furnishings_model, source_art=art),
            partial(estate_crate_planters_model, source_art=art),
            partial(estate_trellises_model, source_art=art),
            partial(estate_garden_shelves_model, source_art=art),
            partial(estate_planted_pairs_model, source_art=art),
            partial(estate_potting_stations_model, source_art=art),
            partial(estate_signage_model, source_art=art),
            partial(estate_small_displays_model, source_art=art),
            partial(estate_showcase_casework_model, source_art=art),
            partial(estate_utility_casework_model, source_art=art),
            partial(estate_powered_furniture_model, source_art=art),
            partial(melos_printed_signs_model, source_art=art),
            partial(melos_hung_curtains_model, source_art=art),
            partial(melos_wall_fixtures_model, source_art=art),
            partial(melos_climbing_ivy_model, source_art=art),
            partial(melos_potted_plants_model, source_art=art),
            partial(melos_garden_furnishings_model, source_art=art),
            partial(melos_interior_furnishings_model, source_art=art),
            partial(melos_records_debris_model, source_art=art),
            partial(estate_garden_vessels_model, source_art=art),
            partial(estate_service_cabinets_model, source_art=art),
            partial(estate_surfaces_model, source_art=art),
            partial(estate_tabletop_model, source_art=art),
            partial(constown_containers_model, source_art=art),
            partial(constown_fixtures_model, source_art=art),
            partial(constown_exterior_model, source_art=art),
            partial(constown_household_model, source_art=art),
            partial(constown_seating_model, source_art=art),
            partial(constown_store_signs_model, source_art=art),
            partial(constown_wall_displays_model, source_art=art),
            liuding_model,
            rocco_cabinet_model,
            rocco_crate_model,
            rocco_bathroom_model,
            partial(rocco_planter_model, source_art=art),
            partial(rocco_windowbox_model, source_art=art),
            rocco_fixture_model,
            rocco_display_model,
            rocco_special_model,
            rocco_special_planter_model,
            raccoon_bathroom_model,
            raccoon_bedroom_model,
            raccoon_bedroom_prop_model,
            raccoon_bass_model,
            partial(raccoon_trophy_model, source_art=art),
            partial(raccoon_kitchen_model, source_art=art),
            partial(raccoon_kitchen_table_model, source_art=art),
            partial(raccoon_seafood_model, source_art=art),
            partial(raccoon_freezer_model, source_art=art),
            raccoon_place_settings_model,
            partial(raccoon_hanging_meat_model, source_art=art),
            partial(raccoon_tv_model, source_art=art),
            partial(raccoon_timber_support_model, source_art=art),
            partial(raccoon_covered_body_model, source_art=art),
            partial(raccoon_coffee_cart_model, source_art=art),
            partial(raccoon_grinder_table_model, source_art=art),
            partial(raccoon_range_model, source_art=art),
            partial(raccoon_flipcover_model, source_art=art),
            partial(raccoon_camping_model, source_art=art),
            partial(raccoon_shelves_model, source_art=art),
            partial(raccoon_barrier_model, source_art=art),
            partial(raccoon_gurney_model, source_art=art),
            partial(raccoon_wooden_bookcase_model, source_art=art),
            partial(raccoon_camp_pot_model, source_art=art),
            partial(raccoon_refrigeration_model, source_art=art),
            partial(raccoon_ornate_bookcase_model, source_art=art),
            partial(raccoon_indoor_bin_model, source_art=art),
            partial(raccoon_metal_ladder_model, source_art=art),
            partial(raccoon_frozen_display_model, source_art=art),
            partial(raccoon_vending_machine_model, source_art=art),
            partial(raccoon_luxury_bed_model, source_art=art),
            partial(raccoon_wardrobe1_model, source_art=art),
            partial(raccoon_wardrobe3_model, source_art=art),
            partial(raccoon_wardrobe4_model, source_art=art),
            partial(raccoon_wardrobe5_model, source_art=art),
            partial(raccoon_street_bin_model, source_art=art),
            partial(raccoon_slums_bin_model, source_art=art),
            partial(raccoon_fire_cabinet_model, source_art=art),
            partial(raccoon_fuel_new_model, source_art=art),
            partial(raccoon_metal_bookshelf_model, source_art=art),
            partial(raccoon_military_crate1_model, source_art=art),
            partial(raccoon_military_crate2_model, source_art=art),
            partial(raccoon_gun_locker1_model, source_art=art),
            partial(raccoon_fuel_old_model, source_art=art),
            partial(raccoon_magazine_entertainment_model, source_art=art),
            partial(raccoon_newspaper_shelf_model, source_art=art),
            partial(raccoon_gun_locker2_model, source_art=art),
            partial(raccoon_magazine_sexy_model, source_art=art),
            partial(raccoon_military_crate3_model, source_art=art),
            partial(raccoon_cyber_crate4_model, source_art=art),
            partial(raccoon_cyber_crate5_model, source_art=art),
            partial(raccoon_supermarket_shelves1_model, source_art=art),
            partial(raccoon_supermarket_shelves2_model, source_art=art),
            partial(raccoon_supermarket_shelves3_model, source_art=art),
            partial(raccoon_supermarket_shelves5_model, source_art=art),
            partial(raccoon_shelving_aliases_model, source_art=art),
            partial(raccoon_office_filing_cabinet_model, source_art=art),
            partial(raccoon_solid_wood_crate7_model, source_art=art),
            partial(raccoon_military_searchlight_model, source_art=art),
            partial(raccoon_medicine_cabinet_model, source_art=art),
            partial(raccoon_wood_treasure_box_model, source_art=art),
            partial(raccoon_bookstore_bookshelf_model, source_art=art),
            partial(raccoon_hazard_case_model, source_art=art),
            partial(raccoon_hazard_case_alias_model, source_art=art),
            partial(raccoon_metal_drum_model, source_art=art),
            partial(raccoon_metal_tool_table_model, source_art=art),
            partial(raccoon_vegetable_rack1_model, source_art=art),
            partial(raccoon_vegetable_rack2_model, source_art=art),
            partial(raccoon_vegetable_rack3_model, source_art=art),
            partial(raccoon_navy_insignia_model, source_art=art),
            partial(raccoon_navy_plaque1_model, source_art=art),
            partial(raccoon_navy_plaque2_model, source_art=art),
            partial(raccoon_kunkun_figure_model, source_art=art),
            partial(raccoon_ammo_exhibition_model, source_art=art),
            partial(raccoon_birdcage3_model, source_art=art),
            partial(raccoon_fish_tank5_model, source_art=art),
            partial(raccoon_gun_shop_sign1_model, source_art=art),
            partial(raccoon_gun_shop_sign2_model, source_art=art),
            partial(raccoon_offroad_tire5_model, source_art=art),
            partial(raccoon_offroad_tire6_model, source_art=art),
            partial(raccoon_offroad_tire7_model, source_art=art),
            partial(raccoon_offroad_tire8_model, source_art=art),
            partial(raccoon_offroad_tire9_model, source_art=art),
            partial(raccoon_steel_column_model, source_art=art),
            partial(raccoon_car_board_model, source_art=art),
            partial(raccoon_metal_tool_box1_model, source_art=art),
            partial(raccoon_portable_generator_model, source_art=art),
            partial(raccoon_stack_tire4_model, source_art=art),
            partial(raccoon_tire_machine_model, source_art=art),
            partial(raccoon_stack_tire3_model, source_art=art),
            partial(raccoon_solar_panel1_model, source_art=art),
            partial(raccoon_tool_box2_model, source_art=art),
            partial(raccoon_solar_panel2_model, source_art=art),
            partial(raccoon_gun_exhibition_model, source_art=art),
            partial(raccoon_stack_tire1_model, source_art=art),
            partial(raccoon_stack_tire2_model, source_art=art),
            partial(raccoon_model_ship1_model, source_art=art),
            partial(raccoon_model_ship2_model, source_art=art),
            partial(raccoon_bird_cage1_model, source_art=art),
            partial(raccoon_video_shelves1_model, source_art=art),
            partial(raccoon_special_tire10_model, source_art=art),
            partial(raccoon_the_ring_model, source_art=art),
            partial(raccoon_morgue_bag_model, source_art=art),
            partial(raccoon_luxury_tank4_model, source_art=art),
            partial(raccoon_street_bin4_model, source_art=art),
            partial(raccoon_street_bin5_model, source_art=art),
            partial(raccoon_street_bin3_model, source_art=art),
            partial(raccoon_fishing_chair_model, source_art=art),
            partial(raccoon_humanoid_target_model, source_art=art),
            partial(raccoon_luxury_tank1_model, source_art=art),
            partial(raccoon_luxury_tank2_model, source_art=art),
            partial(raccoon_lizard_tank_model, source_art=art),
            partial(raccoon_morgue_white_model, source_art=art),
            partial(raccoon_fishing_rod_model, source_art=art),
            partial(raccoon_fishing_shelf_model, source_art=art),
            partial(raccoon_vending5_model, source_art=art),
            partial(raccoon_vending6_model, source_art=art),
            partial(raccoon_vending7_model, source_art=art),
            partial(raccoon_wood_bookshelf3_model, source_art=art),
            partial(raccoon_wood_bookshelf5_model, source_art=art),
            partial(raccoon_wood_bookshelf4_model, source_art=art),
            partial(raccoon_backpack_shelves_model, source_art=art),
            partial(raccoon_military_crate8_model, source_art=art),
            partial(raccoon_bar_stool_model, source_art=art),
            partial(raccoon_guitar_amplifier_model, source_art=art),
            partial(raccoon_black_drum_stool_model, source_art=art),
            partial(raccoon_black_floor_tom_model, source_art=art),
            partial(raccoon_colorful_balloon1_model, source_art=art),
            partial(raccoon_black_hi_hat_model, source_art=art),
            partial(raccoon_black_ride_cymbal_model, source_art=art),
            partial(raccoon_black_kick_drum_model, source_art=art),
            partial(raccoon_black_snare_drum_model, source_art=art),
            partial(raccoon_industrial_concrete_casing_model, source_art=art),
            partial(raccoon_arcade_machine5_model, source_art=art),
            partial(raccoon_industrial_plank_model, source_art=art),
            partial(raccoon_industrial_cement_model, source_art=art),
            partial(raccoon_industrial_wood_core_model, source_art=art),
            partial(raccoon_industrial_casing_model, source_art=art),
            partial(raccoon_arcade_machine3_model, source_art=art),
            partial(raccoon_arcade_machine2_model, source_art=art),
            partial(raccoon_arcade_machine4_model, source_art=art),
            partial(raccoon_bar_table1_model, source_art=art),
            partial(raccoon_bar_table2_model, source_art=art),
            partial(raccoon_wooden_tool_table_model, source_art=art),
            partial(raccoon_arcade_machine1_model, source_art=art),
            partial(raccoon_kfc_chair_model, source_art=art),
            partial(raccoon_kfc_table2_model, source_art=art),
            partial(raccoon_kfc_table1_model, source_art=art),
            partial(raccoon_bar_speaker_cabinet_model, source_art=art),
            partial(raccoon_luxury_desk_lamp_holder_model, source_art=art),
            partial(raccoon_luxury_table_lamp1_model, source_art=art),
            partial(raccoon_luxury_tea_table1_model, source_art=art),
            partial(raccoon_luxury_tv_cabinet_model, source_art=art),
            partial(raccoon_piano_chair1_model, source_art=art),
            partial(raccoon_luxury_floor_lamp1_model, source_art=art),
            partial(raccoon_sculpture_knight2_model, source_art=art),
            partial(raccoon_tool_box_model, source_art=art),
            partial(raccoon_tool_shelves_model, source_art=art),
            partial(raccoon_luxury_couch1_model, source_art=art),
            partial(raccoon_medical_shelves2_model, source_art=art),
            partial(raccoon_sculpture_people1_model, source_art=art),
            partial(raccoon_medical_shelves3_model, source_art=art),
            partial(raccoon_oxygen_tube_model, source_art=art),
            partial(raccoon_sculpture_people2_model, source_art=art),
            partial(raccoon_obstacle_construction_model, source_art=art),
            partial(raccoon_piano_black_model, source_art=art),
            partial(raccoon_luxury_couch2_model, source_art=art),
            partial(raccoon_resident_evil_easel_model, source_art=art),
            partial(raccoon_obstacle_prohibit_model, source_art=art),
            partial(raccoon_microscope_model, source_art=art),
            partial(raccoon_luxury_wall_lamp1_model, source_art=art),
            partial(raccoon_luxury_pendant4_model, source_art=art),
            partial(raccoon_tool_table_model, source_art=art),
            partial(raccoon_research_platform_model, source_art=art),
            partial(raccoon_luxury_pendant3_model, source_art=art),
            partial(raccoon_obstacle_wooden_fence1_model, source_art=art),
            partial(raccoon_luxury_couch3_model, source_art=art),
            partial(raccoon_art_painting_model, source_art=art),
            partial(raccoon_decoration_plant2_model, source_art=art),
            partial(raccoon_decoration_tea_model, source_art=art),
            partial(raccoon_luxury_wall_lamp3_model, source_art=art),
            partial(raccoon_luxury_pendant1_model, source_art=art),
            partial(raccoon_mural_scenery_model, source_art=art),
            partial(raccoon_mural_poster_model, source_art=art),
            partial(raccoon_kfc_poster1_model, source_art=art),
            partial(raccoon_decoration_plant1_model, source_art=art),
            partial(raccoon_kfc_shop_shelves_model, source_art=art),
            partial(raccoon_obstacle_wooden_fence2_model, source_art=art),
            partial(raccoon_kfc_photo_wall_model, source_art=art),
            partial(raccoon_sword_rack_model, source_art=art),
            partial(raccoon_kfc_product_display1_model, source_art=art),
            partial(raccoon_kfc_product_display2_model, source_art=art),
            partial(raccoon_kfc_poster2_model, source_art=art),
            partial(raccoon_kfc_poster3_model, source_art=art),
            partial(raccoon_kfc_poster4_model, source_art=art),
            partial(raccoon_kfc_logo_model, source_art=art),
            partial(raccoon_institute_doctor_model, source_art=art),
            partial(raccoon_institute_nurse_model, source_art=art),
            partial(raccoon_piano_white_model, source_art=art),
            partial(raccoon_kfc_k_model, source_art=art),
            partial(raccoon_bar_counter1_model, source_art=art),
            partial(raccoon_bar_counter3_model, source_art=art),
            partial(raccoon_bar_arcade_machine1_model, source_art=art),
            partial(raccoon_bar_couch_model, source_art=art),
            partial(raccoon_kfc_sign1_model, source_art=art),
            partial(raccoon_kfc_sign2_model, source_art=art),
            partial(raccoon_bar_corner_counter1_model, source_art=art),
            partial(raccoon_bar_counter2_model, source_art=art),
            partial(raccoon_dj_audio1_model, source_art=art),
            partial(raccoon_dj_controller_model, source_art=art),
            partial(raccoon_bar_corner_counter2_model, source_art=art),
            partial(raccoon_bar_middle_counter_n1_model, source_art=art),
            partial(raccoon_bar_metal_bucket_model, source_art=art),
            partial(raccoon_dj_audio2_model, source_art=art),
            partial(raccoon_bar_middle_counter_n2_model, source_art=art),
            partial(raccoon_bar_middle_counter_w1_model, source_art=art),
            partial(raccoon_bar_middle_counter_s1_model, source_art=art),
            partial(raccoon_bar_middle_counter_e1_model, source_art=art),
            partial(raccoon_bar_middle_counter_s3_model, source_art=art),
            partial(raccoon_bar_middle_counter_s4_model, source_art=art),
            partial(raccoon_bar_crane_model, source_art=art),
            partial(raccoon_bar_middle_counter_n3_model, source_art=art),
            partial(raccoon_bar_middle_counter_wn_model, source_art=art),
            partial(raccoon_bar_middle_counter_ws_model, source_art=art),
            partial(raccoon_bar_middle_counter_en_model, source_art=art),
            partial(raccoon_bar_middle_counter_es_model, source_art=art),
            partial(raccoon_bar_middle_counter_s2_model, source_art=art),
            partial(raccoon_casino_logo_model, source_art=art),
            partial(raccoon_bar_middle_counter_n4_model, source_art=art),
            partial(raccoon_kfc_product_display3_model, source_art=art),
            partial(raccoon_kfc_product_display4_model, source_art=art),
            partial(raccoon_kfc_product_display5_model, source_art=art),
            partial(raccoon_kfc_product_display6_model, source_art=art),
            partial(raccoon_kfc_product_display7_model, source_art=art),
            partial(raccoon_decorative_light_model, source_art=art),
            partial(raccoon_metal_stove1_model, source_art=art),
            partial(raccoon_bar_robot_model, source_art=art),
            partial(raccoon_juke_box_model, source_art=art),
            partial(raccoon_metal_low_rack_model, source_art=art),
            partial(raccoon_decoration_crane_model, source_art=art),
            partial(raccoon_pinball_machine_model, source_art=art),
            partial(raccoon_metal_kitchen_rack_model, source_art=art),
            partial(raccoon_vending_machine4_model, source_art=art),
            partial(raccoon_industrial_searchlight_model, source_art=art),
            partial(raccoon_wire_mesh_restricted2_model, source_art=art),
            partial(raccoon_vending_machine2_model, source_art=art),
            partial(raccoon_plant7_model, source_art=art),
            partial(raccoon_plant5_model, source_art=art),
            partial(raccoon_kitchen_rack_model, source_art=art),
            partial(raccoon_wire_mesh_restricted_pillar_model, source_art=art),
            partial(raccoon_wire_mesh_restricted_corner_model, source_art=art),
            partial(raccoon_plant11_model, source_art=art),
            partial(raccoon_plant9_model, source_art=art),
            partial(raccoon_plant10_model, source_art=art),
            partial(raccoon_kunkun_sign01_model, source_art=art),
            partial(raccoon_kunkun_sign02_model, source_art=art),
            partial(raccoon_kunkun_sign03_model, source_art=art),
            partial(raccoon_wire_mesh_restricted1_model, source_art=art),
            partial(raccoon_plant8_model, source_art=art),
            partial(raccoon_plant12_model, source_art=art),
            partial(raccoon_plant13_model, source_art=art),
            partial(raccoon_fallen_leaves_model, source_art=art),
            partial(raccoon_hospital_sign1_model, source_art=art),
            partial(raccoon_hospital_sign2_model, source_art=art),
            partial(raccoon_directors_decorative_bucket_model, source_art=art),
            partial(raccoon_directors_display_rack1_model, source_art=art),
            partial(raccoon_directors_display_rack2_model, source_art=art),
            partial(raccoon_directors_office_sculpture_model, source_art=art),
            partial(raccoon_directors_lockers1_model, source_art=art),
            partial(raccoon_directors_office_desk_model, source_art=art),
            partial(raccoon_directors_vertical_american_flag_model, source_art=art),
            partial(raccoon_reception_room_curtain_model, source_art=art),
            partial(raccoon_directors_boss_chair1_model, source_art=art),
            partial(raccoon_reception_room_table1_model, source_art=art),
            partial(raccoon_police_billboard_model, source_art=art),
            partial(raccoon_boiler_room_device3_model, source_art=art),
            partial(raccoon_directors_vertical_police_flag_model, source_art=art),
            partial(raccoon_boiler_room_device5_model, source_art=art),
            partial(raccoon_reception_grocery_rack2_model, source_art=art),
            partial(raccoon_reception_grocery_rack1_model, source_art=art),
            partial(raccoon_god_xianbei_model, source_art=art),
            partial(raccoon_god_portrait_frames_model, source_art=art),
            partial(raccoon_resident_clinic_sign_model, source_art=art),
            partial(raccoon_solar_energy_logo_model, source_art=art),
            partial(erikas_white_shelves_model, source_art=art),
            partial(erikas_dark_shelves_model, source_art=art),
            partial(erikas_oak_medium_shelves_model, source_art=art),
            partial(erikas_folding_chairs_model, source_art=art),
            partial(erikas_litter_model, source_art=art),
            partial(cathaya_poster1_model, source_art=art),
            partial(cathaya_baihe_frame_model, source_art=art),
            partial(cathaya_poster2_model, source_art=art),
            partial(cathaya_poster3_model, source_art=art),
            partial(cathaya_poster4_model, source_art=art),
            partial(cathaya_poster5_model, source_art=art),
            partial(cathaya_poster6_model, source_art=art),
            partial(cathaya_poster8_model, source_art=art),
            partial(cathaya_poster9_model, source_art=art),
            partial(cathaya_poster10_model, source_art=art),
            partial(cathaya_poster11_model, source_art=art),
            partial(cathaya_poster12_model, source_art=art),
            partial(cathaya_poster13_model, source_art=art),
            partial(cathaya_poster14_model, source_art=art),
            partial(cathaya_poster15_model, source_art=art),
            partial(cathaya_emoji_angry_model, source_art=art),
            partial(cathaya_emoji_bored_model, source_art=art),
            partial(cathaya_emoji_dead_model, source_art=art),
            partial(cathaya_emoji_drunk_model, source_art=art),
            partial(cathaya_emoji_endurance_model, source_art=art),
            partial(cathaya_emoji_cold_model, source_art=art),
            partial(cathaya_emoji_heavy_load_model, source_art=art),
            partial(cathaya_emoji_hungry_model, source_art=art),
            partial(cathaya_emoji_hungover_model, source_art=art),
            partial(cathaya_emoji_hyperthermia_model, source_art=art),
            partial(cathaya_emoji_hypothermia_model, source_art=art),
            partial(cathaya_emoji_injured_model, source_art=art),
            partial(cathaya_emoji_pain_model, source_art=art),
            partial(cathaya_emoji_panic_model, source_art=art),
            partial(cathaya_emoji_restricted_model, source_art=art),
            partial(cathaya_emoji_sick_model, source_art=art),
            partial(cathaya_emoji_stressed_model, source_art=art),
            partial(cathaya_emoji_thirsty_model, source_art=art),
            partial(cathaya_emoji_zombie_model, source_art=art),
            partial(cathaya_emoji_unhappy_model, source_art=art),
            partial(cathaya_emoji_wet_model, source_art=art),
            partial(cathaya_emoji_windchill_model, source_art=art),
            partial(cathaya_poster16_model, source_art=art),
            partial(cathaya_poster18_model, source_art=art),
            partial(cathaya_poster19_model, source_art=art),
            partial(cathaya_radioactive_barrel_model, source_art=art),
            partial(cathaya_umbrella_bucket_model, source_art=art),
            partial(cathaya_military_crate1_model, source_art=art),
            partial(cathaya_grocery_cages_model, source_art=art),
            partial(cathaya_wheelie_bins_model, source_art=art),
            partial(community_waterbeach_paintings_model, source_art=art),
            partial(community_short_plastic_bins_model, source_art=art),
            partial(community_tall_plastic_bins_model, source_art=art),
            partial(community_industrial_crate_model, source_art=art),
            partial(community_fire_extinguisher_boxes_model, source_art=art),
            partial(community_electronic_devices_model, source_art=art),
            partial(community_electronic_screens_model, source_art=art),
            partial(community_yellow_bollard_post_model, source_art=art),
            partial(community_domed_garbage_bin_model, source_art=art),
            partial(community_large_plastic_bins_model, source_art=art),
            partial(community_recording_towers_model, source_art=art),
            partial(community_industrial_cartboxes_model, source_art=art),
            partial(community_garden_spades_model, source_art=art),
            partial(community_industrial_machines_model, source_art=art),
            partial(community_safes_model, source_art=art),
            partial(community_desk_lamp_model, source_art=art),
            partial(community_stacked_wooden_cases_model, source_art=art),
            partial(community_garden_gnomes_model, source_art=art),
            partial(community_musical_instruments_model, source_art=art),
            partial(community_garden_step_ladder_model, source_art=art),
            partial(community_red_lawnmower_model, source_art=art),
            partial(community_used_cardboard_crates_model, source_art=art),
            partial(community_wooden_containers_model, source_art=art),
            partial(community_green_shelves_model, source_art=art),
            partial(community_garden_fencing_model, source_art=art),
            partial(community_sloped_metal_shelves_model, source_art=art),
            partial(community_microscopes_model, source_art=art),
            partial(community_jelly_test_tube_model, source_art=art),
            partial(community_yellow_lawnmowers_model, source_art=art),
            partial(community_flower_containers_model, source_art=art),
            partial(community_flower_barrels_model, source_art=art),
            partial(community_bollard_chains_model, source_art=art),
            partial(community_photocopier_model, source_art=art),
            partial(community_telescopes_model, source_art=art),
            partial(community_computers_model, source_art=art),
            partial(community_garden_art_model, source_art=art),
            partial(community_wheelbarrows_model, source_art=art),
            partial(community_garden_objects2_model, source_art=art),
            partial(community_orange_bicycle_model, source_art=art),
            partial(community_plant_containers1_model, source_art=art),
            partial(community_plant_containers2_model, source_art=art),
            partial(community_closed_dumpsters_model, source_art=art),
            partial(community_open_dumpsters_model, source_art=art),
            partial(community_junkstacks1_model, source_art=art),
            partial(community_junkstacks2_model, source_art=art),
            partial(community_overgrown_objects_model, source_art=art),
            partial(community_toppled_furniture_model, source_art=art),
            partial(havenfall_storage02_crate_stacks_model, source_art=art),
            partial(havenfall_storage02_recessed_bookcases_model, source_art=art),
            partial(havenfall_storage02_fireplace_model, source_art=art),
            partial(havenfall_storage02_steel_racks_model, source_art=art),
            partial(havenfall_storage02_containers_model, source_art=art),
            partial(havenfall_floor_fractures_model, source_art=art),
            partial(havenfall_bicycle_rack_model, source_art=art),
            partial(havenfall_fanzong_wall_art_model, source_art=art),
            partial(havenfall_green_produce_baskets_model, source_art=art),
            partial(havenfall_storage01_market_props_model, source_art=art),
            partial(havenfall_storage01_furniture_model, source_art=art),
            partial(havenfall_counters_model, source_art=art),
            partial(havenfall_tables_model, source_art=art),
            partial(havenfall_tables_debris_model, source_art=art),
            partial(havenfall_bathroom_model, source_art=art),
            partial(havenfall_decorations_model, source_art=art),
            partial(havenfall_window_model, source_art=art),
            partial(havenfall_paintings_model, source_art=art),
            partial(havenfall_shop_fixtures_model, source_art=art),
            partial(havenfall_awnings_and_door_model, source_art=art),
            partial(havenfall_lighting_and_fences_model, source_art=art),
            partial(havenfall_wall_foliage_model, source_art=art),
            partial(havenfall_garden_model, source_art=art),
            partial(havenfall_final_placeables_model, source_art=art),
            partial(perts_party_model, source_art=art),
            partial(cathaya_steel_shelves_model, source_art=art),
            partial(cathaya_fixtures_model, source_art=art),
            partial(cathaya_final_furniture_model, source_art=art),
            partial(cathaya_poster17_model, source_art=art),
            partial(raccoon_east_office_lockers2_model, source_art=art),
            partial(raccoon_east_office_printer_model, source_art=art),
            partial(raccoon_wasteland_boulders_model, source_art=art),
            partial(raccoon_rpd_police_badge_model, source_art=art),
            partial(raccoon_resident_raccoon_city_sign_model, source_art=art),
            partial(raccoon_resident_bucket_model, source_art=art),
            partial(raccoon_art_room_crate5_model, source_art=art),
            partial(raccoon_art_room_crate4_model, source_art=art),
            partial(raccoon_art_room_crate3_model, source_art=art),
            partial(raccoon_art_room_crate2_model, source_art=art),
            partial(raccoon_art_room_crate1_model, source_art=art),
            partial(raccoon_art_room_photos_model, source_art=art),
            partial(raccoon_police_station_water_dispenser_model, source_art=art),
            partial(raccoon_west_office_cabinet1_model, source_art=art),
            partial(raccoon_west_office_cabinet2_model, source_art=art),
            partial(raccoon_west_office_cabinet3_model, source_art=art),
            partial(raccoon_library_wall_painting_model, source_art=art),
            partial(raccoon_conference_room_platform_model, source_art=art),
            partial(raccoon_boiler_room_device6_model, source_art=art),
            partial(raccoon_police_station_crate1_model, source_art=art),
            partial(raccoon_stars_office_blackboard_model, source_art=art),
            partial(raccoon_stars_office_rpd_photo_model, source_art=art),
            partial(raccoon_boiler_room_ladder_model, source_art=art),
            partial(raccoon_boiler_room_oil_tank_model, source_art=art),
            partial(raccoon_boiler_room_chair2_model, source_art=art),
            partial(raccoon_reception_room_platform_model, source_art=art),
            partial(raccoon_police_reception_desk_model, source_art=art),
            partial(raccoon_directors_office_bookcase1_model, source_art=art),
            partial(raccoon_reception_room_table4_model, source_art=art),
            partial(raccoon_reception_room_table3_model, source_art=art),
            partial(raccoon_reception_room_sundries_model, source_art=art),
            partial(raccoon_reception_room_carton1_model, source_art=art),
            partial(raccoon_reception_room_carton2_model, source_art=art),
            partial(raccoon_reception_room_carton3_model, source_art=art),
            partial(raccoon_reception_room_speaker_model, source_art=art),
            partial(raccoon_reception_room_monitor_model, source_art=art),
            partial(raccoon_reception_room_camera_model, source_art=art),
            partial(raccoon_reception_room_lamp_model, source_art=art),
            partial(raccoon_kunkun_sign04_model, source_art=art),
            partial(raccoon_seafood_sign1_model, source_art=art),
            partial(raccoon_seafood_sign2_model, source_art=art),
            partial(raccoon_directors_antique_clock_model, source_art=art),
            partial(raccoon_directors_clothes_rack_model, source_art=art),
            partial(raccoon_directors_lockers2_model, source_art=art),
            partial(raccoon_kunkun_poster1_1_model, source_art=art),
            partial(raccoon_kunkun_poster1_2_model, source_art=art),
            partial(raccoon_kunkun_poster2_1_model, source_art=art),
            partial(raccoon_kunkun_poster2_2_model, source_art=art),
            partial(raccoon_kunkun_poster3_1_model, source_art=art),
            partial(raccoon_kunkun_poster3_2_model, source_art=art),
            partial(raccoon_ming_chu_billboard_model, source_art=art),
            partial(raccoon_directors_office_cabinet_model, source_art=art),
            partial(raccoon_plant4_model, source_art=art),
            partial(raccoon_plant6_model, source_art=art),
            partial(raccoon_vending_machine3_model, source_art=art),
            partial(raccoon_metal_locker_model, source_art=art),
            partial(raccoon_plant3_model, source_art=art),
            partial(raccoon_knight_sculpture_model, source_art=art),
        ):
            authored = reference_model(
                owner,
                name,
                with_grid(name, props),
                art[name][0],
                art[name][1],
                solid_images,
            )
            if authored is not None:
                break
        if authored is None:
            authored = begonia_model(
                owner,
                name,
                with_grid(name, props),
                art[name][0],
                art[name][1],
                solid_images,
            )
        if authored is None:
            authored = authored_model(
                owner,
                name,
                with_grid(name, props),
                art[name][0],
                art[name][1],
                solid_images,
            )
        if authored is None and source:
            authored = bag_model(
                owner,
                name,
                with_grid(name, props),
                art[name][0],
                art[name][1],
                solid_images,
                geometry[source[0]][source[1]],
            )
        if authored is None:
            authored = haven_model(
                owner,
                name,
                with_grid(name, props),
                art[name][0],
                art[name][1],
                solid_images,
                preserve_native=not prefer_profile,
            )
        if authored is None:
            authored = workshop_model(
                owner,
                name,
                with_grid(name, props),
                art[name][0],
                art[name][1],
                solid_images,
            )
        if authored is None:
            authored = display_model(
                owner,
                name,
                with_grid(name, props),
                art[name][0],
                art[name][1],
                solid_images,
            )
        if authored is None and prefer_profile:
            authored = common_model(
                owner,
                name,
                with_grid(name, props),
                art[name][0],
                art[name][1],
                solid_images,
            )
        if authored is None and prefer_profile:
            authored = ornament_model(
                owner,
                name,
                with_grid(name, props),
                art[name][0],
                art[name][1],
                solid_images,
            )
        if authored is None and prefer_profile:
            authored = raccoon_model(
                owner,
                name,
                with_grid(name, props),
                art[name][0],
                art[name][1],
                solid_images,
            )
        if authored is None:
            authored = piano_model(
                owner,
                name,
                with_grid(name, props),
                art[name][0],
                art[name][1],
                solid_images,
            )
        if authored is None:
            authored = figure_model(
                owner, name, props, art[name][0], art[name][1], solid_images
            )
        if authored is None and prefer_profile:
            authored = extra_furniture(
                owner, name, props, art[name][0], art[name][1], solid_images
            )
        if authored is None:
            authored = plant_model(
                name, props, art[name][0], art[name][1], solid_images
            )
        if authored is None and props.get("CustomName", "").lower() in (
            "bath",
            "bathtub",
        ):
            authored = inspected_furniture(
                owner,
                name,
                with_grid(name, props),
                art[name][0],
                art[name][1],
                solid_images,
            )
        if authored is not None:
            mesh, kind = authored
            if not mesh.faces:
                raise ValueError(
                    "Authored profile misses its source grid cell: "
                    + name
                    + " ("
                    + kind
                    + ")"
                )
            meshes[name] = mesh
            records[name] = {
                "properties": source_properties,
                "triangles": mesh.triangles(),
                "native_source": None,
                "authored_shape": kind,
            }
            unresolved.pop(name, None)
            continue
        if source is None:
            replacement = clutter_model(
                owner,
                name,
                with_grid(name, props),
                art[name][0],
                art[name][1],
                solid_images,
            )
            if replacement is None:
                replacement = inspected_furniture(
                    owner,
                    name,
                    with_grid(name, props),
                    art[name][0],
                    art[name][1],
                    solid_images,
                )
            if replacement:
                mesh, kind = replacement
                meshes[name] = mesh
                records[name] = {
                    "properties": source_properties,
                    "triangles": mesh.triangles(),
                    "native_source": None,
                    "authored_shape": kind,
                }
                unresolved.pop(name, None)
            continue
        closed = (
            any(
                word in props.get("CustomName", "").lower()
                for word in (
                    "counter",
                    "cabinet",
                    "locker",
                    "fridge",
                    "refriger",
                    "vending",
                    "drawer",
                    "crate",
                    "box",
                    "barrel",
                    "drum",
                    "safe",
                    "bin",
                    "dumpster",
                    "container",
                    "oven",
                    "stove",
                    "washing",
                    "dryer",
                    "microwave",
                    "dishwasher",
                    "photocopier",
                    "desk",
                    "table",
                    "chair",
                    "couch",
                    "sofa",
                    "bed",
                    "shelves",
                )
            )
            or props.get("GroupName")
            in ("Body Bag", "Containment Bag", "Wrapped Corpse")
            or owner == "HavenFall"
            and props.get("CustomName") in ("ESHF_decoration", "ESHF_furnitureDEC")
        )
        mesh, discarded = mesh_from_native(
            geometry[source[0]][source[1]],
            name,
            art[name][0],
            art[name][1],
            solid_images,
            closed,
        )
        if not mesh.faces:
            unresolved[name] = "Native geometry contains no non-degenerate faces"
            continue
        data = geometry[source[0]][source[1]]
        replacement = (
            furniture_template(
                data,
                name,
                art[name][0],
                art[name][1],
                with_grid(name, props),
                solid_images,
            )
            if len(data) // 24 <= 36
            else None
        )
        if replacement is not None:
            mesh, template_kind = replacement
        else:
            template_kind = None
        if name in repeated:
            mesh = partition(mesh, with_grid(name, props))
            if not mesh.faces:
                unresolved[name] = (
                    "Repeated source proxy needs an authored grid section"
                )
                continue
        meshes[name] = mesh
        conversion[name] = {
            "namespace": source[0],
            "geometry_name": source[1],
            "discarded_degenerate_triangles": discarded,
        }
        if name in repeated:
            conversion[name]["partitioned_repeated_grid_proxy"] = True
        if name in matches and source == tuple(matches[name]["source"]):
            conversion[name]["shape_match_evidence"] = matches[name]["evidence"]
        records[name] = {
            "properties": source_properties,
            "triangles": mesh.triangles(),
            "native_source": conversion[name],
            "solid_furniture_template": template_kind,
        }
    for name, entry in records.items():
        p = visual_properties[name]
        entry["render_properties"] = {
            k: p[k]
            for k in ("Facing", "SpriteGridPos", "CustomName", "GroupName", "MoveType")
            if k in p
        }
        if p.get("_InspectedLabel"):
            entry["inspected_artwork_label"] = p["_InspectedLabel"]
        if name in semantics:
            entry["semantic_source"] = semantics[name]
            p = visual_properties[name]
            entry["render_label"] = (
                p.get("GroupName", "") + " " + p.get("CustomName", "")
            ).strip()
    builds = AUDIT / "builds"
    builds.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=modid + "-", dir=builds) as temp:
        staged = Path(temp)
        assets = staged / "42.22/media/models"
        assets.mkdir(parents=True, exist_ok=True)
        if owner == "RaccoonCityB42":
            for source in raccoon_knight_attributions:
                (assets / source.name).write_bytes(source.read_bytes())
        (staged / "common").mkdir(exist_ok=True)
        (staged / "common/.gitkeep").touch()
        manifest = ["id=" + modid, "name=CJS " + display + " 3D Models", "format=1"]
        items = list(meshes.items())
        separate_details = (
            {
                "DylansGardenStuff01_43",
                "DylansGardenStuff01_44",
                "industry_ddd_01_9",
                "DylansRandomFurniture02_20",
                "DylansRandomFurniture02_21",
            }
            & meshes.keys()
            if owner == "UnofficialMappersCommunityTilePack"
            else set()
        )
        compact_details = (
            {
                "DylansGardenStuff01_32",
                "DylansGardenStuff01_33",
                "DylansClutter01_4",
                "DylansClutter01_5",
                "DylansGardenStuff01_18",
                "trash_containers_tk_01_8",
                "trash_containers_tk_01_9",
                "DylansRandomFurniture02_32",
                "DylansRandomFurniture02_33",
                "industry_tk_02_31",
                "industry_tk_02_32",
                "industry_tk_02_33",
                "industry_tk_02_0",
                "industry_tk_02_1",
                "industry_tk_02_2",
                "industry_tk_02_3",
            }
            & meshes.keys()
            if owner == "UnofficialMappersCommunityTilePack"
            else set()
        )
        if separate_details or compact_details:
            # Carton fields fit the last regular batch without doubling its first page.
            items.sort(
                key=lambda item: (
                    (
                        2
                        if item[0] in compact_details
                        else 1 if item[0] in separate_details else 0
                    ),
                    item[0]
                    in {
                        "DylansGardenStuff01_8",
                        "DylansGardenStuff01_9",
                        "DylansGardenStuff01_10",
                        "DylansGardenStuff01_11",
                    },
                )
            )
        if owner == "UnofficialMappersCommunityTilePack":
            # Measured material swaps retain existing atlas allocations.
            positions = {name: index for index, (name, mesh) in enumerate(items)}
            for left, right in (
                ("DylansGardenStuff01_19", "DylansJunkstacks02_55"),
                ("DylansGardenStuff01_21", "DylansRandomFurniture03_2"),
                ("DylansGardenStuff02_36", "DylansJunkstacks02_44"),
                ("DylansGardenStuff02_37", "DylansRandomFurniture03_4"),
                ("DylansGardenStuff01_30", "city_deco_tk_01_10"),
                ("DylansGardenStuff01_21", "DylansGardenStuff02_14"),
                ("DylansRandomFurniture02_34", "industry_tk_02_33"),
            ):
                if left in positions and right in positions:
                    a, b = positions[left], positions[right]
                    items[a], items[b] = items[b], items[a]
                    positions[left], positions[right] = b, a
        atlas_bytes = 0
        start = 0
        page = 0
        while start < len(items):
            count = min(96, len(items) - start)
            # Small measured groups avoid doubling a full shared page's allocation.
            detail_end = len(items) - len(compact_details)
            regular_end = detail_end - len(separate_details)
            if start < regular_end:
                count = min(count, regular_end - start)
            elif start < detail_end:
                count = min(count, detail_end - start)
            if owner == "UnofficialMappersCommunityTilePack" and start < regular_end:
                # Measured partitions limit atlas memory for source-painted furniture.
                stops = (12, 58, 111, 179, 263, 351, regular_end)
                count = min(count, next(stop - start for stop in stops if stop > start))
            if owner == "HavenFall":
                # Measured partitions keep full-resolution finishes within thirteen pages.
                stops = (49, 102, 146, 220, 247, 286, 378, 467, 543, 639, 707, 778, len(items))
                count = min(count, next(stop - start for stop in stops if stop > start))
            while True:
                group = items[start : start + count]
                materials = {key for n, m in group for ps, key, uv in m.faces}
                textures = {n: art[n][1] for n, m in group if n in materials}
                textures.update(
                    {key: solid_images[key] for key in materials if key in solid_images}
                )
                for name, mesh in group:
                    values = art[name][0]
                    p = visual_properties[name]
                    label = (
                        p.get("GroupName", "") + " " + p.get("CustomName", "")
                    ).lower()
                    detailed_panel = (
                        records[name]
                        .get("authored_shape", "")
                        .startswith(
                            (
                                "LiuDing reference carved wood",
                                "LiuDing reference mortuary hatch",
                            )
                        )
                    )
                    preserve = (
                        detailed_panel
                        or mesh.triangles() <= 8
                        or any(
                            word in label
                            for word in (
                                "sign",
                                "poster",
                                "painting",
                                "plaque",
                                "billboard",
                                "blackboard",
                                "wallboard",
                                "menu board",
                                "wall light",
                                "neon",
                                "casino slots",
                                "photo",
                            )
                        )
                    )
                    if tuple(values[6:]) == (128, 256) and not preserve:
                        for key in (name, name + "_opaque"):
                            if key in textures:
                                im = textures[key]
                                textures[key] = im.resize(
                                    (max(1, im.width // 2), max(1, im.height // 2)),
                                    Image.Resampling.BOX,
                                )
                options = []
                for width in (256, 512, 1024):
                    try:
                        options.append(Atlas(textures, width))
                    except ValueError as error:
                        if not str(error).startswith("art exceeds the shared atlas"):
                            raise
                if options:
                    break
                if count == 1:
                    raise ValueError(
                        "One model exceeds the shared atlas budget: " + group[0][0]
                    )
                count = max(1, count // 2)
            atlas = min(
                options,
                key=lambda a: (a.image.width * a.image.height, max(a.image.size)),
            )
            atlas.image.save(assets / f"page-{page}.png")
            atlas_bytes += sum(
                max(1, atlas.image.width >> level)
                * max(1, atlas.image.height >> level)
                * 4
                for level in range(4)
            )
            (assets / f"page-{page}.mtl").write_text(
                f"newmtl atlas\nKd 1 1 1\nmap_Kd page-{page}.png\n"
            )
            for name, mesh in group:
                path = assets / (name + ".obj")
                mesh.write(path, atlas)
                path.write_text(
                    path.read_text().replace(
                        "mtllib placeables.mtl", f"mtllib page-{page}.mtl"
                    )
                )
                manifest.extend(
                    [f"model.{name}={name}.obj", f"bind.{name}={name},0,0,0,0,1"]
                )
            start += count
            page += 1
        (assets / "package.properties").write_text("\n".join(manifest) + "\n")
        definitions = [
            {"path": e["path"], "sha256": e["sha256"]}
            for e in report["tilefiles"]
            if e["mod"] == owner
        ]
        geometry_owners = {owner} | {
            entry["native_source"]["namespace"]
            for entry in records.values()
            if entry.get("native_source")
        }
        source_geometry = [
            {
                "path": e["source"],
                "sha256": hashlib.sha256(Path(e["source"]).read_bytes()).hexdigest(),
            }
            for e in json.loads((AUDIT / "geometry/index.json").read_text())
            if e["owner"] in geometry_owners
        ]
        budget = {
            "models": len(meshes),
            "total_triangles": sum(m.triangles() for m in meshes.values()),
            "max_triangles": max((m.triangles() for m in meshes.values()), default=0),
            "atlas_pages": page,
            "atlas_unpadded_rgba_bytes_4mips": atlas_bytes,
            "texture_policy": "1x furniture textures from 2x source canvases; retain text/art and thin graphics",
        }
        metadata = {
            "source_owner": owner,
            "source_packs": sources,
            "source_tiledefs": definitions,
            "source_geometry": source_geometry,
            "budget": budget,
            "sprites": records,
            "already_supported": supported,
            "out_of_scope": out_of_scope,
            "unresolved": unresolved,
            "requested_candidates": sorted(needed),
        }
        (staged / "coverage.json").write_text(json.dumps(metadata, indent=2) + "\n")
        (staged / "42.22/mod.info").write_text(
            f"name=CJS {display} 3D Models\nid={modid}\ndescription=Viewpoint models using authored {display} furniture geometry.\nposter=poster.png\nauthor=CJ Storrs\nmodversion={version}\nversionMin=42.22.0\nrequire=\\{owner},\\Viewpoint\n"
        )
        if meshes:
            art[next(iter(meshes))][1].save(staged / "42.22/poster.png")
        lua = staged / "42.22/media/lua/client"
        lua.mkdir(parents=True, exist_ok=True)
        (lua / (modid + ".lua")).write_text(
            f'Events.OnGameStart.Add(function()\n    if not Viewpoint.ModelPacks.register("{modid}", "media/models/package.properties") then\n        error("[{modid}] Model registration failed")\n    end\nend)\n'
        )
        (staged / ".gitignore").write_text("__pycache__/\n*.pyc\n")
        (staged / "README.md").write_text(
            f"""# CJS {display} 3D Models

Separate Viewpoint model pack for {owner}. Requires that source mod and Viewpoint.
No map payloads, save data, collision, containers or loot are changed.
{'For correct floor/table placement after pickup of DylansRandomFurniture02_16..19, enable the separate Community Tile Pack CJS Tweaks companion. It restores four missing upstream tabletop flags; the model pack itself changes no gameplay properties.' if owner == 'UnofficialMappersCommunityTilePack' else ''}

Catalogue: {len(meshes)} models, {len(supported)} already-supported floor variants,
{len(out_of_scope)} explicit catalogue exclusions, {len(unresolved)} unresolved.
See coverage.json for every sprite, source hashes, exclusions and mesh provenance.
{'The equestrian sculpture uses adapted licensed scan geometry; see [attribution and license](42.22/media/models/knight_sculpture.NOTICE.md) and its accompanying provenance record.' if owner == 'RaccoonCityB42' else ''}
{'This pack remains work in progress until unresolved entries are handled.' if unresolved else 'All in-scope entries in this audited catalogue are accounted for.'}
{'The four Kitagawa figure variants are intentionally omitted; see coverage.json for the recorded exclusion.' if owner == 'RaccoonCityB42' else ''}
{'Visual approval is tracked separately in [QUALITY.md](QUALITY.md).' if (root / 'QUALITY.md').exists() else 'Catalogue coverage does not establish reference fidelity; separate visual review is required.'}

Original artwork and authored geometry belong to the source creators. Usable
native geometry is retained; missing or coarse shapes receive low-poly furniture
profiles. Irregular clutter and display figures include explicitly recorded
approximations: single-view sprites cannot establish their hidden surfaces.

Budget: {budget['total_triangles']:,} triangles total; {budget['max_triangles']:,} maximum
per mesh. {page} shared atlas pages, {atlas_bytes/1048576:.2f} MiB unpadded RGBA
at four mip levels. Furniture uses 1x textures from 2x source canvases; text,
wall artwork and thin graphics retain detail. These are asset budgets, not
measurements of frame time or GPU residency. No per-frame Lua is added.

Run `python3 tests/validate_pack.py .` from this project to check catalogue/source
hashes, build packaging, Lua registration and the installed native Viewpoint
manifest/OBJ/MTL/PNG loader. Offline previews supplement those checks; in-game
placement, rotation, pickup and grid assembly still need user validation.

Install as a direct project symlink, enable the mod, then select the pack in
Viewpoint's addon manager. Inventory spawn reference: SPAWN.md.
`python3 tools/build.py` rebuilds using the workspace tools and current audited
sources. It refuses live-linked edits; use a separate Git worktree for updates.
"""
        )
        (staged / "tools").mkdir()
        (staged / "tools/build.py").write_text(
            "from pathlib import Path\nimport subprocess\nworkspace = Path("
            + repr(str(WORKSPACE))
            + ')\nroot = Path(__file__).resolve().parents[1]\nsubprocess.run(["python3", str(workspace / ".tools/pz-model-packs/build_native.py"), "--owner", '
            + repr(owner)
            + ', "--update-unlinked", "--output", str(root)], check=True, cwd=workspace)\n'
        )
        families = collections.defaultdict(list)
        for name, entry in records.items():
            p = entry["properties"]
            label = (
                entry.get("inspected_artwork_label")
                or entry.get("render_label")
                or (p.get("GroupName", "") + " " + p.get("CustomName", "")).strip()
            )
            families[label].append(name)
        spawn = (
            [
                "# Inventory spawn reference",
                "",
                "Use the furniture placement tool after spawning. Assemble matching grid sections for multi-square objects.",
                "",
                "```lua",
                'local i = instanceItem("Moveables.Moveable"); assert(i:ReadFromWorldSprite("'
                + next(iter(records))
                + '")); getPlayer():getInventory():AddItem(i)',
                "```",
                "",
                "| Family | Sprite variants |",
                "|---|---|",
            ]
            if records
            else ["# No modeled inventory sprites yet"]
        )
        for label, names in sorted(families.items()):
            spawn.append(
                "| "
                + label.replace("|", "/")
                + " | "
                + ", ".join("`" + n + "`" for n in names)
                + " |"
            )
        (staged / "SPAWN.md").write_text("\n".join(spawn) + "\n")
        (staged / "tests").mkdir()
        for filename in ("ModelPackAudit.java", "validate_pack.py"):
            shutil.copyfile(
                Path(__file__).parent / filename, staged / "tests" / filename
            )
        validate(staged)
        if (root / "42.22").exists():
            (root / "42.22").replace(staged / "previous-version")
        (staged / "42.22").replace(root / "42.22")
        for filename in ("coverage.json", ".gitignore", "README.md", "SPAWN.md"):
            (staged / filename).replace(root / filename)
        for folder in ("common", "tests", "tools"):
            shutil.copytree(staged / folder, root / folder, dirs_exist_ok=True)
    print(
        modid,
        len(meshes),
        "models,",
        len(unresolved),
        "unresolved; source triangles",
        sum(m.triangles() for m in meshes.values()),
    )
    return root


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--owner", required=True)
    parser.add_argument("--update-unlinked", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    build(args.owner, args.update_unlinked, args.output)
