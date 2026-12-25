import os,sys;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../geo/lib'));import places
import sys,os,json,numpy as np,laspy,time
W=places.TOWN+'/';sys.path.insert(0,W+'tools/lidar')
from common import *
src=f'{EXT}/{PROJECT}/ept-data';out=f'{EXT}/extract-bespoke';os.makedirs(out,exist_ok=True)
nodes=json.load(open(W+'/nodes.json'));e=json.load(open(f'{EXT}/{PROJECT}/ept.json'))
M={f[:-4] for f in os.listdir(G+'/out/landmarks') if f.endswith('.npz')}|{'toa-10192','toa-10509','toa-10646'}
B=[b for b in json.load(open(G+'/records/buildings.json')) if b['id'] in M and b['protected']]
box=np.array([bbox3857(b) for b in B]);p,n=int(sys.argv[1]),int(sys.argv[2])
want=[]
for k in sorted(nodes):
    if int(k.split('-')[0])<7:continue
    x,y,_,w=node_box(e,k)
    if ((box[:,0]<x+w)&(box[:,2]>x)&(box[:,1]<y+w)&(box[:,3]>y)).any():want.append(k)
miss=0;done=0
for k in want[p::n]:
    if os.path.exists(f'{out}/{k}.npy'):continue
    f=f'{src}/{k}.laz'
    if not os.path.exists(f):miss+=1;continue
    l=laspy.read(f,laz_backend=laspy.LazBackend.Lazrs);x,y=np.asarray(l.x),np.asarray(l.y);q=np.zeros(len(x),bool)
    for a,b,c,d in box:q|=(x>a)&(x<c)&(y>b)&(y<d)
    lon,lat=FROM3857.transform(x[q],y[q]);cls=np.asarray(l.classification)[q]
    a=np.empty(int(q.sum()),dtype=[('x','f4'),('s','f4'),('z','f4'),('c','u1'),('last','u1')])
    a['x'],a['s'],a['z'],a['c'],a['last']=(lon+72.515)*82350,(42.39-lat)*111090,np.asarray(l.z)[q],cls,1
    np.save(f'{out}/{k}.npy',a[~np.isin(cls,(7,18))]);done+=1
print('nodes',len(want[p::n]),'read',done,'not on the drive',miss)
