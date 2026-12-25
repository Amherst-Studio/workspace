"""python3 practise.py minutes start.npy   ->  work/polished.npy. The network that learned from the planner now learns from its own steps:
proximal policy optimisation, written out by hand. Everybody is rewarded for their own walk: keep the wished pace along the way, do not
touch people, walls or cars, stay off the street, wait when a car comes, turn gently. Seeds from 1,000,000 up, never those of check.py."""
import os
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import sys,time,multiprocessing as mp
import numpy as np
from sim import *;from net import *
WORK=os.environ.get('WORK',HERE+'/work');T=64;GAM,LAM=.97,.92;VS=[SIZES[0],128,96,1]
def reward(s,last):
    r=s.raw;m=s.move;D=s.D2.reshape(s.M,N);G=s.gid.reshape(s.B,N);fr=(G[:,:,None]==G[:,None,:]).reshape(s.M,N);R=np.zeros(s.M)
    lim=np.where(fr,.62,.85);R-=(2.6*(np.clip(lim-D,0,1)/lim)).sum(1)+8.*(D<.47).sum(1)
    px,py,ux,uy=r['px'],r['py'],r['ux'],r['uy'];t=np.clip(-(px*ux+py*uy)/np.maximum(ux*ux+uy*uy,1e-3),0,3.3);md=np.hypot(px+ux*t,py+uy*t);R-=(1.5*np.where(r['see']&~r['fr']&(t>.05),np.clip(.74-md,0,1)/.74*np.clip(1.1-t/3.3,0,1),0)).max(1)      # on a course to bump into someone
    dw=s.y.soft(s.y.Dw,s.x,s.yy)-.25;R-=1.6*np.clip(.45-dw,0,1)/.45+4.*(dw<.24)
    q=s.y.g.cell(s.x,s.yy);k=s.y.g.kind[q];pc=s.y.g.cell(s.RP[np.arange(s.M),s.sp.astype(int),0],s.RP[np.arange(s.M),s.sp.astype(int),1]);R-=3.*((k==STREET)&~s.y.zeb[q])+.16*(s.y.walk[pc]&~s.y.walk[q]&(k!=STREET))
    d0=r['d0'];w=r['w'];al=s.v*(np.cos(s.h)*d0[:,0]+np.sin(s.h)*d0[:,1]);wait=(r['kerb']<1.6)&(s.danger<2.)|r['cross']&(s.danger<.6)&(np.minimum(np.hypot(r['cx'],r['cy']),99)[:,0]<9);stand=w<.05
    R+=np.where(stand|wait,.35-.6*s.v,.35-.42*np.abs(al-w)/np.maximum(w,.6)-.25*np.clip(s.v-w-.1,0,2)-.12*((s.v<.15)&(s.pau<=0)))
    R-=np.where(r['cross']&(s.danger<.8),.4,0)+np.where((r['kerb']<.7)&(s.danger<1.6)&~r['cross'],1.2*np.minimum(s.v,1),0)
    R-=.08*np.minimum(np.abs(r['lat']),2)**2*np.where(s.pau>0,.3,1);tn=s.turn;R-=.05*tn*tn+.3*np.clip(np.abs(tn)-.8,0,3)+.04*(tn-last[0])**2*.5+.02*np.minimum(s.acc,3)**2*.5
    X=s.x[:,None]-s.cp[...,0][s.w];Y=s.yy[:,None]-s.cp[...,1][s.w];c=s.cd[s.w];a=X*c[...,0]+Y*c[...,1];l=np.abs(-X*c[...,1]+Y*c[...,0]);R-=14.*((np.abs(a)<2.7)&(l<1.3)&s.con[s.w]&(s.cv[s.w]>.5)).any(1)
    return (R*.2).astype(np.float32)
def worker(k,q,arr,n,ver,sig,stop):
    rg=np.random.default_rng(5000+k+int(time.time()));net=Net();val=Net(sizes=VS);seen=-1;Y={};e=k
    while not stop.value:
        a=AREAS[e%2];post=int(rg.integers(1,4));e+=1
        if (a,post) not in Y:
            if len(Y)>3:Y.pop(next(iter(Y)))
            Y[a,post]=Yard(a,post)
        tight=rg.random()<.4;S=Sim(Y[a,post],[int(rg.integers(1_000_000,2**31))],hour=float(rg.uniform(8,18)),crowd=int(rg.integers(1800,5000)),radius=float(rg.uniform(35,60) if tight else rg.uniform(70,115)));M=S.M
        for _ in range(int(rg.integers(8,16))):
            if stop.value:return
            if ver.value!=seen:seen=ver.value;v=np.frombuffer(arr,np.float32).copy();net.load(v[:n]);val.load(v[n:])
            O=np.zeros((T+1,M,CH),np.float32);A=np.zeros((T,M,3),np.float32);LP=np.zeros((T,M),np.float32);RW=np.zeros((T,M),np.float32);OK=np.zeros((T+1,M),bool);SR=np.zeros((T+1,M),np.int64);sg=sig.value
            for t in range(T+1):
                I=S.wishes();O[t]=I;OK[t]=S.move;SR[t]=S.serial
                if t==T:break
                o=net(I);z=rg.normal(size=(M,2))*sg;p=1/(1+np.exp(-np.clip(o[:,2],-15,15)));y=rg.random(M)<p;A[t,:,:2]=o[:,:2]+z;A[t,:,2]=y;LP[t]=-.5*(z*z).sum(1)/sg**2+np.log(np.where(y,p,1-p)+1e-8);last=(S.turn.copy(),);S.step(A[t,:,0]*3,A[t,:,1]*3,y.astype(float));RW[t]=reward(S,last)
            V=val(O.reshape(-1,CH)).reshape(T+1,M);cont=OK[1:]&OK[:-1]&(SR[1:]==SR[:-1]);G=np.zeros((T,M),np.float32);g=np.zeros(M,np.float32)
            for t in range(T-1,-1,-1):nx=np.where(cont[t],V[t+1],V[t]);d=RW[t]+GAM*nx-V[t];g=d+GAM*LAM*g*cont[t];G[t]=g
            m=OK[:T];q.put((O[:T][m].astype(np.float16),A[m],LP[m],G[m],(G+V[:T])[m],float(RW[m].mean())))
class Adam:
    def __init__(s,n):s.p=n.W+n.b;s.a=[np.zeros_like(p) for p in s.p];s.b=[np.zeros_like(p) for p in s.p];s.t=0
    def step(s,g,lr,top=.5):
        s.t+=1;n=np.sqrt(sum(float((x*x).sum()) for x in g));c=min(1,top/(n+1e-9))
        for i,(p,x) in enumerate(zip(s.p,g)):x=x*c;s.a[i]+=.1*(x-s.a[i]);s.b[i]+=.001*(x*x-s.b[i]);p-=lr*(s.a[i]/(1-.9**min(s.t,900)))/(np.sqrt(s.b[i]/(1-.999**min(s.t,20000)))+1e-7)
if __name__=='__main__':
    D=float(sys.argv[1])*60;net=Net().load(np.load(sys.argv[2]));val=Net(2,VS)
    if len(sys.argv)>3:val.load(np.load(sys.argv[3]))
    n=net.count();arr=mp.RawArray('f',n+val.count());B=np.frombuffer(arr,np.float32);B[:]=np.concatenate([net.flat(),val.flat()]);ver=mp.Value('i',0);sig=mp.Value('d',.09);stop=mp.Value('b',0);q=mp.Queue(8);P=[mp.Process(target=worker,args=(k,q,arr,n,ver,sig,stop),daemon=True) for k in range(4)];[p.start() for p in P]
    pa,va=Adam(net),Adam(val);rg=np.random.default_rng(9);t0=time.time();it=0;tot=0;H=[];avg=net.flat();best=None
    while time.time()-t0<D:
        X=[q.get()];
        while sum(len(x[0]) for x in X)<24000:X.append(q.get())
        O,A,LP,G,RT=(np.concatenate([x[i] for x in X]) for i in range(5));O=O.astype(np.float32);H.append(np.mean([x[5] for x in X]));it+=1;tot+=len(O);f=(time.time()-t0)/D;sg=sig.value;lr=3e-4*max(.06,1-f);G=np.clip((G-G.mean())/(G.std()+1e-6),-5,5);warm=it<=12 and len(sys.argv)<4;kl=[]
        for ep in range(3):
            o=rg.permutation(len(O))
            for i in range(0,len(o)-1024,3072):
                j=o[i:i+3072];x=O[j];nb=len(j)
                _,g=val.grad(x,lambda y:(0.,((y[:,0]-RT[j])[:,None]/nb).astype(np.float32)));va.step(g,lr*(6 if warm else 3))
                if warm:continue
                a,l0,ad=A[j],LP[j],G[j]
                def dout(y):
                    e=a[:,:2]-y[:,:2];p=1/(1+np.exp(-np.clip(y[:,2],-15,15)));l=-.5*(e*e).sum(1)/sg**2+np.log(np.where(a[:,2]>.5,p,1-p)+1e-8);r=np.exp(np.clip(l-l0,-4,4));use=np.where(ad>0,r<1.2,r>.8);kl.append(float((l0-l).mean()));c=(ad*r*use)[:,None];d=np.zeros_like(y);d[:,:2]=-c*e/sg**2;d[:,2]=-(c[:,0]*(a[:,2]-p));d[:,2]+=.002*y[:,2];return 0.,(d/nb).astype(np.float32)
                _,g=net.grad(x,dout);pa.step(g,lr)
            if kl and np.mean(kl[-8:])>.03:break
        if not warm:avg+=.03*(net.flat()-avg)
        sig.value=.09-.045*f;B[:]=np.concatenate([net.flat(),val.flat()]);ver.value+=1
        if it%25==0:print(round(time.time()-t0),'s it',it,'samples',round(tot/1e6,2),'M reward',round(float(np.mean(H[-25:])),4),'kl',round(float(np.mean(kl or [0])),4),flush=True);np.save(WORK+'/polished.npy',avg);np.save(WORK+'/value.npy',val.flat())
    np.save(WORK+'/polished.npy',avg);np.save(WORK+'/value.npy',val.flat());stop.value=1;time.sleep(.5);[p.terminate() for p in P];print('done')
