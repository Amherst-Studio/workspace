"""Shared by the batch hadley-center: the helpers of hadley-route9-west with the ground heights of scan/ground-hadley-center.txt."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_hadley_route9_west_common import *

def ground(id_,ring,seat=0.):
    """g(u,v): ground beside the walls, straight from the ground file. ring: the outline in the building frame; seat as in SEAT."""
    p=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'scan','ground-hadley-center.txt');s=open(p).read().split(f'## {id_}\n')[1].split('## ')[0]
    up=float(s.split('raised ')[1].split()[0]);E=[]
    for l in s.splitlines():
        if l.startswith('edge '):
            k=int(l.split()[1]);h=[float(x)+up-seat for x in l.split(': ')[1].split()];E.append((ring[k],ring[(k+1)%len(ring)],h if len(h)>1 else h*2))
    def g(u,v):
        best=(1e9,0)
        for a,b,h in E:
            L=math.dist(a,b) or 1;t=max(0,min(1,((u-a[0])*(b[0]-a[0])+(v-a[1])*(b[1]-a[1]))/L/L));d=math.dist((u,v),(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t))
            if d<best[0]:x=t*(len(h)-1);k=min(int(x),len(h)-2);best=(d,h[k]+(h[k+1]-h[k])*(x-k))
        return best[1]
    return g
