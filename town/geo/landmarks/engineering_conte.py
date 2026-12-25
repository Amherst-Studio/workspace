"""Silvio O. Conte National Center for Polymer Research, UMass Amherst (record toa-3538, whose record name
"Goessmann Laboratory" is wrong; the position is Conte's).

KNOWN (record ring, laser roof): outline; lab slab flat 30.35 m with a pitched roof (eave 37.05, ridge 40.2) over its
 south band; office wing flat 26.35 m; low piece 5.3 m at the north; stair at the south-west.
READ (search summaries of UMass YouMass and history pages, page itself not opened): dedicated 1996, Ellenzweig with
 Whitney Atwood Norcross; office wing 6 storeys, enamelled steel and glass curtain wall; lab wing 8 storeys,
 limestone panels on a granite base.
INFERRED: the 26.35 part is the office wing and the 30.35 part the lab wing; the pitched top is a plant penthouse.
INVENTED: the glazed stair slot and limestone piers on the south face, the door portal, bay widths, window shapes, panel joints, penthouse louvres and stacks, entrances, canopy, dock, colours.
 No photograph was seen."""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from engineering_common import *

NAME='engineering_conte'
IDS=['toa-3538']
A=21.75
LIME=('#c9c1ab','#c2b9a3','#cdc6b2');GRAN='#8b8580';JOINT='#a39c8a';STEEL='#d5d8d6';STEEL2='#c3c8c8';SEAM='#58646a'

LAB=[(-21.93,3.48),(-21.75,-10.13),(-20.33,-10.11),(-20.31,-11.93),(-21.55,-11.95),(-21.39,-24.45),(35.87,-23.73),
     (35.69,-10.41),(34.0,-10.43),(33.97,-8.28),(35.36,-8.26),(35.19,4.66),(-9.89,4.08),(-14.21,4.02)]
OFF=[(-3.58,10.91),(-3.58,27.86),(-15.0,27.67),(-36.8,27.39),(-36.61,12.19),(-14.47,12.48),(-14.44,10.93)]
LINK=[(-18.58,10.89),(-18.5,4.98),(-14.21,4.02),(-9.89,4.08),(-9.89,10.91),(-14.44,10.93)]
LOBBY=[(-3.58,10.91),(1.94,9.62),(3.38,13.38),(4.07,13.12),(7.99,23.1),(7.11,23.42),(8.88,28.21),(-3.58,31.36),
       (-15.04,31.22),(-15.0,27.67),(-3.58,27.86)]
BASE=4.6;FL=3.68;LT=30.35;OT=26.35

def slot_span(L):
    w=(L-2.0)/round((L-2.0)/3.55);return 1.0+w*7+.45,1.0+w*9-.45

def lab(m,lod):
    def ops(i,L):
        o=[]
        if L<2.4:return o
        if L<8:                                   # notch returns and short ends: one narrow window a floor
            if i in(0,):
                for k in range(7):o+=[W(L/2,1.1,BASE+k*FL+1.0,BASE+k*FL+2.9,nv=0,nh=1,d=.3)]
            return o
        n=max(1,round((L-2.0)/3.55));C=bays(L,n,1.0)
        if i==5:                                   # central stair and common rooms: one tall recessed slot
            s0,s1=slot_span(L);o+=[W((s0+s1)/2,s1-s0,BASE+.6,LT-1.25,nv=3,d=.7,frame=ALU,glass=GLASS_B)]
        for j,x in enumerate(C):
            if i==5 and j in(7,8):
                o+=[W(x,2.45,1.35,3.35,nv=1,d=.45,glass=GLASS)];continue
            corner=(j==0 or j==n-1) and n>5
            w=1.5 if corner else 2.45
            for k in range(7):
                z=BASE+k*FL
                if i==11 and 30<x:continue        # behind the link to the office wing
                if k==6:o+=[W(x,w,z+1.15,z+2.55,nv=2,d=.3)]
                else:o+=[W(x,w,z+.95,z+2.9,nv=0 if corner else 2,nh=(.72,),d=.36,sill=CONC)]
            # granite base storey
            if i==5 and abs((LAB[5][0]+x*(LAB[6][0]-LAB[5][0])/L)+14)<2.0:
                o+=[W(x,2.3,.15,3.0,door=True,nv=1,nh=(.82,),d=.6,frame=DARK)]
            elif i==10 and j in(1,2):
                pass                               # loading dock doors added below
            else:o+=[W(x,w,1.35,3.35,nv=1,d=.45,glass=GLASS)]
        return o
    for i in range(len(LAB)):
        col=LIME[0]
        def fn(f,L,i=i):
            if i==11:                              # north face
                wall(f,L,-1.2,LT,col,ops(i,L),lod,'stone',(BASE,GRAN,'stone'))
            else:wall(f,L,-1.2,LT,col,ops(i,L),lod,'stone',(BASE,GRAN,'stone'))
            if lod or L<8:return
            n=max(1,round((L-2.0)/3.55));w=(L-2.0)/n
            for j in range(n+1):                   # panel joints between bays
                x=1.0+w*j;q(f,x-.022,x+.022,BASE+.3,LT-.6,.008,JOINT,'stone')
        face(m,LAB[i],LAB[(i+1)%len(LAB)],fn)
    band(m,LAB,BASE,BASE+.28,.14,'#d3ccba',skip=(12,))
    def south_face(f,L):
        s0,s1=slot_span(L);w=(L-2.0)/round((L-2.0)/3.55)
        for j,(pw,pd) in {1:(.5,.18),4:(.5,.18),7:(.6,.38),9:(.6,.38),12:(.5,.18),15:(.5,.18)}.items():
            x=1.0+w*j;bx(f,x-pw/2,x+pw/2,0,pd,BASE+.28,LT-.9,'#d3ccba','stone')
            if not lod:bx(f,x-pw/2-.08,x+pw/2+.08,0,pd+.08,-.6,BASE,GRAN,'stone')
        if lod:return
        for k in range(1,7):
            z=BASE+k*FL
            for a,b in ((0,s0),(s1,L)):bx(f,a,b,0,.035,z-.03,z+.11,LIME[1],'stone','bfr')
            if z<LT-2:bx(f,s0,s1,-.68,-.56,z-.3,z+.35,STEEL2,'metal_panel')
        for x in (s0+(s1-s0)/3,s0+(s1-s0)*2/3):bx(f,x-.06,x+.06,-.68,-.45,BASE+.6,LT-1.25,STEEL,'metal')
    face(m,LAB[5],LAB[6],south_face)
    if not lod:
        for k in range(1,7):band(m,LAB,BASE+k*FL-.03,BASE+k*FL+.11,.035,LIME[1],skip=(5,12))
    band(m,LAB,LT-.9,LT-.62,.14,'#d3ccba')
    deck(m,LAB,LT-1.0,LT,lod,cope='#d3ccba')
    # ---------------- plant penthouse over the south band, pitched standing-seam roof
    u0,u1,v0,v1=-19.9,34.9,-23.2,-6.9;eave,ridge=36.9,40.1;cv=(v0+v1)/2;z0=LT-1.0
    P=[(u0,v0),(u1,v0),(u1,v1),(u0,v1)]
    for i in range(4):
        def fn(f,L,i=i):
            q(f,0,L,z0,eave,0,STEEL2,'metal_panel')
            n=max(2,round(L/4.6))
            for j,x in enumerate(bays(L,n,.3)):
                if i in(0,2) or j%2==0:
                    if lod:q(f,x-1.6,x+1.6,32.2,35.6,.04,'#565b5e','metal')
                    else:louvre(f,x-1.6,x+1.6,32.2,35.6,step=.42)
            if not lod:
                for j in range(n+1):
                    x=.3+(L-.6)*j/n;bx(f,x-.06,x+.06,0,.07,z0,eave,'#aeb4b5','metal')
        face(m,P[i],P[(i+1)%4],fn)
    e=.55;ze=eave-.05
    m.poly([(u0-e,v0-e,ze),(u1+e,v0-e,ze),(u1+e,cv,ridge),(u0-e,cv,ridge)],'roof_seam',SEAM)
    m.poly([(u1+e,v1+e,ze),(u0-e,v1+e,ze),(u0-e,cv,ridge),(u1+e,cv,ridge)],'roof_seam',SEAM)
    m.poly([(u0,v1,eave),(u0,v0,eave),(u0,cv,ridge-.25)],'metal_panel',STEEL)
    m.poly([(u1,v0,eave),(u1,v1,eave),(u1,cv,ridge-.25)],'metal_panel',STEEL)
    m.poly([(u0-e,v1+e,ze-.2),(u1+e,v1+e,ze-.2),(u1+e,v0-e,ze-.2),(u0-e,v0-e,ze-.2)],'metal',STEEL2)
    for y,a,b in ((v0-e,u0-e,u1+e),(v1+e,u1+e,u0-e)):
        m.poly([(a,y,ze-.2),(b,y,ze-.2),(b,y,ze),(a,y,ze)],'metal',STEEL)
    for x,s in ((u0-e,-1),(u1+e,1)):
        for y in (v0-e,v1+e):
            p=[(x,y,ze-.2),(x,cv,ridge-.2),(x,cv,ridge),(x,y,ze)]
            if (s>0)!=(y<cv):p.reverse()
            m.poly(p,'metal',STEEL)
    if not lod:
        m.box(u0,u1,cv-.14,cv+.14,ridge-.04,ridge+.12,'metal',METAL,'d')
        for x in range(-16,34,4):                 # standing seams
            for vv,s in ((v0-e,1),(v1+e,-1)):
                m.tube((x,vv,ze+.03),(x,cv,ridge+.03),.045,n=4,slot='roof_seam',color='#849094',caps=False)
    # ---------------- fume exhaust stacks and air handlers on the open north half
    for k,x in enumerate((-15,-11.5,-8,2,5.5,9,20,23.5,27)):
        stack(m,x,-3.6,LT-1.0,35.2+(k%3)*.35,.42,lod)
    for x in (-13,3.5,23.5):unit(m,x,.8,LT-1.0,6.0,3.0,2.3,lod)
    if not lod:
        m.box(-17,30,-4.4,-2.9,LT-1.0,LT-.2,'metal_panel','#a7acac','d')   # common exhaust duct
        unit(m,31.5,-2,LT-1.0,3.0,2.4,1.9,lod)

def office(m,lod):
    """Six floors of ribbon glazing between enamelled steel spandrels."""
    zs=[4.6+4.1*k for k in range(5)]
    def curtain(f,L,i,z0,top):
        if L<1.2:q(f,0,L,z0,top,0,STEEL,'metal_panel');return
        m0=.45;rows=[(1.0,3.55)]+[(z+.95,z+3.2) for z in zs]
        ops=[W(L/2,L-2*m0,a,b,nv=max(0,round((L-2*m0)/1.55)-1),nh=(.74,) if a>2 else (.72,),d=.18,frame='#e2e4e2',
               glass=GLASS_B if a>2 else GLASS,reveal=STEEL2) for a,b in rows if a>=z0 and b<top]
        wall(f,L,z0,top,STEEL,ops,lod,'metal_panel',(.9,GRAN,'stone') if z0<.9 else None)
        if lod:return
        n=max(1,round(L/6.2))
        for j in range(n+1):                       # slim steel pilasters outside the glass
            x=.22+(L-.44)*j/n;bx(f,x-.11,x+.11,0,.14,max(z0,.9),top-.3,'#aab0b1','metal')
        for a,b in rows:
            if a-.3>z0:bx(f,m0,L-m0,0,.06,a-.14,a-.04,'#8e9598','metal')
    def ring(P,top,skip=(),low=None):
        for i in range(len(P)):
            if i in skip:continue
            face(m,P[i],P[(i+1)%len(P)],lambda f,L,i=i:curtain(f,L,i,(low or {}).get(i,-1.2),top))
    ring(OFF,OT,skip=(6,))
    face(m,OFF[6],OFF[0],lambda f,L:curtain(f,L,6,-1.2,OT))
    deck(m,OFF,OT-.95,OT,lod,cope=STEEL2,inner=STEEL2)
    # glazed link between the two wings
    ring(LINK,OT-.6,skip=(2,3,4,5))
    face(m,LINK[3],LINK[4],lambda f,L:curtain(f,L,3,-1.2,OT-.6))
    deck(m,LINK,OT-1.3,OT-.6,lod,cope=STEEL2,inner=STEEL2)
    if not lod:band(m,OFF,OT-.95,OT-.7,.16,'#8e9598','metal')
    # roof: mechanical screen and units
    for x in (-31,-22,-11):unit(m,x,19.5,OT-.95,5.2,3.2,2.0,lod)
    m.box(-28,-24,23,26,OT-.97,OT+2.0,'metal_panel','#b7bcbc','d')

def lobby(m,lod):
    """Low glazed entrance wing on the north-east."""
    H=5.3
    def ops(i,L):
        o=[]
        if L<1.6 or i==9:return o
        if i==7:                                   # entrance front (edge from -3.6 to -15)
            o+=[W(L/2,3.8,.12,3.5,door=True,nv=3,nh=(.8,),d=.5,frame=DARK)]
            for x in (1.7,L-1.7):o+=[W(x,2.2,.7,3.8,nv=1,nh=(.75,),d=.3)]
        else:
            n=max(1,round(L/2.6))
            for x in bays(L,n,.25):o+=[W(x,min(2.3,L/n-.3),.55,4.1,nv=1,nh=(.72,),d=.25)]
        return o
    walls(m,LOBBY,-1.2,H,STEEL,ops,lod,skip=(7,10),slot='metal_panel',base=(.5,GRAN,'stone'))
    face(m,LOBBY[7],LOBBY[8],lambda f,L:wall(f,L,-1.2,H,STEEL,ops(7,L),lod,'metal_panel'))
    deck(m,LOBBY,H-.45,H,lod,cope=STEEL2,inner=STEEL2,skip=(10,))
    if lod:
        m.box(-13,-5.8,31.3,33.6,3.7,4.05,'metal',SEAM,'');return
    def fn(f,L):                                   # canopy, steps and lamps at the doors
        bx(f,L/2-3.4,L/2+3.4,0,2.4,3.75,4.0,SEAM,'metal','')
        bx(f,L/2-3.55,L/2+3.55,2.4,2.55,3.65,4.1,STEEL,'metal','')
        for x in (L/2-3.0,L/2+3.0):f.tube((x,-2.15,0),(x,-2.15,3.75),.1,n=10,slot='metal',color=STEEL,caps=False)
        bx(f,L/2-3.6,L/2+3.6,0,2.8,-.3,.12,CONC,'concrete')
        for x in (L/2-2.35,L/2+2.35):lamp(f,x,2.5)
        for x in (L/2-4.4,L/2+4.4):bollard(f,x,2.4)
        for a,b in ((0,L/2-2.0),(L/2+2.0,L)):bx(f,a,b,0,.02,-.6,.5,GRAN,'stone')
    face(m,LOBBY[7],LOBBY[8],fn)
    m.box(-9,-1,22,27.4,H-.46,H+.45,'glass',GLASS_B,'d')   # skylight
    for x in (-7,-5,-3):m.box(x-.05,x+.05,22,27.4,H+.45,H+.52,'metal',ALU,'d')

def service(m,lod):
    if lod:return
    def dock(f,L):                                 # east end: loading dock under a hood
        for x in (L*.38,L*.62):
            bx(f,x-1.6,x+1.6,0,.04,1.1,3.9,'#8b9092','metal')
            for k in range(1,9):bx(f,x-1.6,x+1.6,.04,.07,1.1+k*.31,1.13+k*.31,'#5f6466','metal')
            for s in (-1.8,1.8):bx(f,x+s-.12,x+s+.12,0,.3,.55,1.1,'#232323','metal')
        bx(f,L*.38-2.3,L*.62+2.3,0,2.0,-.3,1.08,CONC2,'concrete')
        bx(f,L*.38-2.3,L*.62+2.3,0,2.2,4.3,4.5,SEAM,'metal','')
        steps(f,L*.62+2.3,L*.62+3.5,1.08,0,.3)
        meterbank(f,L*.62+5.2)
    face(m,LAB[10],LAB[11],dock)
    def south(f,L):
        x=1.0+(L-2.0)/round((L-2.0)/3.55)*1.5      # landing at the recorded south-west door (second bay)
        bx(f,x-1.5,x+1.5,0,1.7,-.4,.14,CONC,'concrete')
        for s in (-1,1):                           # limestone portal, lintel and hung canopy
            bx(f,x+s*1.6-.25,x+s*1.6+.25,0,.34,-.4,3.5,'#d3ccba','stone')
            bx(f,x+s*2.25-.2,x+s*2.25+.2,.5,2.1,-.4,.65,GRAN,'stone')
            bx(f,x+s*2.25-.26,x+s*2.25+.26,.44,2.16,.65,.78,'#d3ccba','stone','')
            lamp(f,x+s*1.6,2.3,.34)
            f.tube((x+s*2.0,-1.75,4.45),(x+s*2.0,-.02,5.6),.03,n=5,slot='metal',color=DARK,caps=False)
        bx(f,x-2.05,x+2.05,0,.42,3.5,4.15,'#d3ccba','stone')
        bx(f,x-2.4,x+2.4,0,1.95,4.22,4.45,SEAM,'metal','')
        for xx in (14.0,45.6):downpipe(f,xx,BASE-.1,'#8f9596')
        meterbank(f,44)
    face(m,LAB[5],LAB[6],south)

def draw(m,b,lod):
    lab(m,lod);office(m,lod);lobby(m,lod);service(m,lod)

build=turned(draw,A)
