"""Wanczyk Nursery store. Surveyed curved house, neck and transverse headhouse.
South storefront, lower annex and attached film house from operator photos.
Side and rear details inferred. See research for measured grades.
"""
from mesh import Mesh
from letters import signband
from math import atan2

NAME = 'wanczyk_store'
IDS = ['ma-110595_899766']


def build(b,lod,m,pieces):
    w=Mesh()
    white='#f7f7f4'
    trim='#c5c4b9'
    wood='#696455'

    arc=[(-4.61,1.54),(-4.06,1.94),(-3.4,2.54),(-2.7,3.16),
         (-2.08,3.8),(-1.4,4.27),(-.6,4.55),(.05,4.63),
         (.7,4.52),(1.42,4.2),(2.1,3.76),(3.1,2.94),(4.61,1.97)]
    def hoop(y):
        return [(-4.61,y,-.58),*[(x,y,z-.009*y) for x,z in arc],(4.61,y,-.58)]
    front,back=hoop(-7.54),hoop(17.46)
    for j in range(len(front)-1):
        w.poly([front[j],front[j+1],back[j+1],back[j]],'roof_membrane',white)
    w.poly(front[::-1],'paint','#c5c4b5')
    w.poly(back+[(1.8,17.46,-.58),(1.8,17.46,2.87),(-1.8,17.46,2.87),(-1.8,17.46,-.58)],'paint','#b9b8aa')
    for s in (-1,1):
        x=s*1.8
        w.box(x-.1,x+.1,17.13,17.57,-.59,3,'wood',wood)
        w.box(0,x,17.02,17.16,-.48,2.9,'wood','#393b33')
        w.box(x*.94,x*.94+.065,17.15,17.21,-.48,2.84,'wood','#868471')
        w.box(s*4.56,s*4.68,-7.53,17.47,-.56,.24,'wood',wood)
        if not lod:
            for z in (.12,1.25,2.65):
                w.box(x-.12,x+.12,17.5,17.6,z,z+.07,'metal','#767a75')
    w.box(-1.86,1.86,17.07,17.58,2.86,3.02,'wood','#928876')
    w.box(-1.75,1.75,16.99,17.71,-.63,-.386,'concrete','#948f82')
    if not lod:
        for j in range(17):
            path=hoop(-7.49+j*1.557)
            for a,c in zip(path,path[1:]):
                w.tube(a,c,.034,n=5,slot='paint',color='#cbcdc6')
    # Narrow bridge leaves the re-entrant corners clear.
    w.box(-2.45,1.99,-8.76,-7.47,-.39,3.22,'wood',wood)
    w.extrude([(-8.75,3.16),(-7.5,3.48),(-7.5,3.6),(-8.75,3.28)],-2.46,2,'metal_panel','#636460')
    red='#b14e48'
    cap='#eeeae0'
    glass='#313f46'
    timber='#c69e65'
    iron='#383732'
    roof='#656b72'
    # The narrower west range has its own parallel, lower ridge.
    for west,east,high,front_z,back_z in [(-3.78,4.8,4.84,3.36,2.94),(-5.87,-3.73,4.32,2.71,2.64)]:
        for end,z in [(-17.24,front_z),(-8.53,back_z)]:
            w.extrude([(end,z),(-12.78,high),(-12.78,high-.11),(end,z-.11)],west,east,'roof_seam',roof if end < -13 else '#72797d')
            w.box(west-.02,east+.02,end-.04,end+.04,z-.14,z+.014,'wood',cap)
            if not lod:
                for j in range(int((east-west)/.37)):
                    x=west+.17+.37*j
                    w.tube((x,end,z+.012),(x,-12.78,high+.012),.022,n=5,slot='metal',color='#727477')
        w.tube((west-.045,-12.78,high),(east+.045,-12.78,high),.065,n=8,slot='metal',color=roof)
        for x in (west+.11,east-.11):
            w.extrude([(-17.12,2.48),(-8.68,2.48),(-8.68,back_z-.08),(-12.78,high-.07),(-17.12,front_z-.09)],x-.05,x+.05,'board_batten',red)
            for end,z in [(-17.25,front_z),(-8.52,back_z)]:
                w.extrude([(end,z),(-12.76,high+.02),(-12.76,high-.12),(end,z-.14)],x-.135,x+.135,'wood',cap)
        w.box(west+.09,east-.09,-8.85,-8.69,-.36,back_z-.07,'board_batten',red)
    w.box(4.49,4.68,-17.13,-8.66,-.35,2.56,'board_batten',red)
    # Open west porch. Grey recessed wall and a tall white-framed opening.
    w.box(-3.92,-3.60,-8.87,-8.65,-.30,2.84,"wood",red)
    w.box(-5.68,-3.64,-17.12,-8.66,-.32,-.012,'concrete','#8c877c')
    w.box(-5.77,-5.58,-17.13,-8.64,2.36,2.53,'wood',cap)
    for y in (-17.035,-14.29,-11.55,-8.75):
        w.box(-5.75,-5.6,y-.071,y+.071,-.34,2.41,'wood',timber)
    for lo,hi in ((-17.11,-15.98),(-14.97,-8.72)):
        w.box(-3.74,-3.57,lo,hi,-.35,2.53,'clapboard','#848784')
    w.box(-3.74,-3.57,-15.98,-14.97,2.08,2.52,'clapboard','#848784')
    w.box(-3.62,-3.55,-15.98,-14.97,-.04,2.10,'glass',glass)
    for y in (-15.98,-14.97):
        w.box(-3.79,-3.59,y-.041,y+.041,-.05,2.14,'wood',cap)
    w.box(-3.8,-3.58,-16.04,-14.91,2.075,2.17,'wood',cap)
    w.box(-3.82,-3.55,-16.03,-14.92,-.29,.001,'concrete',trim)
    # The store's taller gable closes the inner side above the porch.
    w.box(-3.755,-3.56,-17.1,-8.73,2.47,2.59,'wood',wood)
    # South wall has actual openings between jambs.
    def boards(a,c,lo,hi):
        w.box(a,c,-17.14,-16.96,lo,hi,'board_batten',red,skip='lr')
        if not lod:
            for j in range(-20,26):
                x=j*.196
                if a+.022<x<c-.022:
                    w.box(x-.017,x+.017,-17.172,-17.129,lo+.008,hi-.008,'wood','#963c39')
    left=-3.69
    for x,span,z in [(-2.31,.88,.78),(.10,1.76,.09),(2.51,.88,.78)]:
        a,c=x-span/2,x+span/2
        boards(left,a,-.32,3.31)
        boards(a,c,2.23,3.31)
        if z>.5:
            boards(a,c,-.32,z)
            w.box(a,c,-17.022,-16.98,z,2.23,'glass',glass)
            w.box(a-.085,c+.085,-17.245,-16.97,z-.066,z+.02,'wood',cap)
            w.box(a,c,-17.08,-17.019,1.49,1.532,'wood',cap)
        else:
            for u in (a,x):
                w.box(u,u+.88,-17.058,-16.995,z+.009,2.23,'glass','#273237')
                for v in (u+.046,u+.834):
                    w.box(v-.046,v+.046,-17.101,-17.044,z+.004,2.225,'paint',cap)
                for low,high in [(z,.37),(2.06,2.23)]:
                    w.box(u+.003,u+.877,-17.112,-17.055,low,high,'paint',cap)
                if not lod:
                    v=u+(.74 if u<0 else .14)
                    w.tube((v,-17.193,.92),(v,-17.193,1.33),.021,n=8,slot='metal',color='#bcb6a3')
                    for h in (.93,1.32):
                        w.tube((v,-17.2,h),(v,-17.045,h),.021,n=8,slot='metal',color='#bcb6a3')
            w.box(a-.03,c+.03,-17.16,-16.95,-.22,.091,'metal','#b6b3a4')
        for u in (a,c):
            w.box(u-.052,u+.052,-17.203,-16.95,z-.01,2.265,'wood',cap)
        w.box(a-.065,c+.065,-17.215,-16.943,2.225,2.324,'wood',cap)
        left=c
    boards(left,4.62,-.32,3.31)
    for x in (-3.69,4.62):
        w.box(x-.073,x+.073,-17.218,-16.92,-.33,3.35,'wood',cap)
    # Cross-gable dies into the standing seams.
    w.poly([(-2.03,-17.29,3.24),(2.23,-17.29,3.24),(.1,-17.29,4.17)],'board_batten',red)
    for x in (-2.03,2.23):
        poly=[(x,-17.41,3.35),(.1,-17.41,4.24),(.1,-14.54,4.24),(x,-14.54,3.35)]
        w.poly(poly if x<0 else poly[::-1],'roof_seam',roof)
        for y in (-17.38,-17.02):
            w.tube((x,y,3.32),(.1,y,4.21),.082,n=6,slot='wood',color=cap)
    if not lod:
        for j in range(-9,10):
            x=.1+j*.195
            w.box(x-.016,x+.016,-17.312,-17.278,3.26,4.16-abs(j)*.081,'wood','#963c39')
    w.box(-2.035,2.235,-17.357,-17.16,2.83,3.426,'wood',cap)
    signband(w,'WANCZYK NURSERY',-1.99,2.19,-17.36,2.865,3.388,
             band='#425933',color='#f7e7b3',style='serif',lod=lod,margin=.08)
    # Lamps on pale mounting blocks. Upper three hook over the sign.
    for x,h,y in [(-1.02,3.55,-17.29),(.1,3.55,-17.29),(1.22,3.55,-17.29),
                  (-1.348,1.91,-17.14),(1.548,1.91,-17.14)]:
        w.box(x-.087,x+.087,y-.091,y+.025,h-.105,h+.105,'paint',cap)
        arm=[(y-.08,h),(y-.19,h),(y-.29,h+.14),(y-.4,h+.13),(y-.48,h-.02)] if h>3 else [(y-.08,h),(y-.22,h+.035),(y-.29,h-.02)]
        for p,q in zip(arm,arm[1:]):
            w.tube((x,*p),(x,*q),.019,n=6,slot='metal',color=iron)
        a,z=arm[-1]
        w.tube((x,a,z),(x,a,z-.115),.034,.124,10,'metal',iron)
        w.tube((x,a,z-.114),(x,a,z-.128),.098,n=10,slot='paint',color='#f6deb1')
    # Four survey rows, five samples across each.
    rows=[(-19.32,[10,9,11,16,22]),(-18.4,[39,40,36,32,37]),
          (-17.8,[59,60,57,53,49]),(-17.14,[79,83,79,75,71])]
    def corner(j,i):
        return (-1.2+.6*i,rows[j][0],rows[j][1][i]*.001+.005)
    for j in range(3):
        for i in range(4):
            a,b1,c,d=corner(j,i),corner(j,i+1),corner(j+1,i+1),corner(j+1,i)
            for tri in ((a,b1,c),(a,c,d)):
                w.poly(tri,'concrete','#afaa9d')
    # Return the apron edges below grade.
    perimeter=([corner(0,i) for i in range(5)]+[corner(j,4) for j in range(1,4)]
               +[corner(3,i) for i in range(3,-1,-1)]+[corner(j,0) for j in (2,1)])
    for a,c in zip(perimeter,perimeter[1:]+perimeter[:1]):
        w.poly([(*a[:2],-.14),(*c[:2],-.14),c,a],'concrete','#989389')
    # Free-standing front posts are outside the 2.4 m clear path.
    for x in (-3.23,-1.38,1.58,4.08):
        w.box(x-.077,x+.077,-19.15,-18.99,-.27,2.42,'wood',timber)
        w.box(x-.094,x+.094,-19.175,-18.97,2.24,2.43,'metal',iron)
    for y in (-19.08,-17.224):
        w.box(-3.85,4.68,y-.091,y+.091,2.39,2.51,'wood',timber)
    for j in range(17):
        x=-3.81+.526*j
        w.box(x-.045,x+.045,-19.31,-17.17,2.504,2.625,'wood','#bd9663')
    for a,c in [(-3.21,-1.4),(1.6,4.07)]:
        for z in (.15,.91):
            w.box(a,c,-19.124,-19.016,z,z+.064,'wood',timber)
        if not lod:
            for j in range(1,15):
                x=a+(c-a)*j/15
                w.box(x-.022,x+.022,-19.094,-19.048,.21,.93,'wood','#ae926f')
    m.add(w,yaw=atan2(.56,9.22))
