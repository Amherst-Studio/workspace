"""Two repair shops on College Street. Standalone landmark kit module.

MEASURED  Original rings and local vertical datum. USGS MA Western B24
18TYM705693 profiles, checked against MassGIS 2025 and municipal plans.
FOUND  Two south bays, storefront and filling canopy at College Street
Motors. Five east bays, striped awning and shuttered office at Amherst Tire
Center. See the two evidence sheets for camera directions and limits.
https://www.collegestreetmotors.net/
https://www.city-tire.com/
https://gis.amherstma.gov/images/cards/4050.pdf
https://gis.amherstma.gov/images/cards/2452.pdf
https://www.loc8nearme.com/massachusetts/amherst/college-street-motors/4363998/gallery/
https://www.loc8nearme.com/massachusetts/amherst/amherst-tire-center/4284706/gallery/
INFERRED  Glazing dimensions, sash depths, threshold elevations, apron
joints, exact transitions behind the office, partly hidden door sections.
MADE UP  Blind-side fenestration, rear equipment and service hardware.
Unseen elevations are LOOKS UNPROVEN. No site, terrain or registry edits.
"""
from math import atan2, cos, hypot, radians, sin

from mesh import Mesh
from letters import sign, width

NAME = "College Street service shops"
IDS = ["toa-9132", "toa-9137"]
IVORY = "#e3e0d7"
WHITE = "#efede6"
SASH = "#b1afa4"
STEEL = "#585755"
RUBBER = "#292a2b"
SOFFIT = "#bbb8ab"
SLAB = "#a29b8e"
SHINGLE = "#b6b7a8"
PALE = "#cdcdc7"
PANE = "#314145"
DEPTH = .19
BASE = -1.20


def squared(record, angle):
    c, s = cos(angle), sin(angle)
    return [(c*x+s*y, c*y-s*x) for x, y in record["ring"]]


def mount(model, f, start, end):
    model.add(f, (*start, 0), atan2(end[1]-start[1], end[0]-start[0]))


def flat(f, x, r, z, h, color, y=0, slot="paint"):
    if r-x > .001 and h-z > .001:
        f.poly([(x,y,z), (r,y,z), (r,y,h), (x,y,h)], slot, color)


def label(f, lod, text, x, y, z, length, cap, ink, depth=.022):
    h = min(cap, length/width(text, 1))
    sign(f, text, x, y, z-h*.46, h, depth=depth, color=ink, lod=lod)


def wall(f, length, bottom, top, openings, color, slot, lod):
    """Cut actual openings. Each tuple gives left, right, sill and head.
    Inside each reveal the leaf or pane faces outwards at +DEPTH.
    """
    last = 0
    for a, b, z, h in sorted(openings):
        assert last <= a < b <= length and bottom <= z < h <= top
        flat(f, last, a, bottom, top, color, slot=slot)
        flat(f, a, b, bottom, z, color, slot=slot)
        flat(f, a, b, h, top, color, slot=slot)
        d = DEPTH
        A, B, C, D = (a,0,z), (b,0,z), (b,0,h), (a,0,h)
        for u, v in ([(A,B)] if z > .3 else []) + [(B,C), (C,D), (D,A)]:
            f.poly([u, v, (v[0],d,v[2]), (u[0],d,u[2])], "paint",
                   STEEL if h-z > 2.28 else SASH)
        last = b
    flat(f, last, length, bottom, top, color, slot=slot)


def trim(f, rect, size=.065, color=IVORY, y=-.046, bottom=True):
    a,b,z,h = rect
    for x in (a-size, b):
        f.box(x,x+size,y,.0,z,h,"paint",color,skip="b")
    f.box(a-size,b+size,y-.013,.009,h,h+size,"paint",color,skip="b")
    if bottom:
        f.box(a-size-.02,b+size+.02,y-.062,.014,z-.068,z,"paint",color,skip="b")


def glass(f, lod, rect, nx=1, nz=2, color=IVORY, pane=PANE, shutters=None):
    a,b,z,h = rect
    flat(f,a,b,z,h,pane,DEPTH,"glass")
    if shutters:
        for x in (a-.36,b+.07):
            f.box(x,x+.29,-.081,-.012,z-.025,h+.03,"paint",shutters,skip="b")
            if not lod:
                for k in range(2):
                    flat(f,x+.035,x+.255,z+k*(h-z)/2+.038,z+(k+1)*(h-z)/2-.038,
                         "#21141e",-.093,"wood")
                # Recessed wood slats in the upper and lower shutter panels.
                for j in range(20):
                    if j in (9,10):
                        continue
                    t=z+.052+(h-z-.105)*j/20
                    f.poly([(x+.036,-.099,t),(x+.252,-.099,t),
                            (x+.252,-.141,t+.055),(x+.036,-.141,t+.055)],
                           "wood","#211426")
    if lod:
        if nx > 1:
            mid=(a+b)/2
            flat(f,mid-.03,mid+.03,z,h,color,.1)
        return
    trim(f,rect,.055,color)
    for i in range(nx+1):
        mid = a+(b-a)*i/nx
        f.box(max(a,mid-.033),min(b,mid+.033),.087,.185,z+.028,h-.028,"paint",color,skip="b")
    for i in range(nz+1):
        mid = z+(h-z)*i/nz
        f.box(a,b,.069,.086,max(z,mid-.028),min(h,mid+.028),"paint",color,skip="b")


def walk(f, rect, lod, solid=False, leaf=WHITE):
    a,b,z,h = rect
    flat(f,a,b,z,h,leaf,DEPTH)
    if not solid:
        flat(f,a+.13,b-.13,z+.23,h-.17,PANE,.163,"glass")
    f.box(a-.04,b+.04,-.30,.19,-.24,z,"concrete",SLAB,skip="db")
    if lod:
        return
    trim(f,rect,.095,leaf,-.085,False)
    if solid and leaf == WHITE:
        f.box(a+.095,a+.33,.056,.178,z+1.18,z+1.43,"paint",RUBBER)
    hardware(f,rect,solid,leaf)


def bay(f, rect, lod, color, station=False):
    a,b,z,h = rect
    w=(b-a)/4
    dh=(h-z)/5
    flat(f,a,b,z,h,STEEL,DEPTH)
    if lod:
        flat(f,a,b,z+.04,h,color,.14)
        flat(f,a+.06,b-.06,z+2*dh,z+(4 if station else 3)*dh,PANE,.09,"glass")
    else:
        for i in range(5):
            low=z+i*dh
            glazed=i==2 or (station and i==3)
            f.box(a,b,.127,.183,low+.017,low+dh-.009,"paint",color,skip="b")
            for j in range(4):
                x=a+w*j+.046
                right=x+w-.092
                if glazed:
                    f.box(x,right,.096,.12,low+.052,low+dh-.047,"paint",RUBBER,skip="b")
                    flat(f,x+.024,right-.024,low+.08,low+dh-.075,
                         "#242f32" if j%2 else "#2c383a",.08,"glass")
                else:
                    f.box(x,right,.103,.125,low+.048,low+dh-.05,"paint",color,skip="b")
        if station:
            trim(f,rect,.086,IVORY,-.07,False)
        bay_trim(f,rect)
    # Local concrete drive lip, with the outer arris falling to the apron.
    f.extrude([(.19,z),(-.33,z),(-.59,z-.046),(-.59,-.26),(.19,-.26)],
              a,b,"concrete","#8c877b")


def vent(f, lod, x, z, w, h):
    f.box(x-w/2,x+w/2,-.077,.013,z,z+h,"paint",STEEL,skip="b")
    if not lod:
        for i in range(int(h/.085)):
            flat(f,x-w/2+.023,x+w/2-.023,z+.014+i*.085,z+.045+i*.085,"#908e84",-.093)


def packs(f, xs, height):
    for x in xs:
        f.box(x-.134,x+.134,-.21,.01,height,height+.14,"paint",RUBBER,skip="b")
        f.box(x-.093,x+.093,-.188,-.055,height-.05,height,"lit_glass","#ddd8bf",skip="u")


def pipe(f, x, z, color=IVORY):
    f.box(x-.049,x+.049,-.133,-.01,.19,z,"paint",color)
    f.extrude([(-.29,.035),(-.29,.133),(-.13,.19),(-.01,.19)],x-.049,x+.049,"paint",color)
    for t in (1.0,z-.39):
        f.box(x-.066,x+.066,-.15,.005,t,t+.045,"paint",SASH,skip="b")


def plant(f, lod, x, z):
    f.box(x-.48,x+.48,-.39,.01,z,z+.69,"metal_panel",SASH,skip="b")
    if not lod:
        f.tube((x-.09,-.391,z+.34),(x-.09,-.428,z+.34),.266,n=16,color=STEEL)
        for k in range(-3,4):
            y=k*.065
            dx=(.265**2-y*y)**.5
            flat(f,x-.09-dx,x-.09+dx,z+.33+y,z+.35+y,IVORY,-.442)
        for pos in (x-.37,x+.29):
            f.box(pos,pos+.06,-.41,.01,z-.082,z,"metal",STEEL,skip="bu")


def gable(f, l, r, peak, eave, high, color, slot):
    f.poly([(l,0,eave),(r,0,eave),(peak,0,high)],slot,color)


def pitch(m, pts, slot="roof_asphalt", color=SHINGLE, thick=.15):
    """Convex plane with a real underside and fascia. Plan vertices CCW."""
    low = [(x,y,z-thick) for x,y,z in pts]
    m.poly(pts,slot,color)
    m.poly(low[::-1],"paint",SOFFIT)
    for i,j in enumerate(range(1,len(pts)+1)):
        j %= len(pts)
        m.poly([low[i],low[j],pts[j],pts[i]],"paint",IVORY)


def long_roof(m, x0, x1, y0, y1, mid, peak, slope):
    for a,b in ((x0,mid),(mid,x1)):
        def z(x):
            return peak-abs(x-mid)*slope
        pitch(m,[(a,y0,z(a)),(b,y0,z(b)),(b,y1,z(b)),(a,y1,z(a))])

def hardware(f, rect, solid, leaf):
    a,b,z,h=rect
    if not solid:
        # Glazed leaf, stops, kick plate, pull and surface closer.
        for x in (a+.098,b-.126):
            f.box(x,x+.029,.105,.174,z+.205,h-.139,"paint",IVORY,skip="b")
        for t in (z+.204,h-.167):
            f.box(a+.13,b-.13,.111,.16,t,t+.03,"paint",IVORY,skip="b")
        f.box(a+.026,b-.026,.15,.184,z+.024,z+.183,"metal",SASH,skip="b")
        f.box(b-.366,b-.051,.089,.183,h-.122,h-.046,"paint",SASH,skip="b")
        f.tube((b-.08,.083,h-.084),(b-.16,.004,h+.04),.012,n=6,color=STEEL)
    x=b-.089 if solid else a+.067
    f.box(x-.039,x+.039,.133,.177,z+.846,z+1.267,"metal",SASH,skip="b")
    f.tube((x,.09,z+1.191),(x,.128,z+1.191),.021,n=9,color=RUBBER)
    if solid:
        f.tube((x,.06,z+.943),(x,.126,z+.943),.044,n=10,color="#c6ad72")
        if leaf == WHITE:
            f.box(a+.073,a+.36,.032,.116,z+1.423,z+1.45,"paint",STEEL)
            flat(f,a+.126,a+.285,z+1.346,z+1.367,STEEL,.036)
    else:
        for t in (.907,1.096):
            f.tube((x,.035,z+t),(x,.131,z+t),.018,n=8,color=SASH)
        f.tube((x,.026,z+.886),(x,.026,z+1.12),.02,n=9,color=STEEL)
    f.box(a,b,-.055,.185,z+.006,z+.021,"metal",SASH,skip="d")
    for i in (.28,1.66):
        x=a+.014 if solid else b-.015
        f.tube((x,.132,z+i),(x,.132,z+i+.098),.012,n=6,color=SASH)


def bay_trim(f, rect):
    a,b,z,h=rect
    for x in (a+.012,b-.048):
        f.box(x,x+.036,.028,.117,z+.022,h-.035,"paint",RUBBER,skip="b")
    f.box(a,b,.031,.116,h-.033,h,"paint",RUBBER,skip="b")
    f.box(a,b,.071,.125,z+.007,z+.046,"paint",RUBBER,skip="b")
    x=a+(b-a)*.392
    t=z+(h-z)*.345
    f.box(x-.119,x+.119,.065,.097,t-.045,t+.045,"metal",STEEL)
    f.box(x-.087,x+.087,.039,.059,t-.019,t+.018,"metal",SASH)
    # Seal the transition into the adjoining asphalt with a thin dark joint.
    f.box(a+.016,b-.016,-.583,-.543,z-.052,z-.031,"concrete","#55524a",skip="d")


def conduit(f):
    f.box(1.715,7.827,-.096,.009,3.282,3.37,"paint",IVORY,skip="b")
    f.box(1.712,1.817,-.093,.009,3.37,4.291,"paint",IVORY,skip="b")
    f.box(.33,7.718,-.074,.01,2.926,3.01,"paint",SASH,skip="b")
    f.box(6.205,6.619,-.241,.004,2.305,2.782,"metal_panel",SASH,skip="b")
    for x in (6.28,6.48):
        f.tube((x,-.104,.093),(x,-.104,2.29),.023,n=7,color=STEEL)
    packs(f,[5.21],3.56)


def motors_trim(f,w):
    f.box(.017,w-.031,-.137,.005,3.617,3.69,"paint",IVORY,skip="b")
    f.box(-.085,w+.085,-1.423,-1.337,3.388,3.528,"paint",SASH,skip="b")
    f.box(-.21,w+.21,-.541,-.453,6.188,6.314,"paint",IVORY,skip="b")
    f.box(8.456,10.12,-.116,.01,2.327,2.698,"paint",IVORY,skip="b")
    for x in (8.491,9.978):
        f.box(x,x+.096,-.101,.009,.051,2.325,"paint",IVORY,skip="b")
    f.box(10.251,13.554,-.144,.007,.315,.395,"brick","#924f39",skip="b")
    for j in range(5):
        flat(f,10.42+j*.592,10.43+j*.592,.319,.391,SASH,-.156)
    # Small secondary plain-letter service sign at the west pier.
    f.box(.154,.859,-.116,.005,2.031,2.805,"paint","#9e4335",skip="b")
    for txt,z in (("AUTO",2.587),("CARE",2.278)):
        label(f,0,txt,.501,-.123,z,.637,.216,WHITE)
    packs(f,[13.62],3.164)
    for x in (2.47,6.11,9.34):
        f.box(x-.285,x+.285,-.816,-.604,3.357,3.412,"lit_glass",IVORY,skip="u")


def pump_trim(m,x,y,curb):
    for side in (-1,1):
        a=x+side*2.067
        path=[(a,y+dy,h) for dy,h in ((-.369,curb),(-.369,.715),(-.293,.811),
                                        (.293,.811),(.369,.715),(.369,curb))]
        for u,v in zip(path,path[1:]):
            m.tube(u,v,.043,n=8,color=SASH,caps=False)
        for dy in (-.369,.369):
            m.box(a-.086,a+.086,y+dy-.091,y+dy+.091,curb,curb+.032,"metal",STEEL,skip="d")
        # One hose on each long face. Blank controls, never a price board.
        def point(dx,dy,h):
            return (x+side*dx,y+side*dy,h)
        line=[point(*q) for q in ((.46,.394,1.93),(.59,.51,1.71),(.696,.502,.913),
                                   (.663,.487,.433),(.57,.486,.305),(.415,.465,.389),
                                   (.421,.443,1.101),(.50,.334,1.291))]
        for u,v in zip(line,line[1:]):
            m.tube(u,v,.023,n=7,color=RUBBER,caps=False)
        m.tube(line[-2],line[-1],.053,n=7,color=STEEL)
        ya=y+side*.375
        for j in range(3):
            x1=x-.289+j*.202
            m.box(x1,x1+.154,ya,ya+.018*side,.954,1.021,"paint","#c8ae61")
        m.box(x-.24,x+.23,ya,ya+.013*side,1.324,1.482,"glass","#728283")


def tire_trim(f,length):
    for x in (3.523,3.598):
        f.tube((x,-.094,.148),(x,-.094,.725),.024,n=8,color=STEEL)
    for j in range(4):
        x=1.562+j*.562
        f.box(x,x+.547,-.566,-.013,.14,.163,"concrete","#aa9983",skip="d")
    f.box(1.536,length+.015,-.648,-.589,-.159,.114,"wood","#6b5644",skip="bd")
    # A narrow painted bevel on the walk edge, not a parking-lot decal.
    for j in range(7):
        x=1.59+j*.31
        f.poly([(x,-.659,.011),(x+.081,-.659,.011),(x+.125,-.659,.107),
                (x+.045,-.659,.107)],"paint","#d5a63e")
    packs(f,[.398,1.584],2.218)


def utility(f,doors):
    for x in (21.92,22.457):
        f.box(x-.201,x+.191,-.195,.01,.633,1.621,"metal_panel","#848985",skip="b")
        f.tube((x,-.20,1.341),(x,-.294,1.341),.115,n=12,color=SASH)
        f.tube((x,-.302,1.341),(x,-.319,1.341),.088,n=12,color=PANE)
        f.tube((x,-.087,.029),(x,-.087,.633),.033,n=8,color=STEEL)
        f.tube((x,-.069,1.621),(x,-.069,3.675),.031,n=8,color=STEEL)
    f.tube((21.9,-.071,3.701),(23.08,-.071,3.701),.028,n=8,color=STEEL)
    f.tube((22.599,-.424,-.24),(22.599,-.424,1.04),.102,n=12,color="#e1b23c")
    f.box(21.816,22.905,-.574,.013,-.156,.057,"concrete",SLAB,skip="bd")
    f.box(.27,.428,-.181,.008,3.522,3.745,"paint",STEEL,skip="b")
    for a,r,_,h in doors:
        for x in (a+.017,r-.017):
            f.tube((x,-.111,h+.301),(x,-.126,h+.301),.021,n=6,color=SASH)
        f.box(a-.117,r+.117,-.119,-.014,h+.524,h+.556,"metal",SASH,skip="d")

BRICK = "#a56146"
BLOCK = "#8a8a80"
RED = "#df1a30"
ORANGE = "#f04722"


def pump(m, lod, y):
    """One island with paired canopy uprights, cabinet and header."""
    x = 3.61
    curb = .224 if y > -13 else .082
    m.box(x-2.22,x+2.22,y-.54,y+.54,-.36,curb,"concrete",SLAB,skip="d")
    for dx in (-.81,.81):
        m.box(x+dx-.11,x+dx+.11,y-.117,y+.117,curb,3.82,"paint",STEEL,skip="d")
        if not lod:
            m.box(x+dx-.158,x+dx+.158,y-.155,y+.155,curb,.32,"paint",SASH,skip="d")
            m.box(x+dx-.18,x+dx+.18,y-.22,y+.22,3.67,3.77,"paint",STEEL)
    m.box(x-.633,x+.633,y-.334,y+.334,curb,.88,"paint",RED,skip="d")
    m.box(x-.63,x+.63,y-.32,y+.32,.88,1.66,"metal_panel",IVORY,skip="d")
    m.box(x-.755,x+.755,y-.403,y+.403,1.89,2.16,"paint",RED)
    if not lod:
        for dx in (-.56,.56):
            m.box(x+dx-.052,x+dx+.052,y-.26,y+.26,1.66,1.89,"paint",IVORY,skip="du")
        for side in (-1,1):
            a=y+side*.34
            m.box(x-.36,x+.36,a,a+side*.02,1.09,1.55,"glass",RUBBER)
        pump_trim(m,x,y,curb)


def forecourt(m, p, lod):
    # Match the chamfered plan. The back edge tucks into the shallow porch roof.
    outline = [p[2],p[3],p[4],p[5],p[6]]
    m.poly([(*a,4.43) for a in outline],"roof_membrane",WHITE)
    m.poly([(*a,3.76) for a in outline[::-1]],"metal_panel",SOFFIT)
    for i,a in enumerate(outline):
        b=outline[(i+1)%len(outline)]
        w=hypot(b[0]-a[0],b[1]-a[1])
        f=Mesh()
        flat(f,0,w,3.76,4.43,WHITE)
        if i in (0,3):
            # Each return reads left to right from its own forecourt.
            face=Mesh()
            face.poly([(0,0,3.76),(w*.56,0,3.76),(w*.71,0,4.43),(0,0,4.43)],"paint",RED)
            face.poly([(w*.56,0,3.76),(w*.76,0,3.76),(w*(.56+.15*(4.115-3.76)/.67),0,4.115)],"paint",ORANGE)
            f.add(face,(0,-.01,0))
            if i==3:
                label(f,lod,"CITGO",1.73,-.02,4.08,1.88,.395,WHITE,.045)

        if i==2:
            label(f,lod,"CITGO",w*.5,-.018,4.09,1.97,.39,"#21406a",.047)
        mount(m,f,a,b)
    for y in (-9.18,-17.59):
        pump(m,lod,y)
    # Concrete pump pads within the canopy plan. Keep the islands raised.
    for y0,y1 in [(-20.32,-18.13),(-17.05,-13.424),(-13.403,-9.72),(-8.64,-5.84)]:
        # Sloping slab from the change in local class 2 medians.
        z0,z1=(.031+.0168*(v+13.4) for v in (y0,y1))
        m.extrude([(y0,z0),(y1,z1),(y1,-.36),(y0,-.36)],.86,6.316,"concrete","#afa28e")
    if not lod:
        # Panel seams and ribs visible in the overhead and underside views.
        for x in (2.55,4.71):
            m.box(x,x+.061,-20.85,-5.81,4.436,4.47,"paint",SASH,skip="d")
        for y in (-19.41,-17.53,-15.68,-13.72,-11.97,-10.12,-8.25,-6.42):
            m.box(.69,6.54,y,y+.044,4.437,4.456,"paint","#d6d5cd",skip="d")
        for x in (1.13,2.26,3.39,4.52,5.65):
            m.box(x,x+.039,-20.72,-5.82,3.737,3.76,"paint",SASH,skip="u")
        for y in [-7.2,-11.26,-15.52,-19.71]:
            for x in (1.78,5.44):
                m.box(x-.29,x+.29,y-.18,y+.18,3.716,3.76,"lit_glass",WHITE,skip="u")


def motors(m, b, lod):
    angle = radians(-1.595)
    p = squared(b,angle)
    # The surveyed projection includes the eyebrow. The wall sits back
    # one porch depth from edge 1, where the high laser returns begin.
    south, north = p[1][1]+1.148, p[0][1]
    west, east = p[1][0], p[7][0]
    w = east-west
    front = Mesh()
    # Front continues across the small part hidden under the pump canopy.
    garage = [(.92,4.23,.065,2.885),(4.58,7.94,.065,2.885)]
    door = (8.72,9.84,.129,2.229)
    display = (10.41,13.38,.46,2.635)
    wall(front,w,BASE,3.85,garage+[door,display],BRICK,"brick",lod)
    for rect in garage:
        bay(front,rect,lod,"#d9d6ca",True)
    walk(front,door,lod)
    glass(front,lod,display,5,4)
    high = [(x-.437,x+.437,4.769,6.111) for x in (4.16,7.61,10.85)]
    wall(front,w,3.85,6.595,high,IVORY,"clapboard",lod)
    for rect in high:
        glass(front,lod,rect)
    front.box(2.42,6.58,-.141,.012,2.997,3.472,"paint",IVORY,skip="b")
    label(front,lod,"College Street Motors",4.5,-.143,3.212,3.94,.341,RUBBER)
    # A separate shingled eyebrow, continuous above the garage and office.
    front.extrude([(-1.31,3.412),(-1.31,3.517),(.03,4.119),(.03,3.412)],-.05,w+.05,"paint",IVORY)
    pitch(front,[(-.09,-1.37,3.539),(w+.09,-1.37,3.539),
                 (w+.09,.022,4.19),(-.09,.022,4.19)],color=PALE,thick=.04)
    if not lod:
        front.box(7.23,7.99,-.333,.11,4.775,5.104,"metal_panel",SASH)
        vent(front,lod,7.61,4.83,.62,.22)
        front.box(9.94,13.96,-.49,.01,-.26,.129,"concrete","#985748",skip="bd")
        motors_trim(front,w)
    mount(m,front,(west,south),(east,south))

    # Side walls below the transverse ridge, continuing into the lower shop.
    ridge_y = -.153
    joint = 4.421
    d = joint-south
    rear = north-joint
    for e in (False,True):
        f = Mesh()
        lower = [( .47,3.03,.46,2.625)] if e else [(1.39,2.53,1.08,2.47),(5.2,6.33,1.08,2.47)]
        wall(f,d,BASE,3.85,lower,BRICK,"brick",lod)
        for rect in lower:
            glass(f,lod,rect,4 if e else 2,4 if e else 3,IVORY if e else STEEL)
        up = (2.29,3.25,4.74,5.99) if e else (4.26,5.76,4.27,6.09)
        wall(f,d,3.85,6.51,[up],IVORY,"clapboard",lod)
        if e:
            glass(f,lod,up)
            plant(f,lod,8.168,2.84)
        else:
            flat(f,up[0],up[1],up[2],up[3],"#a5a49d",DEPTH,"metal_panel")
            if not lod:
                trim(f,up)
        gable(f,0,d,d/2,6.51,9.24,IVORY,"clapboard")
        vent(f,lod,d/2,7.83,.59,.76)
        if not lod:
            pipe(f,.17 if e else d-.16,6.382)
            if e:
                conduit(f)
        mount(m,f,(east,south) if e else (west,joint),(east,joint) if e else (west,south))

        f = Mesh()
        wins = [(x,x+1.52,2.22,3.29) for x in (2.02,5.73)]
        wall(f,rear,BASE,4.44,wins,BLOCK if e else BRICK,"block" if e else "brick",lod)
        for win in wins:
            glass(f,lod,win,3,2,SASH)
        if not lod:
            pipe(f,rear-.24 if e else .25,4.34)
        mount(m,f,(east,joint) if e else (west,north),(east,north) if e else (west,joint))

    f = Mesh()
    rect = (2.36,3.35,.11,2.22)
    windows = [(6.17,8.03,2.32,3.41),(10.1,11.96,2.32,3.41)]
    wall(f,w,BASE,4.44,[rect,*windows],BLOCK,"block",lod)
    walk(f,rect,lod,True)
    for win in windows:
        glass(f,lod,win,3,2,SASH)
    gable(f,0,w,w/2,4.44,7.36,BLOCK,"block")
    vent(f,lod,w/2,5.23,.97,.67)
    if not lod:
        plant(f,lod,4.9,1.27)
        packs(f,[2.85,11.17],3.64)
    mount(m,f,p[8],p[0])

    # Outer slopes intersect along a V. The high cross gable has a short
    # exposed back wall from the lower eaves up to the roof intersection.
    mid=-1.11
    x0,x1=west-.238,east+.238
    rise = 9.237
    def z(y):
        return rise-(.596 if y<ridge_y else .581)*abs(y-ridge_y)
    for y,r in ((south-.48,ridge_y),(ridge_y,joint+.18)):
        pitch(m,[(x0,y,z(y)),(x1,y,z(y)),(x1,r,z(r)),(x0,r,z(r))],color=PALE)
    join_y = ridge_y+(rise-7.36)/.581
    for x in (west-.276,east+.276):
        edge = 7.36-abs(x-mid)*.414
        pts = [(x,joint,edge),(mid,join_y,7.36),(mid,north+.24,7.36),(x,north+.24,edge)]
        pitch(m,pts if x < mid else pts[::-1],color="#c4c6bf")
    m.poly([(east,joint,4.40),(west,joint,4.40),(west,joint,6.51),(east,joint,6.51)],
           "clapboard",IVORY)
    if not lod:
        m.tube((2.21,5.87,5.81),(2.21,5.87,6.46),.097,color=STEEL)
    forecourt(m,p,lod)

BLUE = "#5b829a"
WINE = "#2e1926"
FABRIC = "#b7273c"
PAPER = "#deddd5"


def awning(f,lod):
    # Sun hood, two closed cheeks, hanging valance, narrow pinstripes.
    a,b=.23,3.52
    front,top=-1.082,3.201
    edge=2.518
    f.extrude([(front,edge-.146),(front,edge),(0,top),(0,edge-.146)],a,b,"paint",FABRIC)
    n=9 if lod else 24
    for j in range(n):
        x=a+.06+(b-a-.12)*j/(n-1)
        w=.025 if not lod else .052
        f.poly([(x,front,edge+.012),(x+w,front,edge+.012),
                (x+w,0,top+.012),(x,0,top+.012)],"paint",PAPER)
        flat(f,x,x+w,edge-.146,edge,PAPER,front-.011)
    if not lod:
        for j in range(1,8):
            y=front*j/8
            z=top-(top-edge)*j/8
            for r,side in ((a-.013,-1),(b+.013,1)):
                q=[(r,y,edge-.14),(r,y+.018,edge-.14),(r,y+.018,z),(r,y,z-.012)]
                f.poly(q if side>0 else q[::-1],"paint",PAPER)
        f.box(a-.01,b+.01,front-.038,front,edge-.025,edge+.012,"paint",WINE)


def tire(m,b,lod):
    p=squared(b,radians(3.034))
    west,east,south,north=p[0][0],p[1][0],p[0][1],p[4][1]
    side=p[3][0]
    shoulder=p[3][1]
    split=south+5.15
    outer=east-west
    width_shop=side-west
    w0=.114
    w1=(west+side)/2
    face,peak=4.835,7.478
    eave,ridge=4.679,7.146
    step,delta=11.21,.274
    office="#c9cbcc"
    # Gable on the road. A single low display at the showroom corner.
    f=Mesh()
    lower=(8.97,10.63,.49,1.97)
    wall(f,outer,BASE,2.89,[lower],office,"clapboard",lod)
    glass(f,lod,lower,1,1,shutters=WINE)
    upper=[(x-.498,x+.498,3.28,4.59) for x in (2.49,6.29,9.98)]
    wall(f,outer,2.89,face,upper,office,"clapboard",lod)
    for q in upper:
        glass(f,lod,q,shutters=WINE)
    gable(f,0,outer,w0-west,face,peak,office,"clapboard")
    vent(f,lod,outer/2,6.34,.42,.62)
    if not lod:
        pipe(f,outer-.116,4.81)
        packs(f,[10.85],2.64)
    mount(m,f,p[0],p[1])

    f=Mesh()
    length=p[2][1]-south
    door=(.51,1.422,.087,2.207)
    window=(1.997,2.981,.462,2.023)
    wall(f,length,BASE,3.18,[door,window],office,"clapboard",lod)
    walk(f,door,lod)
    glass(f,lod,window,1,1,shutters=WINE)
    twin=(1.08,2.86,3.317,4.634)
    wall(f,length,3.18,face,[twin],office,"clapboard",lod)
    glass(f,lod,twin,2,2,shutters=WINE)
    awning(f,lod)
    f.box(1.54,length,-.59,.004,-.21,.132,"wood","#88725b",skip="bd")
    if not lod:
        tire_trim(f,length)
    mount(m,f,p[1],p[2])
    f=Mesh()
    flat(f,0,east-side,BASE,face,office,slot="clapboard")
    mount(m,f,p[2],p[3])
    f=Mesh()
    flat(f,0,split-shoulder,BASE,face,office,slot="clapboard")
    mount(m,f,p[3],(side,split))

    # East forecourt. Leave room for a painted steel door before the first bay.
    f=Mesh()
    service=(.208,1.09,.078,2.178)
    labels=["Oil Changes","Tune-Ups","Brakes","Alignments","Exhaust"]
    doors=[(1.47,4.17,.112,2.985),(5.43,8.13,.112,2.985),
           (8.70,11.50,.112,2.985),(12.51,15.29,.112,2.985),
           (16.33,19.15,.108,3.254)]
    staff=(20.39,21.355,.094,2.194)
    rear_service=(25.29,26.804,.168,2.278)
    wall(f,north-split,BASE,eave,[service,*doors,staff,rear_service],BLUE,"block",lod)
    walk(f,service,lod,True)
    walk(f,staff,lod,True,"#878b89")
    walk(f,rear_service,lod,True,"#797f83")
    flat(f,26.02,26.06,.183,2.23,STEEL,.172)
    for l,r in zip([0]+[q[1] for q in (service,*doors,staff,rear_service)],
                   [q[0] for q in (service,*doors,staff,rear_service)]+[north-split]):
        flat(f,l,r,BASE,.28,"#476880",-.012,"block")
    for i,(rect,txt) in enumerate(zip(doors,labels)):
        a,r,_,h=rect
        color=("#4d4946","#4c4945","#4d4946","#4a4643","#4a4743")[i]
        bay(f,rect,lod,color)
        f.box(a-.096,r+.096,-.101,.01,h+.07,h+.524,"paint",WHITE,skip="b")
        label(f,lod,txt,(a+r)/2,-.105,h+.295,r-a-.055,.31,"#9c2837")
    label(f,lod,"AMHERST TIRE CENTER",5.19,-.011,3.91,7.75,.442,WHITE,.071)
    if not lod:
        packs(f,[.423,11.98,19.4,29.26],4.222)
        pipe(f,23.08,4.472)
        pipe(f,32.67,4.44)
        utility(f,doors)
    flat(f,step-split,north-split,eave,eave+delta,BLUE,slot="block")
    mount(m,f,(side,split),p[4])

    # North service wall and west return, cautiously extrapolated.
    f=Mesh()
    windows=[(1.9,4.33,2.44,3.44),(6.12,8.55,2.44,3.44)]
    back=(9.78,10.74,.13,2.23)
    wall(f,width_shop,BASE,eave+delta,[*windows,back],BLUE,"block",lod)
    for q in windows:
        glass(f,lod,q,4,1,SASH)
    walk(f,back,lod,True)
    gable(f,0,width_shop,width_shop/2,eave+delta,ridge+delta,BLUE,"block")
    vent(f,lod,width_shop/2,5.18,1.15,.82)
    if not lod:
        plant(f,lod,4.9,1.22)
        packs(f,[10.25],2.66)
    mount(m,f,p[4],p[5])

    f=Mesh()
    glassline=[(x,x+2.275,2.502,3.541) for x in (5.32,12.12,16.09,20.06,24.03,28.0)]
    wall(f,north-split,BASE,eave,glassline,"#698195","block",lod)
    for q in glassline:
        glass(f,lod,q,4,1,SASH)
    if not lod:
        for x in (.31,18.3,32.78):
            pipe(f,x,eave-.073)
        vent(f,lod,9.65,2.12,1.18,.74)
    flat(f,0,north-step,eave,eave+delta,"#698195",slot="block")
    mount(m,f,p[5],(west,split))
    f=Mesh()
    flat(f,0,split-south,BASE,face,office,slot="clapboard")
    f.box(1.23,4.36,-.11,.011,1.987,3.072,"paint",WHITE,skip="b")
    flat(f,1.23,4.36,2.862,3.072,"#a32b38",-.123)
    label(f,lod,"TOTAL CAR CARE",2.795,-.116,2.479,2.93,.243,STEEL)
    mount(m,f,(west,split),p[0])

    # Two gable sections. A visible masonry step and a shallow rake overhang.
    f=Mesh()
    flat(f,0,outer,4.49,face,office,slot="clapboard")
    flat(f,0,east-side,3.82,4.49,office,slot="clapboard")
    gable(f,0,outer,outer/2,face,peak,office,"clapboard")
    mount(m,f,(east,split),(west,split))
    for a,bx in ((west-.27,w0),(w0,east+.271)):
        slope=(peak-face)/(w0-west if bx==w0 else east-w0)
        za,zb=(peak-abs(x-w0)*slope for x in (a,bx))
        pitch(m,[(a,south-.247,za),(bx,south-.247,zb),
                 (bx,split+.103,zb),(a,split+.103,za)])
    m.box(side,east,shoulder,split,face-.255,face-.098,"paint",SOFFIT,skip="b")
    slope=(ridge-eave)/(.5*width_shop)
    long_roof(m,west-.238,side+.238,split,step,w1,ridge,slope)
    long_roof(m,west-.261,side+.261,step-.106,north+.235,w1,ridge+delta,slope)
    # Close the short vertical step over the shop roof.
    for a,bx in ((west,w1),(w1,side)):
        za,zb=(ridge-abs(x-w1)*slope for x in (a,bx))
        m.poly([(a,step,za),(bx,step,zb),(bx,step,zb+delta),(a,step,za+delta)],"paint",IVORY)
    # Low roof light visible in the aerial and in the returns by the ridge.
    m.box(.165,1.24,6.11,7.713,6.601,7.067,"metal_panel",STEEL,skip="d")
    pitch(m,[(.117,6.061,7.274),(1.292,6.061,7.058),
             (1.292,7.761,7.058),(.117,7.761,7.274)],"glass","#93a5a8",.079)
    if not lod:
        m.tube((3.11,split-.756,6.26),(3.11,split-.756,6.96),.075,color=STEEL)


def build(b, lod, m, pieces):
    if b.get("protected") or b["id"] not in IDS:
        raise ValueError("Unsupported building")
    local = Mesh()
    if b["id"] == IDS[0]:
        motors(local,b,lod)
        m.add(local,yaw=radians(-1.595))
    else:
        tire(local,b,lod)
        m.add(local,yaw=radians(3.034))
