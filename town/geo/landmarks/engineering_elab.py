"""Engineering Laboratory II, UMass Amherst (record toa-3540).

MEASURED (2015 public laser scan): south bar deck 14.9 m, north part of the bar 14.1 m, a flat 11 m block behind the
 curved end, one tilted roof (7 to 11 m) over the curved end, roof screens to 18.3 m, stacks west of the screens' middle.
KNOWN (record ring, record height 20.4 m): a long bar with a faceted curved north end, stepped west
 and south sides, recorded porches at the south-west and in the north-east notch.
READ (UMass engineering history page and search summaries of Ellenzweig and Tradeline): 2004; about 57,000 sq ft;
 ground to third level of labs; a 190-seat lecture hall; Ellenzweig with Whitney Atwood Norcross.
INFERRED: that the curved end holds the lecture hall and lobby; three tall storeys under a metal plant penthouse.
INVENTED: nearly everything seen: brick and cast stone, window grid, curtain wall and fins, penthouse, stacks,
 entrances, the framed entry bay and the north vestibule, service yard items, colours. No photograph was seen."""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from engineering_common import *

NAME='engineering_elab'
IDS=['toa-3540']
A=17.27
BRICK='#a0553f';BRICK2='#8e4938';CAST='#c3bbaa';CAST2='#b3ab9a';METALW='#aab0b0';FIN='#d0d3d2';ROOFM='#5d676c';FRAME='#cfd2d2'

R=[(17.43,19.95),(14.46,29.85),(9.86,36.14),(3.64,40.83),(-3.69,43.56),(-13.05,26.59),(-16.62,28.56),(-16.68,10.54),
   (-13.78,11.0),(-13.84,0.29),(-10.72,0.71),(-10.72,-42.24),(-10.07,-42.23),(-10.07,-41.67),(-8.02,-41.69),
   (-8.02,-42.21),(0.93,-42.11),(0.92,-41.4),(0.29,-41.41),(0.22,-38.84),(8.56,-38.51),(8.46,-35.88),(15.35,-34.62),
   (15.42,-35.13),(16.11,-35.05),(11.3,6.27),(8.27,5.91),(7.62,11.47),(8.3,11.15),(8.21,12.1),(6.46,12.69),
   (6.27,15.92),(4.0,17.17),(5.4,19.72)]
P8=(-13.67,5.5);P19=(-13.1,19.2)
BPOLY=[P8]+R[9:27]
APOLY=[P8,R[26],R[27],P19,R[8]]
LPOLY=[R[7],R[8],P19,R[27],R[28],R[29],R[30],R[31],R[32],(-2.,18.5),(-2.,22.),(-8.,23.5),R[5],R[6]]
CPOLY=[R[33]]+R[0:6]+[(-8.,23.5),(-2.,22.),(-2.,18.5),R[32]]
CURVE=(0,1,2,3,4)          # edges of the glazed north end
TOP=15.6                               # parapet of the south part of the bar (deck 14.9)
HA,HL=14.6,11.5                        # parapets: north part of the bar, flat block behind the curved end


def slope(x,y):return 10.745+.1287*x-.0894*y      # the tilted roof over the curved end (fitted to the scan)


LEVELS=((1.15,3.9),(5.7,8.5),(10.1,12.9))
DOORS={10:36.6,32:None}    # edge -> x of the entrance (None = middle)

def labops(i,L,T):
    o=[]
    levels=[l for l in LEVELS if l[1]<T-1.6]
    if i==32:return [W(L/2,2.3,.15,3.3,door=True,nv=1,nh=(.78,),d=.45,frame=DARK)]+[W(L/2,2.0,a,b,nv=2,d=.25,frame=FRAME) for a,b in levels[1:]]
    if L<2.6:return o
    door=DOORS.get(i)
    if i==16:                                        # south end: tall stair glazing
        o=[W(L/2,2.6,.9,13.0,nv=2,nh=10,d=.25,frame=FRAME)]
        for x in (1.5,L-1.5):o+=[W(x,1.2,a,b,d=.3,sill=CAST) for a,b in levels]
        return o
    n=max(1,round((L-.8)/5.9));w=(L-.8)/n
    for x in bays(L,n,.4):
        for k,(a,b) in enumerate(levels):
            if door is not None and abs(x-door)<3.6:continue
            ww=min(w-1.5,4.2)
            if ww<.7:continue
            o+=[W(x,ww,a,b,nv=max(1,int(ww/1.0))-0 if ww>1.8 else 0,nh=(.7,),d=.32,frame=FRAME,sill=CAST,head=CAST if k<2 else None,reveal=BRICK2)]
    if door is not None:
        o+=[W(door,3.6,.15,3.5,door=True,nv=3,nh=(.76,),d=.6,frame=DARK)]
        if i==10:o+=[W(door,4.4,5.3,12.9,nv=3,nh=(.3,.37,.68,.75),d=.45,frame=FRAME,sill=CAST,head=CAST)]
    return o

def brickwall(f,L,i,lod,T,z0=-1.2,x0=0,x1=None):
    """Edge i (or the part x0..x1 of it) with its parapet at T."""
    O=labops(i,L,T)
    wall(f,L,z0,T,BRICK,O,lod,'brick')
    if i==10:                                        # raised parapet and piers framing the main door
        x=DOORS[10]
        bx(f,x-3.4,x+3.4,-.42,.2,T-.85,T+1.0,BRICK,'brick','')
        bx(f,x-3.55,x+3.55,-.52,.34,T+1.0,T+1.25,CAST,'stone','')
        for s_ in (-3.0,3.0):
            bx(f,x+s_-.35,x+s_+.35,0,.34,-.6,T+.97,BRICK2,'brick')
    if lod:
        q(f,0,L,T-1.4,T-.85,.04,CAST,'stone')
        return
    bx(f,0,L,0,.14,T-1.4,T-.85,CAST,'stone','b')
    bx(f,0,L,0,.09,T-.2,T+.012,CAST,'stone','b')
    if z0<0:
        for z_0,z_1,pr in ((4.65,4.95,.06),(.55,.95,.09)):
            if z_0<.9 and i in (10,32):
                c=36.6 if i==10 else L/2;h=1.82 if i==10 else 1.16
                bx(f,0,c-h,0,pr,z_0,z_1,CAST2,'stone');bx(f,c+h,L,0,pr,z_0,z_1,CAST2,'stone')
            else:bx(f,0,L,0,pr,z_0,z_1,CAST2,'stone','b')
    n=max(1,round((L-.8)/5.9));w=(L-.8)/n
    if L>7:
        for j in range(n+1):                          # brick piers at the structural grid
            x=min(L-.45,max(.45,.4+w*j))
            if DOORS.get(i) is not None and abs(x-DOORS[i])<3.8:continue
            bx(f,x-.42,x+.42,0,.17,1.02,T-1.4,BRICK2,'brick')
            bx(f,x-.5,x+.5,0,.24,-.6,1.02,CAST2,'stone')

def curtain(f,L,lod,za,zb):
    """Glazing with vertical metal fins under the tilted roof: the head runs from za to zb."""
    n=max(2,round(L/1.55))
    top=lambda x:za+(zb-za)*x/L
    def pane(x0,x1,a,b0,b1,y,color,slot):
        if max(b0,b1)-a<.05:return
        f.poly([(x0,y,a),(x1,y,a),(x1,y,max(a,b1)),(x0,y,max(a,b0))],slot,color)
    wall(f,L,-1.2,.8,CAST,(),lod,'stone')
    if lod:
        pane(0,L,.8,za-.45,zb-.45,0,'#4c626d','glass')
        pane(0,L,4.6,min(5.3,za-.45),min(5.3,zb-.45),-.03,METALW,'metal_panel')
        f.poly([(0,0,za-.45),(L,0,zb-.45),(L,0,zb),(0,0,za)],'metal_panel',METALW)
        return
    for j in range(n):
        x0=L*j/n;x1=L*(j+1)/n
        for a,b in ((.8,4.6),(5.3,9.1),(9.8,13.2)):
            pane(x0,x1,a,min(b,top(x0)-.45),min(b,top(x1)-.45),.12,tone(x0+a,a+L),'glass')
            if min(za,zb)-.45>a+.98:q(f,x0,x1,a+.9,a+.98,-.09,FRAME,'metal')
        for a,b in ((4.6,5.3),(9.1,9.8)):
            pane(x0,x1,a,min(b,top(x0)-.45),min(b,top(x1)-.45),0,METALW,'metal_panel')
    f.poly([(0,0,za-.45),(L,0,zb-.45),(L,0,zb),(0,0,za)],'metal_panel',METALW)
    f.poly([(0,.12,za-.45),(L,.12,zb-.45),(L,0,zb-.45),(0,0,za-.45)],'metal',FRAME)
    for a in (.8,5.3):f.poly([(0,0,a),(L,0,a),(L,.12,a),(0,.12,a)],'metal',FRAME)
    for j in range(n+1):
        x=min(L-.04,max(.04,L*j/n))
        bx(f,x-.035,x+.035,-.12,.26,.8,top(x)-.45,FIN,'metal')

def draw(m,b,lod):
    n=len(R)
    heights={5:HL,6:HL,7:HL,27:HL,28:HL,29:HL,30:HL,31:HL,32:HL,26:HA}
    for i in range(n):
        p0,p1=R[i],R[(i+1)%n]
        if i in CURVE:
            za,zb=slope(*p0),slope(*p1)
            face(m,p0,p1,lambda f,L:curtain(f,L,lod,za,zb))
        elif i==8:                                    # west wall: two heights
            face(m,p0,P8,lambda f,L:brickwall(f,L,99,lod,HA))
            face(m,P8,p1,lambda f,L:brickwall(f,L,99,lod,TOP))
        elif i==33:                                   # south wall of the curved end, under the tilted roof
            def fn(f,L):
                za,zb=slope(*p0)+.3,slope(*p1)+.3
                wall(f,L,-1.2,min(za,zb)-.4,BRICK,[W(x,2.6,a,b_,nv=2,d=.3,frame=FRAME,sill=CAST) for x in bays(L,2,.6) for a,b_ in LEVELS[:2]],lod,'brick')
                z=min(za,zb)-.4;f.poly([(0,0,z),(L,0,z),(L,0,zb),(0,0,za)],'brick',BRICK)
                if not lod:f.poly([(0,0,za),(L,0,zb),(L,.3,zb),(0,.3,za)],'stone',CAST)
            face(m,p0,p1,fn)
        else:
            face(m,p0,p1,lambda f,L,i=i:brickwall(f,L,i,lod,heights.get(i,TOP)))
    for i in CURVE+(5,):                             # round columns at the facet joints of the glazed end
        x,y=R[i];l=math.hypot(x+3,y-22);k=1+.2/l
        m.tube((-3+(x+3)*k,22+(y-22)*k,-.6),(-3+(x+3)*k,22+(y-22)*k,slope(x,y)),.24,n=4 if lod else 10,slot='metal',color=METALW,caps=False)
    for i in CURVE:                                  # sun shades above the lower two floors
        def shade(f,L,i=i):
            for z in (4.55,9.05):
                if min(slope(*R[i]),slope(*R[i+1]))>z+.6:bx(f,0,L,0,.65,z,z+.1,FIN,'metal','')
        if not lod:face(m,R[i],R[i+1],shade)
    if not lod:                                       # parapet backs and coping, mitred at the corners
        ring=[];tops=[]
        for i in range(n):
            if i in(12,13,14,17,18,23,28) or i in CURVE:
                if i not in CURVE:continue
            ring.append(R[i]);tops.append(None if i in CURVE or i==33 else heights.get(i,TOP))
            if i==8:tops[-1]=HA;ring.append(P8);tops.append(TOP)
        I=offset(ring,-.35)
        for i,T in enumerate(tops):
            if T is None:continue
            j=(i+1)%len(ring)
            m.poly([(*I[j],T-.7),(*I[i],T-.7),(*I[i],T),(*I[j],T)],'concrete',CAST2)
            m.poly([(*ring[i],T),(*ring[j],T),(*I[j],T),(*I[i],T)],'stone',CAST)
    # roofs
    for poly,z in ((BPOLY,TOP-.7),(APOLY,HA-.5),(LPOLY,HL-.5)):
        m.poly([(x,y,z) for x,y in poly],'roof_membrane',MEMB)
    m.poly([(x,y,slope(x,y)) for x,y in CPOLY],'roof_seam',ROOFM)
    # steps between the roofs
    def step(p,q_,z0,z1):
        def fn(f,L):
            q(f,0,L,z0,z1,0,BRICK2,'brick')
            if not lod:
                f.poly([(L,.3,z0),(0,.3,z0),(0,.3,z1),(L,.3,z1)],'concrete',CAST2)
                f.poly([(0,0,z1),(L,0,z1),(L,.3,z1),(0,.3,z1)],'stone',CAST)
        face(m,p,q_,fn)
    step(R[26],P8,HA-.5,TOP)                         # south part over north part
    step(R[27],P19,HL-.5,HA)
    step(P19,R[8],HL-.5,HA)
    edge=[R[32],(-2.,18.5),(-2.,22.),(-8.,23.5),R[5]]
    for p,q_ in zip(edge,edge[1:]):                  # flat block's edge above the tilted roof
        def fn(f,L,p=p,q_=q_):
            f.poly([(0,0,slope(*p)-.05),(L,0,slope(*q_)-.05),(L,0,HL),(0,0,HL)],'brick',BRICK2)
            if not lod:
                f.poly([(L,.3,HL-.5),(0,.3,HL-.5),(0,.3,HL),(L,.3,HL)],'concrete',CAST2)
                f.poly([(0,0,HL),(L,0,HL),(L,.3,HL),(0,.3,HL)],'stone',CAST)
        face(m,p,q_,fn)
    # thin eave round the tilted roof
    O=offset(R,.9)
    for i in CURVE:
        j=i+1;a,c=R[i],R[j];oa,oc=O[i],O[j]
        if i==0:oa=(R[0][0]+.8,R[0][1]+.1)
        if i==4:oc=(R[5][0]-.8,R[5][1]+.2)
        za,zc=slope(*a),slope(*c)
        m.poly([(*oa,za+.06),(*oc,zc+.06),(*c,zc+.06),(*a,za+.06)],'metal',ROOFM)
        m.poly([(*oa,za-.22),(*oc,zc-.22),(*oc,zc+.06),(*oa,za+.06)],'metal',FIN)
        if not lod:m.poly([(*a,za-.22),(*c,zc-.22),(*oc,zc-.22),(*oa,za-.22)],'metal',METALW)
    lobby_door(m,lod);penthouse(m,lod);service(m,lod)
    if not lod:entries(m)

def lobby_door(m,lod):
    """Glass vestibule and canopy on the middle facet of the curved end."""
    def fn(f,L):
        c=L/2
        q(f,c-2.2,c+2.2,.15,3.4,.9,'#34474f','glass')
        for s in (-2.2,2.2):bx(f,c+s-.07,c+s+.07,0,.93,.15,3.4,'#3f4446','metal')
        bx(f,c-2.3,c+2.3,0,1.0,3.4,3.62,'#3f4446','metal','')
        if lod:return
        for x in (-1.1,0,1.1):bx(f,c+x-.045,c+x+.045,.9,.95,.15,3.4,'#3f4446','metal')
        bx(f,c-2.13,c+2.13,.9,.94,2.45,2.55,'#3f4446','metal')
        for x in (-.2,.16):bx(f,c+x,c+x+.04,.95,1.02,1.0,1.45,'#cfd2d2','metal')
        bx(f,c-3.2,c+3.2,0,2.6,3.75,3.98,FIN,'metal','')
        bx(f,c-3.2,c+3.2,0,2.9,-.4,.15,'#b0aa9d','concrete')
        for x in (-2.9,2.9):
            f.tube((c+x,-2.35,.15),(c+x,-2.35,3.75),.09,n=8,slot='metal',color=METALW,caps=False)
            bollard(f,c+x*1.45,2.4)
    face(m,R[2],R[3],fn)

def penthouse(m,lod):
    """Metal-clad roof screens round an open plant well, and the lab exhaust stacks."""
    z0=TOP-.7
    blocks=((1.6,-36.,5.6,1.45,18.35),(-8.7,-36.,-5.9,1.45,18.2),(-8.45,-38.6,6.,-36.1,18.3),(-8.45,1.6,5.35,3.6,18.15),(-5.8,-35.9,1.5,1.4,16.2))
    for k,(x0,y0,x1,y1,top) in enumerate(blocks):
        P=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
        for i in range(4 if k<4 else 0):              # the well itself needs only its deck
            def fn(f,L,i=i,top=top):
                q(f,0,L,z0,top,0,METALW,'metal_panel')
                n=max(1,round(L/4.0))
                for j,x in enumerate(bays(L,n,.1)):
                    if j%2==i%2 and top>17 and L>4:
                        if lod:q(f,x-1.3,x+1.3,z0+1.2,top-.7,.04,'#565b5e','metal')
                        else:louvre(f,x-1.3,x+1.3,z0+1.2,top-.7,step=.36)
                if not lod:
                    for j in range(n+1):
                        x=.1+(L-.2)*j/n;bx(f,x-.05,x+.05,0,.06,z0,top-.02,FIN,'metal')
            face(m,P[i],P[(i+1)%4],fn)
        m.poly([(x,y,top) for x,y in P],'roof_seam',ROOFM)
    for k,y in enumerate((-30,-26,-22,-18,-14)):
        stack(m,-4.6,y,16.2,20.5-(k%2)*.25,.38,lod)
    if lod:return
    for x,y in ((11,-27),(10,-6),(12,21)):
        z=slope(x,y) if y>18 else z0
        m.tube((x,y,z-.02),(x,y,z+.6),.2,n=8,slot='metal',color=METAL)
        m.tube((x,y,z+.6),(x,y,z+.75),.32,n=8,slot='metal',color=DARK)

def entries(m):
    def west(f,L):                                   # south-west porch: canopy on posts, paving, lamps
        x=36.6
        bx(f,x-5,x+5,0,2.64,-.4,.15,'#b0aa9d','concrete')
        bx(f,x-5,x+5,0,2.64,3.95,4.2,ROOFM,'metal','')
        bx(f,x-5.1,x+5.1,2.64,2.78,3.85,4.28,FIN,'metal','')
        for px in (x-4.6,x-1.9,x+1.9,x+4.6):
            f.tube((px,-2.35,.1),(px,-2.35,3.95),.1,n=10,slot='metal',color=METALW,caps=False)
        for px in (x-2.4,x+2.4):lamp(f,px,2.5)
        for px in (7.0,25.06):downpipe(f,px,TOP-1.5)
    face(m,R[10],R[11],west)
    def nook(f,L):
        x=L/2
        bx(f,x-1.9,x+1.9,0,1.9,-.4,.15,'#b0aa9d','concrete')
        bx(f,x-1.6,x+1.6,0,1.7,3.6,3.82,ROOFM,'metal','')
        lamp(f,x-1.75,2.4)
    face(m,R[32],R[33],nook)

def service(m,lod):
    if lod:return
    def east(f,L):                                   # back of the labs: gas cylinder cage, cabinets, pipes
        x=10.0
        bx(f,x-3,x+3,0,1.6,-.4,.12,CONC2,'concrete')
        for k in range(7):
            f.tube((x-2.4+k*.5,-.55,.12),(x-2.4+k*.5,-.55,1.55),.13,n=8,slot='metal',color='#6c7f6a' if k%3 else '#8a8f92')
        for k in range(14):
            px=x-2.9+k*5.8/13;f.tube((px,-1.55,0),(px,-1.55,2.0),.02,n=4,slot='metal',color=IRON,caps=False)
        for z in (.35,1.95):f.tube((x-2.9,-1.55,z),(x+2.9,-1.55,z),.025,n=4,slot='metal',color=IRON,caps=False)
        meterbank(f,28.0)
        for px in (6.5,18.4,36.2):downpipe(f,px,TOP-1.5)
        for px in (x-4.6,x+4.6):bollard(f,px,1.6)
    face(m,R[24],R[25],east)

build=turned(draw,A)
