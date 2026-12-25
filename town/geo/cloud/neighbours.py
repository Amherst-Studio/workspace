"""Does a finished model reach into a neighbouring building? Run from town/geo:

    cloud/run.sh py cloud/neighbours.py                    every model in out/landmarks
    cloud/run.sh py cloud/neighbours.py toa-10780 ...      only these
    options: --min 0.05 (m2 that count), --near 90 (metres within which protected buildings are listed for the ids given)

It lays the plan of the near model over the outlines of all other records and, where a neighbour has a finished model too, over that model's plan.
Records keep their origin as [map x, map SOUTH] but their ring as [x, NORTH], so the south value changes its sign. Mixing the two up places
every neighbour on the wrong side; that is the mistake this script was written to end.

Each line: model, neighbour, area over the neighbour's outline, width of the shared patch (how far it reaches in), the height range of the parts that do, their place in the
model's own frame, how much the two OUTLINES already overlap in the records, and the area shared with the neighbour's own finished model.
A shared wall that reaches in 0.1 to 0.3 m is usual between joined buildings. Anything over a PROTECTED building must be put right.
Leaves with 1 when a protected building is touched, else 0.
"""
import argparse,glob,json,math,os,sys
import numpy as np,shapely
from shapely.affinity import translate
from shapely.geometry import Polygon
from shapely.ops import unary_union
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,ROOT+'/lib')
from mesh import load

def place(origin):
    """Origin of a record as (east, north)."""
    return origin[0],-origin[1]

def tris(path):
    meta,lods=load(path);P=lods[0]['pos'].reshape(-1,3,3).astype(float);T=shapely.polygons(P[:,:,:2]);k=shapely.area(T)>1e-4
    return meta,P[k],T[k]

def main():
    ap=argparse.ArgumentParser();ap.add_argument('ids',nargs='*');ap.add_argument('--min',type=float,default=.05);ap.add_argument('--near',type=float,default=90);a=ap.parse_args()
    B=json.load(open(ROOT+'/records/buildings.json'));R={b['id']:b for b in B}
    at={b['id']:place(b['origin']) for b in B};out={b['id']:translate(shapely.make_valid(Polygon(b['ring'])),*at[b['id']]) for b in B}
    size={i:max(math.dist(p,(0,0)) for p in R[i]['ring']) for i in R}
    files={os.path.basename(f)[:-4]:f for f in sorted(glob.glob(ROOT+'/out/landmarks/*.npz'))}
    plans={}
    def plan(i):
        """Model id -> its plan on the map; None without a file."""
        if i not in plans:
            if i not in files:plans[i]=None
            else:
                _,P,T=tris(files[i]);plans[i]=translate(unary_union(list(shapely.buffer(T,.001))),*at[i])
        return plans[i]
    ids=a.ids or list(files);n=bad=done=0
    for i in ids:
        if i not in files:print(f'{i}: no finished model');continue
        meta,P,T=tris(files[i])
        if i not in at:                                          # models without a record keep the origin they were built on
            o=meta.get('origin')
            if not o:print(f'{i}: no record and no origin, not checked');continue
            at[i]=place(o)
        o=at[i];mine=plan(i);own=out.get(i);reach=float(np.abs(P[:,:,:2]).max())*1.5;done+=1;close=[]
        for j,r in out.items():
            if j==i or math.dist(o,at[j])>reach+size[j]+a.near:continue
            prot=R[j].get('protected')
            if prot and a.ids and mine.distance(r)<=a.near:close.append((round(mine.distance(r),1),j,R[j].get('name') or R[j].get('style') or ''))
            area=mine.intersection(r).area
            if area<a.min:continue
            l=translate(r,-o[0],-o[1]);k=shapely.area(shapely.intersection(T,l))>.004;Q=P[k] if k.any() else P
            hit=mine.intersection(r);wide=2*max([shapely.maximum_inscribed_circle(g).length for g in getattr(hit,'geoms',[hit]) if g.area>.004] or [0])
            x0,y0,x1,y1=translate(hit,-o[0],-o[1]).bounds;other=plan(j)
            n+=1;bad+=bool(prot)
            print(f"{i} over {j} {R[j].get('name') or R[j].get('style') or ''}: {area:.2f} m2, {wide:.2f} m wide, z {Q[:,:,2].min():.1f} to {Q[:,:,2].max():.1f}, x {x0:.1f} to {x1:.1f}, y {y0:.1f} to {y1:.1f}"
                  +(f', outlines share {own.intersection(r).area:.2f}' if own is not None else '')+(f', its model shares {mine.intersection(other).area:.2f}' if other is not None else '')+(f'  PROTECTED: {prot}' if prot else ''))
        if a.ids:print(f'{i}: protected within {a.near:.0f} m: '+(', '.join(f'{c[1]} {c[2]} {c[0]} m' for c in sorted(close)) or 'none'))
    print(f'{done} models checked, {n} overlaps, {bad} with a protected building');return 1 if bad else 0
if __name__=='__main__':sys.exit(main())
