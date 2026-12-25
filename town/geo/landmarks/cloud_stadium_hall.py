"""Long low gabled hall with a lean-to on its west side, university farm land, Hadley (toa-10051).

READ (public pages, text only): by its place it belongs to the university's horse and livestock farm on North Maple Street, west of the
 stadium, which is in use. No page found describes this building or says how it is used. The record only says that the land was the
 Commonwealth's.
MEASURED (2015 public laser scan): one gable roof 78 m long, 8.4 m at the ridge, slope one in five, 5.0 m at the eaves; the same slope
 runs on over the lean-to on the west side down to 3.6 m; seven small raised vents along the ridge, about 11 m apart; the ground.
MEASURED (record): the outline. The low building that touches the east side is a record of its own and is not drawn.
INFERRED: a steel-clad riding hall or livestock barn of the usual kind, from its size, slope, place and vents.
INVENTED: cladding, colours, light strips under the eaves, all doors and windows, the rails beside the lean-to, lamps. No signs or names.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_stadium_common import *

NAME='cloud_stadium_hall';IDS=['toa-10051'];A=-5.28
SEAT={'toa-10051':0.}
WL='#b7b3a4';WS='#6d5a4c';TR='#54483f';RF='#7e8584';LT='#cfd3c9';DR='#5f5046';FN='#98938a'
F=.1
def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=ground(IDS[0],R,0.);U=sorted({round(p[0],2) for p in R});V=sorted({round(p[1],2) for p in R});u0,u3=U[0],U[-1];u1=min(U,key=lambda x:abs(x+15));v0,v3=V[0],V[-1];l0,l1=min(V,key=lambda x:abs(x+15.8)),min(V,key=lambda x:abs(x-8.9));e=.3
    r=Body(R,[W_(1.2,8.43,.2045),E_(1.2,8.43,.2045)],slot='roof_seam',color=RF,trim=TR,thick=.2)
    Z=tile(R,[('hall',(u1+e,u3-e,v0+e,v3-e),0,dict(bodies=[r])),('lean',(u0+e,u1+e,l0+e,l1-e),0,dict(bodies=[r]))],('eave',0,dict(open=True,bodies=[r])))
    win=lambda x,z0=1.25,w=1.25,h=1.05:shop(x,w,z0,z0+h,2,1,TR)
    G=lambda s,t:g(*{'N':(t,v3),'S':(t,v0),'W':(u1 if not l0<t<l1 else u0,t),'E':(u3,t)}[s])
    def look(z,nb,L,s,p0,p1):
        n=z['name'];nn=nb['name'] if nb else None;X=along(s,p0);o=[];slide=[]
        if nn not in(None,'eave'):return dict(color=WL,slot='metal_panel',ops=[])
        if n=='hall' and s in 'NS':
            o=[door(X(9.3),F,1.0,2.15,DR,TR)]+[win(X(u)) for u in (-12.6,-9.2,-6.2,6.4,12.4,15.4)]+[shop(X(1.2)+t,1.7,5.75,7.0,2,1,TR) for t in (-2.2,0,2.2)];slide=[(1.2,4.8,4.2)]
        elif n=='hall':
            a_,b_=min(p0[1],p1[1]),max(p0[1],p1[1])
            if s=='E':
                P=[v for v in row(a_+.5,b_-.5,3.7)];o=[win(X(v)) for v in P if not(-28.5<v<-10.5) and min(abs(v-w) for w in (-33.5,6.,28.))>2.6]+[door(X(-7.6),F,1.0,2.15,DR,TR)];slide=[(v,3.6,3.3) for v in (-33.5,6.,28.)]
            else:
                P=row(a_+.6,b_-.6,3.7);mid=(a_+b_)/2;mid=min(P,key=lambda v:abs(v-mid));o=[win(X(v)) for v in P if v!=mid];slide=[(mid,3.3,3.2)]
        elif s=='W':
            P=row(l0+e,l1-e,3.0);o=[W(X(v),1.25,F,F+2.3,door=True,solid=True,frame=TR,leaf=DR,depth=.12,sill=False,head=None) if i%2==0 else win(X(v),1.3,1.0,.9) for i,v in enumerate(P)]
        elif L>4:o=[door(L*.68,F,1.0,2.15,DR,TR),win(L*.3)]
        o=[v for v in o if v['x0']>.15 and v['x1']<L-.15]
        def dress(f,L,o):
            if lod:return
            sl=[(X(t)-w/2-.1,X(t)+w/2+.1) for t,w,_ in slide];fake=o+[dict(x0=x0,x1=x1,z0=-1,z1=4.7) for x0,x1 in sl]
            band(f,fake,1.0,1.06,TR,.045,'metal') if n=='hall' else None
            for t,w,h in slide:
                x=X(t);barn_door(f,x,w,G(s,t)+.06,h,DR,TR,min(1.6,L-x-w/2-.3));pack(f,x,G(s,t)+h+.42)
            if n=='hall' and s in 'EW' and L>8:                      # light strip under the eave
                k=max(1,round((L-.8)/3.7))
                for i in range(k):
                    a=.4+(L-.8)*i/k+.12;q(f,a,a+(L-.8)/k-.24,4.12,4.78,.02,LT,'paint');bx(f,a-.06,a+(L-.8)/k-.18,0,.05,4.79,4.85,TR,'metal','b')
            if s in 'EW':
                for x in ([.25,L-.25]+([L/2+1.9] if L>40 else [])):spout(f,x,color='#77706a')
            if n=='hall' and s in 'NS':
                joints(f,fake+[dict(x0=0,x1=L,z0=0,z1=4.95)],5.5,4.95,5.02,TR);band(f,[],4.98,5.08,TR,.05,'metal')
                bx(f,X(1.2)-2.7,X(1.2)+2.7,0,1.6,G(s,1.2)-.5,G(s,1.2)+.05,PAD,'concrete','bd')
            if n=='hall' and s=='E':meter(f,X(-6.1))
            for v in o:
                if v.get('door') and n!='lean':pack(f,(v['x0']+v['x1'])/2,2.5)
        return dict(color=WL,slot='metal_panel',ops=o,base=(1.0,'metal_panel',WS),extra=dress)
    B=stand(m,Z,lod,-1.2,look,cope=TR,g=g)
    for v in (34.6,23.3,11.9,.5,-10.9,-21.8,-32.5):
        m.box(.7,1.7,v-1.3,v+1.3,8.2,8.72,'metal_panel','#9aa09e','d')
        if not lod:m.box(.5,1.9,v-1.45,v+1.45,8.72,8.8,'metal_panel',RF,'')
    if lod:return
    vents(m,B,((-7.,30.),(9.5,-20.),(-18.,3.)))
    for v0_,v1_ in ((l1+.6,l1+15.),(l0-15.,l0-.6)):                   # paddock rails beside the lean-to
        P=[(u0+1.2,v0_+(v1_-v0_)*i/5) for i in range(6)]
        for u,v in P:z=g(u1,v);m.box(u-.07,u+.07,v-.07,v+.07,z-.7,z+1.35,'wood','#7a7368','d')
        z=(g(u1,v0_)+g(u1,v1_))/2
        for h in (.45,.85,1.22):m.box(u0+1.27,u0+1.31,v0_,v1_,z+h,z+h+.14,'wood','#857d71','')
draw.angle=A
build=turned(draw)
