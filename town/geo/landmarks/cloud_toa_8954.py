"""Former Cadigan Center. Measured USGS decks and stack, west bays from
the Amherst Student (2023) and town image 4600. Unseen elevations inferred.
See out/research/toa-8954.md for sources and grading.
"""
import math
from mesh import Mesh

IDS = ['toa-8954']
NAME = 'cloud_toa_8954'


def build(b, lod, m, pieces):
    h = Mesh()
    box = h.box
    brick, seam = '#be744d', '#b1472e'
    cap, dark, glass = '#773a30', '#302e29', '#827e68'
    slab = '#afa596'

    def pavilion(x, X, y, Y, z, base, cuts):
        e = z - 1.44
        box(x, X, y, Y, base, .48, 'concrete', '#887c71')
        # West wall with slots breaking into the skirt
        box(x+.19, X, y, Y, .48, z-.50, 'brick', brick)
        end = y
        for a, width in cuts:
            l, r = a-width/2, a+width/2
            box(x, x+.19, end, l, .48, z-.50, 'brick', brick)
            box(x, x+.19, l, r, .48, .615, 'brick', brick)
            box(x+.14, x+.18, l, r, .73, e+.35, 'glass', glass)
            box(x-.06, x+.19, l-.05, r+.05, .615, .73, 'stone', slab)
            for u in [l, r] + ([a] if width>1 else []):
                box(x+.03, x+.14, u-.028, u+.028, .73, e+.34, 'metal', dark)
            box(x, x+.19, l, r, e+.35, z-.50, 'brick', brick)
            end = r
        box(x, x+.19, end, Y, .48, z-.50, 'brick', brick)
        box(x+.16, X-.16, y+.16, Y-.16, z-.50, z, 'roof_membrane', '#dad6c9')
        corners = [(x,y),(X,y),(X,Y),(x,Y)]
        for j, (u,v) in enumerate(corners):
            U,V = corners[(j+1)%4]
            w = math.hypot(U-u,V-v)
            f = Mesh()
            intervals = [(0,w,0)]
            if j == 3:
                intervals = []
                start = 0
                for a,width in reversed(cuts):
                    q = Y-a
                    intervals.extend([(start,q-width/2,0),(q-width/2,q+width/2,.32)])
                    start = q+width/2
                intervals.append((start,w,0))
            for l,r,k in intervals:
                def at(t, dz, offset=0):
                    spread = .36-.52*dz/1.44
                    return (t+spread*(2*t/w-1),-spread-offset,e+dz)
                h0 = 1.44
                f.poly([at(l,k),at(r,k),at(r,h0),at(l,h0)],'roof_seam',seam)
                f.poly([at(l,k),at(l,k,-.46),at(r,k,-.46),at(r,k)],'metal',dark)
                if not lod:
                    for n in range(1,round(w/.55)):
                        t = w*n/round(w/.55)
                        if l+.02<t<r-.02:
                            f.poly([at(t-.012,k,.018),at(t+.012,k,.018),
                                    at(t+.012,h0,.018),at(t-.012,h0,.018)],'metal',cap)
            f.box(.21,w-.21,.10,.21,z-.05,z+.055,'metal',cap)
            h.add(f,(u,v,0),math.atan2(V-v,U-u))

    pavilion(-8.89,3.13,.62,10.25,4.07,-.45,[(3.97,.66),(8.09,1.36)])
    pavilion(-8.86,3.15,-9.69,-2.81,4.05,-2.26,[(-7.35,1.26)])
    pavilion(4.75,14.36,-4.30,2.43,5.30,-.45,[])
    box(14.27,15.18,-2.01,.035,-.21,6.81,'brick',brick)
    box(14.19,15.26,-2.09,.11,6.81,6.95,'stone',slab)
    box(-7.87,4.84,-2.99,.96,-.59,2.89,'brick',brick)
    box(-8.94,4.90,-2.91,.86,2.89,3.1,'roof_membrane','#cecabb')
    box(-8.99,-8.92,-2.81,.62,2.80,3.11,'metal',cap)
    # Vestibule. Central blue pair, side lights and recessed pulls.
    box(-8.0,-7.86,-2.55,.36,.86,2.89,'glass','#243d47')
    for y in [-2.54,-2.0,-1.08,-.16,.33]:
        box(-8.075,-7.96,y-.032,y+.032,.9,2.9,'metal','#aaa595')
    for y in [-1.54,-.62]:
        box(-8.04,-8.0,y-.423,y+.423,.94,2.85,'metal_panel','#204b6c')
        if not lod:
            box(-8.076,-8.04,y-.31,y+.31,1.76,2.7,'glass',glass)
            box(-8.07,-8.04,y-.41,y+.41,.95,1.1,'metal',slab)
            u = y+(.31 if y<-1 else -.31)
            for z in [1.75,2.06]:
                box(-8.12,-8.035,u-.016,u+.016,z,z+.025,'metal',dark)
            box(-8.15,-8.08,u-.02,u+.02,1.74,2.09,'metal','#c6c1ac')
    # West approach, ten rises, toe 4.35 m from recessed face.
    box(-9.59,-7.99,-2.42,.26,-.57,.92,'concrete',slab)
    for j in range(1,10):
        x = -9.59-j*.31
        box(x,x+.31,-2.42,.26,-.94,.92-j*.166,'concrete',slab)
    for y in [-2.34,.18]:
        for j in [0,3,6,9]:
            x = -9.55-.31*j
            box(x-.022,x+.022,y-.022,y+.022,.89-.166*j,1.84-.166*j,'metal',dark)
        for z in ([1.84] if lod else [1.84,1.36]):
            h.tube((-9.55,y,z),(-12.42,y,z-1.54),.032,n=6,slot='metal',color=dark)
            h.tube((-9.55,y,z),(-8.08,y,z),.032,n=6,slot='metal',color=dark)
    # Keep the corners of the eaves closed behind the raking metal.
    for y in [-2.81,.62]:
        box(-8.9,-8.0,y-.02,y+.02,2.64,2.89,'metal',cap)
    # North deck, shaded openings and lower service level
    box(-4.92,-1.68,10.24,12.77,.19,.41,'wood','#796454')
    for x in [-4.76,-1.85]:
        box(x-.08,x+.08,12.49,12.65,-.32,.2,'wood',dark)
    for x in [-7.3,-3.3,.55]:
        box(x-.69,x+.69,10.24,10.29,.41 if x==-3.3 else .81,2.59,'glass',glass)
    for x in [-7.25,-4.77,-1.85,1.2]:
        box(x-.62,x+.62,-9.74,-9.68,.85,2.6,'glass',glass)
        box(x-.54,x+.54,-9.73,-9.69,-.89,.07,'glass',glass)
    for y in [-3.3,1.46]:
        box(14.35,14.42,y-.35,y+.35,.95,3.85,'glass',glass)
    if not lod:
        for x in [-4.82,-1.78]:
            for y in [10.45,11.50,12.64]:
                box(x-.04,x+.04,y-.04,y+.04,.41,1.31,'wood',dark)
            box(x-.057,x+.057,10.29,12.74,1.31,1.39,'wood',dark)
        for x in [-8.52,2.74]:
            box(x-.055,x+.055,-9.83,-9.68,-2.09,2.65,'metal',cap)
    for x,y,w in [(-3.35,-1.12,1.18),(.1,-.94,.83),(-2.7,-6.23,.57)]:
        z = 3.1 if y>-3 else 4.05
        box(x-w/2,x+w/2,y-.46,y+.46,z-.09,z+.24,'metal','#89867a')
        if not lod:
            for j in range(6):
                box(x-.37*w,x+.37*w,y-.38+.14*j,y-.32+.14*j,z+.24,z+.26,'metal',dark)
    if not lod:
        for x in [-7.25,-4.77,-1.85,1.2]:
            for z,w in [(.85,.62),(-.89,.54)]:
                for u in [x-w,x,x+w]:
                    box(u-.034,u+.034,-9.805,-9.735,z,z+(1.75 if z>0 else .96),'metal',dark)
                box(x-w-.05,x+w+.05,-9.83,-9.70,z-.08,z,'stone',slab)
        for x in [-7.3,-3.3,.55]:
            for u in [x-.69,x,x+.69]:
                box(u-.032,u+.032,10.28,10.36,.43 if x==-3.3 else .83,2.61,'metal',dark)
        for y in [-3.3,1.46]:
            for z in [1,2.45,3.81]:
                box(14.41,14.49,y-.38,y+.38,z,z+.05,'metal',dark)
        for y in [-2.68,.5]:
            box(-8.12,-7.86,y-.091,y+.091,2.33,2.58,'metal',dark)
            box(-8.135,-8.12,y-.07,y+.07,2.36,2.54,'lit_glass','#ffe6b4')
    m.add(h,yaw=math.radians(5.64))
