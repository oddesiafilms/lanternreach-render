import json,re,subprocess,os
from concurrent.futures import ThreadPoolExecutor as T
D='/home/claude/lr/real/por/'; d=json.load(open(D+'cand.json')); os.makedirs(D+'img',exist_ok=True)
bad=re.search; L=[]
for o,((t,e,a),(u,w,h)) in d.items():
    if not .62<w/h<.93: continue
    if bad(r'Washington|Jefferson|Adams|Madison|Monroe|Lincoln|Napoleon|Bath|Venus|Magdalen|Christ|Saint|Virgin|Madonna|Family|Couple|Children|Sisters|Landscape$|Buddha|Susanna|Lucretia|Child|Slave|Indian',t): continue
    L.append((o,t,e,a,u))
print(len(L))
def g(x):
    p=f'{D}img/{x[0]}.jpg'
    if not os.path.exists(p) or os.path.getsize(p)<9000: subprocess.run(['curl','-s','--max-time','60','-o',p,f'https://api.nga.gov/iiif/{x[4]}/full/!900,1200/0/default.jpg'])
    return os.path.getsize(p) if os.path.exists(p) else 0
with T(8) as ex: s=list(ex.map(g,L))
json.dump(L,open(D+'list.json','w')); print(sum(k>9000 for k in s))
