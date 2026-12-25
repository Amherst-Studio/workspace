import os,sys;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../geo/lib'));import places
import sys,os,json,numpy as np
G=places.GEO;sys.path[:0]=[G+'/lib',places.TOWN+'/tools/lidar']
import scan;from fit import nodes_for;from common import EXT,bbox3857
R={r['id']:r for r in json.load(open(G+'/records/buildings.json'))};M={f[:-4] for f in os.listdir(G+'/out/landmarks')}
def pts(r,sub='extract'):
    ox,oz=r['origin'];x=[a for a,b in r['ring']];y=[b for a,b in r['ring']];A=[]
    for k in nodes_for([bbox3857(r)]):
        f=f'{EXT}/{sub}/{k}.npy'
        if os.path.exists(f):
            a=np.load(f);X=a['x']-ox;Y=oz-a['s'];q=(X>min(x)-5)&(X<max(x)+5)&(Y>min(y)-5)&(Y<max(y)+5);A.append(np.column_stack([X[q],Y[q],a['z'][q],a['c'][q]]))
    if not A:return None
    a=np.concatenate(A);g=a[a[:,3]==2,2]
    if len(a)<200:return None
    g=float(np.median(g)) if len(g)>=10 else float(np.sort(a[:,2])[:max(10,len(a)//50)].mean());a[:,2]-=g;return a[:,:3]
if __name__=='__main__':
    os.makedirs(G+'/scan',exist_ok=True);c=[r for r in R.values() if not r['protected'] and r['id'] not in M and r['kind']!='outbuilding' and r['area']>1100 and ((abs(r['origin'][0]+1065)<900 and abs(r['origin'][1]+49)<900) or (abs(r['origin'][0]+360)<420 and abs(r['origin'][1]-1580)<420))]
    o=[]
    for r in c:
        p=pts(r);f=G+f"/out/shells7/{r['id']}.npz"
        if p is None or not os.path.exists(f):continue
        e,L,N,inn=scan.compare(r,p,np.load(f)['pos0'].reshape(-1,3,3));o.append((e['match'],r['id'],r['name'],round(r['area']),r['height'],r['year'],e,len(p)))
    for v in sorted(o,key=lambda v:v[0])[:26]:print(*v)
    print(len(c),len(o))
