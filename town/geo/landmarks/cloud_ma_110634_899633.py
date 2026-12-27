"""Central Rock Gym, tall hall.
MEASURED USGS MA_Western_1_B24. See research for fit and datum.
FOUND west entrance and north corner, Berkshire Design project photographs
https://www.berkshiredesign.com/retail-mixed-use-hospitality-corporate/central-rock-climbing-gym
INFERRED window spacing, white casing dimensions and cupola details.
INVENTED service fittings and unseen returns. No extension across the gap.
"""
from math import atan2, pi
import numpy as np
from mesh import Mesh
from letters import sign

NAME = 'hadley_climbing_hall'
IDS = ['ma-110634_899633']
WHITE = '#f1efe8'
WALL = '#dfd9cf'
DARK = '#454649'


def west(lod):
    """West elevation in metres from the north corner."""
    w = Mesh()
    span = 26.982
    def trim(a, b, bottom, top, depth=.085, colour=WHITE, inner=.01):
        w.box(a, b, -depth, inner, bottom, top, 'paint', colour, skip='blr' if a == 0 and b == span else 'b')

    def panel(a, b, bottom, top):
        w.poly([(a,0,bottom), (b,0,bottom), (b,0,top), (a,0,top)], 'clapboard', WALL)

    def opening(a, b, bottom, top, door=False):
        depth = .23 if door else .15
        w.box(a,b,depth,depth+.035,bottom,top,'glass','#435763',skip='lrudb')
        for x in (a,b-.105):
            trim(x,x+.105,bottom,top,.065,WHITE,depth+.02)
        for z in (bottom,top-.105):
            trim(a+.105,b-.105,z,z+.105,.055,WHITE,depth+.02)
        if not lod:
            c = (a+b)/2
            if door:
                for x in (c-1,c,c+1):
                    trim(x-.043,x+.043,bottom+.105,top-.105,-.08,'#bec0bb',depth)
                for z in (2.13,2.73):
                    trim(a+.11,b-.11,z,z+.09,-.07,'#c9cac4',depth)
                for x in (c-.15,c+.15):
                    w.tube((x,.012,.86),(x,.012,1.4),.022,slot='metal',color=DARK)
                    for z in (.9,1.34):
                        w.tube((x,.01,z),(x,.23,z),.02,slot='metal',color=DARK)
            else:
                trim(c-.017,c+.017,bottom+.105,top-.105,-.105,WHITE,depth)
                for f in (1/3,2/3):
                    z = bottom+f*(top-bottom)
                    trim(a+.105,b-.105,z,z+.032,-.098,WHITE,depth)

    entrance = 3.58
    panel(0,entrance-1.68,-1.2,3.53)
    panel(entrance+1.68,span,-1.2,3.53)
    opening(entrance-1.68,entrance+1.68,0,3.53,True)
    panel(entrance-1.68,entrance+1.68,-1.2,0)
    panel(0,span,3.53,7.04)
    start = 0
    for centre in (3.58,10.32,16.72,23.36):
        for dx in (-1.94,0,1.94):
            x = centre+dx
            panel(start,x-.81,7.04,8.89)
            opening(x-.81,x+.81,7.04,8.89)
            start = x+.81
        if not lod:
            trim(centre-.21,centre+.21,6.52,6.79,.24,DARK)
            trim(centre-.17,centre+.17,6.5,6.55,.21,'#ece2c4')
    panel(start,span,7.04,8.89)
    panel(0,span,8.89,9.22)
    trim(0,span,8.89,9.22,.106)
    trim(0,span,3.55,3.78,.093)
    for x in (.26,6.99,20.02,span-.26):
        trim(x-.26,x+.26,-.94,9.19,.145)
    trim(1.8,5.36,4.97,6.13,.16,'#433e41')
    for text,z,h in [('CENTRAL',5.62,.38),('ROCK GYM',5.09,.36)]:
        sign(w,text,entrance,-.16,z,h,depth=.03,lod=lod)
    for x in (1.5,5.66):
        w.box(x-.084,x+.084,-1.1,-.93,-.56,3.41,'paint',WHITE)
        w.box(x-.13,x+.13,-1.15,-.88,-.66,.16,'concrete','#a19d96')
        if not lod:
            w.box(x-.14,x+.14,-1.16,-.87,3.22,3.4,'paint',WHITE)
    trim(1.15,6,3.39,3.59,1.33)
    w.extrude([(-1.37,3.57),(0,3.89),(0,3.98),(-1.37,3.66)],1.1,6.05,'roof_seam',DARK)
    if not lod:
        trim(.91,1.5,1.18,1.65,.19,DARK)
        trim(.98,1.43,1.32,1.5,.21,'#b4b3af',-.18)
        trim(1.69,1.8,1.23,1.38,.11,DARK)
    # Review terrain samples in building coordinates. The west wall is raised 11 cm.
    lip = [(x,-.42,z+.004-.11) for x,z in ((1.85,-.032),(3.58,-.002),(5.32,.039))]
    rim = lip + [(5.32,.22,.015),(1.85,.22,.015)]
    base = [(x,y,-.62) for x,y,z in rim]
    def concrete(vertices):
        w.poly(vertices,'concrete','#b6b1a5')
    # Triangulate the warped approach and close the foundation down into grade.
    for j in (0,1):
        concrete([lip[j],lip[j+1],rim[4-j]])
    concrete([rim[1],rim[3],rim[4]])
    for j in range(5):
        concrete([base[j-1],base[j],rim[j],rim[j-1]])
    concrete(base[::-1])
    return w


def build(b, lod, m, pieces):
    hall = Mesh()
    ring = np.array(b['ring'])
    u = ring[11]-ring[0]
    u /= np.linalg.norm(u)
    plan = ring @ np.array([u, [-u[1],u[0]]]).T
    hall.add(west(lod), (*plan[2],.11), -pi/2)
    for k,(a,bp) in enumerate(zip(plan,np.roll(plan,-1,axis=0))):
        if k == 2:
            continue
        side = Mesh()
        dx,dy = bp-a
        length = np.hypot(dx,dy)
        side.poly([(0,0,-1.2),(length,0,-1.2),(length,0,8.62),(0,0,8.62)],'clapboard',WALL)
        def band(x0,x1,z0,z1,d=.08,c=WHITE):
            side.box(x0,x1,-d,.015,z0,z1,'paint',c,skip='blr' if x0 == 0 and x1 == length else 'b')
        band(0,length,3.55,3.78)
        band(0,length,8.55,8.83,.075)
        band(0,.38,-.92,8.85,.13)
        if length > 3:
            band(length-.38,length,-.96,8.87,.13)
        if k in (1,3,7,9,11,5):
            if k in (11,5):
                for x in (length/3,2*length/3):
                    band(x-.18,x+.18,-.95,8.88,.12)
            if not lod:
                x = length-.58
                side.tube((x,-.1,.25),(x,-.1,8.77),.066,slot='metal',color=WHITE)
                side.tube((x,-.1,.25),(x,-.34,.14),.067,slot='metal',color=WHITE)
                for z in (1.2,4,7.6):
                    band(x-.09,x+.09,z,z+.055,.18,'#979590')
        if k == 1:
            for x in (4.95,6.93):
                for j in (x-.87,x+.74):
                    band(j,j+.13,7.04,8.89,.18)
                for j in (7.025,9.045):
                    band(x-.74,x+.74,j,j+.11,.17)
                side.box(x-.745,x+.745,-.1,-.07,7.14,9.04,'glass','#506272',skip='b')
                if not lod:
                    band(x-.02,x+.02,7.15,9.03,.117)
                    for z in (7.77,8.4):
                        band(x-.72,x+.72,z,z+.04,.12)
            if not lod:
                band(5.74,6.16,6.52,6.79,.22,DARK)
                band(6.28,6.85,1.12,1.92,.22,'#91928e')
                for x in (6.38,6.65):
                    side.tube((x,-.12,0),(x,-.12,1.2),.04,slot='metal',color=DARK)
                band(6.5,6.62,3.81,3.98,.17,'#98382f')
        if k == 8:
            band(3,4.25,-.89,2.32,.1)
            side.box(3.1,4.15,-.115,-.06,.03,2.2,'metal','#757978')
            if not lod:
                band(3.88,4.07,.94,1,.19,DARK)
                band(3.46,3.82,2.55,2.78,.24,DARK)
                band(20,21.65,2.17,3.23,.14,DARK)
                for z in np.arange(2.22,3.23,.115):
                    band(20.07,21.58,z,z+.053,.18,'#818383')
        hall.add(side,(*a,0),atan2(dy,dx))
    roof(hall, plan, lod)
    m.add(hall,yaw=atan2(u[1],u[0]))

def roof(hall, plan, lod):
    # Two continuous 3:12 slopes. The side bays have deeper eaves.
    apex = -.78
    def height(y):
        return 12.96-.249*abs(y-apex)

    for k,(a,b) in enumerate(zip(plan,np.roll(plan,-1,axis=0))):
        top = [(*b,height(b[1])-.1)]
        if k in (2,8):
            top.append((a[0],apex,12.86))
        top.append((*a,height(a[1])-.1))
        if k == 2:
            hall.poly([(*a,9.33),(*b,9.33)]+top,'clapboard',WALL)
        else:
            hall.poly([(*a,8.62),(*b,8.62)]+top,'clapboard',WALL)
    for lo,hi,north,south in [(-19.83,-10.81,13.65,-15.28),
                              (-10.81,13.34,15.61,-16.85),
                              (13.34,19.47,14.06,-15.08)]:
        for y in (north,south):
            z = height(y)
            hall.extrude([(apex,12.84),(y,z-.12),(y,z),(apex,12.96)],lo,hi,'roof_asphalt','#cbc9bf',caps=False)
            hall.box(lo,hi,y-.075,y+.075,z-.26,z-.125,'paint',WHITE,skip='lr')
    for x in (-19.83,19.47):
        for y in ((13.65,-15.28) if x<0 else (14.06,-15.08)):
            h = height(y)
            hall.extrude([(apex,12.62),(y,h-.34),(y,h+.025),(apex,12.985)],min(x,x+np.sign(x)*.14),max(x,x+np.sign(x)*.14),'paint',WHITE)
    for x,y0,y1 in [(-10.81,13.65,15.61),(-10.81,-15.28,-16.85),
                    (13.34,14.06,15.61),(13.34,-15.08,-16.85)]:
        hall.extrude([(y0,height(y0)+.018),(y1,height(y1)+.018),(y1,height(y1)-.22),(y0,height(y0)-.22)],min(x,x+np.sign(x)*.08),max(x,x+np.sign(x)*.08),'paint',WHITE)
    hall.tube((-19.31,apex,11.45),(-19.42,apex,11.45),.49,n=24,color=WHITE)
    hall.tube((-19.41,apex,11.45),(-19.44,apex,11.45),.37,n=24,color='#747673')
    if not lod:
        for j in range(-3,4):
            half = (.37**2-(j*.09)**2)**.5
            hall.box(-19.47,-19.43,apex-half,apex+half,11.44+j*.09,11.48+j*.09,'paint',WHITE)
    # Octagonal lantern, measured to the tip rather than the roof percentile.
    hall.lathe([(2,12.24),(2,15.1),(2.23,15.14),(2.23,15.24),(.09,16.25)],
               n=8,center=(-.66,apex),slot='metal',color=WHITE,smooth=False)
    if not lod:
        for j in range(8):
            angle = (j+.5)*pi/4
            louvre = Mesh()
            louvre.box(-.57,.57,-1.87,-1.83,13.52,14.87,'metal','#787b78')
            for z in np.arange(13.55,14.85,.13):
                louvre.box(-.56,.56,-1.92,-1.86,z,z+.065,'metal',WHITE)
            hall.add(louvre,(-.66,apex,0),angle)
