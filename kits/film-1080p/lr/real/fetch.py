import json,subprocess,os
from concurrent.futures import ThreadPoolExecutor as T
tex=['castle_wall_varriation', 'cobblestone_floor_08', 'dark_wood', 'gravel_stones', 'green_metal_rust', 'grey_roof_tiles_02', 'japanese_stone_wall', 'lacquered_cherry_wood', 'large_sandstone_blocks_01', 'medieval_blocks_03', 'medieval_wood', 'monastery_stone_floor', 'plastered_stone_wall', 'rock_face_03', 'rust_coarse_01', 'rusty_metal_04', 'stone_wall', 'stone_wall_05', 'velour_velvet', 'wood_table_worn']
mods=['book_encyclopedia_set_01', 'brass_candleholders', 'brass_goblets', 'fancy_picture_frame_02', 'lantern_chandelier_01', 'large_castle_door', 'street_lamp_01', 'street_lamp_02']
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

# the 72 paintings, from the National Gallery of Art's open images
D='por/'; R=json.load(open(D+'faces.json')); U={x[0]:x[4] for x in json.load(open(D+'list.json'))}; os.makedirs(D+'img',exist_ok=True)
import re
S=eval(re.search(r'^S=(\[.*?\])$',open(D+'bake.py').read(),re.M)[1])
def g(k):
    o=R[k]['o']; p=f'{D}img/{o}.jpg'
    for _ in range(4):
        if os.path.exists(p) and os.path.getsize(p)>9000: return 1
        subprocess.run(['curl','-s','--max-time','60','-o',p,f'https://api.nga.gov/iiif/{U[o]}/full/!900,1200/0/default.jpg'])
    return 0
with T(6) as ex: r=list(ex.map(g,S))
print('paintings',sum(r),'of',len(r)); assert all(r)
