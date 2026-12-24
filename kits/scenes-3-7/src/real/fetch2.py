import json,subprocess,os
from concurrent.futures import ThreadPoolExecutor as T
tex=['castle_brick_02_red','castle_brick_07','stone_wall','rustic_stone_wall']
mods=[]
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
