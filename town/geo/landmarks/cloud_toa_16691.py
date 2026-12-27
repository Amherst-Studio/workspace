"""Johnny's Roadside Diner. Local X follows the southern ribbon windows."""
from mesh import Mesh
import shapely as geo
from math import atan2, sin, cos, pi

NAME = 'cloud_toa_16691'
IDS = ['toa-16691']
silver, dark, pale = '#a7b2af', '#394648', '#e2e3dc'
red, blue = '#bb2925', '#19548e'


def build(b, lod, m, pieces):
    body = Mesh()
    box = body.box
    box(-12.43,12.45,-7.63,8.25,-1.29,.28,'concrete','#756e65')
    box(-12.43,12.45,-7.63,8.25,.28,4.05,'metal_panel',silver)
    box(-11,11,-6.3,8.26,4.05,4.09,'roof_membrane','#827c73')
    # The raised stainless coping rolls down over three elevations.
    def ribbon(at, angle, width, count, service=False, left=False, right=False):
        w=Mesh()
        B=w.box
        w.extrude([(-.17,3.47),(-.17,3.86),(-.08,4.15),(.45,4.46),
                   (1.18,4.73),(1.5,4.73),(1.5,3.47)],.014,width-.014,'metal_panel','#919995')
        # Cut the two street corners along the 45-degree bisectors.
        w.v=[(y if left and x<width/2 else width-y if right and x>width/2 else x,y,z)
             for x,y,z in w.v]
        for z,h,c in [(.36,.14,dark),(.62,.055,blue),(1.34,.07,red),(1.429,.09,pale),
                      (3.08,.12,dark),(3.21,.075,blue),(3.63,.065,red)]:
            B(-.05,width+.05,-.21,.01,z,z+h,'paint',c)
        if not lod:
            for z in [.73,.9,1.07,1.24,3.32,3.74]:
                B(.01,width-.01,-.085 if z<2 else -.22,.01,z,z+.034,'paint',pale)
        for j in range(count):
            x=width*j/count
            a=x+.12
            d=x+width/count-.12
            if service and j>=count-2:
                B(x,d,-.06,0,1.53,3.07,'metal_panel','#879492')
                continue
            B(a,d,-.05,-.005,1.53,3.07,'glass',['#283940','#36464b','#293c42'][j%3])
            if not lod:
                for t in [a,(a+d)/2,d]:
                    B(t-.032,t+.032,-.114,-.045,1.51,3.1,'paint',silver)
                for z in [1.525,2.77,3.025]:
                    B(a,d,-.105,-.03,z,z+.04,'paint',pale)
                B(x,x+.095,-.13,0,1.49,3.11,'metal_panel','#a5aaa1')
                B(x+.04,x+.075,-.19,0,3.79,4.04,'paint',dark)
        body.add(w,at,angle)
    ribbon((-12.43,-7.63,0),0,8.32,5,left=True)
    ribbon((3.3,-7.63,0),0,9.15,5,right=True)
    ribbon((-12.43,8.25,0),-pi/2,15.88,9,right=True)
    ribbon((12.45,-7.63,0),pi/2,15.88,9,True,left=True)
    # Recessed side entries flanking the block-glass projection.
    box(-4.11,3.30,-9.2,-7.63,-.28,.22,'concrete','#918c83')
    box(-3.1,2.28,-9.71,-7.62,-.25,4.18,'metal_panel',silver)
    for x in [-4.09,2.3]:
        box(x,x+.98,-7.69,-7.62,.22,2.53,'glass','#203337')
        for u in [x,x+.91]:
            box(u,u+.07,-7.78,-7.67,.22,2.6,'paint',pale)
        for z in [.23,1.22,2.48]:
            box(x+.065,x+.915,-7.8,-7.68,z,z+.1,'metal_panel',silver)
        box(x,x+.98,-9.22,-7.6,2.61,2.81,'metal_panel',dark)
        if not lod:
            box(x+.71,x+.75,-7.85,-7.75,1.1,1.59,'metal',pale)
        box(x,x+.98,-9.56,-9.18,-.3,.087,'concrete','#a39c8d')
    if not lod:
        # Curved guard beside the east glazing, clear of the door recess.
        for x in [3.75,4.63,5.51]:
            path=[(x,-8.51,-.14),(x,-8.51,.58)]
            path += [(x,-7.92-.59*cos(j*pi/12),.58+.59*sin(j*pi/12)) for j in range(1,7)]
            path.append((x,-7.65,1.17))
            for a,d in zip(path,path[1:]):
                body.tube(a,d,.031,n=6,color=dark)
        for y,z in [(-8.51,.47),(-8.43,.875),(-8.07,1.15)]:
            body.tube((3.75,y,z),(5.51,y,z),.025,n=6,color=dark)
    for z,c in [(.33,dark),(.58,blue),(1.34,red),(1.42,pale),(3.03,blue),(3.62,red)]:
        box(-3.12,2.3,-9.83,-9.7,z,z+.077,'paint',c)
    for x in [-2.91,-1.2,.5]:
        box(x,x+1.58,-9.77,-9.7,1.51,2.94,'glass','#364c4a' if x!=-1.2 else '#202f32')
        if not lod and x!=-1.2:
            for j in range(9):
                u=x+.007+j*.196
                box(u,u+.02,-9.8,-9.76,1.493,2.965,'paint','#82918b')
                box(x,x+1.58,-9.816,-9.765,1.5+j*.179,1.52+j*.179,'paint','#82918b')
    box(-3.12,2.3,-9.85,-9.49,3.79,4.96,'metal_panel','#7ec2cf')
    for x in [-2.97,2.15]:
        body.tube((x,-9.81,3.76),(x,-9.81,5.05),.15,n=10,slot='metal',color=silver)
        body.lathe([(.01,5),(.17,5.06),(.2,5.19),(.15,5.31),(.01,5.37)],10,(x,-9.81),'lit_glass',pale)
    # Hand plotted tube lettering on a two-post sign frame.
    for x in [-1.16,.195]:
        box(x,x+.07,-9.86,-9.78,4.9,6.11,'paint',dark)
    box(-1.68,.86,-9.86,-9.72,5.73,5.82,'metal',dark)
    if not lod:
        glyph=dict(D='00042433312000',I='041424 1410 0020',N='00043034',E='34040030 0212',R='0004343202 1230',
                   J='01003034',O='0004343000',H='0004 0232 3034',Y='041234 1210',
                   S='340402323000',A='00043430 0232')
        for text,z,h,w,c in [('DINER',3.92,.81,.46,red),("JOHNNY'S",5.82,.36,.31,'#302b38')]:
            for j,ch in enumerate(text):
                if ch=="'":
                    body.tube((.397,-9.907,6.19),(.353,-9.907,6.065),.033,n=7,color=dark)
                    continue
                for stroke in glyph[ch].split():
                    pts=[(-.41+(j-len(text)/2+.12+int(a)*.23)*w,-9.88,z+int(d)*h/4)
                         for a,d in zip(stroke[::2],stroke[1::2])]
                    for a,d in zip(pts,pts[1:]):
                        if a!=d: body.tube(a,d,.027 if h<.6 else .04,n=6,slot='paint',color=c)
    if not lod:
        for x in [-3.59,2.8]:
            box(x-.2,x+.2,-9.12,-8.93,2.56,2.61,'lit_glass',pale)
        # Slanted, joined single-line lettering. Coordinates are in tenths of cap height.
        paths={
            'R':'00182949586756452414 2432415062',
            'o':'341403011030424434 445462',
            'a':'4414030110304244 44415062','d':'4414030110304249 49415062',
            's':'02142545342413224130201001 204062','i':'02142421305062 2728',
            'e':'0212334435140201204062','B':'0009 092949586746342404 04345251402000',
            'r':'0214242034455463','k':'0900 0244 13305062',
            'f':'10273929171100 0444','t':'02172910204162 0444',
            'L':'4939181000204262','u':'0411204244405062',
            'n':'02040013344451415062','c':'4435140201204262',
            'h':'091910234554425062','D':'00092959686663311000'}
        def script(word,z,h,pitch,y,r,color):
            # Round the pen turns and join crossing strokes before extruding.
            strokes=[]
            for j,ch in enumerate(word):
                for stroke in paths[ch].split():
                    pts=[(-.41+pitch*(j-len(word)/2+(int(a)+.29*int(b))/6),z+h*int(b)/9)
                         for a,b in zip(stroke[::2],stroke[1::2])]
                    curve=[pts[0]]
                    for a,d in zip(pts,pts[1:]):
                        for t in (.22,.78):
                            curve.append(tuple(q+(v-q)*t for q,v in zip(a,d)))
                    strokes.append(geo.LineString(curve+[pts[-1]]))
            ink=geo.union_all(strokes).buffer(r,quad_segs=3).simplify(.12*r)
            ink=geo.orient_polygons(ink)
            slot='paint' if h>.3 else 'lit_glass'
            for face in geo.constrained_delaunay_triangles(ink).geoms:
                corners=list(geo.orient_polygons(face).exterior.coords)[:-1]
                body.poly([(a,y,b) for a,b in corners],slot,color)
                body.poly([(a,y+2*r,b) for a,b in reversed(corners)],slot,color)
            for region in geo.get_parts(ink):
                for ring in [region.exterior,*region.interiors]:
                    for (a,b),(c,d) in zip(ring.coords,ring.coords[1:]):
                        body.poly([(a,y,b),(a,y+2*r,b),(c,y+2*r,d),(c,y,d)],slot,color)
        script('Roadside',5.06,.55,.405,-9.928,.034,'#12586b')
        for text,z,spacing in [('Breakfast',2.43,.145),('Lunch',2.11,.184),('Dinner',1.79,.163)]:
            script(text,z,.205,spacing,-9.804,.009,'#df7142')
        glyph.update(P='0004343202')
        for j,ch in enumerate('OPEN'):
            for stroke in glyph[ch].split():
                pts=[(-.61+.11*j+.024*int(a),-9.81,2.72+.028*int(b))
                     for a,b in zip(stroke[::2],stroke[1::2])]
                for a,d in zip(pts,pts[1:]):
                    body.tube(a,d,.009,n=5,slot='lit_glass',color='#f68a49')
    # Rear loading threshold and downpipes, kept clear of the separate shed.
    for x in [-10.4,8.9]:
        box(x,x+1.24,8.24,8.34,-.47,1.72,'paint',dark)
        box(x+.08,x+1.16,8.34,8.38,-.46,1.63,'metal_panel','#80837b')
        box(x-.12,x+1.36,8.24,8.65,-1.24,-.48,'concrete','#928c80')
        rise=(.959-.48)/4 if x>0 else (1.067-.48)/4
        for j in range(3):
            box(x-.1,x+1.34,8.65+j*.29,8.94+j*.29,-1.25,-.48-rise*(j+1),"concrete","#958c84")
        box(x-.12,x+1.36,8.25,8.62,1.79,1.93,'metal',silver)
    for x in [-11.7,-4,3,11.6]:
        box(x,x+.13,8.25,8.42,-1.21,4.04,'paint',dark)
    for x,y,w,d,z in [
        (-8,-2.9,1.3,5.1,4.84),(-6.7,-2.55,1.1,1.6,4.91),
        (-5.6,-2.8,3,2,5.13),(-5.6,.5,3,1.85,5.14),
        (-6.7,.9,1.1,1.15,4.86),(-4.75,3.83,1.43,1.4,5.53),
        (-.3,.42,4.7,1.8,5.22),(-1.1,5.1,1.4,1.6,4.98),
        (2.25,2.25,1.24,3.45,5.22),(1.1,3.58,7.85,.83,4.9),
        (6.4,2.17,1.86,1.4,5.16),(-1.5,-5.12,9.65,.73,4.83),
        (5.4,-4.26,1.23,3.51,5.11),(.8,-4.21,1.34,2.81,4.94),
        (-10,-4.8,4.24,.61,4.84),(-9.8,-2.95,1.8,.79,4.91),
        (-1.34,6.75,2.55,.88,4.68),(-1.65,-1.25,1.3,.54,5.08),
        (9.5,.88,.76,1.36,4.9),(-8.5,2.34,3.4,1.09,4.63)
    ]:
        box(x,x+w,y,y+d,4.07,z,'metal_panel','#a19b8c')
        if not lod:
            box(x-.04,x+w+.04,y-.04,y+d+.04,z,z+.055,'metal_panel','#c0bdb2')
            if d>1.5:
                for j in range(5):
                    box(x+.1,x+w-.1,y-.03,y,z-.44+j*.07,z-.41+j*.07,'paint',dark)
                body.tube((x+w/2,y+d/2,z+.055),(x+w/2,y+d/2,z+.12),min(w,d)*.31,slot='metal',color=dark)
    m.add(body,yaw=atan2(2.66,15.65))
