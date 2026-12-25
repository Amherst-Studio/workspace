"""Engineering Laboratory II, UMass Amherst (record toa-3540).

KNOWN (record ring, record height 20.4 m; no laser roof): a long bar with a faceted curved north end, stepped west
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
CURVE=(0,1,2,3,4)          # edges of the glazed north end
TOP=14.6;PTOP=19.4
LEVELS=((1.15,3.9),(5.7,8.5),(10.1,12.9))
DOORS={10:36.6,32:None}    # edge -> x of the entrance (None = middle)

def labops(i,L):
    o=[]
    if i==32:return [W(L/2,2.3,.15,3.3,door=True,nv=1,nh=(.78,),d=.45,frame=DARK)]+[W(L/2,2.0,a,b,nv=2,d=.25,frame=FRAME) for a,b in LEVELS[1:]]
    if L<2.6:return o
    door=DOORS.get(i)
    if i==16:                                        # south end: tall stair glazing
        o=[W(L/2,2.6,.9,13.0,nv=2,nh=10,d=.25,frame=FRAME)]
        for x in (1.5,L-1.5):o+=[W(x,1.2,a,b,d=.3,sill=CAST) for a,b in LEVELS]
        return o
    n=max(1,round((L-.8)/5.9));w=(L-.8)/n
    for x in bays(L,n,.4):
        for k,(a,b) in enumerate(LEVELS):
            if door is not None and abs(x-door)<3.6:continue
            ww=min(w-1.5,4.2)
            if ww<.7:continue
            o+=[W(x,ww,a,b,nv=max(1,int(ww/1.0))-0 if ww>1.8 else 0,nh=(.7,),d=.32,frame=FRAME,sill=CAST,head=CAST if k<2 else None,reveal=BRICK2)]
    if door is not None:
        o+=[W(door,3.6,.15,3.5,door=True,nv=3,nh=(.76,),d=.6,frame=DARK)]
        if i==10:o+=[W(door,4.4,5.3,12.9,nv=3,nh=(.3,.37,.68,.75),d=.45,frame=FRAME,sill=CAST,head=CAST)]
    return o

def brickwall(f,L,i,lod):
    O=labops(i,L)
    wall(f,L,-1.2,TOP,BRICK,O,lod,'brick')
    if i==10:                                        # raised parapet and piers framing the main door
        x=DOORS[10]
        bx(f,x-3.4,x+3.4,-.42,.2,13.75,15.6,BRICK,'brick','')
        bx(f,x-3.55,x+3.55,-.52,.34,15.6,15.85,CAST,'stone','')
        for s in (-3.0,3.0):
            bx(f,x+s-.35,x+s+.35,0,.34,-.6,15.57,BRICK2,'brick')
    if lod:
        q(f,0,L,13.2,13.75,.04,CAST,'stone')
        return
    n=max(1,round((L-.8)/5.9));w=(L-.8)/n
    if L>7:
        for j in range(n+1):                          # brick piers at the structural grid
            x=min(L-.45,max(.45,.4+w*j))
            if DOORS.get(i) is not None and abs(x-DOORS[i])<3.8:continue
            bx(f,x-.42,x+.42,0,.17,1.02,13.2,BRICK2,'brick')
            bx(f,x-.5,x+.5,0,.24,-.6,1.02,CAST2,'stone')

def curtain(f,L,lod):
    """Full-height glazing with vertical metal fins."""
    n=max(2,round(L/1.55))
    wall(f,L,-1.2,.8,CAST,(),lod,'stone')
    if lod:
        q(f,0,L,.8,13.2,0,'#4c626d','glass');q(f,0,L,13.2,TOP,0,METALW,'metal_panel')
        q(f,0,L,4.6,5.3,.03,METALW,'metal_panel');q(f,0,L,9.1,9.8,.03,METALW,'metal_panel')
        return
    bands=((.8,4.6),(5.3,9.1),(9.8,13.2))
    for k,(a,b) in enumerate(bands):
        for j in range(n):
            x0=L*j/n;x1=L*(j+1)/n
            q(f,x0,x1,a,b,-.12,tone(x0+k,a+L),'glass')
        q(f,0,L,a+.9,a+.98,-.09,FRAME,'metal')
        f.poly([(0,0,a),(L,0,a),(L,.12,a),(0,.12,a)],'metal',FRAME)
        f.poly([(0,.12,b),(L,.12,b),(L,0,b),(0,0,b)],'metal',FRAME)
    for a,b in ((4.6,5.3),(9.1,9.8),(13.2,TOP)):q(f,0,L,a,b,0,METALW,'metal_panel')
    for j in range(n+1):
        x=min(L-.04,max(.04,L*j/n))
        bx(f,x-.035,x+.035,-.12,.26,.8,13.2,FIN,'metal')

def draw(m,b,lod):
    n=len(R)
    for i in range(n):
        def fn(f,L,i=i):
            if i in CURVE:curtain(f,L,lod)
            else:brickwall(f,L,i,lod)
        face(m,R[i],R[(i+1)%n],fn)
    for i in CURVE+(5,):                             # round columns at the facet joints of the glazed end
        x,y=R[i];l=math.hypot(x+3,y-22);k=1+.2/l
        m.tube((-3+(x+3)*k,22+(y-22)*k,-.6),(-3+(x+3)*k,22+(y-22)*k,TOP),.24,n=4 if lod else 10,slot='metal',color=METALW,caps=False)
    for i in CURVE:                                  # sun shades above the lower two floors
        def shade(f,L):
            for z in (4.55,9.05):bx(f,0,L,0,.65,z,z+.1,FIN,'metal','')
        if not lod:face(m,R[i],R[i+1],shade)
    brick=tuple(i for i in range(n) if i not in CURVE)
    band(m,R,13.2,13.75,.14,CAST,skip=CURVE)
    if not lod:
        band(m,R,4.65,4.95,.06,CAST2,skip=CURVE)
        band(m,R,.55,.95,.09,CAST2,skip=CURVE+(10,32))
        for i,x,h in ((10,36.6,1.82),(32,None,1.16)):       # the base course stops at the doors
            def fn(f,L,x=x,h=h):
                c=L/2 if x is None else x
                bx(f,0,c-h,0,.09,.55,.95,CAST2,'stone');bx(f,c+h,L,0,.09,.55,.95,CAST2,'stone')
            face(m,R[i],R[i+1],fn)
    deck(m,[p for i,p in enumerate(R) if i not in(12,13,14,17,18,23,28)],TOP-.7,TOP,lod,cope=CAST,inner=CAST2,
         skip=CURVE)                                  # the small wall notches are left out of the parapet
    # flat eyebrow roof over the curved glazing
    O=offset(R,1.0)
    for i in CURVE:
        j=i+1;a,c=R[i],R[j];oa,oc=O[i],O[j]
        if i==0:oa=(R[0][0]+.8,R[0][1]+.1)
        if i==4:oc=(R[5][0]-.8,R[5][1]+.2)
        m.poly([(*oa,TOP+.3),(*oc,TOP+.3),(*c,TOP+.3),(*a,TOP+.3)],'metal',ROOFM)
        m.poly([(*oa,TOP-.05),(*oc,TOP-.05),(*oc,TOP+.3),(*oa,TOP+.3)],'metal',FIN)
        if not lod:m.poly([(*a,TOP-.05),(*c,TOP-.05),(*oc,TOP-.05),(*oa,TOP-.05)],'metal',METALW)
        if i in(0,4):
            e,o=(a,oa) if i==0 else (c,oc)
            p=[(*e,TOP-.05),(*o,TOP-.05),(*o,TOP+.3),(*e,TOP+.3)]
            m.poly(p if i==0 else p[::-1],'metal',FIN)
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
    """Metal-clad plant storey with a low pitched cap, and lab exhaust stacks."""
    z0=TOP-.7
    for x0,x1,y0,y1,top in ((-6.5,7.5,-31,1.5,PTOP),(-9.5,3.5,11,23,17.4)):
        P=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
        for i in range(4):
            def fn(f,L,i=i,top=top):
                q(f,0,L,z0,top,0,METALW,'metal_panel')
                k=max(2,round(L/4.0))
                for j,x in enumerate(bays(L,k,.3)):
                    if j%2==i%2:
                        if lod:q(f,x-1.3,x+1.3,z0+1.6,top-.8,.04,'#565b5e','metal')
                        else:louvre(f,x-1.3,x+1.3,z0+1.6,top-.8,step=.36)
                if not lod:
                    for j in range(k+1):
                        x=.3+(L-.6)*j/k;bx(f,x-.05,x+.05,0,.06,z0,top-.2,FIN,'metal')
                    bx(f,0,L,0,.1,z0+1.15,z0+1.3,FIN,'metal')
            face(m,P[i],P[(i+1)%4],fn)
        O=offset(P,.45);c=((x0+x1)/2,(y0+y1)/2);h=(x1-x0)/2*.55
        r0=(c[0],y0+h,top+.55);r1=(c[0],y1-h,top+.55)
        a,b_,cc,d=[(x,y,top) for x,y in O]
        for p in ((a,b_,r0),(b_,cc,r1,r0),(cc,d,r1),(d,a,r0,r1)):m.poly(list(p),'roof_seam',ROOFM)
        if not lod:m.poly([d,cc,b_,a],'metal',METALW)
    for k,y in enumerate((-27,-23.5,-20,-16.5,-13)):
        stack(m,9.6,y,z0,20.4-(k%2)*.25,.38,lod)
    if lod:return
    m.box(7.5,9.6,-27.5,-12.5,z0+.45,z0+1.0,'metal_panel','#a3a8a8','l')
    for x,y in ((-6,-37),(2,-36),(-9,6),(3,6)):unit(m,x,y,z0,3.2,2.4,1.5)
    for x,y in ((11,-27),(10,-6),(-13,16),(-13,23),(12,21)):
        m.tube((x,y,z0-.02),(x,y,z0+.8),.2,n=8,slot='metal',color=METAL)
        m.tube((x,y,z0+.8),(x,y,z0+.95),.32,n=8,slot='metal',color=DARK)

def entries(m):
    def west(f,L):                                   # south-west porch: canopy on posts, paving, lamps
        x=36.6
        bx(f,x-5,x+5,0,2.64,-.4,.15,'#b0aa9d','concrete')
        bx(f,x-5,x+5,0,2.64,3.95,4.2,ROOFM,'metal','')
        bx(f,x-5.1,x+5.1,2.64,2.78,3.85,4.28,FIN,'metal','')
        for px in (x-4.6,x-1.9,x+1.9,x+4.6):
            f.tube((px,-2.35,.1),(px,-2.35,3.95),.1,n=10,slot='metal',color=METALW,caps=False)
        for px in (x-2.4,x+2.4):lamp(f,px,2.5)
        for px in (7.0,25.06):downpipe(f,px,13.1)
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
        for px in (6.5,18.4,36.2):downpipe(f,px,13.1)
        for px in (x-4.6,x+4.6):bollard(f,px,1.6)
    face(m,R[24],R[25],east)

build=turned(draw,A)
