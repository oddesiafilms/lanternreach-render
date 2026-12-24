import json,subprocess,os
from concurrent.futures import ThreadPoolExecutor as T
tex=['stone_brick_wall_001','medieval_blocks_03','castle_wall_varriation','stone_wall_05','cobblestone_floor_08','monastery_stone_floor','grey_roof_tiles_02','dark_wood','medieval_wood','wood_table_worn','lacquered_cherry_wood','rusty_metal_04','green_metal_rust','rust_coarse_01','velour_velvet','plastered_stone_wall','gravel_stones','rock_face_03','large_sandstone_blocks_01']
mods=['street_lamp_01','street_lamp_02','large_castle_door','lantern_chandelier_01','brass_candleholders','brass_goblets','fancy_picture_frame_02','book_encyclopedia_set_01']
def j(n):
    return json.loads(subprocess.run(['curl','-s','--max-time','40',f'https://api.polyhaven.com/files/{n}'],capture_output=True).stdout)
def dl(u,p):
    os.makedirs(os.path.dirname(p),exist_ok=True)
    if not os.path.exists(p) or os.path.getsize(p)<500: subprocess.run(['curl','-s','--max-time','120','-o',p,u])
def t(n):
    f=j(n); out=[]
    for k in f:
        kl=k.lower()
        if kl in('diffuse','nor_gl','rough','ao','displacement','metal','arm') or kl.startswith('col'):
            r=f[k].get('2k') or f[k].get('1k'); 
            if r and 'jpg' in r: dl(r['jpg']['url'],f'tex/{n}/{kl}.jpg'); out.append(k)
    return n,out
def m(n):
    f=j(n); g=f['gltf'].get('1k') or f['gltf']['2k']; g=g['gltf']; dl(g['url'],f'mod/{n}/{n}.gltf')
    for k,v in g['include'].items(): dl(v['url'],f'mod/{n}/{k}')
    return n,list(g['include'])
with T(8) as ex:
    for r in ex.map(t,tex): print(*r)
    for r in ex.map(m,mods): print(*r)
