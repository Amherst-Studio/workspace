"""West-facing stepped house.
MEASURED April 2024 return profiles, high ridge between two lower gables.
FOUND https://ssl.cdn-redfin.com/photo/52/bigphoto/997/72989997_1_3.jpg
INFERRED spring 2025 east arrays replace west bank. MADE UP hidden openings.
"""
from math import radians, pi
from mesh import Mesh

NAME = 'cloud_ma_111676_900761'
IDS = ['ma-111676_900761']


def build(b, lod, m, pieces):
    # X south, Y east. Front jetty steps back twice toward the garage.
    house = Mesh()
    box = house.box
    cedar, rake, sash = '#62473a', '#563931', '#e0dac9'
    shutter, glass = '#282626', '#344549'
    base = '#938979'

    def section(a, c, front, rear, ridge, peak, pitch, jetty):
        def z(y):
            return peak - pitch*abs(y-ridge)
        box(a,c,front+jetty,rear,-.65,.29,'concrete',base)
        box(a,c,front+jetty,rear,.29,2.54,'clapboard',cedar)
        house.extrude([(front,2.54),(rear,2.54),(rear,z(rear)-.08),
                       (ridge,peak-.08),(front,z(front)-.08)], a,c,'clapboard',cedar)
        for side,y in enumerate((front-.31,rear+.31)):
            profile = [(y,z(y)),(ridge,peak),(ridge,peak-.16),(y,z(y)-.16)]
            house.extrude(profile,a-.18,c+.18,'roof_asphalt','#8c7864')
            box(a-.21,c+.21,y-.058,y+.058,z(y)-.21,z(y)-.025,'paint',rake)
            if not lod:
                for end in (a-.212,c+.172):
                    house.extrude([(v+.013*(ridge-v),u-.045) for v,u in profile],end,end+.04,'paint',rake)
                dy = y + (.26 if not side else -.26)
                x = a+.13 if c in (7.21,-9.01) else c-.12
                foot = dy + (jetty if not side else 0)
                path = [(foot,-.34)]
                if jetty and not side:
                    path.extend([(foot,2.36),(dy,2.57)])
                path.extend([(dy,z(y)-.38),(y,z(y)-.1)])
                for start,end in zip(path,path[1:]):
                    house.tube((x,*start),(x,*end),.05,slot='metal',color=rake)
    section(-14.02,-9.01,-2.09,4.47,1.04,4.37,.49,0)
    section(-9.01,2.57,-5.01,4.47,-.51,7.35,.435,.46)
    section(2.57,7.21,-4.08,4.47,.08,7.18,.435,.69)
    section(7.21,13.96,-4.08,3.42,-.36,4.29,.405,0)
    # Glazing framed separately, in a wall's own axes.
    def opening(x,y,z,w=1.18,h=1.35,angle=0,blinds=False,door=False):
        o = Mesh()
        r = w/2
        o.box(-r,r,-.055,.02,z+.015,z+h-.015,'glass',glass)
        if lod:
            o.box(-r-.06,r+.06,-.04,.025,z-.06,z+h+.06,'paint',sash)
        else:
            for u in (-r,r):
                o.box(u-.044,u+.044,-.135,0,z+.01,z+h-.01,'paint',sash)
            for k in (z,z+h):
                o.box(-r-.075,r+.075,-.16,0,k-.045,k+.045,'paint',sash)
            if door and w>1:
                for u in (-r/2,r/2):
                    o.box(u-.038,u+.038,-.126,-.05,z+.02,z+h-.02,'paint',sash)
                    o.box(u-r/2+.04,u+r/2-.04,-.115,-.06,z+.04,z+.4,'paint',sash)
                    o.box(u*.24-.02,u*.24+.02,-.19,-.11,z+.86,z+1.12,'metal','#867454')
                o.box(-.06,.06,-.14,-.05,z+.03,z+h-.03,'paint',sash)
            elif door:
                o.box(-r+.045,r-.045,-.123,-.06,z+.04,z+1.07,'wood',rake)
                o.box(r-.15,r-.09,-.19,-.1,z+.9,z+1.02,'metal',base)
            else:
                o.box(-r,r,-.112,-.05,z+h*.48,z+h*.48+.055,'paint',sash)
                if blinds:
                    for u in (-r-.22,r+.22):
                        o.box(u-.16,u+.16,-.086,0,z-.04,z+h+.04,'wood','#4b533d')
                        for v in (z+.12,z+.74):
                            o.box(u-.115,u+.115,-.105,-.08,v,v+.46,'wood','#585d48')
        house.add(o,(x,y,0),angle)
    for x in (-6.95,-3.2,.59):
        opening(x,-5.01,3.16,blinds=True)
        if x != -3.2:
            opening(x,-4.55,.89,blinds=True)
    opening(-3.2,-4.55,.475,1.49,2.01,door=True)
    opening(5.05,-4.08,3.16,blinds=True)
    opening(4.18,-3.39,.333,.94,2.08,door=True)
    opening(6.28,-3.39,1.03,.91,1.17)
    for y in (-2.66,2.69):
        opening(7.21,y,3.58,.94,1.1,pi/2)
    opening(13.96,1.15,1.03,1.55,1.06,pi/2)
    opening(-11.65,-2.09,.92,1.45,1.21)
    for y in (-.63,2.99):
        opening(-14.02,y,.88,1.22,1.32,-pi/2)
    for x in (-11.6,-7.05,-3.75,-.55,4.8):
        opening(x,4.47,.94,1.35,1.2,pi)
        if x > -9:
            opening(x,4.47,3.22,1.11,1.24,pi)
    for x in (8.98,12.13):
        box(x-1.33,x+1.33,-4.14,-4.02,0,2.39,'metal_panel','#302d2a')
        box(x-1.27,x+1.27,-4.17,-4.13,1.34,1.93,'glass','#253236')
        if not lod:
            for j in range(5):
                u = x-1.28+j*.64
                box(u-.034,u+.034,-4.203,-4.14,.02,2.37,'paint','#463e39')
            for z in (.05,.69,1.34,1.93,2.35):
                box(x-1.31,x+1.31,-4.21,-4.155,z-.025,z+.025,'paint','#493e37')
    # West apron, piecewise ruled to edge 4 at 3 m.
    for x,u,h,k in [(7.3,10.55,-.16,-.216),(10.55,13.9,-.216,-.269)]:
        house.poly([(x,-7.08,h),(u,-7.08,k),(u,-4.12,.01),(x,-4.12,.01)],'concrete',base)
    for x,h in [(7.3,-.16),(13.9,-.269)]:
        side=[(x,-7.08,h),(x,-7.08,-.43),(x,-4.12,-.43),(x,-4.12,.01)]
        house.poly(side if x>10 else side[::-1],'concrete',base)
    for x,y,z in [(-3.2,-4.55,.435),(4.18,-3.39,.293)]:
        for n in range(3 if x<0 else 2):
            box(x-1.07,x+1.07,y-1.23-n*.31,y-.31*n if n==0 else y-.92-n*.31,
                -.46+n*.01,z-n*.16,'concrete',base)
    if not lod:
        for x,y in [(-4.32,-4.55),(-2.1,-4.55),(5.04,-3.39),(7.36,-4.08),(13.76,-4.08)]:
            box(x-.08,x+.08,y-.11,y,1.8,2.08,'metal',shutter)
            box(x-.064,x+.064,y-.195,y-.1,1.84,2.03,'glass','#d1bd91')
            box(x-.105,x+.105,y-.218,y-.03,2.03,2.09,'metal',shutter)
        for y,z in [(-4.76,.4),(-5.72,.4),(-6.27,.115)]:
            house.tube((-4.19,y,z-.075),(-4.19,y,z+.88),.029,slot='metal',color=sash)
        for u,v in [((-4.76,1.28),(-5.72,1.28)),((-5.72,1.28),(-6.27,.96))]:
            house.tube((-4.19,*u),(-4.19,*v),.035,slot='metal',color=sash)
        for x in (7.53,10.51,10.6,13.55):
            box(x-.043,x+.043,-4.231,-4.07,-.12,2.41,'paint',rake)
        for x in (8.98,12.13):
            for col in range(4):
                for row in (0,1):
                    u = x-1.19+col*.64
                    v = .12+row*.63
                    box(u,u+.47,-4.183,-4.134,v,v+.36,'paint','#393532')
        for x in (-7.8,-4.2,-.4,3.8):
            box(x-.22,x+.22,4.46,4.54,.35,.61,'metal',rake)
            for j in range(4):
                box(x-.18,x+.18,4.535,4.575,.38+.05*j,.4+.05*j,'metal',shutter)
    # Two separate fields with a clear service gap.
    for a,n in [(-8.02,4),(-2.31,7)]:
        for j in range(n):
            x = a+j*1.02
            for y in (1.01,2.76):
                z = 7.35-.435*(y+.51) if x<2.57 else 7.18-.435*(y-.08)
                box(x+.36,x+.62,y+.76,y+.86,z-.57,z-.26,'metal',shutter)
                house.extrude([(y,z+.11),(y+1.72,z-.638),(y+1.72,z-.7),(y,z+.05)],
                              x,x+1,'metal_panel','#263549')
    m.add(house,yaw=radians(-84.32))
