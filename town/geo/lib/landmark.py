"""One-off buildings. ./run.sh py lib/landmark.py landmarks/<name>.py [more.py]
A file defines NAME and IDS (record ids it builds) and
    def build(b, lod, m, pieces):   b = record (ring etc., with b['roof'] = laser roof or None); draw into Mesh m;
                                    lod 0 near, 1 far; pieces.append((kit name,x,y,z,yaw,sx,sz)) for lod 0 only
Writes out/landmarks/<id>.npz and runs lib/check.py on it. A module may be shared by several ids (towers)."""
import sys,os,json,math
from kit import module,G
from mesh import Mesh,save,load
import check
def run(p):
    k=module(p);R={r['id']:r for r in json.load(open(G+'/records/buildings.json'))};L=json.load(open(G+'/records/roofs.json'));bad=0
    for i in k.IDS:
        b=dict(R[i]);b['roof']=L.get(i);out=[];pieces=[]
        for lod in(0,1):
            m=Mesh(i);q=[];k.build(b,lod,m,q);out.append(m)
            if lod==0:pieces=[[str(a[0]),*map(float,a[1:])] for a in q]
        pieces=[a[:6]+[a[7]] if len(a)==8 else a for a in pieces]   # (name,x,y,z,yaw,sx,sz); a third scale is dropped
        if any(len(a)!=7 for a in pieces):print('PIECES must be (name,x,y,z,yaw,sx,sz)');bad+=1;pieces=[a for a in pieces if len(a)==7]
        for a in pieces:
            if not os.path.exists(f'{G}/out/kit/{a[0]}.npz'):print('NO SUCH KIT PIECE',a[0]);bad+=1
        f=f'{G}/out/landmarks/{i}.npz'
        save(f,out,dict(name=i,kind='landmark',style=k.NAME,ground=0,id=i,origin=b['origin'],scheme=getattr(k,'SCHEME',0),pieces=pieces,seat=getattr(k,'SEAT',{}).get(i),ring=b['ring']))
        me,B,Wn,T=check.check(f);P=load(f)[1][0]['pos'];lo,hi=P.min(0),P.max(0)
        x=[q[0] for q in b['ring']];y=[q[1] for q in b['ring']]
        if lo[0]<min(x)-6 or hi[0]>max(x)+6 or lo[1]<min(y)-6 or hi[1]>max(y)+6:B.append('reaches more than 6 m outside its footprint')
        if b['height'] and abs(hi[2]-b['height'])>max(3,.15*b['height']):Wn.append(f"top is {hi[2]:.1f} m, survey says {b['height']}")
        if T[0]>24000:B.append(f'lod0 {T[0]} triangles, limit 24000')
        if T[-1]>2500:B.append(f'lod1 {T[-1]} triangles, limit 2500')
        bad+=bool(B);print('FAIL' if B else 'ok  ',i,k.NAME,'triangles',T,'pieces',len(pieces),*['| '+s for s in B],*['| note: '+s for s in Wn])
    return bad
if __name__=='__main__':sys.exit(sum(run(p) for p in sys.argv[1:])>0)
