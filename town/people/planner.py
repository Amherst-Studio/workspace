"""The teacher: for every body it tries 60 or so short futures (turn, then walk at some speed), lets the others go on along their own
ways, and keeps the best. Far too slow and all-seeing for the game; the network learns to do the same from what one body sees."""
import numpy as np
from sim import *
TT=np.array([.4,.9,1.5,2.2,3.,3.8],np.float32)                     # moments looked at, s
AN=np.radians([0,8,-8,18,-18,32,-32,52,-52,80,-80,120,-120]).astype(np.float32);SP=np.array([1.,.72,.42,0.,1.18],np.float32)
W=dict(near=15.,touch=90.,room=1.05,temp=.12,wall=40.,lane=.55,prog=3.4,turn=1.0,dspeed=.55,right=.12,street=70.,car=80.,swing=.8)
def plan(s,k=W):
    r=s.raw;act=np.nonzero(s.move)[0];n=len(act);out=np.zeros(s.M),np.zeros(s.M),np.zeros(s.M)
    if not n:return out
    al=np.arange(s.M);T=len(TT)
    # what everybody (standing people too) is expected to do: first keep going, then bend back to the own way
    c,sn=np.cos(s.h),np.sin(s.h);go=s.v*s.move;w=np.where(s.move,np.where(r['w']<.05,0,np.minimum(s.v+.5,r['w'])),0)
    tx,ty,_,_=0,0,0,0;P=np.zeros((s.M,T,2),np.float32)
    for j,t in enumerate(TT):
        q=s.sp+w*t;p,d,hw,_=s.on_way(al,q);o=s.lane(al,hw)*(.4+.6*np.minimum(t/2,1))+(r['lat']+s.lane(al,r['hw']))*(.6-.6*np.minimum(t/2,1));wx=p[:,0]-d[:,1]*o;wy=p[:,1]+d[:,0]*o;f=min(t/1.6,1)
        P[:,j,0]=np.where(s.move,(s.x+c*go*t)*(1-f)+wx*f,s.x);P[:,j,1]=np.where(s.move,(s.yy+sn*go*t)*(1-f)+wy*f,s.yy)
    hold=s.wait&s.move;P[hold]=np.stack([s.x,s.yy],1)[hold][:,None]
    D=s.D.reshape(s.M,N)[act];K=7;o=np.argpartition(D,K,1)[:,:K];nd=np.take_along_axis(D,o,1);oi=o+(act//N*N)[:,None];Q=P[oi];Q[nd>9]=1e5;fr=(s.gid[oi]==s.gid[act][:,None])
    # own futures
    want=np.arctan2(r['ny'],r['nx'])[act];w0=np.maximum(r['w'][act],0);v=s.v[act];hd=s.h[act]
    A=np.concatenate([np.repeat(AN[None],n,0),want[:,None]],1);A=wrap(np.clip(A+np.where(np.arange(len(AN)+1)<len(AN),want[:,None]*.5,0)[:, :],-2.6,2.6));V=w0[:,None]*SP;na,nv=A.shape[1],len(SP)
    a=np.repeat(A,nv,1);u=np.tile(V,(1,na));C=a.shape[1];tr=np.minimum(np.abs(a)/2.6,1.2)                       # time to turn, during which the body cuts the corner
    X=np.zeros((n,C,T,2),np.float32);t=TT[None,None];ta=.45;dist=u[...,None]*t+(v[:,None,None]-u[...,None])*ta*(1-np.exp(-t/ta));sh=np.clip(tr[...,None]/t*.5,0,1);an=hd[:,None,None]+a[...,None]*(1-sh);X[...,0]=s.x[act][:,None,None]+np.cos(an)*dist;X[...,1]=s.yy[act][:,None,None]+np.sin(an)*dist
    J=np.zeros((n,C),np.float32);tw=np.exp(-TT/2.2)
    # people
    X0=np.stack([s.x[act],s.yy[act]],1)[:,None,None];Q0=np.stack([s.x[oi],s.yy[oi]],2);Q0[nd>9]=1e5
    E=X[:,:,None]-Q[:,None];E=np.concatenate([np.broadcast_to((X0-Q0[:,None])[:,:,:,None],E.shape[:3]+(1,2)),E],3);S0,S1=E[:,:,:,:-1],E[:,:,:,1:];g_=S1-S0;gg=np.maximum(g_[...,0]**2+g_[...,1]**2,1e-6);f_=np.clip(-(S0[...,0]*g_[...,0]+S0[...,1]*g_[...,1])/gg,0,1);cx_=S0[...,0]+g_[...,0]*f_;cy_=S0[...,1]+g_[...,1]*f_;d=np.sqrt(cx_*cx_+cy_*cy_)      # nearest approach within each piece of the future
    away=(E[...,1:,0]*g_[...,0]+E[...,1:,1]*g_[...,1]>0)&(f_<=0);R=np.where(fr,.66,k['room'])[:,None,:,None];pen=np.clip((R-d)/R,0,1);J+=((k['near']*pen*pen+k['touch']*np.clip(np.where(fr,.54,.72)[:,None,:,None]-d,0,1)**2*4)*np.where(away,.35,1)*tw).sum((2,3))
    # walls and streets
    y=s.y;fx,fy=X[...,0].ravel(),X[...,1].ravel();g=y.g;ci=np.clip(((fy-g.y0)*2).astype(np.int32),0,g.h-1)*g.w+np.clip(((fx-g.x0)*2).astype(np.int32),0,g.w-1);dw=(y.Dw.ravel()[ci]-.25).reshape(n,C,T);J+=(k['wall']*(np.clip(.42-dw,0,1)**2*5+(dw<.12)*.4)*tw).sum(2)
    cr=r['cross'][act]|(r['kerb'][act]<5);ds=y.Ds.ravel()[ci].reshape(n,C,T);J+=(k['street']*((ds<.55)&~cr[:,None,None])*np.where(np.abs(r['lat'][act])>2.2,.01,.12)[:,None,None]*tw).sum(2)
    pt=k['prog']*(1+np.minimum(s.stuck[act],6)*.8)
    # the own lane, progress along the way, comfort
    q=np.minimum(s.sp[act][:,None]+w0[:,None]*TT,(s.rn[act]-1)[:,None]);ii=np.repeat(act,T);p,dd,hw,_=s.on_way(ii,q.ravel());o=s.lane(ii,hw)*np.clip((s.rn[ii]-1-q.ravel())/2.5,0,1);G=np.stack([p[:,0]-dd[:,1]*o,p[:,1]+dd[:,0]*o],1).reshape(n,T,2);dd=dd.reshape(n,T,2)
    ex=X-G[:,None];along=(ex*dd[:,None]).sum(3);lat=-ex[...,0]*dd[:,None,:,1]+ex[...,1]*dd[:,None,:,0]
    J+=k['lane']*(np.minimum(lat*lat,4)*tw).sum(2)*.5+pt[:,None]*np.clip(-along[:,:,3]/np.maximum(w0,.5)[:,None],-.03,2.)+pt[:,None]*.5*np.clip(-along[:,:,5]/np.maximum(w0,.5)[:,None],-.03,3.)
    turn=2.6*a;J+=.9*(u<.1)*np.minimum(s.stuck[act]+.5,3)[:,None]+k['turn']*(1-np.cos(a))+k['dspeed']*np.abs(u-v[:,None])/np.maximum(w0,.7)[:,None]+k['right']*(a<-.05)+k['swing']*np.minimum(np.abs(turn-s.turn[act][:,None])/3,1.)**2
    # cars
    danger=s.danger[act];wait=(r['kerb'][act]<1.5)&(danger<2.4);slow=(r['kerb'][act]<3.5)&(danger<2.4)
    b=J.argmin(1);m=np.arange(n);js=np.partition(J,1,1);aa=a[m,b];uu=u[m,b]
    # blend the best few so that the lesson is smooth
    pw=np.exp(-(J-J.min(1,keepdims=True))/k['temp']);pw*=np.sign(a)*np.sign(aa)[:,None]>-.5;pw*=(u>.05)|(uu<.05)[:,None];pw/=pw.sum(1,keepdims=True);aa=(pw*a).sum(1);uu=(pw*u).sum(1)
    uu=np.where(slow,np.minimum(uu,np.maximum(.35,(r['kerb'][act]-.9)*.8)),uu);out[0][act]=np.clip((uu-v)/.4,-3.5,1.8);out[1][act]=np.clip(2.6*aa,-3,3);out[2][act]=(wait|(r['w'][act]<.02)|((uu<.08)&(v<.25))).astype(float);return out
