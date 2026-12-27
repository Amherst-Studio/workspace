"""Pride at Bay Road. Sources and grade notes in out/research/ma-108621_899305.md.
Measured ridge, dormers, plant well and porch. Photos establish the west
service gable, brick cheeks and south siding. Inferred glazing and east service.
"""
import math
from mesh import Mesh

NAME = 'cloud_ma_108621_899305'
IDS = ['ma-108621_899305']
cream, trim, brick = '#eee9df', '#f4f0e7', '#744237'
roof, steel, dark = '#393a3c', '#96989a', '#363a3b'


def build(b, lod, m, pieces):
    s = Mesh()
    box, face = s.box, s.poly
    # Follow both changes of direction in the east rake.
    def east(y):
        return 17.90 + (.304 if y > .59 else -.164) * (y-.59)

    def band(a, c, lo, hi, slot, color):
        for y, z in zip(a, c):
            x, X = east(y), east(z)
            face([(x,y,lo),(X,z,lo),(X,z,hi),(x,y,hi)],slot,color)

    ys = [-9.81, -.65, .59, 8.91]
    band(ys, ys[1:], -.26, .19, 'concrete', steel)
    band(ys, ys[1:], .19, 3.66, 'clapboard', cream)
    box(-19.39,-19.11,-9.8,8.85,-.25,.16,'concrete',steel)
    box(-19.38,-19.12,-9.79,8.82,.16,3.79,'clapboard',cream)
    box(-19.36,19.61,-9.81,-9.57,.16,4,'clapboard',cream)
    box(-19.37,-9.1,8.46,8.86,.16,3.88,'brick',brick)
    box(10.9,20.42,8.43,8.91,.16,3.86,'brick',brick)
    box(-9.13,10.93,8.37,8.61,3.18,3.96,'brick',brick)
    box(-9.1,10.9,8.34,8.52,.008,3.26,'glass','#304449')
    box(-9.14,10.94,8.45,8.84,-.2,.01,'concrete',steel)

    for left,right in [(-9.1,.34),(2.66,10.9)]:
        box(left,right,8.53,8.75,-.12,.18,'metal',steel)
    box(-19.37,19.61,-9.82,-9.61,-.26,.16,'concrete',steel)
    for left,right in [(-19.37,-9.1),(10.9,20.42)]:
        box(left,right,8.42,8.9,-.24,.16,'concrete',steel)

    def h(y):
        return 10.26-.673*abs(y+.65)

    # Sloping roof cut around the rectangular recessed service platform.
    for a,c in zip(ys,ys[1:]):
        for x,reverse in [(east,False),(lambda y:-19.37,True)]:
            pts=[(x(a),a,3.66),(x(c),c,3.66),(x(c),c,h(c)),(x(a),a,h(a))]
            face(pts[::-1] if reverse else pts,'clapboard',cream)
            q=-.14 if reverse else .14
            u,v=x(a)+q,x(c)+q
            face([(u,a,h(a)-.22),(v,c,h(c)-.22),(v,c,h(c)),(u,a,h(a))][::(-1 if reverse else 1)],'paint',trim)
            face([(x(a),a,h(a)),(x(c),c,h(c)),(v,c,h(c)),(u,a,h(a))][::(-1 if not reverse else 1)],'roof_asphalt',roof)
    cuts=[-9.81,-8.37,-4.55,-.65,.59,8.91]
    for a,c in zip(cuts,cuts[1:]):
        spans=[(-19.37,east(a),east(c))] if a!=-8.37 else [(-19.37,-6.6,-6.6),(8.6,east(a),east(c))]
        for x,r,t in spans:
            face([(x,a,h(a)),(r,a,h(a)),(t,c,h(c)),(x,c,h(c))],'roof_asphalt',roof)
    for y in (-9.81,8.91):
        box(-19.48,east(y)+.12,y-.1,y+.1,3.8,h(y),'paint',trim)
    box(-6.6,8.6,-8.37,-4.55,5,5.2,'roof_membrane','#84817c')
    box(-6.65,8.65,-4.63,-4.53,5.1,7.66,'metal_panel',steel)
    for x in (-6.6,8.6):
        box(x-.06,x+.06,-8.37,-4.55,5.15,7.62,'metal_panel',steel)
    for x in (-4.9,1.6,6.2):
        box(x-1.25,x+1.25,-7.5,-5.5,5.19,6.62,'metal_panel','#bab8ac')
        if not lod:
            for dx in (-.61,.61):
                s.tube((x+dx,-6.5,6.61),(x+dx,-6.5,6.7),.49,n=16,slot='metal',color=dark)
    box(-6.68,8.68,-8.46,-8.35,5.04,5.37,'paint',trim)
    for x in range(-6,9):
        box(x-.04,x+.04,-8.46,-8.35,5.29,6.13,'paint',trim)
    if not lod:
        for bay in range(-6,8):
            for picket in range(1,6):
                x=bay+picket/6
                box(x-.03,x+.03,-8.44,-8.37,5.31,6.1,'paint',trim)
    box(-6.68,8.68,-8.48,-8.33,6.08,6.18,'paint',trim)
    box(.45,1.38,-1.15,-.19,9.8,11.18,'clapboard',cream)
    box(.35,1.48,-1.23,-.11,10.86,11,'paint',trim)
    cap=[(.28,-1.3),(1.55,-1.3),(1.55,-.04),(.28,-.04)]
    for a,c in zip(cap,cap[1:]+cap[:1]):
        face([(*a,11.12),(*c,11.12),(.915,-.67,11.53)],'metal',dark)

    def gable(x,y,w,e,r,start):
        # Ridge perpendicular to the main roof.
        for sign in (-1,1):
            a=x+sign*w
            pts=[(a,start,e),(x,start,r),(x,y,r),(a,y,e)]
            face(pts[::(-sign)],'roof_asphalt',roof)
            q=[(a,y,e-.20),(x,y,r-.20),(x,y,r),(a,y,e)]
            face(q[::sign],'paint',trim)
        face([(x+w,y-.04,e),(x,y-.04,r),(x-w,y-.04,e)][::-1],'clapboard',cream)
        box(x-w,x+w,start,y-.05,e-.15,e,'paint',trim)

    gable(1.58,11.23,5.55,4,8.13,3.21)
    for x in (-11.15,13.2):
        gable(x,6.93,1.36,6.44,7.64,3.35)
        box(x-1.22,x+1.22,4.8,6.85,5.1,6.46,'clapboard',cream)
        box(x-.76,x+.76,6.84,6.89,5.33,6.35,'glass',dark)
        for dx in (-.79,0,.79):
            box(x+dx-.045,x+dx+.045,6.855,6.94,5.29,6.39,'paint',trim)
    for x in (-3.56,6.65):
        box(x-.21,x+.21,10.49,10.91,-.22,1.04,'brick',brick)
        box(x-.15,x+.15,10.55,10.85,.99,3.94,'paint',trim)
    box(-3.9,7.1,10.47,10.97,3.57,3.91,'paint',trim)
    # Ground-level storefront, paired doors offset from the roof centre.
    for x in [-9.1+i*1.2 for i in range(9)]+[1.5+i*1.175 for i in range(9)]:
        box(x-.045,x+.045,8.47,8.73,.08,3.26,'metal',steel)
    for z in (2.26,3.2):
        box(-9.1,10.9,8.51,8.74,z,z+.085,'metal',steel)
    for x in (.4,1.5,2.6):
        box(x-.055,x+.055,8.54,8.78,.03,2.15,'metal',trim)
    box(.34,2.66,8.52,8.89,-.13,.018,'concrete',steel)
    box(.34,2.66,8.51,8.79,2.15,2.29,'metal',trim)
    # Shallow transition across the porch to the forecourt.
    s.extrude([(8.89,-.17),(10.74,-.17),(10.74,-.046),(8.89,.018)],.34,2.66,'concrete',steel)
    box(-20.61,-19.38,-6.14,-4.36,-.18,-.025,'concrete',steel)
    box(5.29,6.96,-10.98,-9.83,-.21,.018,'concrete',steel)
    # Service doors and shelters, west then south.
    box(-19.44,-19.35,-6,-4.54,-.025,2.19,'metal',steel)
    box(-21.29,-19.36,-6.58,-3.85,3.78,3.9,'metal',steel)
    for y in (-6.46,-3.96):
        box(-21.22,-21.14,y,y+.08,-.24,3.8,'metal',steel)
    # The April 2019 charger view shows a glazed leaf and pitched fabric hood.
    box(5.5,6.75,-9.88,-9.76,.17,2.18,'glass','#415456')
    for x in (5.5,6.75):
        box(x-.045,x+.045,-9.96,-9.77,.018,2.23,'metal',trim)
    for z,top in ((.018,.21),(2.09,2.22)):
        box(5.545,6.705,-9.95,-9.79,z,top,'metal',steel)
    s.extrude([(-10.82,2.43),(-9.75,2.43),(-9.75,3.12)],5.1,7.2,'paint','#20645d')
    box(5.09,7.21,-10.84,-9.78,2.28,2.44,'paint','#184465')
    if not lod:
        for x in (1.32,1.68):
            for z in (.94,1.40):
                box(x-.019,x+.019,8.51,8.92,z,z+.04,'metal',steel)
        for x in (.95,2.05):
            box(x-.48,x+.48,8.49,8.76,.018,.15,'metal',steel)
            box(x-.27,x+.27,8.52,8.81,2.02,2.13,'metal',dark)
        for y in (-6,-4.54):
            box(-19.48,-19.36,y-.04,y+.04,.01,2.22,'metal',trim)
        box(6.47,6.51,-10.04,-9.99,.85,1.31,'metal',steel)
        for z in (.88,1.25):
            box(6.48,6.50,-10.01,-9.86,z,z+.03,'metal',dark)
        for x in (5.63,6.15,6.67):
            s.tube((x,-10.81,2.44),(x,-9.80,3.09),.013,n=6,slot='paint',color='#184c4a')
        for y in (-3.72,-2.98,-2.24):
            s.tube((-19.84,y,-.22),(-19.84,y,.88),.06,slot='paint',color=trim)
        for x in (1.32,1.68):
            box(x-.026,x+.026,8.82,8.94,.9,1.48,'metal',steel)
        for x in (-8.65,-7,-5.4,-2.4,-.8,3.8,5.35,7.8,9.45,11):
            s.tube((x,9.38,-.2),(x,9.38,.93),.084,slot='paint',color=trim)
        for x in (-17,-10,-3,3,8,15):
            box(x-.17,x+.17,-10.01,-9.78,3.22,3.46,'metal',dark)
        for x in (-19.22,-8,4,18.99):
            box(x-.065,x+.065,-9.96,-9.8,.05,3.94,'paint',trim)
        # Diagonal braces under the light metal canopy, as seen from the west.
        for y in (-6.46,-3.96):
            s.tube((-21.18,y+.04,3.38),(-20.59,y+.04,3.81),.035,slot='metal',color=steel)
        for x in (-9.64,11.44):
            box(x-.12,x+.12,8.84,9.06,2.63,3.04,'metal',dark)
            box(x-.08,x+.08,9.04,9.08,2.69,2.96,'lit_glass','#eadbb2')
        for x in (-3.56,6.65):
            for z in (1.03,3.44):
                box(x-.235,x+.235,10.46,10.94,z,z+.086,'paint',trim)
        for x in (-17.6,-13.3,-7.4,-1,10.4,15.5):
            box(x-.066,x+.066,-9.91,-9.81,.18,3.76,'paint',cream)
        for j in range(76):
            z=.23+j*.13
            a=max(-9.8,-.65-(10.18-z)/.673)
            c=min(8.83,-.65+(10.18-z)/.673)
            box(-19.396,-19.365,a,c,z,z+.023,'clapboard','#ded8cb')
            if z<3.8:
                box(-19.3,19.49,-9.84,-9.8,z,z+.023,'clapboard','#ded8cb')
    m.add(s,yaw=math.radians(14.08))
