"""Hadley bike shop. USGS spring 2024 measurements in the research note.
FOUND west shingled end and transoms in Berkshire Design DSC_0052
https://www.berkshiredesign.com/retail-mixed-use-hospitality-corporate/central-rock-climbing-gym
INFERRED transom spacing, threshold and height of door leaves.
INVENTED returns and east service door details. Plain round panel without logo.
"""
from math import atan2, pi
from mesh import Mesh

IDS = ['ma-110702_899655']
NAME = 'hadley_cycle_shop'
CEDAR = '#805334'
FRAME = '#513a2c'
PATINA = '#58766c'
CREAM = '#d1c9b7'


def storefront(lod):
    f = Mesh()
    def face(x0,x1,z0,z1,slot='wall_shingle',colour=CEDAR,y=0):
        f.poly([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],slot,colour)

    def rail(a,b,l,h,col=FRAME,depth=.06):
        f.box(a,b,-depth,.212,l,h,'wood',col,skip='b')

    face(-7.93,7.93,-1.2,0,'concrete','#989488')
    face(-7.93,7.93,4.1,4.56)
    last = -7.93
    for centre in (-5,0,5):
        a,b = centre-1.96,centre+1.96
        face(last,a,0,4.1)
        last = b
        face(a,b,0,4.1,'glass','#384b51',.196)
        rail(a,a+.14,-.93,4.1)
        rail(b-.14,b,-.93,4.1)
        rail(a+.14,b-.14,3.96,4.1)
        # Carry each recessed bay to the foundation in both detail levels.
        f.box(a+.14,b-.14,-.05,.2,-.96,0,'concrete','#989488')
        rail(a+.14,b-.14,0,.105,CREAM)
        rail(a+.14,b-.14,2.41,2.55)
        if not lod:
            for x in (centre-.61,centre+.61):
                rail(x-.032,x+.032,2.55,3.96,FRAME,-.06)
            rail(a+.14,b-.14,3.22,3.3,FRAME,-.045)
        if centre == 5:
            f.box(3.07,6.93,-.35,.15,-.86,.045,'concrete','#a69d91')
            rail(a+.14,b-.14,2.12,2.41,CREAM)
            for x in (4,5,6):
                rail(x-.065,x+.065,.112,2.11,CREAM,.03)
            rail(4.065,5.935,.118,.34,CREAM)
            if not lod:
                for x in (4.82,5.18):
                    f.tube((x,-.07,.85),(x,-.07,1.32),.024,slot='metal',color=FRAME)
                    for z in (.86,1.31):
                        f.tube((x,-.07,z),(x,.22,z),.021,slot='metal',color=FRAME)
                f.box(2.39,2.66,-.055,.01,1.4,1.81,'paint',CREAM)
        else:
            rail(a+.14,b-.14,.105,.28)
            if not lod:
                for x in (centre-.63,centre+.63):
                    rail(x-.04,x+.04,.28,2.41,FRAME,-.083)
    face(last,7.93,0,4.1)
    f.box(-1.16,1.16,-.11,.04,4.79,7.1,'board_batten',PATINA)
    f.tube((0,-.09,5.91),(0,-.2,5.91),.8,n=24,slot='metal',color='#303536')
    f.tube((0,-.2,5.91),(0,-.23,5.91),.62,n=24,slot='paint',color=CREAM)
    if not lod:
        for x,z,y in [(-2.52,4.44,0),(2.52,4.44,0),(0,7.16,-.13)]:
            f.box(x-.1,x+.1,y-.1,.04,z-.14,z+.12,'metal',PATINA)
            f.tube((x,y,z),(x,-.48,z+.08),.036,slot='metal',color=PATINA)
            f.tube((x,-.48,z+.08),(x,-.52,z-.16),.04,slot='metal',color=PATINA)
            f.tube((x,-.52,z-.26),(x,-.52,z-.14),.2,.06,slot='metal',color=PATINA)
            f.tube((x,-.52,z-.29),(x,-.52,z-.255),.113,slot='paint',color=CREAM)
    return f

def build(b,lod,m,pieces):
    shop = Mesh()
    ax,ay = b['ring'][0]
    bx,by = b['ring'][1]
    x0,x1 = -18.387,18.376
    eave = 4.66
    ridge = 9.68
    shop.add(storefront(lod),(x0,0,.1),-pi/2)
    for x,turn in ((x0,-pi/2),(x1,pi/2)):
        end = Mesh()
        offset = -.35+.011*x
        mid = offset if x>0 else -offset
        end.poly([(-7.93,0,eave),(7.93,0,eave),(7.93,0,ridge-.583*(7.93-mid)),
                  (mid,0,ridge),(-7.93,0,ridge-.583*(7.93+mid))],'wall_shingle',CEDAR)
        if x == x1:
            end.poly([(-7.93,0,-1.2),(7.93,0,-1.2),(7.93,0,eave),(-7.93,0,eave)],'wall_shingle','#76533d')
            end.box(-2.2,2.2,-.12,.02,-.87,3.84,'wood',FRAME)
            end.box(-2.05,2.05,-.14,-.1,.04,3.65,'metal_panel','#938575')
            if not lod:
                for j in range(1,8):
                    end.box(-2.04,2.04,-.16,-.13,j*.46,j*.46+.035,'metal',FRAME)
                end.box(4,5.21,-.07,.04,-.89,2.26,'wood',FRAME)
                end.box(4.1,5.11,-.104,-.05,.04,2.14,'metal',PATINA)
                end.box(4.84,5.04,-.18,-.1,.92,.98,'metal',CREAM)
        for s in (-1,1):
            end.box(s*7.93,s*7.76,-.086,.01,-.94,eave,'wood',FRAME)
        shop.add(end,(x,0,0),turn)
    for s in (-1,1):
        side = Mesh()
        length = x1-x0
        side.poly([(0,0,-1.2),(length,0,-1.2),(length,0,eave),(0,0,eave)],'wall_shingle',CEDAR)
        side.box(0,length,-.085,.02,-.98,.26,'concrete','#928a7e')
        side.box(0,length,-.102,.025,eave-.22,eave,'wood',FRAME)
        if not lod:
            for x in (.32,length/2,length-.32):
                side.tube((x,-.18,.24),(x,-.18,eave),.065,slot='metal',color=PATINA)
                side.tube((x,-.18,.24),(x,-.46,.12),.066,slot='metal',color=PATINA)
                for z in (.52,2.4,4.4):
                    side.box(x-.087,x+.087,-.255,.01,z,z+.06,'metal',FRAME)
        shop.add(side,(x0 if s<0 else x1,s*7.93,0),0 if s<0 else pi)
    for s in (-1,1):
        y = s*7.93
        def peak(x):
            return -.35+.011*x
        def z(x,y):
            return ridge-.583*abs(y-peak(x))
        edge = [(x0,y,eave),(x1,y,eave),(x1,y,z(x1,y)),(x0,y,z(x0,y))]
        shop.poly(edge if s<0 else edge[::-1],'wall_shingle',CEDAR)
        a,b = x0-.32,x1+.32
        y = s*8.34
        pts = [(a,y,z(a,y)),(b,y,z(b,y)),(b,peak(b),ridge),(a,peak(a),ridge)]
        pts = pts if s<0 else pts[::-1]
        shop.poly(pts,'roof_asphalt','#dbcec0')
        for p,q in zip(pts,pts[1:]+pts[:1]):
            if p[2] == q[2]:
                continue
            shop.poly([p,(*p[:2],p[2]-.14),(*q[:2],q[2]-.14),q],'wood',FRAME)
        if not lod:
            shop.tube((a,y,z(a,y)-.11),(b,y,z(b,y)-.11),.087,slot='metal',color=PATINA)
    shop.extrude([(-2.02,8.57),(1.28,8.57),(1.28,9.79),(-.37,10.74),(-2.02,9.79)],
                 -3.46,.43,'wall_shingle',CEDAR)
    shop.extrude([(-2.16,9.71),(-.37,10.74),(1.42,9.71),(1.42,9.83),(-.37,10.86),(-2.16,9.83)],
                 -3.58,.55,'roof_asphalt','#c5bcb5')
    if not lod:
        for y in (-2.02,1.28):
            for x in (-2.79,-1.52,-.25):
                shop.box(x-.48,x+.48,y-.05,y+.05,9.01,9.63,'metal',FRAME)
                for j in range(5):
                    shop.box(x-.43,x+.43,y-.078,y+.078,9.06+j*.11,9.11+j*.11,'metal',PATINA)
    shop.box(2.78,3.36,-5.43,-4.94,6.59,7.84,'metal','#807872')
    shop.box(2.7,3.44,-5.5,-4.85,7.84,7.97,'metal',FRAME)
    m.add(shop,yaw=atan2(ay-by,ax-bx))
