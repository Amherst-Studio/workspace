"""A copy of today's walkers, from the brief: people near the player wander at random on the half-metre map of sidewalks, stand, sit
and cross. Written from that description, not from the game's code. They do turn aside from someone right in front of them."""
import math
import numpy as np
from sim import *
class Wander(Sim):
    def __init__(s,yard,seeds,**k):
        super().__init__(yard,seeds,**k);M=s.M;s.want=s.h.copy();s.busy_=np.zeros(M);s.over=np.zeros(M,bool);s.rg=np.random.default_rng(seeds[0]+7);g=yard.g;w=yard.walk
        rr,cc=np.nonzero(w&(np.hypot((np.arange(g.h)*.5+g.y0-s.F[0,1])[:,None],np.arange(g.w)*.5+g.x0-s.F[0,0])<s.R-15));k=s.rg.choice(len(rr),M);s.x[:]=cc[k]*.5+.25+g.x0;s.yy[:]=rr[k]*.5+.25+g.y0
        s.on[:]=True;s.stand[:]=False;s.v[:]=1.3;s.pace[:]=1.15+.4*s.rg.random(M);s.h[:]=s.want[:]=s.rg.random(M)*6.28;s.serial[:]=np.arange(M);s.pau[:]=0
        class P:pass
        s.party=[]
        for i in range(M):p=P();p.id=i;s.party.append(p)
        s.mem[:]=0;s.gid[:]=np.arange(M);s.rn[:]=1;s.RE[:]=-1
    def arrive(s):pass
    def second(s):pass
def wander(s):
    g=s.y.g;m=s.M;ok=lambda a,d:s.y.walk[g.cell(s.x+np.cos(a)*d,s.yy+np.sin(a)*d)]&(np.hypot(s.x+np.cos(a)*d-s.F[0,0],s.yy+np.sin(a)*d-s.F[0,1])<s.R)
    s.busy_=np.maximum(s.busy_-DT,0);s.pau=s.busy_.astype(np.float32);st=(s.rg.random(m)<DT/40)&(s.busy_<=0)&~s.over;s.busy_=np.where(st,3+17*s.rg.random(m),s.busy_)
    s.want=np.where((s.rg.random(m)<DT/7)&~s.over,s.want+s.rg.normal(size=m)*.7,s.want);bad=~ok(s.want,.9)&~s.over
    st=g.kind[g.cell(s.x+np.cos(s.want)*1.6,s.yy+np.sin(s.want)*1.6)]==STREET;go=bad&st&(s.rg.random(m)<.03)          # now and then straight over the street
    s.over|=go;s.over&=~(ok(s.h,.0)&ok(s.want,.9)&(s.rg.random(m)<.3));bad&=~s.over;hit=s.over&(s.y.Dw[g.cell(s.x+np.cos(s.want),s.yy+np.sin(s.want))]<.4);s.over&=~hit;bad|=hit
    if bad.any():
        A=s.want[:,None]+np.array([.5,-.5,1,-1,1.6,-1.6,2.3,-2.3,3.14]);G=np.stack([ok(A[:,j],.9) for j in range(9)],1);f=np.where(G,s.rg.random(G.shape)+np.arange(9)*.25,9+s.rg.random(G.shape));s.want=np.where(bad,A[np.arange(m),f.argmin(1)],s.want)
    r=s.raw;fr=r['see']&(r['px']>0)&(r['px']<.8)&(np.abs(r['py'])<.4);s.want=np.where(fr.any(1)&~s.over,s.want+.35,s.want);s.want=wrap(s.want)
    w=np.where(s.busy_>0,0,s.pace);return (w-s.v)/.3,np.clip(6*wrap(s.want-s.h),-3,3),(s.busy_>0).astype(float)
