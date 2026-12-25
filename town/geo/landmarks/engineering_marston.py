"""Marston Hall, UMass Amherst (record toa-4442; the record name "Marcus Hall" is wrong, the position is Marston's).

KNOWN (record ring and laser roof): U-shaped outline open to the north, flat roof 12.6 m, two small north stair
 projections, stair positions at the south centre, west side and north-west.
READ (search summaries of the UMass YouMass entry and Wikidata; pages themselves bot-checked, not opened): built
 1950-54 in two phases, Appleton & Stearns, neoclassical; machine-made brick in common bond, brick corner quoins,
 narrow limestone frieze and cornice tying three wings; central block of nine bays with the entrance in the middle,
 entrance entablature, carved plaque in a swan's-neck surround; stair extensions with large round-headed sash
 windows in brick arches with limestone keystones; two penthouse towers.
INFERRED: which faces are which; storey heights; the nine bays as 4 + wide centre + 4.
INVENTED: window sizes and glazing bars, wing bay counts, door design, penthouse places, roof plant, rear doors,
 colours. No photograph was seen."""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from engineering_common import *

NAME='engineering_marston'
IDS=['toa-4442']
A=24.06
BRICK='#9b5141';BRICK2='#8d4738';QUOIN='#ae6c55';LIME='#cdc6b4';LIME2='#bfb8a6';FRAME='#dcd8cc';DOOR='#3f4a44'

R=[(33.71,18.86),(26.27,18.86),(26.27,20.72),(21.7,20.71),(21.69,19.01),(14.1,19.01),(14.1,6.27),(-13.98,6.26),
   (-13.99,19.03),(-21.45,19.03),(-21.44,20.7),(-25.99,20.69),(-25.99,19.04),(-33.63,19.04),(-33.63,-15.75),
   (-14.07,-15.75),(-14.07,-14.61),(-2.71,-14.61),(-2.71,-15.72),(2.81,-15.72),(2.82,-14.56),(14.11,-14.56),
   (14.12,-15.7),(33.71,-15.7)]
TOP=12.63
FLOORS=((1.95,4.25),(5.4,7.7),(8.75,10.75))
BAYS={14:6,16:4,20:4,22:6,23:11,0:2,4:2,5:4,6:9,7:4,8:2,12:2,13:11}

def sash(x,w,a,b,floor):
    return W(x,w,a,b,nv=2,nh=(.25,.5,.75),frame=FRAME,d=.2,sill=LIME,head=LIME if floor==0 else None,reveal=BRICK2)

def ops(i,L,lod):
    o=[]
    if i in(2,10):                                   # stair extensions
        o=[W(L/2,2.3,4.7,10.8,arch=LIME,nv=3,nh=(.14,.28,.42,.56,.7,.84),frame=FRAME,d=.25,sill=LIME),
           W(L/2,1.7,.2,3.0,door=True,nv=1,nh=(.8,),frame=DOOR,d=.3,head=LIME)]
    elif i==18:                                      # frontispiece: doors, then a tall window a floor
        o=[W(L/2,2.3,.92,3.95,door=True,nv=3,nh=(.72,),frame=DOOR,d=.45,glass=GLASS)]
        o+=[W(L/2,2.0,7.2,8.1,nv=2,frame=FRAME,d=.2,sill=LIME),W(L/2,2.0,8.75,10.75,nv=2,nh=(.33,.66),frame=FRAME,d=.2,sill=LIME,head=LIME)]
    elif i in BAYS:
        n=BAYS[i];m=.55 if i in(16,20) else .75
        for x in bays(L,n,m):
            if i==13 and abs(x-(19.04+4.2))<1.7:     # west side door (recorded stoop)
                o+=[W(x,1.9,.55,3.6,door=True,nv=1,nh=(.78,),frame=DOOR,d=.35,head=LIME)]
                for k,(a,b) in enumerate(FLOORS[1:]):o+=[sash(x,1.45,a,b,k+1)]
                continue
            w=1.45
            o+=[W(x,w,.22,.98,nv=2,frame=FRAME,d=.18)]
            for k,(a,b) in enumerate(FLOORS):o+=[sash(x,w,a,b,k)]
    if not lod:
        for p in o:
            if not p.get('head') and not p.get('arch'):p['soldier']=True
    return o

def quoins(f,L,at_start,at_end):
    z=1.36;k=0
    while z<11.05:
        w=.85 if k%2==0 else .52
        if at_start:bx(f,0,w,0,.06,z,z+.36,QUOIN,'brick')
        if at_end:bx(f,L-w,L,0,.06,z,z+.36,QUOIN,'brick')
        z+=.41;k+=1

QC={14:(1,0),13:(0,1),23:(1,0),22:(0,1),0:(1,0),12:(0,1)}   # which ends of an edge carry quoins

GAPS={2:(None,.85),10:(None,.85),13:(19.04+4.2,.95),18:(None,1.31)}   # edge: (door centre, half width)

def front(f,L):
    c=L/2
    # limestone door surround: pilasters, entablature, plaque with a swan's-neck head
    for s in (-1,1):
        x=c+s*1.55
        bx(f,x-.28,x+.28,0,.16,1.2,3.85,LIME,'stone')
        bx(f,x-.34,x+.34,0,.22,.9,1.2,LIME2,'stone')
        bx(f,x-.34,x+.34,0,.22,3.85,4.05,LIME2,'stone')
    bx(f,c-1.95,c+1.95,0,.2,4.05,4.55,LIME,'stone')
    bx(f,c-2.15,c+2.15,0,.42,4.55,4.72,LIME2,'stone')
    bx(f,c-1.1,c+1.1,0,.07,4.9,6.15,LIME,'stone')
    bx(f,c-.85,c+.85,.07,.09,5.1,5.95,'#aea794','stone')
    for s in (-1,1):                                 # scroll pediment
        P=[(c+s*(1.35-1.1*t),6.15+.55*math.sin(t*math.pi/2)**1.5) for t in (0,.25,.5,.75,1)]
        for (x0,z0),(x1,z1) in zip(P,P[1:]):
            q4=[(x0,-.12,z0),(x1,-.12,z1),(x1,-.12,z1+.2),(x0,-.12,z0+.2)]
            f.poly(q4 if s<0 else q4[::-1],'stone',LIME)
            t4=[(x0,-.12,z0+.2),(x1,-.12,z1+.2),(x1,0,z1+.2),(x0,0,z0+.2)]
            f.poly(t4 if s<0 else t4[::-1],'stone',LIME)
        bx(f,c+s*.25-.13,c+s*.25+.13,0,.16,6.68,6.92,LIME,'stone')
    f.lathe([(.01,6.15),(.17,6.35),(.1,6.55),(.19,6.75),(.02,7.0)],8,(c,-.12),'stone',LIME)
    for s in (-1,1):lamp(f,c+s*2.3,2.6)
    # landing, flight and side cheeks
    bx(f,c-2.6,c+2.6,0,1.5,-.4,.9,'#b5afa2','concrete')
    steps(f,c-2.1,c+2.1,.9,1.5,.34)
    for s in (-1,1):
        bx(f,c+s*2.6-.28,c+s*2.6+.28,1.5,3.2,-.4,.75,BRICK2,'brick','')
        bx(f,c+s*2.6-.34,c+s*2.6+.34,1.45,3.26,.75,.9,LIME,'stone','')
        rail(f,[(c+s*2.45,-.15,.9),(c+s*2.45,-1.45,.9)],.95)

def stoop(f,x,h,w=2.8):
    bx(f,x-w/2,x+w/2,0,1.4,-.4,h,'#b0aa9d','concrete')
    steps(f,x-w/2+.2,x+w/2-.2,h,1.4)
    bx(f,x-w/2+.1,x+w/2-.1,0,1.2,3.75,3.92,LIME,'stone','')
    lamp(f,x+w/2+.25,2.3)

def draw(m,b,lod):
    n=len(R)
    for i in range(n):
        a,c=R[i],R[(i+1)%n]
        def fn(f,L,i=i):
            O=ops(i,L,lod)
            wall(f,L,-1.2,TOP,BRICK,O,lod,'brick')
            if lod:return
            for o in O:
                if o.get('soldier') and o['x1']-o['x0']<1.8 and o['z0']>1:
                    q(f,o['x0']-.09,o['x1']+.09,o['z1'],o['z1']+.26,.012,'#7f3d30')
            if i in QC:quoins(f,L,*QC[i])
            if i in GAPS:
                x,h=GAPS[i];x=L/2 if x is None else x
                bx(f,0,x-h,0,.08,1.12,1.34,LIME,'stone');bx(f,x+h,L,0,.08,1.12,1.34,LIME,'stone')
            if i==18:front(f,L)
            if i==13:stoop(f,19.04+4.2,.55)
            if i==10:stoop(f,L/2,.2,3.4)
            if i==2:stoop(f,L/2,.2,3.4)
            if i in(5,7):downpipe(f,.45,11.1)
            if i==6:
                for x in (.45,L-.45):downpipe(f,x,11.1)
        face(m,a,c,fn)
    band(m,R,1.12,1.34,.08,LIME,skip=tuple(GAPS))    # water table (broken at the doors)
    band(m,R,11.12,11.42,.06,LIME)                   # limestone frieze
    band(m,R,11.68,11.86,.16,LIME2)
    band(m,R,11.86,12.0,.34,LIME)                    # cornice
    deck(m,R,11.95,TOP,lod,cope=LIME,inner=BRICK2)
    for s in (-1,1):                                 # the two brick penthouse towers
        x0,x1=sorted((s*7.6,s*12.8));y0,y1=-10.5,-3.5
        P=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
        for i in range(4):
            def fn(f,L,i=i):
                q(f,0,L,11.9,15.6,0,BRICK)
                if lod:return
                if i in(0,2):
                    for x in (L*.3,L*.7):louvre(f,x-.55,x+.55,13.1,14.8,step=.28)
                else:louvre(f,L/2-1.2,L/2+1.2,13.1,14.8,step=.28)
            face(m,P[i],P[(i+1)%4],fn)
        m.box(x0-.12,x1+.12,y0-.12,y1+.12,15.6,15.82,'stone',LIME,'')
        if not lod:
            m.box(x0-.07,x1+.07,y0-.07,y1+.07,15.05,15.2,'stone',LIME2,'')
            for cx in (x0,x1):                       # corner piers so the towers are not plain cubes
                for cy in (y0,y1):m.box(cx-.22,cx+.22,cy-.22,cy+.22,11.9,15.05,'brick',BRICK2,'du')
    for x,y in ((-25,10),(-25,-6),(24,8)):unit(m,x,y,11.95,3.6,2.4,1.5,lod)
    if lod:return
    for x,y in ((-30,0),(-28,14),(-5,-3),(3,-3),(28,-8),(19,12),(29,14)):
        m.tube((x,y,11.93),(x,y,12.9),.17,n=8,slot='metal',color=METAL)
        m.tube((x,y,12.9),(x,y,13.0),.27,n=8,slot='metal',color=DARK)
    m.box(18,23,-3,1,11.93,12.7,'metal_panel','#8d9190','d')
    for x0 in (-22,-18,16):                          # pitched-glass skylights and a duct run between the towers
        m.box(x0,x0+2.6,5-9,5-6.6,11.93,12.35,'metal','#8d9190','d')
        m.box(x0+.12,x0+2.48,-3.88,-1.72,12.35,12.46,'glass',GLASS_C,'d')
    m.box(-7.4,7.4,-7.6,-6.8,12.25,12.75,'metal_panel','#9ca0a0','')
    for x in (-6,-2,2,6):m.box(x-.08,x+.08,-7.5,-6.9,11.93,12.25,'metal',DARK,'du')
    def court(f,L):                                  # service door, hoist beam, cabinets and plant in the court
        x=L*.5
        bx(f,x-1.3,x+1.3,0,1.3,-.4,.14,'#b0aa9d','concrete')
        bx(f,x-.85,x+.85,0,.06,.14,2.45,'#565d58','metal')
        bx(f,x-.02,x+.02,.06,.08,.2,2.4,DARK,'metal')
        bx(f,x-1.3,x+1.3,0,1.2,2.75,2.95,LIME,'stone','')
        for s in (-1.1,1.1):f.tube((x+s,-1.0,2.75),(x+s,-.02,2.0),.035,n=5,slot='metal',color=IRON,caps=False)
        lamp(f,x+1.3,2.2)
        meterbank(f,x-6,-.02)
        for k in (4.5,7.2):
            bx(f,x+k,x+k+1.9,.4,1.5,.1,1.25,'#989c9b','metal_panel')
            bx(f,x+k-.15,x+k+2.05,.25,1.65,-.4,.1,CONC2,'concrete')
        for dx in (-9,9.8):bollard(f,x+dx,1.9)
    face(m,R[6],R[7],court)

build=turned(draw,A)
