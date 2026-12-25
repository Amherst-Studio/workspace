"""python3 train.py minutes [start.npy]  ->  out of training: work/net.npy. Three workers walk the network through the simulator and ask the
planner what it would have done at each step; the main process learns from that (handwritten backpropagation and Adam).
Training worlds use seeds from 1,000,000 up; check.py uses small ones."""
import os
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import sys,time,multiprocessing as mp
import numpy as np
from sim import *;from planner import plan;from net import *
WORK=os.environ.get('WORK',HERE+'/work')
def worker(k,q,arr,ver,stop):
    rg=np.random.default_rng(1000+k+int(time.time()));net=Net();n=net.count();seen=-1;Y={};e=0
    while not stop.value:
        a=AREAS[(e+k)%2];post=int(rg.integers(1,4));e+=1
        if (a,post) not in Y:
            if len(Y)>3:Y.pop(next(iter(Y)))
            Y[a,post]=Yard(a,post)
        tight=rg.random()<.45;S=Sim(Y[a,post],[int(rg.integers(1_000_000,2**31))],hour=float(rg.uniform(8,18)),crowd=int(rg.integers(1500,5500)),radius=float(rg.uniform(35,60) if tight else rg.uniform(70,115)));X=[];Z=[];led=rg.random(S.M)<.5
        for t in range(int(rg.integers(250,700))):
            if stop.value:return
            if ver.value!=seen:seen=ver.value;net.load(np.frombuffer(arr,np.float32).copy())
            I=S.wishes();o=net(I);act=[o[:,0]*3,o[:,1]*3,(o[:,2]>0).astype(float)];beta=max(0.,1-seen/12)
            if t%2==0 or beta>0:
                p=plan(S)
                if t%2==0:m=S.move;X.append(I[m].astype(np.float16));Z.append(np.stack([p[0]/3,p[1]/3,p[2]],1)[m].astype(np.float16))
                if beta>0:
                    if t%25==0:led=rg.random(S.M)<beta
                    act=[np.where(led,u,v) for u,v in zip(p,act)]
            S.step(*act)
            if t%30==0:kick=(rg.random(S.M)<.06)&S.move;S.h=np.where(kick,wrap(S.h+rg.normal(size=S.M)*.5),S.h).astype(np.float32);S.v=np.where(kick,S.v*rg.uniform(.3,1.1,S.M),S.v).astype(np.float32)
            if len(X)==40:q.put((np.concatenate(X),np.concatenate(Z)));X=[];Z=[]
def lesson(y,t,w):
    d=y-t;st=t[:,2]>.5;m=np.where(st,.15,1.)*w;g=np.zeros_like(y);n=len(y)
    e=d[:,0];g[:,0]=np.clip(e,-.25,.25)*m*1.;l=np.abs(e)*m;e=d[:,1];g[:,1]=np.clip(e,-.25,.25)*m*3;l=l+np.abs(e)*m*3
    p=1/(1+np.exp(-np.clip(y[:,2],-20,20)));g[:,2]=(p-st)*.25*w;return float(l.mean()),(g/n).astype(np.float32)
if __name__=='__main__':
    T=float(sys.argv[1])*60;os.makedirs(WORK,exist_ok=True);net=Net(1)
    if len(sys.argv)>2:net.load(np.load(sys.argv[2]))
    n=net.count();arr=mp.RawArray('f',n);np.frombuffer(arr,np.float32)[:]=net.flat();ver=mp.Value('i',12 if len(sys.argv)>2 else 0);stop=mp.Value('b',0);q=mp.Queue(12);P=[mp.Process(target=worker,args=(k,q,arr,ver,stop),daemon=True) for k in range(3)];[p.start() for p in P]
    CAP=3_000_000;BX=np.zeros((CAP,SIZES[0]),np.float16);BZ=np.zeros((CAP,3),np.float16);fill=0;at=0;M1=[np.zeros_like(p) for p in net.W+net.b];M2=[np.zeros_like(p) for p in net.W+net.b];avg=net.flat();rg=np.random.default_rng(3);t0=time.time();it=0;tot=0;L=[];last=t0
    while time.time()-t0<T:
        while not q.empty() or fill<60000:
            x,z=q.get();k=len(x);tot+=k
            if at+k>CAP:at=0
            BX[at:at+k]=x;BZ[at:at+k]=z;at+=k;fill=max(fill,at)
        for _ in range(20):
            j=rg.integers(0,fill,2048);x=BX[j].astype(np.float32);z=BZ[j].astype(np.float32);w=.6+1.2*(x[:,32]>.45)+1.0*(np.abs(z[:,1])>.12)+.6*(x[:,11]>.3);l,g=net.grad(x,lambda y:lesson(y,z,w.astype(np.float32)));L.append(l);it+=1
            f=(time.time()-t0)/T;lr=1.2e-3*max(0.,1-f)**1.2*min(1,it/300)+1.5e-5;gn=np.sqrt(sum(float((a*a).sum()) for a in g));c=min(1,1/(gn+1e-9))
            for i,(p,a) in enumerate(zip(net.W+net.b,g)):M1[i]+=.1*(a*c-M1[i]);M2[i]+=.001*(a*a*c*c-M2[i]);p-=lr*(M1[i]/(1-.9**min(it,1000)))/(np.sqrt(M2[i]/(1-.999**min(it,20000)))+1e-8)
        avg+=.004*20/4*(net.flat()-avg) if it>2000 else net.flat()-avg
        if time.time()-last>10:
            last=time.time();np.frombuffer(arr,np.float32)[:]=net.flat() if it<2000 else avg;ver.value+=1;np.save(WORK+'/net.npy',avg)
            if ver.value%6==0:print(round(time.time()-t0),'s it',it,'samples',tot,'loss',round(float(np.mean(L[-2000:])),4),flush=True)
    np.save(WORK+'/net.npy',avg);stop.value=1;time.sleep(1);[p.terminate() for p in P];print('done',it,tot)
