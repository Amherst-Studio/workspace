"""Fails when the packed town covers a hand-made building.  usage: geo/run.sh py tools/bespoke_guard.py <folder with fabric.bin> [...]
Two tests: no protected record may be packed unless pack.py lists it in BETTER with a reason; and no packed building may stand
on detailed geometry of the separate hand-made files (schools, campus), whatever the records say about protection."""
import os,sys;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../geo/lib'));import places
import sys,json,struct,zlib,re,os,numpy as np,shapely as s
W=places.TOWN+'/';G=W+'geo';Q=places.GAME+'/Assets/Resources/'
better=set(re.findall(r"^    '((?:toa|ma)-[^']+)': '",open(G+'/engine/pack.py').read(),re.M))
R=json.load(open(G+'/records/buildings.json'));P=[r for r in R if r['protected']]
poly=lambda r:s.Polygon([(r['origin'][0]+a,r['origin'][1]-b) for a,b in r['ring']]).buffer(0)
pg=np.array([poly(r) for r in P]);tree=s.STRtree(pg)
def seq(p):
    b=open(p,'rb').read();q=0
    while q<len(b):n=struct.unpack_from('<i',b,q)[0];f=np.frombuffer(b,'<f4',n//4,q+4).reshape(-1,3);yield f[:len(f)//2].reshape(-1,3,3).mean(1);q+=4+n
hand=np.concatenate(list(seq(Q+'Places.bytes'))[:3]+[a for k,a in enumerate(seq(Q+'College.bytes')) if k!=2])
hp=s.points(hand[:,0],hand[:,2]);bad=0
for d in sys.argv[1:]:
    b=open(d+'/fabric.bin','rb').read();c=struct.unpack_from('<I',b,8)[0];o=12+3*c;ns=b[o];o+=1
    for _ in range(ns):o+=1+b[o]+4
    o+=96;nb,nc,packed,rawn=struct.unpack_from('<IIII',b,o);z=zlib.decompress(b[o+16:o+16+packed],-15);p=0;rings=[]
    for _ in range(nb):
        x,y,n=struct.unpack_from('<ffH',z,p);p+=10;a=np.frombuffer(z,'<f4',2*n,p).reshape(-1,2);p+=8*n;rings.append(s.Polygon(a+[x,y]).buffer(0));p+=1+8*z[p]
    g=np.array(rings);i,j=tree.query(g,'intersects');share=s.area(s.intersection(g[i],pg[j]))/np.minimum(s.area(g[i]),s.area(pg[j]))
    hit=sorted({P[k]['id'] for k in j[share>.5]}-better)
    t=s.STRtree(g);u,v=t.query(hp,'within');n=np.bincount(v,minlength=nb);cover=[(int(n[k]),[round(q) for q in g[k].centroid.coords[0]]) for k in np.nonzero(n>300)[0]]
    print(d,'buildings',nb,'| hand-made buildings covered:',len(hit),hit[:30],'| standing on hand-made meshes:',cover)
    bad+=len(hit)+len(cover)
print('BESPOKE GUARD','FAIL' if bad else 'PASS');sys.exit(1 if bad else 0)
