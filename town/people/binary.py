"""python3 binary.py: writes what the C# side reads: out/people-<area>.bin and out/people-life.bin. The layout is in INTEGRATE.md."""
import json,struct,sys
import numpy as np
from ground import HERE,AREAS
import life,sim
VERSION=1
TYPES=sorted(life.GROUP);GROUPS=list(life.AGAIN);KINDS=life.KINDS
RULES='need look bend creep gapk tau gain wall wallk slow right brake'.split();LOOKS='late early line kerb'.split()
class Out:
    def __init__(s,magic):s.b=bytearray(magic.encode());s.i(VERSION)
    def i(s,*v):s.b+=struct.pack(f'<{len(v)}i',*map(int,v))
    def f(s,*v):s.b+=struct.pack(f'<{len(v)}f',*v)
    def d(s,*v):s.b+=struct.pack(f'<{len(v)}d',*v)
    def u(s,*v):s.b+=bytes(map(int,v))
    def t(s,v):v=v.encode();s.u(len(v));s.b+=v
    def save(s,p):open(p,'wb').write(s.b);print(p.split('/')[-1],len(s.b))
cm=lambda v:int(round(v*100))
def area(a):
    w=json.load(open(f'{HERE}/out/ways-{a}.json'));p=json.load(open(f'{HERE}/out/places-{a}.json'));g=open(f'{HERE}/out/ground-{a}.bin','rb').read();o=Out('P13A')
    _,W,H,x0,y0,_=struct.unpack('<4siifff',g[:24]);o.i(W,H);o.f(x0,y0);o.i(len(g)-24);o.b+=g[24:]
    o.d(*w['cost']);o.i(len(w['nodes']))
    for q in w['nodes']:o.i(cm(q[0]),cm(q[1]));assert abs(q[0]*100-cm(q[0]))<1e-6
    o.i(len(w['links']))
    for A,B,k,h,m in w['links']:o.i(A,B);o.u(k);o.f(h);o.i(len(m)//2);o.i(*map(cm,m))
    for t in TYPES:
        q=p['types'].get(t,dict(open=[0,0],pull=[0]*8,stay=[0,0]));o.d(*q['open'],*q['pull'],*q['stay'])
    o.i(len(p['places']))
    for t,x,y,n,f,z,_ in p['places']:o.u(TYPES.index(t));o.i(cm(x),cm(y),n);o.d(f,z)
    m=life.MIX['umass' if a.startswith('umass') else 'downtown'];o.i(len(m))
    for k,v in m.items():o.u(KINDS.index(k));o.d(v)
    o.save(f'{HERE}/out/people-{a}.bin')
def rest():
    o=Out('P13L');o.i(len(GROUPS));o.d(*life.AGAIN.values());o.i(len(TYPES))
    for t in TYPES:o.t(t);o.u(GROUPS.index(life.GROUP[t]))
    o.i(len(KINDS))
    for k in KINDS:w=life.WHO[k];o.t(k);o.d(*w['pace'],w['grass'],w['stop'],w['far'],*[w['likes'].get(t,0) for t in TYPES])
    o.i(len(RULES));o.f(*[sim.RULE[k] for k in RULES]);o.i(len(LOOKS));o.f(*[sim.LOOK[k] for k in LOOKS])
    z=np.load(HERE+'/out/mind.npz');s=[int(v) for v in z['sizes']];o.i(len(s),*s)
    for i in range(len(s)-1):o.b+=z[f'w{i}'].astype('<f4').tobytes()+z[f'b{i}'].astype('<f4').tobytes()
    o.save(HERE+'/out/people-life.bin')
if __name__=='__main__':
    for a in AREAS:area(a)
    rest()
