"""python3 review.py  ->  review/<area>.gif (looping: random walk left, graph with simple rules right)
and review/<area>-trails.png (4 minutes of trails: random walk, rules, network)."""
import os
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import sys,colorsys,multiprocessing as mp
from PIL import Image,ImageDraw,ImageFont
from sim import *;from net import *;from walk0 import Wander,wander
INK=np.array([[150,176,128],[150,98,90],[84,84,92],[166,166,172],[228,223,212]],np.uint8);KIND={k:tuple(int(v*255) for v in colorsys.hsv_to_rgb(h,s,b)) for k,(h,s,b) in dict(student=(.6,.85,.95),shopper=(.93,.75,.9),worker=(.0,0,.12),jogger=(.08,1,1),dog=(.45,1,.55),older=(.76,.6,.75),friends=(.15,.95,.98)).items()}
def base(y,F,half,px):
    g=y.g;r,c=g.cell(F[0]-half,F[1]-half);n=half*4;im=Image.fromarray(INK[g.kind[r:r+n,c:c+n]]).resize((px,px),0);d=ImageDraw.Draw(im);k=px/half/2
    for a,b in y.t.zebra:
        L=np.hypot(*(b-a));e=(b-a)/max(L,1e-6);o=np.array([-e[1],e[0]])*1.1
        for t in np.arange(.4,L-.4,1.3):p=a+e*t;q=a+e*min(t+.6,L);d.polygon([tuple((v-F+half)*k) for v in(p+o,q+o,q-o,p-o)],fill=(235,235,235))
    for p in y.posts:v=(p-F+half)*k;d.ellipse([v[0]-1.5,v[1]-1.5,v[0]+1.5,v[1]+1.5],fill=(60,90,50))
    return im
def shoot(z):
    a,who,F,half,px,t0,frames,long=z;y=Yard(a);S=(Wander if who=='random' else Sim)(y,[7],focus=np.array(F) if F else None,radius=115.);F=S.F[0].copy();B=base(y,F,half,px);k=px/half/2;mv=wander if who=='random' else mover(read()) if who=='network' else rules;T={};out=[];U=lambda x,q:((x-F[0]+half)*k,(q-F[1]+half)*k)
    for t in range(t0+frames*4 if frames else long):
        S.wishes();S.step(*mv(S))
        if t%2==0:
            for i in np.nonzero(S.on)[0]:T.setdefault(int(S.serial[i]),[]).append(U(S.x[i],S.yy[i])+(t,))
        if frames and t>=t0 and (t-t0)%4==0:
            im=B.copy();d=ImageDraw.Draw(im)
            for q in T.values():
                p=[v[:2] for v in q if v[2]>t-150]
                if len(p)>1 and q[-1][2]>t-6:d.line(p,fill=(255,250,170) ,width=1)
            for j in range(NC):
                if S.con[0,j]:
                    c=S.cp[0,j]-F+half;e=S.cd[0,j];o=np.array([-e[1],e[0]]);d.polygon([tuple((c+e*u+o*v)*k) for u,v in((2.2,.9),(2.2,-.9),(-2.2,-.9),(-2.2,.9))],fill=(200,205,215),outline=(30,30,30))
            for i in np.nonzero(S.on)[0]:
                x,q=U(S.x[i],S.yy[i]);col=(230,60,50) if who=='random' else KIND[S.party[i].kind];d.ellipse([x-3,q-3,x+3,q+3],fill=col,outline=(20,20,20));d.line([x,q,x+math.cos(S.h[i])*5.5,q+math.sin(S.h[i])*5.5],fill=(20,20,20))
            out.append(im)
    if frames:return F.tolist(),out
    d=ImageDraw.Draw(B)
    for s,q in T.items():
        p=[v[:2] for v in q]
        if len(p)>1:d.line(p,fill=tuple(int(v*255) for v in colorsys.hsv_to_rgb(s*.618%1,.95,.5+.35*(s%2))),width=2)
    return F.tolist(),[B]
def main(who='rules'):
    font=ImageFont.load_default(size=16);names=dict(random="today's random walk (copy)",rules='graph + simple rules (default)',network='graph + network (option)')
    J=[(a,w,None,h,p,t0,fr,2400) for a in AREAS for w,h,p,t0,fr in(('random',55,440,300,70),(who,55,440,300,70),('random',90,700,0,0),('rules',90,700,0,0),('network',90,700,0,0))]
    with mp.Pool(4) as p:R=p.map(shoot,J,1)
    def row(ims,labels,px):
        im=Image.new('RGB',(px*len(ims)+8*(len(ims)-1),px+26),(250,250,248));d=ImageDraw.Draw(im)
        for j,(q,l) in enumerate(zip(ims,labels)):d.text((j*(px+8)+6,4),names[l],fill=(20,20,20),font=font);im.paste(q,(j*(px+8),26))
        return im
    for i,a in enumerate(AREAS):
        r=[q[1] for q in R[i*5:i*5+5]];fr=[row(z,('random',who),440).quantize(96,dither=0) for z in zip(r[0],r[1])];fr[0].save(f'{HERE}/review/{a}.gif',save_all=True,append_images=fr[1:],duration=130,loop=0,optimize=True);row([q[0] for q in r[2:]],('random','rules','network'),700).save(f'{HERE}/review/{a}-trails.png',optimize=True);print(a,'done')
if __name__=='__main__':main(*sys.argv[1:])
