"""Wildwood Barbeque, Hadley. West is right when viewed from the north lot.
Measured two offset gables, kitchen lean-to, plant and rear cover in 2024.
Operator and Restaurantji photos show red porch, ramp, white dining room.
East wall, rear service doors and unseen utility detail inferred. See research.
"""
from math import pi
from mesh import Mesh
from letters import sign

NAME = 'wildwood_barbeque'
IDS = ['ma-111655_900118']
RED = '#9e302c'
WHITE = '#eeeae1'
TRIM = '#e3dfd4'
DARK = '#363239'
GLASS = '#181b1e'
POST = '#665345'


def build(b, lod, m, pieces):
    h = Mesh()

    def facade(x, y, angle, length, top, color, openings):
        # Openings listed from the left arris, as seen outside.
        w = Mesh()
        def board(a, b, z, t):
            if b-a > .001:
                w.box(a,b,0,.16,z,t,'clapboard',color,skip='lrbud' if t==top and z==.37 else 'lrbu' if t==top else 'lrbd' if z==.37 else 'lrb')
        u = 0
        w.box(.01,length-.01,.02,.21,-1.17,.37,'block','#4c4642',skip='lrbdu')
        for c, width, sill, head, kind in openings:
            a, d = c-width/2, c+width/2
            board(u,a,.37,top)
            if sill>.37:
                board(a,d,.37,sill)
            board(a,d,head,top)
            u = d
            door = kind=='door'
            if lod:
                w.poly([(a,.02,sill),(d,.02,sill),(d,.02,head),(a,.02,head)],'glass',GLASS)
                u = d
                continue
            w.box(a,d,.105,.16,sill,head,'metal' if door else 'glass',RED if door else GLASS)
            for j in (a,d-.057):
                w.box(j,j+.057,-.046,.105,sill,head,'paint',TRIM)
            for j in (sill,head-.063):
                w.box(a+.057,d-.057,-.052,.104,j,j+.063,'paint',TRIM)
            if door:
                w.box(a+.14,d-.14,.05,.104,sill+.42,head-.14,'glass',GLASS)
                w.box(a+.105,d-.105,.01,.05,sill+1.03,sill+1.09,'metal',RED)
                w.box(a+.105,d-.105,.01,.05,sill+.34,sill+.42,'metal',RED)
                if not lod:
                    w.box(d-.15,d-.09,-.02,.1,sill+.84,sill+1.14,'metal',DARK)
                    w.tube((d-.12,-.02,sill+.99),(d-.29,-.02,sill+.99),.023,slot='metal',color=TRIM)
                    w.box(a+.08,d-.08,-.027,.102,head-.12,head-.066,'metal',DARK)
                    w.box(a-.04,d+.04,-.22,-.01,sill-.06,sill,'metal','#ada798')
                continue
            if not lod:
                mid=(sill+head)/2
                w.box(a+.057,d-.057,.003,.103,mid-.024,mid+.024,'paint',WHITE)
                for frac in (1/3,2/3):
                    j=a+width*frac
                    w.box(j-.011,j+.011,.046,.1,sill+.063,head-.063,'paint','#aaa7a4')
                for j in (mid+.24,mid+.48):
                    w.box(a+.06,d-.06,.022,.046,j,j+.019,'paint','#aaa7a4')
                w.box(a-.029,d+.029,-.106,-.053,sill-.026,sill+.037,'paint',TRIM)
        board(u,length,.37,top)
        w.box(0,length,-.064,.02,top-.12,top,'paint',TRIM)
        if not lod:
            for j in (0,length-.082):
                w.box(j,j+.082,-.05,.012,.37,top-.12,'paint',color if color==RED else TRIM)
        h.add(w,(x,y,0),angle)

    def porch(c):
        return (c,.94,1.47,3.13,'window')

    def sash(c):
        return (c,1.01,1.38,3.18,'window')

    def entry(c):
        return (c,1.04,.56,2.66,'door')

    facade(-4.27,-12.57,0,8.36,3.39,RED,[porch(.88+i*1.1) for i in range(7)])
    facade(4.09,-12.57,pi/2,7.97,3.39,RED,[porch(.75+i*1.05) for i in range(5)]+[entry(6.58)])
    facade(-4.27,-4.6,-pi/2,7.97,3.39,RED,[porch(.82+i*1.05) for i in range(7)])
    facade(4.09,-4.6,pi/2,12.1,4.22,WHITE,[sash(3.1),sash(5.4),sash(7.6),entry(10.25)])
    facade(-4.27,7.5,-pi/2,12.1,4.22,WHITE,[sash(3),sash(5.5),sash(8.4)])
    facade(4.09,7.5,pi/2,4.82,3.25,WHITE,[sash(3.4)])
    facade(-4.27,12.32,-pi/2,4.82,3.25,WHITE,[])
    facade(4.09,12.32,pi,8.36,3.25,WHITE,[entry(5.7)])

    def gable(start, end, peak, half, center, color, shingle):
        r = Mesh()
        edge = peak-half*.5
        r.extrude([(-half,edge),(0,peak),(half,edge)],start+.014,end-.014,'clapboard',color)
        section = [(-half,edge),(0,peak),(half,edge),(half,edge+.1),
                   (0,peak+.1),(-half,edge+.1)]
        r.extrude(section,start-.19,end+.16,'roof_asphalt',shingle)
        for j in (start-.23,end+.16):
            r.extrude(section,j,j+.04,'paint',TRIM)
        for j in (-half,half):
            r.box(start-.18,end+.15,j-.045,j+.045,edge-.095,edge+.075,'metal',WHITE)
        h.add(r,(center,0,0),pi/2)
    gable(-12.57,-4.6,5.39,4.28,-.24,RED,'#36353b')
    gable(-4.6,7.5,6.49,4.84,-.57,WHITE,'#878073')
    h.box(-4.11,3.93,-4.6,-4.39,3.33,4.11,'clapboard',WHITE)
    h.box(-4.11,3.93,7.23,7.5,3.23,4.1,'clapboard',WHITE)
    # Rear kitchen roof and lower open equipment shelter beyond the wall.
    h.extrude([(7.49,3.24),(12.32,3.24),(12.32,3.29),(7.49,4.02)],-4.27,4.09,'clapboard',WHITE)
    h.extrude([(7.44,4.02),(12.65,3.24),(12.65,3.35),(7.44,4.13)],-4.59,4.25,'roof_membrane','#747472')
    h.extrude([(12.32,3),(17.78,2.31),(17.78,2.42),(12.32,3.11)],-4.3,3.76,'roof_seam','#adaea8')
    for x in (-4.13,-.11,3.61):
        h.box(x-.065,x+.065,17.54,17.67,-.82,2.38,'metal',POST)
    h.box(-2.17,.02,7.43,8.93,3.92,5.37,'metal_panel','#b8baba')
    h.box(-2.22,.07,7.38,8.98,5.37,5.44,'metal',TRIM)
    h.box(.06,1.73,12.61,15.31,2.71,3.84,'metal_panel','#c9c8bc')
    h.box(.24,1.51,12.74,13.66,3.84,4.09,'metal','#ddddda')
    h.box(-1.27,1.04,-12.71,-12.57,3.74,4.56,'wood','#522d22')
    sign(h,'WILDWOOD',-.115,-12.725,4.14,.231,color='#f5d99d',depth=.035,lod=lod)
    sign(h,'BARBEQUE',-.115,-12.725,3.86,.175,color=TRIM,depth=.035,lod=lod)

    def walk(y0, y1, z0, z1):
        h.extrude([(y0,z0-.145),(y1,z1-.145),(y1,z1),(y0,z0)],4.09,5.78,'wood',POST)
        for x in (4.23,5.64):
            for y,z in ((y0+.13,z0),(y1-.13,z1)):
                h.box(x-.056,x+.056,y-.056,y+.056,-.9,z-.095,'wood',POST)
    # Inferred run between the two photographed decks. The lower landing
    # turns west into the lot, with a shallow apron meeting the falling grade.
    high, low, rear = -4.86, 2.22, 4.34
    foot = -.025
    walk(-6.99,high,.55,.55)
    walk(high,low,.55,foot)
    h.box(4.09,5.78,low,rear,-.38,foot,'concrete','#a19e94')
    apron = Mesh()
    apron.extrude([(-6.5,-.38),(-5.78,-.38),(-5.78,foot),(-6.5,-.084)],
                  low,rear,'concrete','#a19e94')
    h.add(apron,yaw=pi/2)
    walk(rear,7.1,.55,.55)

    def rail(a,b,start,end,count,embed=.025):
        for i in range(count+1):
            t=i/count
            x,y=[v+(w-v)*t for v,w in zip(a,b)]
            z=start+(end-start)*t
            if i%5==0 or not lod:
                d=.047 if i%5==0 else .021
                h.box(x-d,x+d,y-d,y+d,z-embed,z+.94,'paint',WHITE)
        for v in (.12,.94):
            h.tube((*a,start+v),(*b,end+v),.046,n=6,slot='paint',color=TRIM)
    rail((4.16,-6.9),(5.68,-6.9),.55,.55,10)
    rail((5.68,-6.73),(5.68,high-.11),.55,.55,10)
    for x in (4.28,5.68):
        rail((x,high),(x,low),.55,foot,40)
        # Short level return into a terminal post, outside the turning space.
        h.tube((x,low,foot+.94),(x,low+.30,foot+.94),.046,n=6,slot='paint',color=TRIM)
        h.box(x-.047,x+.047,low+.253,low+.347,foot,foot+.99,'paint',WHITE)
    rail((4.16,rear+.06),(5.68,rear+.06),.55,.55,10)
    rail((5.68,rear+.18),(5.68,6.95),.55,.55,15)
    # Four treads and a fifth rise to the sampled parking grade at y=8.30.
    rise = (.55 + .237) / 5
    for j in range(4):
        y=7.1+j*.305
        h.box(4.13,5.72,y,y+.305,-.68,.55-(j+1)*rise,'wood',POST,skip='f')
        h.box(-2.2,-1,12.32+j*.29,12.61+j*.29,-.68,.43-j*.13,'concrete','#918d82',skip='fb' if j<3 else 'f')
    rail((5.68,7.13),(5.68,8.3),.55-rise,.55-4*rise,10,embed=rise)
    if not lod:
        h.tube((5.68,high-.11,1.49),(5.68,high,1.49),.045,slot='paint',color=TRIM)
        for j in range(10):
            y=-4.53+j*.495
            h.box(4.075,4.92,y,y+.068,3.26,3.37,'wood','#5e493c')
        h.box(4.81,4.9,-4.55,.05,3.12,3.26,'wood',POST)
        for y in (-4.43,-.07):
            h.tube((4.12,y,2.54),(4.84,y,3.2),.049,slot='wood',color=POST)
        for x in (-2.52,2.31):
            h.tube((x,-12.58,4.04),(x,-12.88,4.04),.026,slot='metal',color=DARK)
            h.tube((x,-12.88,3.91),(x,-12.88,4.04),.155,.046,slot='metal',color=DARK)
        for y in (-6.97,-5.26,4.63,6.7):
            h.box(4.09,4.19,y-.082,y+.082,2.35,2.68,'metal',DARK)
            h.box(4.19,4.25,y-.065,y+.065,2.38,2.63,'paint','#ffdc9e')
        # Flashing where each roof meets the taller dining block.
        for side in (-1,1):
            h.tube((-.24,-4.82,5.51),(-.24+side*4.28,-4.82,3.37),.043,
                   slot='metal',color='#565355')
        for y in (-4.41,7.35):
            h.tube((-4.37,y,-.29),(-4.37,y,4.08),.059,slot='metal',color=WHITE)
        for x in (-4.13,3.61):
            h.tube((x,17.6,1.73),(x,16.86,2.42),.06,slot='metal',color=POST)
        # Deck edges and visible tread noses.
        for j in range(4):
            y=7.1+(j+1)*.305
            tread = .55-(j+1)*rise
            h.box(4.13,5.72,y,y+.026,tread-.057,tread,'wood','#947656',skip='f')
        for y in (-6.9,high-.11,rear+.06,6.95):
            h.box(5.61,5.75,y-.07,y+.07,1.49,1.54,'paint',TRIM)
        for j in range(14):
            h.box(-2.07,-.08,8.93,8.99,4.21+j*.075,4.248+j*.075,'metal',DARK)
        for x in (-3.8,2.45):
            h.box(x,x+.73,12.34,12.72,.42,1.65,'metal','#777a77')
            h.tube((x+.3,12.5,-.3),(x+.3,12.5,.42),.05,slot='metal',color=DARK)
    m.add(h,yaw=pi+.1655)
