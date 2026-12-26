"""Motel on Route 9, Hadley (ma-113990_901591) and its drive-in canopy (ma-113964_901637): a long two-storey 1966 motor lodge with a taller 1990s wing across its north end.
Every main feature with its source: records/facts/route9-motel.json. In short:

MEASURED (2015 public laser scan): the long wing's shallow gable, ridge 7.3 m and eaves 5.5 m, with the recess on its west
 side; the north wing's flat roof at 11.7 m behind a sloping screen from 12.0 to 13.7 m that turns every corner; two stair
 and lift tops at 13.6 and 12.4 m; the one-storey lobby at 5.2 m with the same screen to 6.9 m; the low links; two roof
 units; the drive-in canopy on the north side, 10.5 m square, eaves 6.3 m, rim 8.0 m, flat and sunk to 6.2 m in the middle.
SEEN (captioned newspaper pictures of 2021, looked at, not copied): pinkish-tan brick on north wing, lobby and canopy;
 recessed panels between flat piers with tall dark windows in them; ribbed dark metal on all sloping roofs; the canopy on
 heavy square brick posts and the black door hood under it; the long wing's open balconies, eight bays in the north half, with white
 rails, glass doors, a lamp and plum-coloured walls between them; dark red brick in the middle part.
SEEN (state aerials 2021 and 2023): white roofs on the long wing, the north wing and the lobby.
SEEN (picture in a blog article of September 2024, looked at, not copied), from the pool, which lies west of the south half beside the
 recess: seven balcony bays with pale, closely set rails and green-glazed doors; dark red brick on the end wall and in the recess; a
 blank brick front there with a dark window among plum boards at its right; chimney, round roof fans, pale roof edge.
INFERRED: the same balconies on the west side of the north half and the east side of the south half; the ground floor behind the pool's
 fence; windows of the west and south walls; room depth of the balconies.
GUESSED: the south end and the small west door canopy's look. No sign: the name on the pictures is no longer in use.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_downtown_route9_common import *

NAME='cloud_downtown_route9_motel';IDS=['ma-113990_901591','ma-113964_901637'];A=34.15
SEAT={'ma-113990_901591':-1.24}   # the model keeps the heights of the scan; the game ground here is that much lower
PINK='#b98a72';PIER='#bd8f77';PLUM='#8a666a';DARKB='#75443b';STU2=PINK;MAN='#565a5c';RF='#dcdddb';TR='#4a4744';FR='#38393a';UNIT='#a39d90';RAIL='#dfe1e1'
G0={0:[-.31,-.08,-.09],1:[-.09,-.08,-.07,-.01,.14,.35,.63,.53,.6,.57,.22],2:[.22,.38],3:[.38,.51],4:[.51,-.49],5:[-.49,-.36,-.14,-.02,.04],6:[.04,-.43],7:[-.43,-.56],
 8:[-.56,-1.03,-1.12,-1.12,-1.11,-1.07,-1.19,-1.2],9:[-1.2,-1.14],10:[-1.14,-1.12],11:[-1.12,-1.15],12:[-1.15,-1.2],13:[-1.2,-1.16],14:[-1.16,-1.18],15:[-1.18,-1.25],
 16:[-1.25,-1.15,-1.22,-1.19,-1.23,-1.24,-1.35],17:[-1.35,-1.28,-1.31,-1.35,-1.31],18:[-1.31,-1.24,-1.22,-1.23,-1.23,-1.2,-1.16,-1.13,-1.14,-1.16,-1.19,-1.18,-1.16,-1.18,-1.16,-1.17,-1.04],
 19:[-1.04,-1.03],20:[-1.03,-.28],21:[-.28,-.31]}
FN=(1.75,4.95,8.15);FW=(.22,2.85);FL=1.22        # floors of the north wing, the long wing and the lobby
CR=3.07                                          # ridge of the long wing

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=slope(R,G0,-1.24);k=dict(color=MAN,trim=TR,thick=.24,slot='roof_seam');far=60
    def P(ax,at_,r,z=12.0):return slope_(ax,at_,z,r)
    cap=(0,0,13.7);N=P('v',44.68,-.95);E=P('u',7.75,-1.0)
    # the screen: one hipped block for every step of the outline, all with the same slope
    B1=Body((-32.72,8.5,35.16,45.33),[P('u',-32.5,1.0),N,E,P('v',35.9,1.05),cap],**k)
    B2=Body((-30.86,8.5,29.25,45.33),[P('u',-30.6,1.05),N,E,P('v',30.2,1.05),cap],**k)
    B3=Body((-28.7,-24.6,27.1,45.33),[P('u',-28.0,1.05),N,P('v',28.05,1.05),cap],**k)
    B4=Body((5.6,8.5,30.7,45.33),[E,N,P('v',31.3,1.05),cap],**k)
    led=[Body(q_,[(0,0,12.0)],color=MAN,trim=TR,thick=.24) for q_ in ((-32.72,8.5,35.0,45.33),(-30.86,-24.6,29.25,45.33),(-28.7,-24.6,27.1,45.33),(5.6,8.5,30.7,45.33))]
    scr=[B1,B2,B3,B4,*led]
    k2=dict(k,thick=.22);c2=(0,0,6.95)
    LB=Body((8.3,18.55,30.2,45.3),[slope_('u',17.6,5.4,-1.0),slope_('v',44.95,5.4,-1.05),slope_('v',30.9,5.4,1.0),c2],**k2);LL=Body((8.3,18.55,30.2,45.3),[(0,0,5.36)],**k2)
    k3=dict(color=RF,trim=TR,thick=.26,slot='roof_membrane')
    wing=[Body((-8.15-.3,14.29+.3,v0,v1),[slope_('u',CR,7.28,.16),slope_('u',CR,7.28,-.16)],**k3) for v0,v1 in ((-61.68,-28.18),(-14.11,23.32))]
    rec=Body([(.63,-28.6),(14.59,-28.6),(14.59,-13.7),(.63,-13.7),(.63,-17.95),(-3.36,-17.95),(-3.36,-25.34),(.63,-25.34)],[slope_('u',2.8,6.2,.16),slope_('u',CR,7.28,-.16)],**dict(k3,trim='#cfcfca'))   # beside the recess
    link=Body((-1.36,10.13+.25,23.2,25.6),[slope_('u',4.4,6.35,.185),slope_('u',4.4,6.35,-.165)],**k3)
    F=lambda n,a,d,h:(n,a,d,dict(par=h,decks=('roof_membrane',RF),inner=PINK))
    I=[(-30.75,42.72),(-30.75,37.7),(-28.3,37.7),(-28.3,32.45),(-25.75,32.45),(-25.75,30.0),(-24.7,30.0),(-24.7,27.75),(1.2,27.75),(1.2,30.95),(5.6,30.95),(5.65,30.95),(5.65,42.72)]
    def cut(L,*holes):                                       # keep only the rim of the hipped blocks, in simple pieces
        O=[]
        for q_ in L:
            for g_ in parts(q_.poly.difference(shp.union_all(holes))):O.append(Body(g_,q_.planes,q_.slot,q_.color,q_.trim,q_.thick))
        return O
    scr=cut(scr,Polygon(I).buffer(-.06,join_style=2),box(1.2,25,5.55,30.9),box(-24.64,26,5.55,30));lob=cut((LB,LL),box(8,32.96,15.49,43.04))
    Z=tile(R,[F('stair',(1.2,5.6,28.3,30.95),13.55,.08),F('lift',(.6,6.2,25.6,28.3),12.35,.08),F('edge',(-24.7,.6,27.0,27.75),12.1,0),F('deck',I,11.72,0),
        F('pocket',(-31,-28.5,27,29.45),4.95,.08),('scr',[(-33,46),(-33,29.45),(-28.5,29.45),(-28.5,27),(-24.7,27),(-24.7,30.95),(8.3,30.95),(8.3,46)],0,dict(bodies=scr)),
        F('ldeck',(8.3,15.55,32.9,43.1),5.18,0),('lobby',(8.3,19,30.37,46),0,dict(bodies=lob)),F('mid',(5.6,10.2,25.6,30.96),6.12,.1),('link',(-1.2,10.2,23.2,25.6),0,dict(bodies=[link])),
        ('rec',(-4,15,-28.48,-13.81),0,dict(bodies=[rec])),F('conn',(-10.2,-1.2,23.2,27.4),4.95,.08)],('wing',0,dict(bodies=wing)))
    room=lambda x,z,w=2.2:W(x,w,z+.72,z+2.15,bars=(1,0),frame=FR,depth=.12,sill=False,head=None)
    def look(z,nb,L,s,p0,p1):
        n=z['name'];o=[];out=nb is None
        if n in('stair','lift'):return dict(color=PINK,slot='brick',ops=[W(L/2,1.0,FN[2]+1,FN[2]+2.1,bars=(0,1),frame=FR,depth=.1)] if n=='lift' and s=='S' else [])
        if n in('deck','ldeck'):return dict(color='#a9aaa8',slot='roof_membrane')
        if n in('scr','edge','pocket'):
            if nb is not None and nb['name'] in('deck','stair','lift','edge','mid') and n!='edge':return dict(color='#7a746b',slot='roof_membrane') if nb['name']=='deck' else dict(color=PINK,slot='brick')
            tall=lambda x,f_,w=1.0:W(x,w,f_+.25,f_+2.25,bars=(1,0) if w>1.2 else (0,0),frame=FR,depth=.16,sill=False,head=None)
            P=[]
            if L>5:
                k_=max(1,round(L/4.5));w=L/k_
                if s=='N' and out:                           # rooms mirrored in pairs: the windows sit beside every other pier
                    for i in range(k_):
                        u=p0[0]-w*(i+.5)
                        P.append(i*w)
                        x=w*(i+.5)+(.75 if i%2 else -.75)
                        for j,f_ in enumerate(FN):
                            if -1<u<4 and j==0:o.append(W(p0[0]-1.35,3.4,FN[0]-.4,FN[0]+2.2,door=True,frame=FR,leaf='#26282a',depth=.3)) if not any(v.get('door') for v in o) else 0
                            else:o.append(tall(x,f_,1.7))
                    P.append(L)
                elif s=='E':o=[tall(L/2+t_*1.6,f_) for t_ in (-1,1) for f_ in FN[(1 if nb is not None else 0):]]
                else:
                    for i in range(k_):
                        for j,f_ in enumerate(FN):
                            if (nb is not None or n=='pocket') and j==0 or n=='pocket':continue
                            o.append(tall(w*(i+.5),f_,1.7 if s=='S' and i%2==0 else 1.0))
            elif L>2.6 and n!='pocket' and s in 'EW' and out:o=[tall(L/2,f_) for f_ in FN]
            if s=='W' and out and abs(p0[1]-35.16)<.1:
                o=[W(1.0,1.15,FN[0]+.02,FN[0]+2.25,door=True,frame=FR,leaf='#2f3133',depth=.16)]+[tall(3.4,f_) for f_ in FN]
            def dress(f,L,o):
                if lod or not out:return
                for i,x in enumerate(P):                     # flat piers and the band over the recessed panels
                    x0,x1=max(f.ends[0]+.002,x-.55-(.0 if 0<x<L-.1 else .5)),min(f.ends[1]-.002,x+.55+(.0 if 0<x<L-.1 else .5))
                    bx(f,x0,x1,0,.13,-.6,11.05,PIER,'brick','bdu')
                if P:bx(f,f.ends[0]+.002,f.ends[1]-.002,0,.13,11.05,11.74,PIER,'brick','bu')
                for v in o:
                    if v.get('door') and s=='W':lamp(f,v['x1']+.4,v['z0']+1.95)
            return dict(color=PINK,slot='brick',ops=o,extra=dress)
        if n=='lobby':
            if not out:return dict(color=TAR,slot='roof_membrane')
            tl=lambda x,w:W(x,w,FL+.3,FL+2.45,bars=(1,0) if w>1.3 else (0,0),frame=FR,depth=.2,sill=False,head=None)
            o={'N':[tl(L*.3,2.4),tl(L*.72,1.3)],'E':[tl(L*.33,1.5),tl(L*.7,1.5)],'S':[tl(L*.3,1.2),tl(L*.7,1.2)]}.get(s,[]) if L>5 else []
            return dict(color=PINK,slot='brick',ops=o)
        if n in('mid','link','conn'):
            if not out:return dict(color=PINK,slot='brick')
            zf=1.3 if n=='conn' else .5
            o=[W(x,1.5,zf+1.0,zf+2.4,bars=(1,0),frame=FR,depth=.12) for x in bays(L,max(1,round(L/3.2)),.3)] if L>2.2 else []
            if n=='mid' and s=='E':o=[W(1.6,1.5,1.0,3.2,door=True,frame=FR,leaf='#2f3133',depth=.16)]
            return dict(color=PINK,slot='brick',ops=o,base=None,extra=lambda f,L,o:None if lod else [lamp(f,v['x1']+.3,v['z0']+1.9) for v in o if v.get('door')])
        # the long wing: open balconies between plum cross walls; the middle part and the ends are dark red brick
        if not out:return dict(color=DARKB,slot='brick')
        k_=0;bal=n=='wing' and s in 'EW' and L>20
        if bal:
            k_=round(L/4.5);w=L/k_
            for i in range(k_):
                for f_ in FW:o.append(W(w*(i+.5),w-.24,f_,f_+2.36,door=f_<1,bars=(3,0),frame='#c9cccb',glass='#7c9196',depth=1.35,sill=False,head=None))
        elif n=='rec' and s=='W' and L>5:pass                 # blank brick towards the pool
        elif n=='rec' and s=='W' and p0[1]<-24 and L>2.5:o=[W(1.15,1.9,f_+.75,f_+2.15,bars=(1,1),frame=FR,depth=.12,sill=False,head=None) for f_ in FW]
        elif n=='rec' and L>5:o=[W(x,1.5,f_+.8,f_+2.1,bars=(1,0),frame=FR,depth=.12) for x in bays(L,max(1,round(L/3.8)),.4) for f_ in FW]
        elif s=='S' and L>12:
            c=CR-p0[0];o=[W(c,1.7,FW[0],FW[0]+2.2,door=True,frame=FR,leaf='#2f3133',depth=.2),W(c,1.7,FW[1]+.6,FW[1]+2.2,bars=(1,1),frame=FR,depth=.16)]
        def side_(f,L,o):
            if lod:return
            if n=='rec' and s=='W':
                if L>5:                                     # downpipe and a small round lamp under the eaves
                    f.tube((.35,-.07,-.3),(.35,-.07,5.0),.045,n=6,slot='metal',color='#6b4a44',caps=False);f.tube((2.0,0,4.75),(2.0,-.16,4.68),.1,n=8,slot='lit_glass',color='#e9e2c4')
                elif o:                                     # plum boards round the window
                    a,e=o[0]['x0'],o[0]['x1'];H=[(FW[0]-.02,FW[0]+.75),(FW[0]+2.15,FW[1]+.75),(FW[1]+2.15,5.35)];q(f,e,L,H[0][0],5.35,.012,PLUM,'board_batten');q(f,f.ends[0],a,H[0][0],5.35,.012,PLUM,'board_batten');[q(f,a,e,z0,z1,.012,PLUM,'board_batten') for z0,z1 in H]
            for v in o:
                if not bal:
                    if v.get('door'):lamp(f,v['x1']+.38,2.15)
                    continue
                a,e,z=v['x0'],v['x1'],v['z0'];c=(a+e)/2
                q(f,c,e,z,v['z1'],-1.22,PLUM,'board_batten')
                if z<1:                                     # patio doors: the ground is level with the floor here
                    q(f,a,c,z,v['z1'],-1.22,'#7c9196','glass')
                    for x_ in (a+.05,(a+c)/2,c-.05):q(f,x_-.04,x_+.04,z,v['z1'],-1.2,'#c9cccb','metal')
                for x_,d_ in ((a+.012,(-1.25,-.012)),(e-.012,(-.012,-1.25))):f.poly([(x_,-d_[0],z),(x_,-d_[1],z),(x_,-d_[1],v['z1']),(x_,-d_[0],v['z1'])],'stucco',shade(PLUM,.94))
                bx(f,c+.35,c+.5,-1.22,-1.1,z+1.55,z+1.85,'#3a3230','metal','b')   # the solid half with its lamp
                if z>1:
                    for h in (.08,.92):bx(f,a,e,-.1,-.05,z+h,z+h+.05,RAIL,'metal','lrb')
                    for i in range(17):
                        x=a+.03+(e-a-.06)*i/16;bx(f,x-.012,x+.012,-.09,-.06,z+.13,z+.92,RAIL,'metal','bdu')
            if bal:
                for i in range(2,k_,3):f.tube((w*i,-.07,.05),(w*i,-.07,5.2),.05,n=6,slot='metal',color=shade(PLUM,.9),caps=False)
        return dict(color=PLUM if bal else DARKB,slot='stucco' if bal else 'brick',ops=o,extra=side_)
    B=stand(m,Z,lod,-.9,look,cope='#5a5653',g=g)
    if not lod:                                              # black hood over the doors, pavement to the canopy (which has a record of its own)
        m.box(-1.3,4.0,45.3,47.6,4.25,4.75,'metal','#232426','')
        m.box(-2.3,8.9,45.4,47.6,-.5,1.42,'concrete','#a9a498','d')
    m.box(-33.0,-30.65,33.55,35.14,5.18,5.42,'wood',TR,'');m.box(-32.95,-32.75,33.6,33.8,-.3,5.18,'wood',TR,'du')
    for a in ((11.9,13.7,34.9,36.7,6.25),(12.6,14.2,39.9,42.0,6.1)):
        if lod:m.box(*a[:4],5.18,a[4],'metal_panel','#8f9593','d')
        else:plant(m,(a[0]+a[1])/2,(a[2]+a[3])/2,5.18,a[1]-a[0],a[3]-a[2],a[4]-5.18)
    if lod:return
    m.box(-32.9,-30.65,33.6,35.1,-.3,FN[0]-.02,'concrete','#a9a498','d')
    for u,v in ((-20,36),(-8,38),(-14,33),(-2,35)):m.tube((u,v,11.7),(u,v,12.25),.18,n=8,slot='metal',color=METAL)
    vents(m,B,[(CR+(1.6 if i%2 else -1.6),-57+i*7.4) for i in range(11) if i not in(4,5)],.35)
    stack(m,5.4,-24.35,5.6,7.7,1.05,.8,lod,color='#7d4a3e',pots=0)               # chimney and round roof fans, where the scan has them
    for u,v in ((2.3,-50.2),(2.1,-38.3),(2.0,-3.6),(2.1,8.3),(5.5,-17.0)):
        z=height(B,u,v)
        for r0,r1,h0,h1,c in ((.17,.17,-.1,.3,METAL),(.36,.36,.3,.42,'#a9adae'),(.3,.3,.42,.66,'#8f9496'),(.36,.12,.66,.82,'#b4b8b8')):m.tube((u,v,z+h0),(u,v,z+h1),r0,r1,n=10,slot='metal',color=c)
draw.angle=A

CU,CV,CZ=3.63,52.54,1.35                                     # the canopy's own record in the motel's frame, and the ground there
def canopy(m,b,lod,pieces):
    """The drive-in canopy: brick posts and beams, a hipped ribbed roof round a sunken flat middle."""
    c0,c1,d0,d1=-1.95-CU,8.55-CU,47.95-CV,58.45-CV;z0,z1=6.3-CZ,8.0-CZ;r_=2.3;e_=.12;zb,zm=5.0-CZ,6.2-CZ
    for u in (c0,c1-1.25):
        for v in (d0,d1-1.25):m.box(u,u+1.25,v,v+1.25,-1.2,zb,'brick',PIER,'du')
    m.box(c0,c1,d0,d1,zb,z0,'brick',PIER,'du')
    m.poly([(c0,d1,zb),(c1,d1,zb),(c1,d0,zb),(c0,d0,zb)],'stucco','#cfc8bd')
    O=[(c0-e_,d0-e_),(c1+e_,d0-e_),(c1+e_,d1+e_),(c0-e_,d1+e_)];N_=[(c0+r_,d0+r_),(c1-r_,d0+r_),(c1-r_,d1-r_),(c0+r_,d1-r_)]
    for i in range(4):
        a,b_,c,d=O[i],O[(i+1)%4],N_[(i+1)%4],N_[i]
        m.poly([(*a,z0),(*b_,z0),(*c,z1),(*d,z1)],'roof_seam',MAN);m.poly([(*b_,z0-.18),(*b_,z0),(*a,z0),(*a,z0-.18)][::-1],'metal',TR)
    if lod:m.poly([(*p,z1) for p in N_],'roof_membrane',RF);return
    w=.75;I=[(c0+r_+w,d0+r_+w),(c1-r_-w,d0+r_+w),(c1-r_-w,d1-r_-w),(c0+r_+w,d1-r_-w)]      # level rim, then the sunken middle
    for i in range(4):
        c,d,p,s=N_[i],N_[(i+1)%4],I[(i+1)%4],I[i]
        m.poly([(*c,z1),(*d,z1),(*p,z1),(*s,z1)],'metal',TR);m.poly([(*p,zm),(*s,zm),(*s,z1),(*p,z1)],'metal_panel','#8e9190')
    m.poly([(*p,zm) for p in I],'roof_membrane',RF)
    m.poly([(*p,z0-.18) for p in reversed(O)],'metal',TR)
    n=16;k=(z1-z0)/(r_+e_)                                    # upright ribs on the four slopes
    for a,b_,s in ((c0,c1,0),(d0,d1,1)):
        for i in range(1,n):
            x=a+(b_-a)*i/n;r=min(r_,x-a,b_-x)
            for lo,sg in ((d0 if s==0 else c0,1),(d1 if s==0 else c1,-1)):
                A_,B_=lo-sg*e_,lo+sg*r;P=[(x-.02,A_,z0+.04),(x+.02,A_,z0+.04),(x+.02,B_,z0+.04+k*(r+e_)),(x-.02,B_,z0+.04+k*(r+e_))]
                if s:P=[(v,u,z) for u,v,z in P]
                m.poly(P if (sg>0)!=bool(s) else P[::-1],'metal',shade(MAN,1.18))
    for u in (c0+3.2,c1-3.2):
        for v in (d0+3.2,d1-3.2):m.box(u-.25,u+.25,v-.25,v+.25,zb-.06,zb-.004,'lit_glass','#efe6c4','')
    for u in (c0,c1-1.25):
        for v in (d0,d1-1.25):m.box(u-.05,u+1.3,v-.05,v+1.3,-1.2,.12,'concrete','#a9a498','d')
canopy.angle=A
def build(b,lod,m,pieces):turned(draw if b['id']==IDS[0] else canopy)(b,lod,m,pieces)
