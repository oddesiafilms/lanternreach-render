"""Downloads CC0 Poly Haven models and textures. python3 fetch.py OUTDIR"""
import json,os,sys,urllib.request,concurrent.futures as cf
O=sys.argv[1];UA={'User-Agent':'oddesiafilms-steampunk-film/1.0'}
MODELS='''ArmChair_01 GothicBed_01 GothicCabinet_01 GothicCommode_01 ClassicNightstand_01 WoodenTable_01 WoodenTable_02 WoodenTable_03 WoodenChair_01 Shelf_01 Lantern_01 Chandelier_01 Chandelier_02 Chandelier_03 alarm_clock_01 antique_katana_01 barrel_stove bench_vice_01 book_encyclopedia_set_01 decorative_book_set_01 brass_blowtorch brass_candleholders brass_goblets brass_pan_01 brass_pot_01 brass_pot_02 brass_vase_01 brass_vase_02 brass_vase_03 brass_vase_04 bunsen_burner chemistry_set desk_lamp_arm_01 drawer_cabinet drill_press_01 fancy_picture_frame_01 fancy_picture_frame_02 hanging_industrial_lamp hanging_picture_frame_01 hanging_picture_frame_02 hanging_picture_frame_03 industrial_pipe_lamp industrial_wall_sconce lantern_chandelier_01 lightbulb_01 magnifying_glass_01 mantel_clock_01 old_bed_frame ornate_mirror_01 painted_wooden_cabinet painted_wooden_nightstand pocket_watch vintage_pocket_watch pot_enamel_01 round_wooden_table_01 round_wooden_table_02 round_spectacles side_table_01 side_table_tall_01 small_wooden_table_01 standing_chalkboard_01 standing_picture_frame_01 standing_picture_frame_02 stationery_supplies street_lamp_01 street_lamp_02 street_rat tea_set_01 throw_pillows_01 treasure_chest vintage_cabinet_01 vintage_hand_drill vintage_microscope vintage_oil_lamp vintage_suitcase vintage_telephone_wall_clock vintage_grandfather_clock_01 vintage_wooden_drawer_01 water_manhole_cover wicker_basket_01 wicker_basket_02 wine_bottles_01 wine_barrel_01 wooden_barrels_01 wooden_bookshelf_worn wooden_bowl_01 wooden_bucket_01 wooden_candlestick wooden_crate_01 wooden_crate_02 wooden_cutting_board wooden_display_shelves_01 wooden_spoon wooden_stool_01 wooden_table_02 modular_industrial_pipes_01 modular_pipes modular_electric_cables pliers screwdriver adjustable_wrench combination_wrench cross_pein_hammer handsaw_wood old_gas_mask seadogs_compass metal_trash_can carved_wooden_plate ceramic_vase_01 jug_01 fishermans_hat industrial_microscope old_drill_press large_castle_door postcard_set_01 retro_multimeter small_oil_can_01 oil_tin metal_jug planter_box_01 planter_box_02 planter_pot_clay wooden_broom wooden_bucket_02 wooden_ladder wooden_ladder_02 wooden_military_crate old_military_crate large_iron_gate modular_fire_escape modular_metal_gutter lion_head bull_head painted_wooden_bench hand_truck gallinera_chair antique_ceramic_vase_01 marble_bust_01 chess_set dutch_ship_medium gothic_coffee_table horse_statue_01 Ottoman_01 vintage_binocular wooden_stool_02 painted_wooden_stool folding_wooden_stool wooden_bowl_02 croissant yellow_onion CheeseBox_01 Rockingchair_01 spinning_wheel_01 old_military_compressor hand_plane_no4 rusted_hacksaw wooden_hammer_01 pipe_wrench metal_stool_01 metal_stool_02 gothic_statue wooden_lantern_01 can_rusted ornate_medieval_dagger worn_metal_rack'''.split()
TEX='''red_brick_03 red_brick_04 brick_wall_001 brick_wall_10 dark_brick_wall factory_brick large_red_bricks medieval_red_brick mixed_brick_wall church_bricks_03 cobblestone_floor_04 cobblestone_floor_08 cobblestone_03 cobblestone_05 cobblestone_large_01 square_cobblestone stone_pavers pavement_03 slab_tiles large_floor_tiles_02 worn_plaster_wall worn_cracked_plaster damaged_plaster plastered_wall_04 grey_plaster_03 yellow_plaster_02 decrepit_wallpaper rectangular_parquet herringbone_parquet old_wood_floor wood_floor_worn dark_wooden_planks plank_flooring_04 brown_planks_03 dark_wood fine_grained_wood lacquered_cherry_wood rosewood_veneer1 rosewood_veneer_02 oak_wood_planks wood_table_worn wood_table_001 marble_01 marble_mosaic_tiles long_white_tiles floor_tiles_06 interior_tiles brown_leather leather_red_02 velour_velvet quatrefoil_jacquard_fabric fabric_pattern_05 fabric_pattern_07 dirty_carpet metal_plate rusty_metal_02 rusty_metal_04 rust_coarse_01 green_metal_rust roof_slates_02 roof_slates_03 concrete_wall_008'''.split()
def get(u,p):
    if os.path.exists(p) and os.path.getsize(p): return
    os.makedirs(os.path.dirname(p),exist_ok=True)
    for k in range(4):
        try:
            d=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read();open(p+'.t','wb').write(d);os.replace(p+'.t',p);return
        except Exception as e: err=e
    print('MISS',u,err)
def files(n): return json.load(urllib.request.urlopen(urllib.request.Request('https://api.polyhaven.com/files/'+n,headers=UA),timeout=60))
def model(n):
    try:
        f=files(n)['gltf'];r='2k' if '2k' in f else sorted(f)[0];g=f[r]['gltf'];b=f'{O}/models/{n}/';J=[(g['url'],b+n+'.gltf')]
        for k,v in g['include'].items():
            if '..' in k or k.startswith('/'): continue
            J.append((v['url'],b+k))
        return J
    except Exception as e: print('NOMODEL',n,e);return []
def tex(n):
    try:
        f=files(n);J=[]
        for k,s in(('Diffuse','diff'),('nor_gl','nor'),('Rough','rough'),('Displacement','disp'),('AO','ao')):
            if k in f and '2k' in f[k]: J.append((f[k]['2k']['jpg']['url'],f'{O}/tex/{n}_{s}.jpg'))
        return J
    except Exception as e: print('NOTEX',n,e);return []
KHR=[(f'https://raw.githubusercontent.com/KhronosGroup/glTF-Sample-Assets/main/Models/{m}/glTF-Binary/{m}.glb',f'{O}/khr/{m}.glb') for m in ('StainedGlassLamp','AntiqueCamera','GlassHurricaneCandleHolder','Lantern')]
with cf.ThreadPoolExecutor(12) as x:
    J=KHR+[j for l in list(x.map(model,MODELS))+list(x.map(tex,TEX)) for j in l];print(len(J),'files');list(x.map(lambda j:get(*j),J))
