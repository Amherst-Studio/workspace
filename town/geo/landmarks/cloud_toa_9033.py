"""West Cape. Card 538 establishes shutters, storm door and skylight.
Dormer and ell slopes from B24. Unseen elevations and apron inferred."""
from mesh import Mesh
from math import pi

NAME = 'west_cape'
IDS = ['toa-9033']
white, siding, roof = '#f6f4ec', '#e2e4de', '#c3c0a8'
pine, glass, iron = '#34483b', '#34404a', '#282726'


def build(b, lod, m, pieces):
    a = Mesh()

    def box(l,r,y,v,z,t,c=white,s='paint'):
        a.box(l,r,y,v,z,t,s,c)

    def wing(l,r,profile,base):
        p = [(profile[0][0],base), *profile, (profile[-1][0],base)]
        a.extrude(p,l,r,'clapboard',siding)
        for (y,z),(v,h) in zip(profile,profile[1:]):
            a.extrude([(y,z-.015),(v,h-.015),(v,h+.10),(y,z+.10)],l-.13,r+.13,'paint',white)
            a.extrude([(y,z+.10),(v,h+.10),(v,h+.17),(y,z+.17)],l-.15,r+.15,'roof_asphalt',roof)
        for y,z in (profile[0],profile[-1]):
            box(l-.14,r+.14,y-.09,y+.09,z-.12,z+.05)

    wing(-1,12.91,[(-6.99,2.82),(-2.25,6.94),(2.19,2.96)],-1.0)
    wing(3.1,9.12,[(-1.96,6.66),(2.12,5.23)],3.11)
    wing(-1.01,2.86,[(2.16,3.02),(6.12,2.36)],-1.05)
    wing(-5.42,-.96,[(-6.98,2.31),(-4.92,4.27),(.52,2.58)],-1.09)
    # Turn garage profile across the long axis.
    garage = Mesh()
    garage.extrude([(-11.03,-1.16),(-11.03,1.23),(-7.53,3.91),(-5.24,2.11),(-5.24,-1.16)],-11.39,2.62,'clapboard',siding)
    for x,u,z,h in [(-11.03,-7.53,1.23,3.91),(-7.53,-5.24,3.91,2.11)]:
        garage.extrude([(x,z-.02),(u,h-.02),(u,h+.1),(x,z+.1)],-11.48,2.75,'paint',white)
        garage.extrude([(x,z+.1),(u,h+.1),(u,h+.17),(x,z+.17)],-11.5,2.77,'roof_asphalt',roof)
    a.add(garage,yaw=-pi/2)
    box(-6.52,-5.32,-4.22,-2.58,-1.15,2.34,siding,'clapboard')
    box(-6.63,-5.26,-4.32,-2.49,2.34,2.54,roof,'roof_asphalt')
    box(6.88,7.56,-1.1,-.37,5.72,8.09,'#886152','brick')
    box(6.82,7.62,-1.15,-.31,8.09,8.20,'#938e83','concrete')
    # Roof light follows the steeper short front pitch.
    # Glazing sits inside a raised metal curb.
    for w,d,c in [(.63,.07,iron),(.54,.105,'#78929c')]:
        j = .055 if w < .6 else 0
        a.extrude([(-6.51+j,2.94+j),(-5.52-j,3.88-j),(-5.52-j,3.88-j+d),(-6.51+j,2.94+j+d)],-3.3-w,-3.3+w,'metal',c)

    def sash(x,y,z,side=0,shutters=False):
        q=Mesh()
        def part(l,r,f,g,h,t,c=white,slot='paint'):
            q.box(l,r,f,g,h,t,slot,c)
        part(-.43,.43,-.02,.01,0,1.35,glass,'glass')
        for k in (-.44,.44):
            part(k-.043,k+.043,-.14,.03,-.04,1.4)
            if shutters:
                u=k*1.58
                part(u-.2,u+.2,-.092,.02,-.032,1.391,pine)
                if not lod:
                    for j in range(19):
                        h=.03+j*.069
                        part(u-.164,u+.164,-.115,-.09,h,h+.019,'#43604f')
        for h in (0,.66,1.35):
            part(-.453,.453,-.103,-.017,h-.032,h+.032)
        if not lod:
            part(-.53,.53,-.19,.02,-.08,-.01)
            for u in (-.14,.14):
                part(u-.012,u+.012,-.045,-.012,.01,1.337)
            for h in (.33,1.0):
                part(-.419,.419,-.051,-.018,h,h+.023)
        a.add(q,(x,y,z),side)

    for x in (0.53,3.29,8.72,11.48):
        sash(x,-6.99,.92,shutters=True)
    for x in (4.44,7.77):
        sash(x,2.12,3.53,pi)
    for x in (4.19,7.98,11.48):
        sash(x,2.19,.78,pi)
    for x in (-.04,1.85):
        sash(x,6.12,.52,pi)
    for y in (-4.99,-.41):
        sash(12.91,y,.83,pi/2)
    sash(12.91,-2.3,3.59,pi/2)
    for y in (2.8,7.6):
        sash(-5.24,y,.46,pi/2)
    sash(-8.1,11.39,.25,pi)
    sash(-3.21,-6.98,.63)
    # Framed storm door, paired bronze lanterns, shallow cornice
    box(5.5,6.5,-7.02,-6.97,.31,2.43,'#302824','wood')
    for x in (5.45,6.55):
        box(x-.066,x+.066,-7.17,-6.98,.24,2.49)
    box(5.27,6.73,-7.21,-6.96,2.42,2.56)
    box(5.2,6.8,-7.27,-6.96,2.56,2.62)
    box(5.41,6.59,-7.19,-6.96,.29,.35)
    box(5.54,5.61,-7.13,-7.01,1.23,1.35,iron,'metal')
    for x in (5.05,6.95):
        box(x-.09,x+.09,-7.16,-6.97,2.05,2.37,iron,'metal')
        box(x-.061,x+.061,-7.19,-7.15,2.1,2.3,'#efd7ac','lit_glass')
    for i in range(3):
        box(5.09-.013*i,6.91+.013*i,-8.21-.32*i,-6.96 if i==0 else -7.92-.32*i,-.75+i*.01,.31-.16*i,'#958576','stone')
    # Garage threshold and ruled apron, interpolated from edge 13.
    box(-9.46,-6.62,-2.66,-2.59,-.35,1.84,'#c6c6ba','metal_panel')
    for x in (-9.51,-6.57):
        box(x-.06,x+.06,-2.76,-2.60,-.6,1.94)
    box(-9.58,-6.48,-2.78,-2.57,1.84,1.99)
    for j in range(1,5):
        z=-.35+j*.43
        box(-9.45,-6.63,-2.685,-2.65,z,z+.033,'#87867d')
    l,r=-9.46,-6.62
    p=[(l,-4.12,-.546),(r,-4.12,-.607),(r,-2.62,-.35),(l,-2.62,-.35)]
    p.insert(1,(-8.04,-4.12,-.625))
    for face in ([p[0],p[1],p[4]], [p[1],p[2],p[3]], [p[1],p[3],p[4]]):
        a.poly(face,'concrete','#96958e')
    for u,v in zip(p,p[1:]+p[:1]):
        a.poly([(*u[:2],-.95),(*v[:2],-.95),v,u],'concrete','#837d73')
    m.add(a,yaw=-1.271)
