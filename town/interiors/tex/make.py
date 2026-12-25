"""The five surface textures the interiors add to town/geo/tex, in the same form: <slot>.png (grey, mean .5, overlays on the
face colour) and <slot>_detail.png (R albedo, G normal Y, B smoothness, A normal X).  ../geo/run.sh py ../interiors/tex/make.py (from town/geo)"""
import os,sys,json,numpy as np
H=os.path.dirname(os.path.abspath(__file__));G=os.path.join(H,'..','..','geo','tex');sys.path.insert(0,G)
import make as K
from make import Tile,ramp,near,widths,pieces,N
from PIL import Image
def grain():                                                        # furniture wood: long grain, no joints
    t=Tile('grain',1.2);a=t.noise(.35,.004);b=t.noise(.12,.0012);w=t.noise(.5,.03);c=np.sin((t.V*2*np.pi/ .05)+1.6*w)
    g=.5+.034*a+.03*b+.022*c+.012*t.noise(.2);return t,g,.0002*b,.5+.06*a
def boards():                                                       # narrow strip floor, worn down the middle of nothing in particular
    t=Tile('boards',2.4);n=30;p=t.S/n;k=np.floor(t.V/p).astype(int)%n;f=t.V%p;g=np.full((N,N),.5);j=np.zeros((N,N))
    for c in range(n):
        m=k==c;W=widths(t.rng,t.S,.5,1.3);i,a,b=pieces(t.U[m],t.S,W,t.rng.uniform(0,t.S));g[m]+=t.rng.normal(0,.045,len(W))[i];j[m]=t.cover(np.minimum(a,b),.0012)
    e=np.minimum(f,p-f);s=t.cover(e,.0013);fine=t.noise(.09,.0012);wear=t.noise(.28)
    g+=.028*fine+.02*t.noise(.4,.006)+.018*wear-.27*np.maximum(s,j)-.05*ramp(-e,-.006,0);return t,g,-.0018*np.maximum(s,j)+.0001*fine,.5+.07*wear-.2*s
def tile():                                                         # 8 x 8 square tiles on 1.2 m; scale the uv for other sizes
    t=Tile('tile',1.2);p=.15;d=np.minimum(np.abs(near(t.U,p)),np.abs(near(t.V,p)));i=np.floor(t.U/p).astype(int)%8;j=np.floor(t.V/p).astype(int)%8
    tone=t.rng.normal(0,.022,(8,8))[j,i];gr=t.cover(d,.0022);g=.52+tone+.01*t.noise(.03)-.2*gr*(1+.25*t.noise(.1))-.03*ramp(-d,-.012,-.002)
    tilt=(t.rng.normal(0,.0006,(8,8))[j,i]*((t.U%p)/p)+t.rng.normal(0,.0006,(8,8))[j,i]*((t.V%p)/p));return t,g,-.0016*gr+tilt,.62-.4*gr
def tin():                                                          # pressed metal ceiling, panels of .6 m
    t=Tile('tin',1.2);p=.6;x,y=near(t.U+p/2,p),near(t.V+p/2,p);r=np.hypot(x,y);e=p/2-np.maximum(abs(x),abs(y));q=near(t.U,.1);w=near(t.V,.1)
    h=.012*ramp(e,.0,.03)-.010*ramp(e,.045,.07)+.008*np.exp(-((r-.13)/.016)**2)+.012*np.exp(-(r/.05)**2)+.005*np.exp(-((r-.19-.02*np.cos(8*np.arctan2(y,x)))/.012)**2)+.003*np.exp(-((q*q+w*w)/.0003))*(e<.06)
    gy,gx=np.gradient(h,t.px);g=.5-.16*np.clip(gy*1.0+gx*.4,-1,1)-.1*t.cover(e,.002)+.012*t.noise(.12);return t,g,h,.5+.05*t.noise(.2)
def weave():                                                        # cloth and carpet
    t=Tile('weave',.6);p=.6/128;a=np.sin(2*np.pi*t.U/p);b=np.sin(2*np.pi*t.V/p);o=((np.floor(t.U/p*1)+np.floor(t.V/p*1))%2)*2-1
    g=.5+.05*o*(abs(a)-abs(b))+.03*t.noise(.006)+.025*t.noise(.06);return t,g,.0007*o*(abs(a)-abs(b)),.2+.0*g
if __name__=='__main__':
    K.HERE=H;S={}
    for f in (grain,boards,tile,tin,weave):
        t,g,h,s=f();g=g-g.mean()+.5
        Image.fromarray(np.uint8(np.clip(g,0,1)*255+.5)).save(f'{H}/{f.__name__}.png');d=K.detail(t,g,h,s)
        (d if isinstance(d,Image.Image) else Image.fromarray(np.asarray(d))).save(f'{H}/{f.__name__}_detail.png');S[f.__name__]=t.S
    json.dump(S,open(H+'/scale.json','w'),indent=1);print(S)
