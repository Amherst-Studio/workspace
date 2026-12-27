"""University Drive. Northeast view in the MassMedicum filing, PDF p60.
Local x follows the main ridge. North arch is open to the parking apron.
South and west fenestration inferred. See the research note for dating.
"""
from math import atan2, cos, sin, dist
from mesh import Mesh

NAME = 'cloud_ma_114871_902746'
IDS = ['ma-114871_902746']
FIELD = '#935946'
BASE = '#a15f3f'
COURSE = '#bf7959'
SASH = '#302c2a'
GLASS = '#191719'
FASCIA = '#e1e3e4'
SHINGLE = '#b1ac92'


def hip(m, x0, x1, y0, y1, eave, west, east, lod):
    """Ridge endpoints in plan order from the transverse scan profiles."""
    a, b, c, d = [(x, y, eave) for x, y in
                  ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    if west[0] == east[0]:
        a,b,c,d = b,c,d,a
        west,east = sorted((west,east),key=lambda v:v[1])
    for plane in ((a,b,east,west), (b,c,east), (c,d,west,east), (d,a,west)):
        m.poly(plane, 'roof_asphalt', SHINGLE)
    m.box(x0,x1,y0,y1,eave-.24,eave,'paint',FASCIA,'u')
    if not lod:
        m.box(x0-.025,x1+.025,y0-.025,y1+.025,eave-.04,eave+.005,'metal','#818184')
        for p,q in ((a,west),(b,east),(c,east),(d,west),(west,east)):
            m.tube(p,q,.048,n=6,slot='roof_asphalt',color='#858074')


def facade(m, a, b, lights, lod, height=3.88):
    # Coordinates along wall, depth positive inward. Cut the courses at reveals.
    f = Mesh()
    length = dist(a,b)
    def rect(l,r,z,h,y,mat,col):
        if h-z > .001 and r-l > .001:
            f.poly([(l,y,z),(r,y,z),(r,y,h),(l,y,h)],mat,col)
    def panel(l,r,z,h):
        for lo,hi,color in ((-.42,.96,BASE),(.96,1.16,COURSE),(1.16,2.61,FIELD),
                            (2.61,2.83,COURSE),(2.83,height,FIELD)):
            rect(l,r,max(z,lo),min(h,hi),0,'block',color)
        if not lod:
            for j in range(1,19):
                k = .14+.205*j
                if z < k < h-.01:
                    rect(l,r,k,k+.009,-.003,'block','#a77560')
    last = 0
    for centre,width,sill,head,panes in lights:
        l,r = centre-width/2,centre+width/2
        panel(last,l,-.42,height)
        panel(l,r,-.42,sill)
        panel(l,r,head,height)
        last = r
        door = sill < .3
        if lod:
            rect(l,r,sill,head,0,'glass',GLASS)
            continue
        dp = .2 if door else .135
        rect(l+.065,r-.065,sill+.065,head-.065,dp,'glass',GLASS)
        for x in (l,r-.065):
            f.box(x,x+.065,0,dp,sill+.065,head-.065,'metal',SASH)
        for z in (sill,head-.065):
            f.box(l,r,-.032,dp,z,z+.065,'metal',SASH)
        for j in range(1,panes):
            x = l+j*width/panes
            f.box(x-.034,x+.034,dp-.075,dp-.005,sill+(.18 if door else .065),head-.065,'metal',SASH)
        if door:
            f.box(l+.065,r-.065,.03,dp-.012,sill+2.22,sill+2.3,'metal',SASH)
            f.box(l+.065,r-.065,.04,dp-.012,sill+.065,sill+.18,'metal','#514c47')
            for x in (centre-.115,centre+.115):
                f.tube((x,-.025,sill+.8),(x,-.025,sill+1.31),.018,slot='metal',color='#b6b2a7')
                for z in (sill+.81,sill+1.30):
                    f.tube((x,-.025,z),(x,.2,z),.017,slot='metal',color='#b6b2a7')
        else:
            f.box(l-.04,r+.04,-.067,dp,sill-.046,sill,'metal','#543d33')
    panel(last,length,-.42,height)
    if not lod:
        for centre,_,sill,_,_ in lights:
            if sill < .3 or length>10 or length<5:
                f.box(centre-.105,centre+.105,-.14,0,3.33,3.45,'metal',SASH)
                f.box(centre-.083,centre+.083,-.12,-.02,3.30,3.33,'paint','#eee1bd')
    m.add(f,at=(*a,0),yaw=atan2(b[1]-a[1],b[0]-a[0]))


def approach(m, inner, outer, sill, bottom, grades, colour):
    """Join a level inner edge to measured crossfall with upward triangles."""
    def face(*points):
        m.poly(points, 'concrete', colour)

    if outer < inner:
        grades = grades[::-1]
    for (x,z),(u,h) in zip(grades,grades[1:]):
        a,b = (x,inner,sill),(u,inner,sill)
        c,d = (u,outer,h),(x,outer,z)
        face(a,b,c)
        face(a,c,d)
        face(d,c,(u,outer,bottom),(x,outer,bottom))
    x,z = grades[0]
    u,h = grades[-1]
    face((x,inner,sill),(x,outer,z),(x,outer,bottom),(x,inner,bottom))
    face((u,outer,h),(u,inner,sill),(u,inner,bottom),(u,outer,bottom))
    face((x,inner,bottom),(x,outer,bottom),(u,outer,bottom),(u,inner,bottom))
    # The landing or wall closes the inner edge.


def entry(m,lod,ring):
    # The photo shows daylight through the east side of the porch and
    # a shallow segmental arch across the narrow masonry portal.
    facade(m,ring[1],ring[4],[(2.34,2.02,.045,3.51,2)],lod)
    m.box(-.005,4.66,5.8,8.16,-.17,.034,'concrete','#afa99f')
    approach(m,8.16,8.68,.034,-.12,
             [(.92,.005),(1.58,.013),(2.32,.020),(3.01,.025),(3.73,.032)],'#aaa59c')
    for a,b in ((.87,1.39),(3.25,3.77)):
        m.box(a,b,7.55,8.15,1.16,4.31,'block',FIELD)
        m.box(a-.012,b+.012,7.54,8.16,-.19,.96,'block',BASE)
        m.box(a-.014,b+.014,7.53,8.17,.96,1.16,'block',COURSE)
    for x in (.10,4.32):
        m.box(x,x+.22,5.81,6.13,3.76,4.32,'metal',SASH)
    for j in range(12):
        x,X = [1.39+1.86*i/12 for i in (j,j+1)]
        z,Z = [3.4+.40*(1-((u-2.32)/.93)**2) for u in (x,X)]
        m.poly([(X,8.15,Z),(x,8.15,z),(x,8.15,4.31),(X,8.15,4.31)],'block',FIELD)
        m.poly([(x,7.55,z),(X,7.55,Z),(X,7.55,4.31),(x,7.55,4.31)],'block',FIELD)
        m.poly([(x,7.55,z),(x,8.15,z),(X,8.15,Z),(X,7.55,Z)],'block',BASE)


def build(b,lod,m,pieces):
    f = Mesh()
    t = .074
    ring = [(x*cos(t)-y*sin(t),x*sin(t)+y*cos(t)) for x,y in b['ring']]
    # edge 11 faces the road. Parking elevation runs from 0 through 4.
    lights = {
        0: [(2.37,2.18,1.16,2.61,3)],
        4: [(1.61,1.45,1.16,2.61,1),(5.63,3.42,1.16,2.61,3)],
        5: [(2.6,1.5,1.16,2.61,1),(7.85,1.5,1.16,2.61,1)],
        8: [(3.39,1.98,-.09,2.64,2)],
        10: [(2.56,2.24,1.16,2.61,2),(6.11,1.41,1.16,2.61,1)],
        11: [(2.26,1.55,1.16,2.61,1),(5.64,1.55,1.16,2.61,1),(9.13,1.55,1.16,2.61,1)]
    }
    for i in (0,4,5,6,7,8,9,10,11):
        facade(f,ring[i],ring[(i+1)%12],lights.get(i,[]),lod)
    entry(f,lod,ring)
    # South walk falls away toward the west.
    f.box(-3.59,-1.28,-8.35,-8.27,-.32,-.09,'concrete','#ada99f')
    approach(f,-8.35,-8.84,-.09,-.32,
             [(-3.59,-.133),(-3,-.122),(-2.45,-.113),(-1.9,-.104),(-1.28,-.093)],'#ada99f')
    hip(f,-9.22,9.58,-5.55,6.28,3.99,(-3.84,.47,6.62),(4.16,.47,6.62),lod)
    hip(f,-6.02,1.07,-8.91,-1.65,3.96,(-2.55,-5.62,5.64),(-2.55,-2.3,5.64),lod)
    hip(f,-.15,4.82,3.35,8.94,4.52,(2.28,6.85,5.44),(2.28,3.74,5.44),lod)
    m.add(f,yaw=-t)
