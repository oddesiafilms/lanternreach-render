"""Free CC0 textures and scans from Poly Haven, only the files the film uses."""
import json,urllib.request,os,shutil
from concurrent.futures import ThreadPoolExecutor
A=os.environ.get('ASSETS','/home/claude/harbor/assets'); K=os.path.dirname(os.path.abspath(__file__)); H={'User-Agent':'harbor-film/1.0'}
def j(u):
    for i in range(5):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=60))
        except Exception as e: err=e
    raise err
def dl(u,p):
    if os.path.exists(p) and os.path.getsize(p)>0: return
    os.makedirs(os.path.dirname(p),exist_ok=True)
    for i in range(5):
        try: d=urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=180).read(); open(p,'wb').write(d); return
        except Exception as e: err=e
    raise err
M={'2k':"namaqualand_cliff_01 namaqualand_cliff_02 coastal_cliff_02 boulder_01".split(),'1k':"namaqualand_boulder_05 potted_plant_01 potted_plant_02 planter_pot_clay ship_pinnace wine_barrel_01 wooden_crate_01 wicker_basket_01 wicker_basket_02 street_lamp_01 street_lamp_02 jug_01 ceramic_vase_01 antique_ceramic_vase_01 wooden_bucket_01 painted_wooden_bench fern_02 anthurium_botany_01 calathea_orbifolia_01".split()}
T={'2k':"rock_face_03 marble_cliff_05 worn_rock_natural_01 patio_tiles damaged_plaster red_plaster_weathered white_plaster_rough_01 coast_sand_01 rocks_ground_02".split(),'1k':"palm_tree_bark weathered_planks".split()}
jobs=[]
for r,Ls in M.items():
    for k in Ls:
        f=j(f'https://api.polyhaven.com/files/{k}')['blend']; b=f[r]['blend']; jobs.append((b['url'],f'{A}/m/{k}/{k}.blend')); jobs+=[(x['url'],f'{A}/m/{k}/{p}') for p,x in b['include'].items()]
        if k in('coastal_cliff_02','namaqualand_cliff_02'): jobs+=[(x['url'],f'{A}/m/{k}/{p}') for p,x in f['4k']['blend']['include'].items() if 'diff' in p or 'nor' in p]
for r,Ls in T.items():
    for k in Ls:
        f=j(f'https://api.polyhaven.com/files/{k}'); jobs+=[(f[mp][r]['jpg']['url'],f'{A}/t/{k}_{o}.jpg') for mp,o in(('Diffuse','diff'),('Displacement','disp')) if mp in f]
with ThreadPoolExecutor(6) as ex: list(ex.map(lambda a:dl(*a),jobs))
os.makedirs(f'{A}/img',exist_ok=True); os.makedirs(f'{A}/sky',exist_ok=True); [shutil.copy(f'{K}/img/{x}',f'{A}/img/') for x in os.listdir(f'{K}/img')]; shutil.copy(f'{K}/sky.exr',f'{A}/sky/'); print(len(jobs),'files')
