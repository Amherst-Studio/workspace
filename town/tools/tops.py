import os,sys;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../geo/lib'));import places
import json,os,numpy as np,sys
G=places.GEO+'/';F=json.load(open(G+'records/roofs.json'));o=[]
def top(d,i):
    p=np.load(f'{G}out/{d}/{i}.npz')['pos0'].reshape(-1,3);return p[:,2].max()
n=0
for f in os.listdir(G+'out/shells8'):
    i=f[:-4]
    if i not in F or not os.path.exists(f'{G}out/shells7/{i}.npz'):continue
    n+=1;want=max(p['ridge'] for p in F[i]['parts'] if p['area']>=10) if F[i].get('parts') else F[i]['ridge'];a,b=top('shells7',i),top('shells8',i)
    o.append((b-want,a-want,i))
a=np.array([x[:2] for x in o]);print(n,'roofs; lower than the scan by >1 m: old',(a[:,1]<-1).sum(),'new',(a[:,0]<-1).sum());o.sort();print([(round(x,1),round(y,1),i) for x,y,i in o[:12]])
