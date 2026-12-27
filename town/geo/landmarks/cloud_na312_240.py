"""Deerfield offset industrial halls.
MEASURED Two shallow dual pitches, shared step wall and mechanical plant.
FOUND MassGIS 109748_913393 and west parking in the state aerials.
https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery
INFERRED West approach for staff and east service apron.
MADE UP Panel colours, bay layout, entry hardware and grilles.
"""
from math import atan2, hypot, sin, cos
from mesh import Mesh


def elevation(m, lod, a, b, top, openings, base, paint, band):
    """Draw in wall coordinates. Each opening replaces its section of cladding."""
    dx, dy = b[0]-a[0], b[1]-a[1]
    length = hypot(dx, dy)
    w = Mesh()
    def face(l, r, lo, hi, material, colour, depth=0):
        w.poly([(l,depth,lo),(r,depth,lo),(r,depth,hi),(l,depth,hi)],material,colour)

    def panel(l, r):
        face(l,r,-1.9,base,'concrete','#88867e')
        face(l,r,base,top,'metal_panel',paint)
        if not lod and r-l>2:
            w.box(l,r,-.045,.015,base,base+.09,'metal',band,skip='blr')
            for j in range(1,int((r-l)/5)+1):
                x = l+(r-l)*j/(int((r-l)/5)+1)
                w.box(x-.05,x+.05,-.052,.02,base+.1,top,'metal',paint,skip='b')

    last = 0
    for x,width,z,kind in sorted(openings):
        l,r = x-width/2,x+width/2
        assert l>last and r<length
        panel(last,l)
        h = z+dict(dock=3.15,roll=4.08,entry=2.1,light=1.46,vent=1.1)[kind]
        assert h<top
        face(l,r,-1.9,z,'concrete' if z<=base else 'metal_panel',paint if z>base else '#88867e')
        face(l,r,h,top,'metal_panel',paint)
        last = r
        door = kind in ('dock','roll')
        slot,col = ('metal_panel','#9e9f98') if door else ('metal','#414344') if kind=='vent' else ('glass','#344b58')
        face(l,r,z,h,slot,col,0 if lod else .14)
        if lod:
            continue
        for j in [l,r]:
            w.box(j-.078,j+.078,-.09,.16,z,h,'metal',band)
        w.box(l-.11,r+.11,-.115,.16,h,h+.12,'metal',band)
        w.box(l-.09,r+.09,-.16,.16,z-.08,z,'concrete','#a19e93')
        if door:
            for j in range(1,int((h-z)/.44)+1):
                w.box(l+.08,r-.08,.09,.15,z+.44*j-.025,z+.44*j,'metal','#626965')
            for j in [l+.18,r-.18]:
                w.box(j-.095,j+.095,-.22,.02,z-.46,z-.09,'metal','#303332')
                w.tube((j,-.65,z-1.25),(j,-.65,z+.82),.082,slot='metal',color='#c99437')
            if kind=='dock':
                for j in [l-.17,r+.17]:
                    w.box(j-.08,j+.08,-.36,.01,z,h,'metal','#373839')
                w.box(l-.24,r+.24,-.37,.02,h+.14,h+.44,'metal','#373839')
        elif kind=='vent':
            for j in range(9):
                w.box(l+.08,r-.08,-.008,.15,z+.12*j,z+.12*j+.04,'metal','#787b78')
        else:
            w.box(x-.04,x+.04,.04,.145,z,h,'metal',band)
            w.box(l,r,.018,.14,h-.46,h-.4,'metal',band)
            if kind=='entry':
                w.box(l,r,-.012,.14,z+.012,z+.25,'metal',band)
                for j in [x-.13,x+.13]:
                    w.tube((j,-.078,z+.78),(j,-.078,z+1.28),.022,slot='metal',color='#d0ccc1')
                    for dz in [.78,1.28]:
                        w.tube((j,-.078,z+dz),(j,.15,z+dz),.019,slot='metal',color='#c5c1b5')
                w.box(l-.38,r+.38,-1.16,-.01,z-.48,z-.08,'concrete','#ada99f')
                w.box(l-.34,l-.14,-.18,.02,h-.36,h+.01,'metal',band)
                w.box(l-.31,l-.17,-.2,-.16,h-.29,h-.06,'lit_glass','#e3dabb')
    panel(last,length)
    if not lod and length>4:
        w.tube((.23,-.082,base-.28),(.23,-.082,top),.073,slot='metal',color=band)
        w.box(.01,.16,-.065,.02,base+.1,top,'metal',band)
    m.add(w,(*a,0),atan2(dy,dx))


def plant(m,lod,angle,units):
    p = Mesh()
    for x,y,width,depth,z,h in units:
        p.box(x-width/2,x+width/2,y-depth/2,y+depth/2,z,h,'metal_panel','#93948c')
        if lod:
            continue
        p.box(x-width/2-.06,x+width/2+.06,y-depth/2-.06,y+depth/2+.06,h,h+.08,'metal','#c1c0b6')
        p.tube((x,y,h+.08),(x,y,h+.14),min(width,depth)*.31,n=12,slot='metal',color='#474b48')
        for j in range(4):
            p.box(x-width*.39,x+width*.39,y-depth/2-.04,y-depth/2+.02,h-.12*j-.14,h-.12*j-.08,'metal','#545b5b')
    m.add(p,yaw=angle)


NAME = 'cloud_na312_240'
IDS = ['na312-240']


def build(b,lod,m,pieces):
    ring = b['ring']
    # The narrow shoulders differ in length. Do not square up the seam.
    north = [ring[i] for i in (0,1,2,3,7)]
    south = [ring[i] for i in (3,4,5,6,7)]
    for wing,peak,ridge,base,tint in [(north,5.87,-.08,4.89,'#b0aca2'),
                                     (south,8.91,-.55,7.85,'#bcbab0')]:
        def cross(p):
            return p[0]*cos(.136)+p[1]*sin(.136)-ridge
        def cap(p):
            return peak-.042*abs(cross(p))
        for sign in [-1,1]:
            half = []
            for u,v in zip(wing,wing[1:]+wing[:1]):
                a,d = cross(u)*sign,cross(v)*sign
                if a>=0:
                    half.append(u)
                if a*d<0:
                    half.append([x+(y-x)*a/(a-d) for x,y in zip(u,v)])
            m.poly([(*p,cap(p)) for p in half],'roof_seam',tint)
            for u,v in zip(half,half[1:]+half[:1]):
                if abs(cross(u))+abs(cross(v))<1e-5:
                    continue
                m.poly([(*u,base),(*v,base),(*v,cap(v)),(*u,cap(u))],'metal_panel','#bab8ad')
                if not lod:
                    m.tube((*u,cap(u)),(*v,cap(v)),.068,slot='metal',color='#585f60')
    # High wall above the lower roof, facing north.
    u,v=ring[7],ring[3]
    m.poly([(*u,5.0),(*v,5.0),(*v,7.85),(*u,7.85)],'metal_panel','#aaa99f')
    bays = {
        0:[(4,2,1.22,'light'),(8,2,1.22,'light'),(22,2.6,2.2,'vent')],
        1:[(3.6,2.4,1,'light'),(7.4,2.4,1,'light'),(12,2,.12,'entry'),
           (16,2.4,1,'light'),(20,2.4,1,'light')],
        3:[(5,3.4,.035,'roll'),(10,1.85,.18,'entry'),(21,2.6,4.6,'vent'),(30,3.7,.025,'roll')],
        4:[(9,2.1,3.3,'vent'),(27,2.1,3.3,'vent')],
        # The two bays over the depressed yard remain raised.
        5:[(6,3.7,.03,'roll'),(13,3.7,.03,'roll'),(25,2,.015,'entry'),(31,2.4,1.4,'light')],
        7:[(4.3,3.8,.07,'roll'),(12,2,.18,'entry'),(18.5,2.4,1.15,'light')]}
    for i,(a,d) in enumerate(zip(ring,ring[1:]+ring[:1])):
        low = i in (0,1,2,7)
        elevation(m,lod,a,d,4.89 if low else 7.85,bays.get(i,[]),.55,
                  '#b9b4a6' if low else '#a5a399','#3f5558')
    plant(m,lod,.136,[(6.2,26.3,4.1,2.6,5.35,6.83),(6.3,17.4,4,2.4,5.32,6.82),
                      (-7.2,22.7,2.4,1.7,5.36,7.29),(-2.4,9.4,1.7,1.7,5.6,7.15),
                      (-14.6,-13.4,2,1.95,8.1,10.08),(-12.6,-6.9,2.3,1.85,8.22,9.67),
                      (-11.8,-23.7,2.3,1.3,8.32,9.42),(1.8,-17,2.4,2,8.6,10.14),
                      (1.7,-23.7,2.8,2,8.6,10.68),(3.2,-1,2.7,1.6,8.6,10.61),
                      (1.4,-7,2.3,1.8,8.6,9.82),(1.6,2.3,1.7,1.45,8.6,10.31)])
