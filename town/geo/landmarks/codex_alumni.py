"""Alumni Gymnasium complex.
MEASURED  Rotated plan, cross hips, pyramid tiers, folded spans and lower links.
FOUND  Brick, white trim, columns, gallery and roof metals in college photos
https://athletics.amherst.edu/facilities/alumni-gymnasium/8
INFERRED  Spacing behind trees and metal roof transitions.
MADE UP  Secondary doors, lights, service equipment and buried levels.
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from old_campus_common import *
from letters import sign

NAME = 'codex_alumni'
IDS = ['toa-16898']
RED, WHITE, GREY = '#903e24', '#e3e0d6', '#b0b0a9'


def rect(a,b,c,d):
    return [(a,c),(b,c),(b,d),(a,d)]


def tier(m,x,y,w,d,z,u,v,h,color,slot='roof_slate'):
    low, high = rect(x-w,x+w,y-d,y+d), rect(x-u,x+u,y-v,y+v)
    for i in range(4):
        m.poly([(*low[i-1],z),(*low[i],z),(*high[i],h),(*high[i-1],h)],slot,shade(color,(.94,1.04,.98,1.02)[i]) if slot=='roof_slate' else color)
    m.poly([(*p,h) for p in high],'roof_membrane',color)


def fieldhouse(m,lod):
    # Three pairs of ruled surfaces sharing the longitudinal spine.
    x0 = 32.55
    n = 3 if lod else 8
    for j in range(3):
        cy = -59.3+j*17.9
        def point(i,k):
            x,y = 17.75*i/n, 8.95*k/n
            z = min(12.27-.059*abs(x*y), 2.86+(17.75-abs(x))*(1.43-.103*abs(y)))
            return x0+x,cy+y,z
        for i in range(-n,n):
            for k in range(-n,n):
                a,b,c,d = point(i,k),point(i+1,k),point(i+1,k+1),point(i,k+1)
                m.poly([a,b,c],'roof_seam','#fffcf9',True)
                m.poly([c,d,a],'roof_seam','#fffcf9',True)
        for side in (-1,1):
            x=x0+side*17.75
            face(m,(x,cy-side*8.95),(x,cy+side*8.95),
                 lambda f,L:wall(f,L,-1.2,2.86,RED,[W(8.95,8.4,.75,2.58,bars=(7,1),head=None)],lod))
            if not lod:
                m.box(x-.22,x+.22,cy-8.95,cy-8.52,-1.2,2.91,'concrete',WHITE)
    for side,y in [(-1,-68.25),(1,-14.55)]:
        for i in range(-n,n):
            a,b = [point(t,side*n) for t in (i,i+1)]
            if side>0:a,b=b,a
            m.poly([(a[0],y,-1.2),(b[0],y,-1.2),b,a],'brick',RED)
        if not lod:
            for x in bays(35.5,8):
                h=12.1-.53*abs(x-17.75)
                m.box(14.7+x,15+x,y-.15,y+.15,-1,h,'concrete',WHITE)


def court_base(f,lod):
    # Solid rusticated storey flush with the column bases. The gallery above is open.
    w=Mesh()
    doors=(2.05,6,9.95)
    if lod:wall(w,12,-1.2,3.15,WHITE,[W(x,1.83,.12,2.85,door=True) for x in doors],1,'stone')
    else:
        # Stone reveals and three pairs of panelled leaves.
        for a,b in ((0,1.135),(2.965,5.085),(6.915,9.035),(10.865,12)):
            q(w,a,b,-1.2,3.15,0,WHITE,'stone')
            bx(w,a,b,0,.06,-1.2,.93,'#a3907b',skip='bldr')
            for j in range(5):
                q(w,a,b,.98+.42*j,1.002+.42*j,.009,'#aea99f','stone')
        for x in doors:
            for t in (x-.915,x+.915):
                bx(w,t-.055,t+.055,-.21,.07,.12,2.86,WHITE,skip='bud')
            bx(w,x-.96,x+.96,-.21,.08,2.85,3.15,WHITE,skip='bu')
            bx(w,x-.92,x+.92,-.22,.19,-1.2,.12,STONE,skip='bd')
            for side in (-1,1):
                c=x+.44*side
                q(w,c-.44,c+.44,.12,2.85,-.18,'#362526','wood')
                for z,h in ((.27,.52),(.94,.46),(1.55,.45),(2.16,.52)):
                    bx(w,c-.318,c+.318,-.18,-.131,z,z+h,'#4d3430','wood')
                    q(w,c-.279,c+.279,z+.045,z+h-.045,-.119,'#291d21','wood')
                bx(w,c-.24,c+.24,-.18,-.077,2.71,2.81,DARK,'metal')
                bx(w,c-.41,c+.41,-.18,-.15,.14,.23,METAL,'metal')
                t=x+side*.105
                bx(w,t-.022,t+.022,-.18,-.06,1.02,1.34,'#bca87d','metal')
            bx(w,x-.027,x+.027,-.18,-.09,.13,2.84,METAL,'metal')
        for x in (3.92,8.08):
            bx(w,x-.09,x+.09,0,.18,1.98,2.42,IRON,'metal')
            w.lathe([(.08,1.86),(.14,1.95),(.2,2.42)],8,(x,-.28),'glass','#acada2')
            w.lathe([(.21,2.42),(.21,2.49),(.11,2.64),(.022,2.67),(.02,2.87)],8,(x,-.28),'metal',IRON)
            bx(w,x-.13,x+.13,.13,.43,1.83,1.94,IRON,'metal','')
        bx(w,7.09,7.25,0,.055,1.11,1.36,IRON,'metal')
        bin_(w,8.16,.43)
        # Crossed balusters between the four column plinths.
        for a,b in ((1.1,3.59),(4.7,7.3),(8.41,10.9)):
            for z in (3.72,4.4):
                bx(w,a,b,.1,.15,z,z+.042,IRON,'metal','')
            for j in range(4):
                u=a+.012+j*(b-a)/4
                bx(w,u,u+.03,.11,.14,3.61,4.42,IRON,'metal','')
                v=u+(b-a)/4
                w.tube((u,-.12,3.74 if j%2 else 4.38),(v,-.12,4.38 if j%2 else 3.74),.016,n=4,color=IRON,caps=False)
    f.add(w,at=(0,-3.5,0))
    for t in (0,12):
        bx(f,t-.04,t+.04,0,3.5,-1.2,3.15,WHITE,skip='budf')


def draw(m,b,lod,pieces):
    def block(a,b,c,d,z,style='low',skip=(),base=-1.2,roof='#f4f5f2'):
        ring=rect(a,b,c,d)
        y_is_north=c>55
        for i,p in enumerate(ring):
            if i in skip:continue
            def side(f,L):
                ops=[]
                if style=='low' and y_is_north and i==2:
                    wall(f,L,base,z,RED,[],lod)
                    for x in bays(L,9):
                        q(f,x-1,x+1,6,7.25,.04,WHITE,'stone')
                        q(f,x-.88,x+.88,6.13,7.12,.06,GLASS,'glass')
                elif style=='low':
                    for x in bays(L,max(1,round(L/3.3)),.45):
                        if a==-43.8 and i in (1,3) and abs(x-L/2)<6.4:continue
                        if a==2.4 and i in (0,2) and (abs(x-L/2)<6 or (i==0 and c<0)):continue
                        if not lod and a==-43.8 and i in (1,3):
                            bx(f,x-.65,x+.65,0,.16,.55,.7,STONE,skip='b')
                            bx(f,x-.62,x+.62,0,.07,2.46,2.58,WHITE,skip='b')
                            for t in (x-.49,x+.49):
                                bx(f,t-.035,t+.035,-.19,-.11,.72,2.44,FRAME,'paint')
                            bx(f,x-.48,x+.48,-.19,-.105,1.55,1.6,FRAME,'paint')
                        ops.extend([W(x,1.35,3.98,7.04,bars=(2,4),sill=False,head=None),W(x,1.05,.7,2.45,bars=(1,1),head=None,sill=False)])
                    wall(f,L,base,3.32,WHITE,ops[1::2],lod,'stone')
                    wall(f,L,3.32,z,RED,ops[::2],lod)
                    if not lod:bx(f,0,L,0,.15,3.22,3.47,WHITE)
                elif style=='hall':
                    for x in bays(L,5):
                        ops.append(W(x,4.5,4.7,6.5,frame=DARK,bars=(5,1),head=None,sill=False))
                    if i==0:
                        ops.extend(W(x,2.25,.1,2.2,door=True,leaf=IRON) for x in (15,35))
                    elif i==3:ops.append(W(5,2.12,.1,2.2,door=True,leaf=METAL))
                    wall(f,L,base,z,'#b46540',ops,lod)
                    for x in [L*t/5 for t in range(6)]:
                        bx(f,max(.02,x-.45),min(L-.02,x+.45),0,.24,base,z-.1,WHITE,skip="bud")
                elif style=='clerestory':
                    for x in bays(L,round(L/3.6)):
                        ops.append(W(x,1.95,z-1.7,z-.64,bars=(3,1),head=None,sill=False))
                    wall(f,L,base,z,RED,ops,lod)
                else:
                    if L>7 and i==0:
                        ops=[W(L/2,2.1,.12,2.22,door=True,leaf=DARK)]
                        if not lod:lamp(f,L/2+1.5,2.35)
                    wall(f,L,base,z,RED,ops,lod)
                    if not lod and L>9:louvre(f,1.8,2,1.4,2.35)
                if not lod:bx(f,0,L,0,.29,z-.38,z,WHITE)
                if not lod:bx(f,0,L,0,.12,z-.61,z-.46,WHITE)
            face(m,p,ring[(i+1)%4],side)
        m.poly([(*p,z) for p in ring],'roof_membrane',roof)

    def portico(x,y,yaw,main=False):
        f=Mesh()
        xs=(-3.95,0,3.95)
        if main:court_base(f,lod)
        else:wall(f,12,-1.2,3.28,WHITE,[W(6+t,1.95,.16,2.26,door=True,leaf=DARK) for t in xs],lod,'stone')
        wall(f,12,3.28,11.3,RED,[W(6+t,1.72,4,7.45,bars=(2,5)) for t in xs],lod)
        bx(f,0,12,0,3.8,3.15,3.6,WHITE,'stone','')
        cap=12.15 if abs(yaw)==math.pi/2 else 11.47
        bx(f,0,12,0,4.1,10.45,cap,WHITE,'stone','')
        for t in xs:
            q(f,5+t,7+t,8.94,9.7,.08,WHITE,'stone')
        for t in (.55,4.15,7.85,11.45):
            if lod:bx(f,t-.35,t+.35,2.85,3.7,3.6,10.45,WHITE,'stone','')
            else:column(f,t,3.29,3.6,10.45,.44,n=9,color=WHITE)
            if not main:bx(f,t-.46,t+.46,2.85,3.72,-1.2,3.15,WHITE,'stone','')
        if not lod:
            if not main:
                for t in (4,8):lamp(f,t,2.45)
            if main:sign(f,'AMHERST ALUMNI GYMNASIUM',6,-4.1,10.71,.44,color=DARK,depth=.025)
        pitched(f,-.18,12.18,-4.1,8,cap,26,'v',over=.19,color='#ccc6c2',gable=WHITE,lod=lod)
        m.add(f,at=(x-6*math.cos(yaw),y-6*math.sin(yaw),0),yaw=yaw)

    # Main cross and two opposing courtyard pavilions.
    block(-43.8,-.8,13,65.4,8.64,skip=(0,))
    block(-43,-.81,3.9,13,7.94,'service',skip=(0,2),roof='#b7a896')
    block(-35.4,-9.2,23.1,54.3,12.2,'clerestory',base=8.55)
    tier(m,-22.3,38.7,13.55,16,12.2,5.9,8.35,16.2,'#bebeba')
    tier(m,-22.3,38.7,5.95,8.4,16.23,1.35,3.8,18.38,'#bebeba')
    for x,yaw in [(-44.24,-math.pi/2),(-.36,math.pi/2)]:
        block(min(x,-22),max(x,-22),32.22,45.18,12.13,"clerestory",skip=(1,3),base=8.6)
        portico(x,38.7,yaw,x> -22)
        pitched(m,min(x,-22)+.23,max(x,-22)-.23,32.2,45.2,12.15,27,over=.25,color='#bebeba',gable=WHITE,lod=lod)
    for y,direction in [(3,1),(68.7,-1)]:
        half=13.3 if direction==1 else 7.5
        block(2.4,46,y-half,y+half,8.63)
        for a in (2.46,36.54):
            c=y+direction*half
            block(a,a+9.4,min(c,c+direction*2.75),max(c,c+direction*2.75),8.68,skip=(0 if direction==1 else 2,))
        block(10,38.2,y-half,y+half,11.07,'clerestory',base=8.55)
        tier(m,24.1,y,14.4,half+.4,11.08,5.65,max(.3,half-6.85),15.43 if direction==1 else 14.98,'#b2b2af')
        portico(24.1,y+direction*(half-1),math.pi if direction==1 else 0)
    portico(24.1,76.25,math.pi)
    block(-.8,2.4,61.6,65.01,8.58,'service')
    block(-.8,2.4,4.02,15.7,8.59,'service')
    block(2.9,15,-48,-14.52,2.86,'service')
    block(7.6,45.9,-14.52,-10.3,6.72,'service')
    block(46.35,54,-13.9,-6.4,3.06,'service')
    block(-47.1,2.9,-45.8,4.3,7.22,'hall')
    # Open south shelter with sloped standing-seam deck and a folded front edge.
    m.extrude([(-49.85,3.41),(-45.77,4.37),(-45.77,4.54),(-49.85,3.58)],
              -37.4,-6.8,'metal_panel','#c8cdcf')
    if not lod:
        for x in (-37,-27,-17,-7.2):
            m.box(x-.08,x+.08,-49.5,-49.34,-.26,3.54,'metal',DARK)
            m.box(x-.18,x+.18,-49.6,-49.24,-.5,.36,'concrete',STONE)
            m.tube((x,-49.42,2.78),(x,-48.42,3.81),.052,n=5,color=DARK,caps=False)
        m.box(-37.42,-6.78,-49.94,-49.81,3.37,3.54,'metal',METAL)
        for x in (-32.1,-12.1):
            m.box(x-1.16,x+1.16,-46.2,-45.8,-.4,.1,'concrete',STONE)
        for y in (30.8,46.6):
            face(m,(-.8,y-1.2),(-.8,y+1.2),lambda f,L:bench(f,1.2,.65))
    block(-52,-47.1,-26.5,-15,3.39,'service',skip=(1,))
    # Three pitches meet the west wall, with the short hip facing the drive.
    a,b,c,d=rect(-52.18,-47.06,-26.68,-14.82)
    ridge=(-50.42,-20.75,6.12)
    end=(-47.06,-20.75,6.12)
    m.poly([(*a,3.39),(*b,3.39),end,ridge],'roof_slate','#988084')
    m.poly([(*c,3.39),(*d,3.39),ridge,end],'roof_slate','#83655c')
    m.poly([(*d,3.39),(*a,3.39),ridge],'roof_seam','#b9d2e0')
    tier(m,-22.2,-20.9,25.35,25.35,7.24,12.9,12.9,15.02,GREY)
    tier(m,-22.2,-20.9,12.97,12.97,15.04,5.55,5.55,19.62,'#cad5db','metal_panel')
    tier(m,-22.2,-20.9,5.6,5.6,19.67,.45,.45,23.22,GREY)
    block(2.91,9.3,-43,-14.6,4.35,"service",base=2.8)
    fieldhouse(m,lod)
    if not lod:
        for x in (20,27):
            plant(m,x,2,15.45,1.8,1.6,.68)
        plant(m,-34,9,7.95,4,2,1.15)

draw.angle=-13.15
build=turned(draw)
