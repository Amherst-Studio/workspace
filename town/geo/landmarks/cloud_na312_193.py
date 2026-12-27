"""Trackside field barn, Whately.
MEASURED  USGS 2024 ridge 8.06 m, pitches 0.65 south and 0.628 north.
FOUND  Bright folded roof. Dirt track along south eave, loose equipment west of the gable.
https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/orthos2023/MapServer
INFERRED  Agricultural curing or storage use, timber framing.
MADE UP  Siding colours, shutter divisions, end doors and hardware.
"""
import math
from mesh import Mesh


def sheet(m, half, width, peak, rise, south, north):
    """Folded galvanized sheets. The slight longitudinal rise is surveyed."""
    def z(x, y):
        return peak + x*rise - abs(y)*(south if y < 0 else north)

    for a,b in [(-width,0),(0,width)]:
        face = [(x,y,z(x,y)) for x,y in [(-half,a),(half,a),(half,b),(-half,b)]]
        m.poly(face,'roof_seam','#afb6b7')
        m.poly([(x,y,h-.105) for x,y,h in reversed(face)],'metal','#766f64')
        for j in (1,3,0 if a else 2):
            p,q = face[j],face[(j+1)%4]
            m.poly([(*p[:2],p[2]-.105),(*q[:2],q[2]-.105),q,p],'metal','#90928c')
    m.tube((-half,0,z(-half,0)),(half,0,z(half,0)),.09,n=8,slot='metal',color='#bcbdb4')
    return z


def vent_wall(length, heights, boards, cuts, lod, walk=None, step=.12):
    """Vertical airing shutters between fixed boards on the long walls."""
    m=Mesh()
    a,b=heights
    def panel(l,r,bottom,top,mat,color):
        m.poly([(l,0,bottom),(r,0,bottom),(r,0,top),(l,0,top)],mat,color)
    panel(0,length,-1.2,.14,'concrete','#736e63')
    m.poly([(0,0,.14),(length,0,.14),(length,0,b),(0,0,a)],'board_batten',boards[0])
    for j,(x,y) in enumerate(zip(cuts,cuts[1:])):
        h=min(a+(b-a)*x/length,a+(b-a)*y/length)
        m.box(x+.016,x+.095,-.10,.02,.105,h-.07,'wood',boards[2],skip='b')
        if lod:
            continue
        if j == walk:
            u=(x+y)/2
            m.box(u-.55,u+.55,-.09,.01,step-.02,2.26,'wood',boards[2],skip='b')
            m.box(u-.48,u+.48,-.13,-.08,step+.01,2.19,'wood',boards[1],skip='b')
            for t in (.32,1.98):
                m.box(u-.46,u+.46,-.17,-.119,t,t+.12,'wood',boards[0])
            m.box(u+.29,u+.36,-.21,-.13,.98,1.11,'metal','#393734')
            m.box(u-.62,u+.62,-.44,0,min(-.25,step-.37),step,'concrete','#898277')
            continue
        for k in range(4):
            t=x+.15+(y-x-.22)*k/4
            w=(y-x-.22)/4
            m.box(t,t+w*.69,-.054,.012,.25,h-.28,'wood',boards[(j+k)%3],skip='b')
            for v in (.56,h-1.01):
                m.box(t,t+.17,-.078,-.046,v,v+.055,'metal','#46423c')
    m.box(-.012,length+.012,-.125,.01,.15,.255,'wood',boards[2],skip='b')
    return m


def sliding_end(span, crown, opening, top, boards, lod, vents, sill=.03):
    m=Mesh()
    m.poly([(-span,0,-1.2),(span,0,-1.2),(span,0,crown[2]),
            (0,0,crown[1]),(-span,0,crown[0])],'board_batten',boards[0])
    m.box(-opening,opening,-.095,.01,sill-.28,top,'wood',boards[2],skip='b')
    m.box(-opening*1.85,opening*1.85,-.28,.01,top,top+.13,'metal','#524d45')
    for side in (-1,1):
        x=side*opening*.5
        m.box(x-opening*.49,x+opening*.49,-.15,-.08,sill,top-.04,'board_batten',boards[1])
        if lod:
            continue
        for h in (sill+.07,top*.5,top-.25):
            m.box(x-opening*.475,x+opening*.475,-.21,-.14,h,h+.14,'wood',boards[0])
        m.tube((x-opening*.44,-.18,sill+.22),(x+opening*.44,-.18,top-.28),.062,n=4,slot='wood',color=boards[0])
        m.box(.1*side,.16*side,-.27,-.14,1,1.33,'metal','#3b3937')
        for u in (x-.6,x+.6):
            m.box(u-.055,u+.055,-.24,-.132,top-.36,top+.025,'metal','#38332e')
    for x in vents:
        m.box(x-.42,x+.42,-.065,.01,5.46,6.31,'wood','#312e2c',skip='b')
        if not lod:
            for k in range(6):
                m.box(x-.43,x+.43,-.135,-.06,5.49+k*.14,5.56+k*.14,'wood',boards[1])
    return m


NAME = 'na312_193'
IDS = ['na312-193']


def build(b, lod, m, pieces):
    barn = Mesh()
    height = sheet(barn, 20.675, 5.305, 8.06, 0.0058, 0.65, 0.628)
    timber = ('#755140', '#805f4b', '#543e34')
    posts = [0, 3.4, 6.8, 10.2, 13.5, 17, 20.2, 23.6, 27, 30.4, 33.8, 37.1, 40.4]
    x, y = 20.2, 4.65
    low = height(-x,-y), height(x,-y)
    high = height(x,y), height(-x,y)
    barn.add(vent_wall(2*x, low, timber, posts, lod, 3, step=.005), (-x,-y,0))
    barn.add(vent_wall(2*x, high, timber, posts, lod, None), (x,y,0), math.pi)
    east = low[1], height(x,0), high[0]
    west = high[1], height(-x,0), low[0]
    barn.add(sliding_end(y,east,2.06,4.14,timber,lod,[-1, 1]), (x,0,0), math.pi/2)
    barn.add(sliding_end(y,west,1.84,4.05,timber,lod,[0],sill=-.10), (-x,0,0), -math.pi/2)
    m.add(barn, yaw=0.08)
