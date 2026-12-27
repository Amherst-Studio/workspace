"""Sunset terrace. Intersecting ridges, paired sash, lancet and bracketed balcony.
Form B 40359 shows the west face. See research for changes and inferred work.
"""
from mesh import Mesh
from math import pi

NAME = 'sunset_stick'
IDS = ['toa-9691']
sage, ivory, glass = '#d7cfaa', '#ede4ce', '#464648'
asphalt, masonry, timber = '#403c34', '#955542', '#ab997a'


def build(b, lod, m, pieces):
    h = Mesh()
    box = h.box

    def mass(a,c,d,e,top,grade):
        box(a,c,d,e,grade,.21,'brick',masonry)
        box(a,c,d,e,.21,top,'clapboard',sage)

    mass(-3,4.05,-14.31,-9.52,7.76,-.92)
    mass(-4.91,5.25,-9.52,.72,7.73,-.86)
    mass(5.25,6.81,-9.53,-3.81,7.77,-.58)
    mass(-6.51,-4.91,-4.96,.84,7.74,-.74)
    mass(-4.26,3.25,.72,5.93,5.24,-.47)
    mass(-4.26,3.24,5.93,12.12,3.005,-.39)
    mass(-4.28,3.12,12.12,17.18,2.59,-.23)
    h.extrude([(12.12,2.59),(12.12,3.02),(14,3.01),(17.18,2.605),(17.18,2.59)],
              -4.28,3.12,'clapboard',sage)
    mass(3.12,4.61,12.12,14.23,2.8,-.15)

    def gable(w,a,c,d,e,peak,low,high,skin):
        slope=(high-low)/(peak-d)
        # Inset the cheeks from the wall plane. The exposed upper edge
        # tracks each underside with 20 mm of overlap into the roof.
        left = low + .015*slope
        right = low + .015*(high-low)/(e-peak)
        w.extrude([(d+.015,low-.39),(d+.015,left-.14),(peak,high-.14),
                   (e-.015,right-.14),(e-.015,low-.39)],a-.012,c+.012,skin,sage)
        ridge=[(d-.24,low-.24*slope),(peak,high),(e+.24,low-.24*(high-low)/(e-peak))]
        w.extrude(ridge+[(y,z-.16) for y,z in ridge[::-1]],a-.25,c+.28,'roof_asphalt',asphalt)
        for y,z in [ridge[0],ridge[-1]]:
            w.box(a-.23,c+.26,y-.04,y+.04,z-.26,z-.05,'wood',ivory)

    front=Mesh()
    gable(front,-14.31,-5.82,-4.05,3,-.58,7.92,10.26,'board_batten')
    h.add(front,yaw=pi/2)
    gable(h,-4.91,6.81,-9.53,-3.81,-6.58,8.03,10.16,'clapboard')
    gable(h,-6.51,5.25,-4.96,.84,-2.06,7.99,10.17,'clapboard')
    # Short crown between the opposing cross ridges.
    box(-2.26,2.13,-6.6,-2.07,7.69,10.11,'clapboard',sage)
    box(-2.29,2.16,-6.63,-2.04,10.11,10.24,'roof_membrane','#64615a')
    east=Mesh()
    gable(east,.72,5.93,-3.25,4.26,.55,5.37,7.94,'clapboard')
    h.add(east,yaw=pi/2)
    h.extrude([(5.74,3.005),(5.74,4.52),(9.2,3.12),(9.2,3.005)],-4.26,3.24,'clapboard',sage)
    h.extrude([(5.71,4.54),(9.21,3.17),(14,3.12),(17.32,2.7),
               (17.32,2.58),(14,3),(9.21,3.05),(5.71,4.42)],-4.41,3.38,'roof_membrane','#b6b3ac')
    box(3.21,4.69,12,14.33,2.8,3.08,'roof_membrane','#aaa69b')
    for x in [-2.83,3.52]:
        box(x-.38,x+.38,-4.53,-3.65,8.84,11.85,'brick',masonry)
        box(x-.46,x+.46,-4.61,-3.57,11.85,12.04,'stone','#948e81')

    def sash(w,x,y,z,width=1,hgt=1.91):
        a,c=x-width/2,x+width/2
        w.box(a,c,y-.049,y+.02,z,z+hgt,'glass',glass)
        if lod:
            w.box(a-.09,c+.09,y-.025,y,z-.09,z+hgt+.09,'paint',ivory)
            return
        for u in [a,c]:
            w.box(u-.074,u+.074,y-.171,y,z-.1,z+hgt+.1,'wood',ivory)
        for v in [z,z+hgt*.51,z+hgt]:
            w.box(a,c,y-.129,y-.035,v-.045,v+.045,'wood',ivory)
        w.box(a-.16,c+.16,y-.25,y+.01,z-.14,z-.067,'wood',timber)
        w.box(a-.15,c+.15,y-.21,y,z+hgt+.06,z+hgt+.16,'wood',ivory)

    for x in [-.58,1.72]:
        sash(h,x,-14.31,1.14,1.05,2.05)
        sash(h,x,-14.31,5.12,1,1.93)
    for yaw,at,bays,levels in [
        (pi/2,(6.81,0,0),[-8,-5.42],[1.16,5.05]),
        (pi/2,(5.25,0,0),[-2.41],[1.16,5.05]),
        (-pi/2,(-6.51,0,0),[.84,3.13],[1.14,5.07]),
        (-pi/2,(-4.91,0,0),[6.08,8.23],[1.16,5.05]),
        (pi/2,(3.25,0,0),[2.13,4.47],[1.18]),
        (-pi/2,(-4.26,0,0),[-4.35,-2.02,-7.51],[1.12]),
        (pi,(0,17.18,0),[-1.36,1.97],[1.07])]:
        w=Mesh()
        for x in bays:
            for z in levels:
                sash(w,x,0,z,1.04,1.18 if len(levels)==1 else 1.85)
        h.add(w,at=at,yaw=yaw)
    # Two doors facing the northern drive.
    # Separate cross-sloped thresholds. Triangulate the two halves of each
    # twisted apron between the measured outer edge and its door.
    for y,grades in [(12.17,(-.217,-.213,-.150)),
                          (15.45,(-.124,-.057,.017))]:
        outer = [(-4.85,y+dy,z) for dy,z in zip((-1.39,0,1.39),grades)]
        inner = [(-4.38,v,z+.042) for _,v,z in outer]
        for j in range(2):
            a,b0 = outer[j:j+2]
            c,d = inner[j:j+2]
            # Bottom seal meets each apron without a raised lip.
            h.poly([d,c,(-4.38,c[1],.09),(-4.38,d[1],.09)],'metal','#71695f')
            for face in [(a,c,d),(a,d,b0)]:
                h.poly(face,'concrete','#97928b')
        for a,c in [(outer[0],inner[0]),(inner[-1],outer[-1])]:
            h.poly([(a[0],a[1],-.32),(c[0],c[1],-.32),c,a],
                   'concrete','#89857e')
        box(-4.38,-4.24,y-1.39,y+1.39,.09,2.41,'wood','#c4bdac')
        if not lod:
            for j in range(4):
                box(-4.41,-4.36,y-1.28,y+1.28,.23+j*.53,.64+j*.53,'paint','#d3cdbf')
    box(4.58,4.69,12.53,13.73,.22,2.33,'wood','#5b4938')
    box(4.6,5.08,12.46,13.8,.01,.22,'stone',timber)

    # Welcoming left porch and opposite gallery, with high windows set back.
    for a,c,y,z in [(-4.91,-3,-13.33,-1.04),(4.05,6.06,-13.58,-.62)]:
        box(a,c,y,-9.52,z,.19,'wood',timber)
        box(a-.1,c+.1,y-.17,-9.47,3.69,3.92,'wood',ivory)
        for u in [a+.1,c-.1]:
            box(u-.095,u+.095,y+.04,y+.24,.19,3.69,'wood',ivory)
            if not lod:
                for v in [.27,2.95,3.48]:
                    box(u-.13,u+.13,y,y+.27,v,v+.1,'wood',timber)
                h.tube((u,y+.13,2.75),((a+c)/2,y+.13,3.65),.085,n=4,slot='wood',color=ivory)
        sash(h,(a+c)/2,-9.52,4.57,1,2.03)
    box(-4.52,-3.38,-9.67,-9.51,.19,2.5,'wood','#49382e')
    sash(h,5.04,-9.52,1.09,1.12,1.87)
    for j in range(5):
        box(-4.75,-3.13,-14.83+.3*j,-14.53+.3*j,-1.05,-.66+.17*j,'wood',timber)
    box(-1.36,2.5,-15.25,-14.27,4.32,4.55,'wood',ivory)
    box(-1.41,2.55,-15.3,-15.18,5.05,5.15,'wood',ivory)
    for x in [-1.28,.57,2.43]:
        box(x-.055,x+.055,-15.24,-15.12,4.55,5.08,'wood',timber)
        h.tube((x,-14.36,3.59),(x,-15.18,4.34),.083,n=4,slot='wood',color=ivory)
    # Lancet under the rake.
    pts=[(.24,8),(.91,8),(.91,8.86),(.57,9.17),(.24,8.86)]
    h.poly([(x,-14.37,z) for x,z in pts],'glass',glass)
    if not lod:
        # Cut trim across the gable and repeated small brackets beneath the gallery.
        for j in range(-7,8):
            x=.57+.415*j
            box(x-.022,x+.022,-14.358,-14.3,7.79,9.99-abs(j)*.27,'wood','#d9d1b6')
        for y in [-4.69,.59]:
            h.tube((-6.55,y,.04),(-6.55,y,7.89),.066,slot='metal',color=ivory)
        for y in [-4.41,-2.12,.2]:
            h.tube((-6.53,y,3.67),(-6.93,y,4.47),.1,n=4,slot='wood',color=timber)
            box(-6.99,-6.5,y-.12,y+.12,4.41,4.57,'wood',ivory)
        for j in range(7):
            x=-1.22+j*.59
            box(x-.043,x+.043,-15.31,-15.09,4.19,4.37,'wood',timber)
        for a,c,y in [(-4.91,-3,-13.33),(4.05,6.06,-13.58)]:
            box(a+.1,c-.1,y-.02,y+.26,2.99,3.63,'wood','#978667')
            for x in [a+.17,c-.17]:
                h.tube((x,y+.11,2.49),(x,y+.97,3.66),.087,n=4,slot='wood',color=ivory)
        for (x,z),(u,v) in zip(pts,pts[1:]+pts[:1]):
            h.tube((x,-14.42,z),(u,-14.42,v),.057,n=4,slot='wood',color=ivory)
        for x in [-2.92,4]:
            box(x-.072,x+.072,-14.49,-14.29,.21,7.81,'wood',ivory)
        for x,z in [(-3.22,7.74),(4.27,7.74)]:
            h.tube((x,-14.59,z),(.58,-14.59,10.22),.135,n=4,slot='wood',color=ivory)
        for x in [-1.31,2.47]:
            box(x-.05,x+.05,-15.27,-14.29,5.03,5.13,'wood',ivory)
        for j in range(23):
            x=-1.21+.16*j
            box(x-.029,x+.029,-15.23,-15.17,4.565,5.05,'wood',ivory)
        for x in [-.012,1.15]:
            box(x-.045,x+.045,-14.44,-14.275,.27,7.71,'wood','#dbd0ad')
        for z in [.63,3.53,7.58]:
            box(-1.42,2.56,-14.47,-14.3,z,z+.1,'wood',ivory)
        for x in [-4.56,-3.34]:
            box(x-.075,x+.075,-9.81,-9.52,.19,2.64,'paint',ivory)
        box(-4.27,-3.62,-9.71,-9.65,1.31,2.32,'glass',glass)
        box(-3.56,-3.5,-9.82,-9.64,1.05,1.26,'metal','#ad8651')
        box(-4.79,-4.61,-9.89,-9.51,2.17,2.51,'lit_glass','#e9ce96')
    m.add(h,yaw=-1.3433597)
