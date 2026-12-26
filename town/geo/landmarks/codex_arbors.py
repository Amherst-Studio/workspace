"""The Arbors at Amherst.
MEASURED courtyard and angled wings, eave and ridge sections, tall vents.
FOUND paired sash, pale clapboard, trellis, fanlight and columns in
https://arborsassistedliving.com/wp-content/uploads/2025/03/amherst-768x510-1.jpg
INFERRED hip intersections and alternating bays from the aerial and scan.
MADE UP unseen elevations, sash counts away from entry and service hardware.
"""
import math, os, sys
sys.path.insert(0,os.path.dirname(__file__))
from old_campus_common import (turned, face, wall, W, q, bx, column, lamp, pitched,
                               shade, plant, bays, downpipe, Mesh)

NAME='codex_arbors'
IDS=['toa-17012']
TRIM='#eeeae0'
SIDING='#fbefda'
SLATE='#788669'
GLASS='#394851'
OUT=[(-29,-34),(33.7,-34),(33.7,20.7),(-6,47.1),(-29,11.3)]
IN=[(-13.5,-18.6),(18.5,-18.6),(18.5,12.3),(-1.6,25.7),(-12,8.8)]
RIDGE=[(-21.3,-26.1),(26,-26.1),(26,16.5),(-3.55,36.4),(-21.85,9.6)]


def casing(f,o):
    a,b,z,h=o['x0'],o['x1'],o['z0'],o['z1']
    for x in (a,b):
        bx(f,x-.046,x+.046,-.08,.052,z+.01,h,TRIM,'wood')
    bx(f,a-.073,b+.073,0,.077,h,h+.11,TRIM,'wood')
    if not o.get('door'):return
    bx(f,a,b,-.38,.14,z,z+.026,'#aaa89f','metal','bd')
    for x in (a+.13,b-.41):
        bx(f,x,x+.28,-.344,-.27,h-.13,h-.058,'#867e6a','metal')
        f.tube((x+.1,.27,h-.062),(x+.27,.18,h+.028),.016,n=6,color='#82796c')
    for x in (a+.12,(a+b)/2+.12):
        bx(f,x,x+(b-a)/2-.24,-.35,-.326,z+.06,z+.19,'#b69d64','metal')


def facade(m,p,r,lod,n,door=None,paired=True,base=.12,high=6.23,blank=(),bank=False):
    def side(f,L):
        ops=[]
        for j,x in enumerate(bays(L,n) if n else []):
            if j in blank:continue
            for z in ((3.89,) if bank else (.8,3.89)):
                if j==door and z<1:
                    ops.append(W(x,1.68,base,base+2.1,door=True,leaf=TRIM,head=None))
                    continue
                for dx in ((-.61,.61) if paired else (0,)):
                    ops.append(W(x+dx,1.04,z,z+1.52,head=None,depth=.16,
                                 frame=TRIM,glass=GLASS if j%3 else '#46555b',bars=(0,1)))
        wall(f,L,-1.18,high,shade(SIDING,1-.012*(n%3)),ops,lod,'clapboard')
        bx(f,0,L,0,.21,high-.24,high,TRIM,'wood','blr')
        if lod:return
        bx(f,0,L,0,.1,3.04,3.22,TRIM,'wood','blr')
        for x in (0,L-.13):q(f,x,x+.13,.02,high,.025,TRIM,'wood')
        if L>12:downpipe(f,.25,high-.2)
        if door is not None:
            x=bays(L,n)[door]
            lamp(f,x+1.21,2.01)
            bx(f,x-1.18,x+1.18,0,1.25,-1.2,base,'#aba69b','concrete')
        for o in ops:
            if o.get('door') or (o['z0']<1 and door is not None):
                casing(f,o)
            if o.get('door'):continue
            a,b,z=o['x0'],o['x1'],o['z0']
            for x in (a+.37,b-.37):
                q(f,x,x+.025,z+.79,z+1.44,-.117,TRIM,'wood')
            q(f,a+.08,b-.08,z+1.13,z+1.16,-.11,TRIM,'wood')
    face(m,p,r,side)


def portico(m,lod):
    # West projecting entrance, in local coordinates looking straight into the doors.
    def entry(f,L):
        ops=[W(L/2,1.98,.12,2.22,door=True,leaf=TRIM,head=None)]
        for x in (1.1,2.38,4.65,5.9,7.15,9.43,10.68):
            ops.append(W(x,1.04,3.89,5.4,head=None,bars=(2,2),frame=TRIM))
            if abs(x-5.9)>2:ops.append(W(x,1.04,.8,2.33,head=None,bars=(2,2),frame=TRIM))
        wall(f,L,-1.15,6.25,SIDING,ops,lod,'clapboard')
        f.poly([(1.2,0,6.25),(10.6,0,6.25),(5.9,0,9.25)],'clapboard',SIDING)
        if lod:return
        for o in ops:
            if o['z0']<1:casing(f,o)
        bx(f,4.68,7.12,0,.19,2.33,2.4,TRIM,'wood')
        for x in (5.41,6.39):
            bx(f,x-.02,x+.02,-.35,-.301,1,2.03,TRIM,'wood')
            for z in (1.29,1.66):
                bx(f,x-.30,x+.30,-.35,-.297,z,z+.036,TRIM,'wood')
        bx(f,4.69,4.82,0,.08,1.09,1.31,'#837e74','metal')
        q(f,4.71,4.8,1.14,1.22,.088,'#ede4cd','paint')
        # Slatted bench on the sheltered side of the porch.
        for x in (7.77,9.21):
            for d in (.23,.66):
                bx(f,x,x+.073,d,d+.07,.12,.72 if d>.6 else .55,TRIM,'wood')
            bx(f,x,x+.073,.21,.28,.55,1.1,TRIM,'wood')
            bx(f,x-.008,x+.081,.263,.74,.72,.79,TRIM,'wood')
        for j in range(5):
            d=.2+.116*j
            bx(f,7.68,9.38,d,d+.1,.55,.603,TRIM,'wood','d')
        for z in (.76,.92,1.05):
            bx(f,7.7,9.36,.28,.33,z,z+.1,TRIM,'wood')
        arc=[(5.9+1.68*math.cos(t*math.pi/16),-.04,5.74+1.68*math.sin(t*math.pi/16)) for t in range(17)]
        f.poly(arc,'glass',GLASS)
        for a,b in zip(arc,arc[1:]):f.tube(a,b,.086,n=6,color=TRIM)
        for v in arc[2:16:2]:f.tube((5.9,-.065,5.74),(v[0],-.065,v[2]),.025,n=5,color=TRIM)
        inner=[(5.9+.83*math.cos(t*math.pi/10),-.087,5.74+.83*math.sin(t*math.pi/10)) for t in range(11)]
        for a,b in zip(inner,inner[1:]):f.tube(a,b,.032,n=5,color=TRIM)
        bx(f,4.1,7.7,0,.09,5.63,5.76,TRIM)
        for x in (4.56,7.24):lamp(f,x,1.98)
    face(m,(-31,10.1),(-31,-1.7),entry)
    for p,r in [((-31,-1.7),(-29,-1.7)),((-29,10.1),(-31,10.1))]:
        facade(m,p,r,lod,0)
    pitched(m,-31,-15.64,-.5,8.9,6.32,33,over=.32,color=SLATE,lod=lod)
    m.box(-35,-30.94,.12,8.28,3.15,3.69,'wood',TRIM)
    m.box(-41.2,-34.9,.05,8.35,3.14,3.78,'wood',TRIM)
    m.box(-40.55,-35.55,1.25,7.15,3.78,5.02,'wood','#c3c3b5','d')
    pitched(m,-40.55,-35.55,1.25,7.15,5.02,35,axis='v',hip=True,over=.24,color=SLATE,lod=lod)
    for x in (-40.73,-35.36,-32.32):
        for y in (.59,7.81):
            if lod:m.box(x-.21,x+.21,y-.21,y+.21,-.4,3.15,'stone',TRIM)
            else:
                column(m,x,-y,-.05,3.15,.25,10,TRIM)
                m.tube((x,y,.23),(x,y,.31),.306,.27,12,'stone',TRIM)
                m.tube((x,y,2.73),(x,y,2.79),.234,n=12,slot='wood',color=TRIM)
    if lod:return
    m.box(-41.23,-31,.02,8.38,-.45,.12,'concrete','#c6bfb1','d')
    for x in (-40,-38,-36,-34,-32):
        m.box(x,x+.022,.07,8.33,.12,.125,'concrete','#918b80','d')
    m.box(-32.27,-31,3.1,5.3,.12,.141,'paint','#56524b','d')
    for x in (-40.61,-35.49):
        for j in range(29):
            y=1.28+j*.2
            m.box(x-.035,x+.035,y,y+.045,3.79,5.01,'wood',TRIM)
    for y in (1.22,7.18):
        for j in range(24):
            x=-40.48+.202*j
            m.box(x,x+.045,y-.03,y+.03,3.79,5.01,'wood',TRIM)
    for y in (-.1,8.5):
        m.tube((-38.05,y-.08,4.34),(-38.05,y+.08,4.34),.36,n=12,slot='wood',color=TRIM)
    for y in (-.08,8.48):
        curve=[(-41.2+6.3*j/16,y,3.79+1.11*math.sin(math.pi*j/16)) for j in range(17)]
        for a,b in zip(curve,curve[1:]):m.tube(a,b,.102,n=6,color=TRIM)
    for j in range(14):
        y=.18+j*.61
        m.box(-35.1,-30.95,y,y+.14,3.7,3.85,'wood','#76736c')
    for y in (1.15,7.25):
        m.box(-34.75,-30.98,y-.1,y+.1,-.9,.14,'concrete','#aba89f')


def draw(m,b,lod,pieces):
    for i in range(5):
        j=(i+1)%5
        for loop,inside in [(OUT,False),(IN,True)]:
            a,c=(j,i) if inside else (i,j)
            p,r=loop[a],loop[c]
            if inside and i==4:
                # The court wall sets back at the low dining wing.
                for start,stop,outer in [(-18.6,-6.4,-13.49),(-6.4,8.8,-15.52)]:
                    a0,a1=[(-21.3-.55*(v+26.1)/35.7,v,9.34) for v in (start,stop)]
                    m.poly([(outer,start,6.21),(outer,stop,6.21),a1,a0],'roof_asphalt',SLATE)
                    facade(m,(outer,start),(outer,stop),lod,3)
                m.poly([(*RIDGE[0],9.37),(-21.42,-18.6,9.34),(-13.49,-18.6,6.21)],'roof_asphalt',SLATE)
                m.poly([(-21.84,8.8,9.34),(-15.52,8.8,6.21),(-12,8.8,6.23),(*RIDGE[4],9.37)],'roof_asphalt',SLATE)
                facade(m,(-13.49,-6.4),(-15.52,-6.4),lod,0)
                facade(m,(-15.52,8.8),(-12,8.8),lod,0)
                continue
            if inside and i==1:
                # Valley above the recessed corner where the east wing meets the south.
                v=(23.4,-21.35,7.38)
                e=(26,-18.15,9.37)
                k=(26,-26.1,9.37)
                for pts in [[(*p,6.23),(*r,6.23),v,e],[e,(*RIDGE[2],9.37),(*p,6.23)],
                            [v,(*r,6.23),k],[e,v,k]]:
                    m.poly(pts,'roof_asphalt',SLATE)
            else:
                m.poly([(*p,6.23),(*r,6.23),(*RIDGE[c],9.37),(*RIDGE[a],9.37)],'roof_asphalt',SLATE)
            if not lod and inside:
                m.tube((*RIDGE[i],9.38),(*RIDGE[j],9.38),.085,n=5,color='#454b50',caps=False)
            if inside:
                facade(m,p,r,lod,[7,7,5,4,5][i],{0:3,2:2}.get(i),blank=())
            elif i==4:
                facade(m,p,(-29,10.1),lod,0)
                facade(m,(-29,-1.7),r,lod,7,1,base=.08,blank=(4,5,6))
            else:
                facade(m,p,r,lod,[14,12,10,9][i],{3:4}.get(i),bank=i==1,blank={0:(0,1,12,13),1:(0,1),2:(8,9),3:(0,1)}.get(i,()))
    # End pavilions stand proud of the long wings.
    for x,y,w,d in [(-33.3,-36.3,11.4,10.7),(21.4,-36,12.48,11.3)]:
        facade(m,(x,y),(x+w,y),lod,3)
        facade(m,(x,y+d if x<0 else -34.1),(x,y),lod,2 if x<0 else 0)
        facade(m,(x+w,y),(x+w,y+d if x>0 else -34.1),lod,2 if x>0 else 0,bank=x>0)
        pitched(m,x,x+w,y,y+d,6.26,33 if x<0 else 24,hip=True,over=.26,color=SLATE,lod=lod)
    # West return and the short hipped ridge at the southwest corner.
    facade(m,(-32.1,-18.3),(-32.1,-25.6),lod,2)
    facade(m,(-29,-18.3),(-32.1,-18.3),lod,1,0,base=-.21)
    pitched(m,-32.1,-20,-33.6,-18.3,6.24,26,axis='v',hip=True,over=.19,color=SLATE,lod=lod)

    end=Mesh()
    facade(end,(0,0),(11.3,0),lod,3)
    facade(end,(11.3,0),(11.3,10.7),lod,2)
    facade(end,(0,10.7),(0,0),lod,2)
    # Transverse short ridge ahead of the main ridge, with a hip toward the drive.
    pitched(end,0,11.3,0,10.7,6.27,32,hip=True,over=.22,color=SLATE,lod=lod)
    for a,c in [(1.4,6.24),(18.6,6.24)]:
        pts=[(-.6,a,c),(5.8,a,c),(5.8,10,9.56),(-.6,10,9.56)]
        end.poly(pts if a<10 else pts[::-1],'roof_asphalt',SLATE)
    end.poly([(5.8,1.4,6.24),(11.4,2.2,6.24),(5.8,10,9.56)],'roof_asphalt',SLATE)
    end.poly([(11.4,2.2,6.24),(11.4,17,6.24),(5.8,10,9.56)],'roof_asphalt',SLATE)
    end.poly([(11.4,17,6.24),(5.8,18.6,6.24),(5.8,10,9.56)],'roof_asphalt',SLATE)
    pitched(end,2.35,9.1,.2,10.7,6.25,34,over=.13,color=SLATE,gable=SIDING,lod=lod)
    m.add(end,(1.5,45.4,0),yaw=math.radians(146.3))
    portico(m,lod)
    pitched(m,-31,-20,-6.5,10,6.2,27,axis='v',hip=True,over=.16,color=SLATE,lod=lod)
    m.box(-30.95,-28.96,-6.4,-1.72,-1,6.22,'clapboard',SIDING,'url')
    facade(m,(-30.98,-1.71),(-30.98,-6.41),lod,1)
    m.box(-8.11,-5.55,-5.29,.12,-.89,3.86,'clapboard',SIDING,'l')
    m.box(-15.53,-8.02,-6.39,-.22,3.74,3.95,'roof_membrane','#babbb6','d')

    # Lower court wing, membrane and plant.
    m.box(-15.6,-8,-.2,8.2,-1.15,4.39,'clapboard',SIDING,'lur')
    m.box(-15.69,-7.92,-.26,8.28,4.39,4.53,'roof_membrane','#d3d3d1','d')
    def patio(f,L):
        ops=[W(4.2,1.76,.11,2.21,door=True,leaf=TRIM,head=None)]
        for x in (1.72,6.68):
            ops.append(W(x,2.16,.78,2.79,bars=(2,1),head=None,frame=TRIM))
        wall(f,L,-1.15,4.39,SIDING,ops,lod,'clapboard')
        if not lod:lamp(f,5.31,2)
    face(m,(-8,-.2),(-8,8.2),patio)
    plant(m,-11.4,-4,3.94,1.3,1.8,.79,lod)
    # Raised cross gable and its circular vent above the lower fanlight gable.
    pitched(m,-28.1,-18.65,-5.2,7.6,6.79,35,gable=SIDING,over=.12,color=SLATE,lod=lod)
    m.box(-28.16,-27.86,-.18,2.56,10.16,11.57,'clapboard',SIDING,'d')
    m.box(-28.22,-27.8,-.25,2.63,11.57,11.72,'metal',TRIM,'d')
    m.tube((-28.1,1.2,9.94),(-28.25,1.2,9.94),.61,n=16,slot='metal',color='#79807d')
    if not lod:
        for j in range(8):
            m.box(-28.28,-28.22,.76,1.64,9.55+j*.1,9.59+j*.1,'metal',TRIM)
    for x,y,ang in [(3.5,-26,0),(26,-12,90),(-14.5,19.5,56.3),(10.5,27,-33.7)]:
        f=Mesh()
        f.box(-1.7,1.7,-1.44,1.44,7.2,10.47,'clapboard',SIDING,'d')
        f.box(-1.79,1.79,-1.54,1.54,10.47,10.64,'metal',TRIM,'d')
        if not lod:
            for t in (-1,1):
                f.tube((0,t*1.43,9.86),(0,t*1.49,9.86),.52,n=16,slot='metal',color='#696f71')
                for z in range(6):
                    f.box(-.37,.37,t*1.51-.025,t*1.51+.025,9.58+z*.11,9.62+z*.11,'metal','#a7a9a4')
        m.add(f,(x,y,0),yaw=math.radians(ang))


draw.angle=-10.4
build=turned(draw)
