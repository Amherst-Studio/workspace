"""Chabad House at Amherst.
MEASURED: May 2024 USGS dual tile scan. Two ridge directions, flared eaves,
cross gables, connector, chimneys and the shallow pitch over the large addition.
FOUND: https://chabadhouseatamherst.org/wp-content/uploads/2020/08/chabad-house-picture.jpg
Brick, timbered peaks, orange-red entrance, porch and light siding.
INFERRED: roof intersections, partial side windows and step heights.
INVENTED: rear, west end and obscured openings, fittings, sash divisions.
"""
import math
import numpy as np
from mesh import Mesh

NAME = 'cloud_toa_10430'
IDS = ['toa-10430']
BRICK = '#bb9786'
BOND = '#b08072'
OAK = '#3a272a'
PLASTER = '#cfb89f'
STONE = '#ac9b84'
ROOF = '#c1c8c4'
SIDING = '#d0d1c7'
FRAME = '#e4dcca'
RED = '#aa3917'
GLASS = '#454649'


def build(b, lod, m, pieces):
    dx, dy = np.subtract(b['ring'][1], b['ring'][0])
    yaw = math.atan2(dy, dx)
    h = Mesh()

    roof_depth = .11

    def plane(points, slot='roof_slate', color=ROOF, thickness=roof_depth):
        # Order each roof from above, then return along the exposed edge.
        if sum(a[0]*d[1]-d[0]*a[1] for a,d in zip(points,points[1:]+points[:1])) < 0:
            points = points[::-1]
        h.poly(points,slot,color)
        under = [(x,y,z-thickness) for x,y,z in points]
        h.poly(under[::-1],'wood',OAK)
        for j in range(len(points)):
            h.poly([under[j-1],under[j],points[j],points[j-1]],'wood',OAK)

    def pitch(l,r,profile,material='roof_slate',color=ROOF):
        for (y,z),(v,w) in zip(profile,profile[1:]):
            plane([(l,y,z),(r,y,z),(r,v,w),(l,v,w)],material,color)

    def cross(front,back,profile):
        for (x,z),(u,w) in zip(profile,profile[1:]):
            plane([(x,front,z),(x,back,z),(u,back,w),(u,front,w)])

    def wall(a,d,top,bays=(),slot='brick',col=BRICK,foot=-.52):
        """Bays are (station from a, width, list of openings from bottom up)."""
        length = math.dist(a,d)
        w = Mesh()
        def panel(l,r,z,t,mat=slot,colour=col,depth=0):
            if t>z and r>l:
                w.poly([(l,depth,z),(r,depth,z),(r,depth,t),(l,depth,t)],mat,colour)
        def mould(l,r,y,z,t,colour=OAK):
            w.box(l,r,y,.116,z,t,'wood',colour,skip='b')
        if foot < -2 and a[1] == d[1]:
            # Along the addition, lift the toe with the contour towards the link.
            cuts = [0,3.4,6.8,10.2,length]
            for u,v,z0,z1 in zip(cuts,cuts[1:],[-2.4,-2.4,-2.34,-1.59],[-2.4,-2.34,-1.59,-.84]):
                if d[0] < a[0]:
                    u,v,z0,z1 = length-v,length-u,z1,z0
                w.poly([(u,0,z0),(v,0,z1),(v,0,.23),(u,0,.23)],'stone',STONE)
        else:
            panel(0,length,foot,.23,'stone',STONE)
        left = 0
        for ix,(x,width,openings) in enumerate(bays):
            l,r = x-width/2,x+width/2
            assert left <= l < r <= length, (a,d,x)
            panel(left,l,.23,top)
            z = .23
            for sill,head,kind in openings:
                panel(l,r,z,sill)
                door = kind in ('entry','service')
                trim = FRAME if kind=='entry' else OAK
                panel(l,r,sill,head,'paint' if door else 'glass',
                      RED if door else [GLASS,'#514849','#39393a'][ix%3],.13)
                corners = [(l,sill),(r,sill),(r,head),(l,head)]
                for (u,v),(p,q) in zip(corners,corners[1:]+corners[:1]):
                    w.poly([(u,0,v),(p,0,q),(p,.13,q),(u,.13,v)],slot,col)
                if not lod:
                    for u in (l,r-.077):
                        mould(u,u+.077,-.045,sill,head,trim)
                    mould(l+.078,r-.078,-.042,head-.08,head,trim)
                    if not door:
                        mid = (sill+head)/2
                        mould(l+.078,r-.078,.04,mid-.04,mid+.04)
                        if width>1.16:
                            mould(x-.04,x+.04,.005,sill,head-.08)
                        for u in [sill+.27*(head-sill),sill+.76*(head-sill)]:
                            panel(l+.08,r-.08,u,u+.026,'wood',OAK,.088)
                        for u in ([x-width*.24,x+width*.24] if width>1.16 else [x]):
                            panel(u-.013,u+.013,sill,head-.08,'wood',OAK,.08)
                        w.box(l-.055,r+.055,-.107,.09,sill-.092,sill+.008,'stone',STONE)
                        w.box(l-.07,r+.07,-.045,.02,head+.01,head+.145,'brick',BOND)
                    else:
                        mould(l+.08,r-.08,-.04,head-.53,head-.45,trim)
                        for u in range(4):
                            span=(width-.18)/4
                            panel(l+.1+u*span,l+.07+(u+1)*span,head-.44,head-.09,'glass',GLASS,.081)
                        if kind=='entry':
                            for u in [l+.18,r-.18]:
                                mould(u-.035,u+.035,.013,sill,head-.54,FRAME)
                                panel(u-.065,u+.065,sill+.42,head-.61,'glass',GLASS,.01)
                                for v in [.49,.89,1.29,1.69]:
                                    mould(u-.068,u+.068,-.017,sill+v,sill+v+.033,FRAME)
                            for u in [x-.29,x+.29]:
                                for v in [.18,.82]:
                                    panel(u-.21,u+.21,sill+v,sill+v+.52,'wood','#962f20',.111)
                        w.box(r-.4,r-.353,-.04,.135,sill+.84,sill+1.1,'metal','#ba995d')
                z = head
            panel(l,r,z,top)
            left = r
        panel(left,length,.23,top)
        h.add(w,(*a,0),math.atan2(d[1]-a[1],d[0]-a[0]))

    # West addition. The west end exposes a full extra storey of foundation.
    pitch(-16.51,-2.43,[(-4.94,5.79),(-.14,7.82),(4.97,5.74)],'roof_asphalt','#adb3a8')
    for x,side in [(-16.29,-1),(-2.62,1)]:
        pts=[(x,-4.6,5.85),(x,4.65,5.85),(x,-.14,7.77)]
        h.poly(pts[::side],'clapboard',SIDING)
    upper=[(3.47,5.03,'sash')]
    pair=[(.88,2.38,'sash'),*upper]
    wall((-2.62,4.65),(-16.29,4.65),5.85,
         [(3.6,1.57,upper),(7.18,1.57,pair),(10.78,1.57,pair)],'clapboard',SIDING,-2.39)
    wall((-16.29,4.65),(-16.29,-4.6),5.85,
         [(2.24,1.2,pair),(6.94,1.2,pair)],'clapboard',SIDING,-2.39)
    wall((-16.29,-4.6),(-2.62,-4.6),5.85,
         [(1.88,1.46,pair),(5.16,1.46,pair),(8.45,1.46,pair),(11.72,1.46,upper)],
         'clapboard','#c8c5b8',-2.39)
    wall((-2.62,-4.6),(-2.62,4.65),5.85,[(7.01,1.34,upper)],'clapboard',SIDING,-.96)
    # Solar modules on the southwest slope, aligned to the eave.
    rise = 2.03/4.8
    for i in range(8):
        x=-15.38+i*1.38
        for j in range(2):
            y=-4.25+j*1.5
            z=5.79+(y+4.94)*rise+.104
            # Two rails per module. Embed 12 mm into the roof and 8 mm into the frame.
            for inset in (.29,1.09):
                v=y+inset
                bottom=z-.116+inset*rise
                top=bottom+.072
                plane([(x+.06,v,top),(x+1.27,v,top),(x+1.27,v+.075,top+.075*rise),
                       (x+.06,v+.075,top+.075*rise)],'metal','#53545a',.072)
            plane([(x,y,z),(x+1.33,y,z),(x+1.33,y+1.45,z+1.45*rise),(x,y+1.45,z+1.45*rise)],
                  'glass','#444a52',.052)
    # Low link across the narrow waist.
    pitch(-2.65,2.17,[(-4.79,3.24),(-.03,4.32),(.82,3.95)],'roof_asphalt',ROOF)
    wall((.63,.65),(-2.62,.65),3.98,[(1.64,1.69,[(1.08,2.85,'sash')])],foot=-.88)
    wall((-2.62,-4.6),(2.01,-4.6),3.25,[(2.2,1.49,[(.87,2.61,'sash')])],foot=-.86)

    # Steep central ridge, flared eaves and the projecting parking-side gable.
    ridge = [(-4.82,4.45),(-3.62,5.74),(.72,10.76),(4.16,6.36),(5.92,4.42)]
    shoulder = [(.58,7.92),(3.05,7.73),(5.92,4.42)]
    pitch(1.83,14.04,ridge)
    pitch(.44,1.83,shoulder)

    def soffit(y, profile=ridge):
        return float(np.interp(y,*zip(*profile)))-roof_depth

    # The lower roof fascia already closes its thickness. Stop the west
    # brick cheek where the top of that roof meets the main soffit.
    def clearance(y):
        return soffit(y)-float(np.interp(y,*zip(*shoulder)))

    meet = .72+(3.05-.72)*clearance(.72)/(clearance(.72)-clearance(3.05))
    h.poly([(1.83,.58,7.92),(1.83,.58,soffit(.58)),
            (1.83,.72,soffit(.72)),(1.83,meet,soffit(meet))],'brick',BOND)
    h.poly([(1.83,.65,7.85),(2.01,.65,7.85),(2.01,.65,soffit(.65)),
            (1.83,.65,soffit(.65))],'brick',BOND)
    wall((.63,5.56),(.63,.65),4.72,foot=-.87)
    h.poly([(.63,5.56,4.72),(.63,.65,4.72),(.63,.65,7.86),(.63,3.05,7.66)],'brick',BOND)
    wall((.63,.65),(2.01,.65),7.85,foot=-.89)
    wall((2.01,.65),(2.01,-4.6),4.55,foot=-.86)
    h.poly([(2.01,.65,4.55),(2.01,-4.6,4.55),
            *[(2.01,y,soffit(y)) for y in (-4.6,-3.62,.65)]],'brick',BOND)
    main=[(1.04,2.94,'sash')]
    stacked=main+[(3.83,5.61,'sash')]
    wall((13.83,-4.4),(13.83,5.74),4.50,[(7.89,1.11,main)],col=BOND)
    h.poly([(13.83,-4.4,4.50),(13.83,5.74,4.50),
            *[(13.83,y,soffit(y)) for y in (5.74,4.16,.72,-3.62,-4.4)]],'brick',BOND)
    pitch(11.17,15.72,[(-4.61,3.24),(-1.56,7.61),(1.43,3.18)])
    wall((10.3,-4.4),(15.51,-4.4),3.46,[(3.03,1.12,main)])
    wall((15.51,-4.4),(15.51,1.22),3.46,[(1.14,1,main),(2.83,1.18,[(.42,2.54,'service')])])
    h.poly([(15.51,-4.4,3.46),(15.51,1.22,3.46),(15.51,-1.56,7.54)],'brick',BRICK)
    wall((15.51,1.22),(13.83,1.22),3.46,[(.8,1.26,[(.41,2.63,"service")])])
    # Three bays face the road. The middle gable projects further than the others.
    wall((13.83,5.74),(11.08,5.74),4.58,[(1.57,1.36,main)])
    wall((11.08,5.74),(11.08,6.44),3.56)
    wall((11.08,6.44),(5.45,6.44),3.56,[(2.47,1.82,[(.43,2.98,'entry')])])
    wall((5.45,6.44),(5.45,5.56),3.56)
    wall((5.45,5.56),(.63,5.56),4.78,[(1.22,1.59,main)])
    cross(6.64,2.82,[(5.35,3.53),(6.39,4.25),(8.61,7.69),(10.91,4.22),(11.18,3.51)])
    # Back steps in plan around a shallow gabled extension and a small lean-to.
    wall((2.01,-4.6),(5.09,-4.6),4.6,[(1.55,1.25,main)])
    wall((5.09,-4.6),(5.09,-7.47),3.37)
    wall((5.09,-7.47),(7.19,-7.47),3.37,[(1.05,1.04,[(.26,2.42,'service')])])
    wall((7.19,-7.47),(7.19,-5.71),3.37)
    pitch(4.95,7.36,[(-7.62,3.39),(-4.26,4.12)],'roof_asphalt',ROOF)
    wall((7.19,-5.71),(10.3,-5.71),5.99,[(1.64,1.42,stacked)])
    wall((10.3,-5.71),(10.3,-4.4),6.01)
    wall((7.19,-1.67),(7.19,-5.71),5.94)
    cross(-7.61,-2.43,[(7.04,5.91),(9,6.67),(10.7,5.92)])
    pitch(6.92,11.19,[(-2.59,8.42),(-1.34,8.99)])
    for x,y,w,d,z,base in [(1,2.49,.68,1.19,11.89,7.12),(10.68,.61,.69,.8,11.83,9.91)]:
        h.box(x-w/2,x+w/2,y-d/2,y+d/2,base,z,'brick',BOND)
        h.box(x-w/2-.07,x+w/2+.07,y-d/2-.07,y+d/2+.07,z-.18,z+.04,'stone',STONE)
    def sash(at,yaw,width,height,split=False):
        # Shallow projecting casement with the glazing behind the perimeter.
        w=Mesh()
        l,r=-width/2,width/2
        w.box(l,r,-.045,.12,0,height,'wood',OAK)
        w.poly([(l+.065,-.054,.08),(r-.065,-.054,.08),
                (r-.065,-.054,height-.08),(l+.065,-.054,height-.08)],'glass','#554e4c')
        if not lod:
            for x in [l,r-.073]:
                w.box(x,x+.073,-.15,-.036,0,height,'wood',OAK)
            for z in [0,height-.079,height*.51]:
                w.box(l+.073,r-.073,-.13,-.03,z,z+.079,'wood',OAK)
            for x in [-.021] if not split else [-width*.25,-.034,width*.25]:
                w.box(x,x+.042,-.093,-.046,.08,height-.08,'wood',OAK)
            for z in [height*.26,height*.78]:
                w.box(l+.078,r-.078,-.087,-.042,z,z+.028,'wood',OAK)
            w.box(l-.084,r+.084,-.2,.02,-.096,.011,'stone',STONE)
        h.add(w,at,yaw)

    def timber(at,yaw,half,height):
        w=Mesh()
        w.poly([(-half,0,0),(half,0,0),(0,0,height)],'stucco',PLASTER)
        for u in [-1,1]:
            w.tube((u*half,-.044,0),(0,-.044,height),.078,n=4,slot='wood',color=OAK)
        w.box(-half,half,-.09,.04,-.088,.04,'wood',OAK)
        for t in ([-.48,0,.48] if not lod else [0]):
            w.box(t*half-.045,t*half+.045,-.068,.028,.02,height*(1-abs(t)),'wood',OAK)
        h.add(w,at,yaw)

    # North-facing gables. Narrow side dormers spring out of the roof slope.
    for x,y,peak,half,spring in [(4.43,5.86,7.64,1.21,5.94),
                                 (8.61,6.46,7.69,1.12,5.94),
                                 (12.23,5.87,7.28,.98,5.82)]:
        if x != 8.61:
            cross(y+.19,2.82,[(x-half-.11,spring-.06),(x,peak),(x+half+.11,spring-.06)])
        h.box(x-half+.095,x+half-.095,3.47,y,3.55 if x==8.61 else 4.36,
              spring+.07,'brick',BRICK)
        timber((x,y+.018,spring),math.pi,half,peak-spring-.067)
        sash((x,y+.026,3.94),math.pi,1.28 if x==8.61 else 1.13,spring-4.04,True)
    # Small cheek walls fill the return from the main eave to the cross roof.
    for x,sgn,v,z in [(5.45,-1,5.56,3.58),(11.08,1,5.74,3.77)]:
        h.poly([(x,v,3.56),(x,6.44,3.56),(x,6.44,z),(x,v,z)][::sgn],'brick',BOND)
    h.poly([(5.45,5.56,3.56),(5.45,5.56,4.78),(6.83,5.56,4.78),
            (6.83,5.56,3.56)],'brick',BRICK)
    h.poly([(9.94,5.74,3.56),(9.94,5.74,4.58),(11.08,5.74,4.58),
            (11.08,5.74,3.56)],'brick',BRICK)
    # Raking brick shoulders around the principal doorway.
    for side in [-1,1]:
        x=8.61+side*1.03
        u=5.45 if side<0 else 11.08
        v,w=(6.39,4.18) if side<0 else (10.91,4.15)
        pts=[(x,6.44,3.56),(u,6.44,3.56),(v,6.44,w),(x,6.44,6.03)]
        h.poly(pts[::-side],'brick',BRICK)
    for x,z,w in [(8.61,3.03,2.04),(8.61,3.27,1.74)]:
        h.box(x-w/2,x+w/2,6.43,6.54,z,z+.137,'stone',STONE)
    for x in [7.59,9.63]:
        h.box(x-.095,x+.095,6.425,6.56,.39,3.1,'stone',STONE)
    for j in range(3):
        h.box(7.31,9.91,6.41+j*.34,6.75+j*.34,-.49,.43-.168*j,'stone',STONE,skip='d')
    # The lower gable and the large upper peak face across the parking area.
    timber((15.534,-1.56,5.98),math.pi/2,1.08,1.53)
    timber((13.86,.72,9.15),math.pi/2,1.14,1.47)
    sash((15.542,-1.56,4.02),math.pi/2,.86,1.81)
    sash((13.872,.72,7.27),math.pi/2,.67,1.68)
    sash((13.872,3.49,4.69),math.pi/2,.97,1.71)
    for x in [4.28,12.96]:
        cross(-4.71,-2.04,[(x-1,5.81),(x,7.23),(x+1,5.81)])
        h.box(x-.85,x+.85,-4.64,-2.68,4.35,5.97,'brick',BOND)
        timber((x,-4.66,5.92),0,.92,1.22)
        sash((x,-4.672,4),0,.99,1.81)
    # Back dormer set above the projecting roof.
    h.box(7.04,11.06,-2.55,-1.62,6.43,8.36,'clapboard',SIDING)
    for x in [8.01,10.03]:
        sash((x,-2.56,7.05),0,1.12,1.19)
    # Small covered porch platform and north exit at the parking end.
    h.box(13.84,15.46,1.19,2.51,-.46,.41,'concrete',STONE)
    for x in [14.01,15.27]:
        h.box(x-.106,x+.106,2.22,2.43,.37,3.01,'brick',BOND)
    pitch(13.72,15.59,[(1.07,3.41),(2.63,3.05)])
    for j in range(2):
        h.box(13.93,15.37,2.51+j*.31,2.82+j*.31,-.38,.24-.16*j,'concrete',STONE)
    h.box(15.49,15.88,-2.41,-.75,-.28,.42,'stone',STONE)
    for i in range(2):
        h.box(15.88+i*.32,16.2+i*.32,-2.39,-.77,-.36,.25-.16*i,'stone',STONE)
    if not lod:
        for x,y,z in [(-16.26,4.66,-2.32),(-2.74,4.66,-.8),(-16.25,-4.62,-2.31),
                      (.74,5.59,-.61),(13.73,5.78,-.31),(2.13,-4.66,-.42)]:
            top=5.79 if x<0 else 4.57
            h.tube((x,y,z),(x,y,top),.065,n=8,slot='metal',color='#56443d')
            for t in [1.05,3.86]:
                h.box(x-.077,x+.077,y-.083,y+.083,t,t+.049,'metal',OAK)
        for x in [-16.24,-2.73]:
            for y in [4.65,-4.6]:
                h.box(x-.071,x+.071,y-.051,y+.051,.22,5.86,'paint',FRAME)
        for y in [-4.9,4.93]:
            h.box(-16.53,-2.41,y-.074,y+.074,5.62,5.77,'metal','#645851')
        for x in [7.33,9.91]:
            h.box(x-.09,x+.09,6.414,6.6,2.09,2.45,'metal',OAK)
            h.box(x-.068,x+.068,6.59,6.66,2.12,2.39,'lit_glass','#e4cc9f')
        for y in [-2.86,2.38]:
            h.box(-16.41,-16.25,y-.56,y+.56,-1.21,-.63,'metal',OAK)
            for i in range(5):
                h.box(-16.45,-16.39,y-.5,y+.5,-1.14+i*.09,-1.106+i*.09,'metal','#78726d')
    # Close the eave returns and exposed triangles at the rear junctions.
    h.poly([(7.19,-5.71,5.99),(10.3,-5.71,5.99),(9,-5.71,6.6)],'brick',BOND)
    h.poly([(10.3,-4.4,3.46),(13.83,-4.4,3.46),(13.83,-4.4,4.82),
            (10.3,-4.4,4.82)],'brick',BOND)
    for x,f in [(5.09,1),(7.19,-1)]:
        h.poly([(x,-4.6,3.37),(x,-7.47,3.37),(x,-4.6,4.0)][::f],'brick',BOND)
    for x,y in [(7.4,-7.27),(10.35,-7.27)]:
        h.box(x-.095,x+.095,y-.095,y+.095,-.49,6.03,'wood',OAK)
        h.box(x-.155,x+.155,y-.155,y+.155,-.52,.37,'stone',STONE)
    if not lod:
        for x in [4.43,12.23]:
            h.box(x-.69,x+.69,5.55,5.84,3.88,4.42,'brick',BOND)
        for x in [7.57,9.67]:
            for z in [.72,1.27,1.82,2.37]:
                h.box(x-.125,x+.125,6.5,6.575,z,z+.25,'stone','#c4ad95')
        for x in [7.71,9.5]:
            h.box(x-.055,x+.055,6.43,6.52,.45,2.92,'paint',FRAME)
        for y in [1.38,2.33]:
            h.box(15.22,15.49,y-.124,y+.124,.38,.79,'stone',STONE)
        h.box(13.99,15.48,2.37,2.56,2.85,3.03,'wood',OAK)
        # Rain goods at the two stepped eaves and around the link.
        for l,r,y,z in [(.5,3.25,5.91,4.38),(5.62,6.21,5.91,4.38),
                        (10.97,11.29,5.91,4.38),(13.32,14.01,5.91,4.38),
                        (-2.62,2.03,-4.77,3.18)]:
            h.box(l,r,y-.045,y+.065,z-.055,z+.072,'metal','#60493c')
        for x,y,z in [(13.71,5.78,4.39),(.74,5.59,4.39),(-2.74,4.66,5.68),
                      (-16.26,4.66,5.68),(-16.25,-4.62,5.68)]:
            h.tube((x,y,z-.21),(x,5.9 if x>0 else math.copysign(4.92,y),z),
                   .064,n=8,slot='metal',color=OAK)
        h.box(-1.73,-1.07,-4.75,-4.57,.73,1.48,'metal_panel','#82796e')
        h.tube((-1.44,-4.68,-.86),(-1.44,-4.68,.76),.05,slot='metal',color=OAK)
        for z in [.98,1.08,1.18,1.28]:
            h.box(-1.62,-1.19,-4.78,-4.74,z,z+.039,'metal',OAK)
        for x in [7.42,10.33]:
            h.tube((x,-7.26,5.04),(x,-6.38,6.01),.074,n=4,slot='wood',color=OAK)
    h.box(5.41,6.87,-7.82,-7.45,-.39,.24,"stone",STONE)
    h.box(5.41,6.87,-8.13,-7.82,-.38,.078,"stone",STONE)
    m.add(h,yaw=yaw)
