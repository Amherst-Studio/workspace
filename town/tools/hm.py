import os,sys;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../geo/lib'));import places
import sys,json,os,numpy as np;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mkscan import *
G=places.GEO+'/'
s=json.load(open(G+'cloud/houses_samples.json'));ids=[i for v in s['final'].values() for i in v] if isinstance(s['final'],dict) else s['final']
o=[]
for i in ids:
    r=R[i]
    try:
        p=pts(r)
        if p is None:continue
        m=[scan.compare(r,p,np.load(f'{G}out/{d}/{i}.npz')['pos0'].reshape(-1,3,3))[0]['match'] for d in ('shells7','shells8')];o.append((m[1]-m[0],i,*m))
    except Exception as e:print(i,repr(e)[:100])
o.sort();a=np.array([x[2:] for x in o]);print(len(o),'homes, median match before/after',np.median(a,0).round(3),'mean',a.mean(0).round(3));print('worst',[(round(x[0],3),x[1]) for x in o[:4]],'best',[(round(x[0],3),x[1]) for x in o[-3:]])
