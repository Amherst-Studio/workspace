"""The ground: half-metre map of an area, distances to things, straight-line tests. Map metres: x east, y SOUTH."""
import json,os
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));TOWN=os.path.dirname(HERE)
AREAS=('downtown','umass-core');STEP=.5
OPEN,BUILDING,STREET,ASPHALT,WALK=range(5)
HALF=[2.85,4.3,5,5.9,7]                      # half width of a road by its type

def reach(mask,far):
    """Distance in metres from every cell to the nearest True cell, exact up to `far` metres (then `far`)."""
    n=int(far/STEP)+1;big=float((n+1)**2);a=np.where(mask,0.,big).astype(np.float32)
    for ax in (0,1):
        o=a.copy()
        for k in range(1,n+1):
            s=[slice(None)]*2;t=[slice(None)]*2;s[ax]=slice(k,None);t[ax]=slice(None,-k);s,t=tuple(s),tuple(t)
            np.minimum(o[t],a[s]+k*k,out=o[t]);np.minimum(o[s],a[t]+k*k,out=o[s])
        a=o
    return np.minimum(np.sqrt(a)*STEP,far)

def spread(seed,mask,n):
    a=seed.copy()
    for _ in range(n):
        b=a.copy();b[1:]|=a[:-1];b[:-1]|=a[1:];b[:,1:]|=a[:,:-1];b[:,:-1]|=a[:,1:];a=b&(mask|seed)
    return a
def surfaces(g):
    """(real walks and paths, broad parking lots). Grey asphalt is a path unless it is broad or lies straight beside a street."""
    K=g.kind;asp=K==ASPHALT;far=7.5 if g.area.startswith('umass') else 4.
    inner=reach(~asp,far+.5)>far;lot=(reach(inner,far+1)<=far+.5)&asp
    kerb=spread(K==STREET,asp&~lot,10)&asp
    return (K==WALK)|(asp&~lot&~kerb),lot

class Ground:
    def __init__(self,area):
        z=np.load(f'{TOWN}/map/{area}.npz',allow_pickle=False);self.area=area
        self.kind=z['kind'];self.bld=z['bld'];self.ids=[str(i) for i in z['ids']];self.x0=float(z['x0']);self.y0=float(z['y0'])
        self.h,self.w=self.kind.shape;self.x1=self.x0+self.w*STEP;self.y1=self.y0+self.h*STEP
        self.roads=[(n,t,np.array(p,float).reshape(-1,2)) for n,t,_,p in json.loads(str(z['roads']))]
    def cell(self,x,y):
        c=np.clip(((np.asarray(x)-self.x0)/STEP).astype(np.int64),0,self.w-1);r=np.clip(((np.asarray(y)-self.y0)/STEP).astype(np.int64),0,self.h-1)
        return r,c
    def at(self,x,y):return self.kind[self.cell(x,y)]
    def line(self,a,b,step=.25):
        """Kinds met on the straight line a-b."""
        a,b=np.asarray(a,float),np.asarray(b,float);n=max(2,int(np.hypot(*(b-a))/step)+1);t=np.linspace(0,1,n)[:,None];p=a+(b-a)*t
        return self.at(p[:,0],p[:,1])
    def inside(self,x,y,m=0):return (x>self.x0+m)&(x<self.x1-m)&(y>self.y0+m)&(y<self.y1-m)
