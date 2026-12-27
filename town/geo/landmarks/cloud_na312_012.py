"""Leverett solar barn. Measured ridge and footprint, array from aerial.
Inferred doors, vents and finishes. Lower-level face and joinery routines
also used by the other individually drawn elevations in this batch.
"""
import math
import shapely as s
from shapely.affinity import rotate
from mesh import Mesh

NAME = 'cloud_na312_012'
IDS = ['na312-012']
TRIM = '#ded9c9'
IRON = '#343c40'


def plane(m, area, height, base, wall, roof, lod):
    """Cut a planar roof face to its survey boundary and close the skirt."""
    for part in s.get_parts(area):
        if part.area < .00001:
            continue
        points = list(s.orient_polygons(part).exterior.coords)
        top = [(x,y,height(x,y)) for x,y in points]
        m.poly(top[:-1], *roof)
        for a,b in zip(top,top[1:]):
            x,y,z = a
            u,v,w = b
            m.poly([(x,y,base),(u,v,base),(u,v,w-.12),(x,y,z-.12)], *wall)
            m.poly([(x,y,z-.12),(u,v,w-.12),b,a], 'paint', IRON)


def elevation(m, line, base, wall, bays, lod):
    """Local distance along the surveyed edge, outside at negative depth."""
    (x,y),(u,v) = line
    length = math.hypot(u-x,v-y)
    e = Mesh()
    def slab(a,b,z,h,mat,depth=0):
        e.poly([(a,depth,z),(b,depth,z),(b,depth,h),(a,depth,h)], *mat)
    last = 0
    for center,width,sill,head,kind in bays:
        a,b = center-width/2,center+width/2
        assert last<a<b<length and head<base,(length,a,b,base)
        slab(last,a,-.6,base,wall)
        slab(a,b,-.6,sill,wall)
        slab(a,b,head,base,wall)
        last=b
        glass=kind=='window'
        finish=('glass','#455966') if glass else ('wood','#49574e')
        slab(a,b,sill,head,finish,.16)
        for l,r in [(a-.09,a),(b,b+.09)]:
            e.box(l,r,-.065,.17,sill,head,'paint',TRIM)
        e.box(a-.11,b+.11,-.09,.18,head,head+.1,'paint',TRIM)
        e.box(a-.11,b+.11,-.13,.18,sill-.08,sill,'concrete','#a4a099')
        if lod: continue
        if glass:
            e.box(a,b,.095,.14,(head+sill)/2-.025,(head+sill)/2+.025,'paint',TRIM)
            e.box(center-.024,center+.024,.09,.145,sill,head,'paint',TRIM)
        elif kind=='slide':
            e.box(a-.36,b+.36,-.17,-.10,head+.11,head+.18,'metal',IRON)
            for l,r in [(a,center),(center,b)]:
                e.box(l+.02,l+.09,.06,.15,sill,head,'wood',TRIM)
                e.tube((l+.09,.085,sill+.1),(r-.06,.085,head-.1),.055,n=5,slot='wood',color=TRIM)
        else:
            slab(a+.14,b-.14,1.14,1.93,('glass','#526773'),.13)
            e.box(b-.13,b-.08,.02,.15,.92,1.04,'metal',TRIM)
            e.box(a-.15,b+.15,-.55,.01,-.32,.01,'concrete','#aaa799')
            e.box(a-.22,b+.22,-.6,.02,head+.15,head+.23,'metal',IRON)
    slab(last,length,-.6,base,wall)
    if not lod:
        e.box(0,length,-.045,.02,-.5,.015,'concrete','#8c8981')
        e.box(0,.105,-.065,.01,.02,base,'paint',TRIM)
    m.add(e,(x,y,0),math.atan2(v-y,u-x))


def build(b,lod,m,pieces):
    plan=rotate(s.Polygon(b['ring']),16.65,origin=(0,0))
    barn=Mesh()
    boards=('board_batten','#873f34')
    tin=('roof_seam','#a6b4bb')
    for section,sign in [(s.box(-20,-8,20,-1.07),1),(s.box(-20,-1.07,20,8),-1)]:
        plane(barn,plan & section,lambda x,y:7.94+sign*.665*(y+1.07),3.55,boards,tin,lod)
    openings=[
        [(4.9,3.7,.06,3.31,'slide')],
        [(t,1.06,1.43,2.5,'window') for t in (4,10,16,22,28)],
        [(5,3.45,.06,3.26,'slide')],
        [(4,1,.06,2.22,'door'),(8,1.1,1.25,2.46,'window'),(15,3.9,.06,3.25,'slide'),
         (23,1.1,1.25,2.46,'window'),(30,1.1,1.25,2.46,'window')]]
    for line,bays in zip(zip(plan.exterior.coords,list(plan.exterior.coords)[1:]),openings):
        elevation(barn,line,3.55,boards,bays,lod)
    # West bank of solar collectors on the sunward pitch.
    for j in range(3):
        for i in range(10):
            x,y=-16.9+i*1.22,-4.75+j*1.08
            barn.poly([(a,c,8.77+.665*c) for a,c in [(x,y),(x+1.18,y),(x+1.18,y+1.03),(x,y+1.03)]],'glass','#354659')
    m.add(barn,yaw=math.radians(-16.65))
