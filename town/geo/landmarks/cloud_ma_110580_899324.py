"""Eastern Maple, two storeys with tiered street gallery and three ridges."""
from math import pi
from mesh import Mesh

NAME = 'maple_gallery'
IDS = ['ma-110580_899324']


def build(b, lod, m, pieces):
    h = Mesh()
    cream, blue, green = '#eee1c7', '#87999c', '#244840'
    roof, glass = '#666362', '#374653'
    box = h.box

    def gable(x,y,start,end,width,peak,pitch,angle):
        g = Mesh()
        base = .21 if start < -5 else (.26 if angle == 0 else .28)
        z = peak-width*pitch
        g.extrude([(-width,base),(width,base),(width,z-.12),(0,peak-.12),(-width,z-.12)],
                  start,end,'clapboard',blue)
        g.box(start,end,-width,width,base-1,base,'stone','#847e71')
        for side in (-1,1):
            e = side*(width+.26)
            low = peak-abs(e)*pitch
            g.extrude([(0,peak),(e,low),(e,low-.15),(0,peak-.15)],
                      start-.24,end+.24,'roof_asphalt',roof)
            g.box(start-.25,end+.25,e-.045,e+.045,low-.19,low,'paint',cream)
            for a in (start-.275,end+.24):
                g.extrude([(0,peak),(e,low),(e,low-.19),(0,peak-.19)],a,a+.034,'paint',cream)
        h.add(g,(x,y,0),yaw=angle)

    gable(-2.02,0,-9.36,1.37,3.87,9.96,.93,pi/2)
    gable(0,-2.28,-1.96,4.68,3.15,8.83,.89,0)
    gable(-.49,0,.15,10.39,3,7.71,.97,pi/2)
    # The lean-to section runs in the north direction.
    ell = Mesh()
    ell.extrude([(-6.27,.23),(-2.5,.23),(-2.5,3.69),(-6.27,3.02)],.86,10.31,'clapboard',blue)
    ell.extrude([(-6.55,3.10),(-2.35,3.86),(-2.35,3.66),(-6.55,2.90)],.64,10.56,'roof_seam',roof)
    h.add(ell,yaw=pi/2)
    box(2.515,6.27,.86,10.31,-.7,.25,'block','#898379')
    box(6.51,6.59,.63,10.57,2.86,3.11,'paint',cream)
    # Local x follows each elevation from left to right as seen outside.
    def wall(x,y,angle,bays,door=None):
        f = Mesh()
        def trim(a,u,z,t,d=.125,col=cream,slot='paint'):
            if lod:
                f.poly([(a,-d,z),(u,-d,z),(u,-d,t),(a,-d,t)],slot,col)
            else:
                f.box(a,u,-d,-(.072 if d in (.093,.094,.108,.13,.185) and col==cream else .061 if slot=='glass' else 0),z,t,slot,col,skip='b')
        for u,s,w,height in bays:
            a,r,t = u-w/2,u+w/2,s+height
            trim(a-.09,r+.09,s-.08,t+.09,.061)
            trim(a,r,s,t,.072,glass,'glass')
            if not lod:
                for k in (a-.04,r+.04):
                    trim(k-.036,k+.036,s,t,.13)
                trim(a-.14,r+.14,t,t+.105,.16)
                trim(a-.14,r+.14,s-.07,s,.185)
                trim(a+.01,r-.01,s+height*.5-.03,s+height*.5+.03,.108)
                for k in (u-w/6,u+w/6):
                    trim(k-.012,k+.012,s+.01,t-.01,.093)
                for k in (.25,.75):
                    trim(a+.01,r-.01,s+k*height-.012,s+k*height+.012,.094)
        if door is not None:
            u = door
            trim(u-.66,u+.66,.29,2.77,.11)
            trim(u-.52,u+.52,.31,2.53,.13,green)
            trim(u-.39,u+.39,1.38,2.37,.14,glass,'glass')
            if not lod:
                for dx in (-.21,.21):
                    trim(u+dx-.17,u+dx+.17,.46,1.23,.16,'#356059')
                trim(u-.02,u+.02,1.39,2.36,.18,green)
                trim(u-.38,u+.38,1.85,1.89,.18,green)
                trim(u+.4,u+.473,1.19,1.35,.21,'#c79653','metal')
                trim(u-.73,u+.73,2.73,2.86,.21)
                trim(u-.62,u+.62,.26,.34,.23)
                trim(u-.96,u-.78,1.92,2.25,.24,'#493f32','metal')
                trim(u-.94,u-.8,1.97,2.19,.25,'#f9d596','lit_glass')
        h.add(f,(x,y,0),yaw=angle)

    def paired(xs):
        return [(u,s,.91,1.54) for u in xs for s in (1,3.94)]

    wall(0,-9.36,0,paired([-4.72,-2.47])+[(.17,3.94,.91,1.54),(-2,7.49,.69,1)],.17)
    wall(-5.89,0,-pi/2,paired([-.15,2.36,5.48,7.96]))
    wall(1.85,0,pi/2,paired([-8.18,-6.71]))
    wall(0,-5.43,0,paired([3.31]))
    wall(4.68,0,pi/2,paired([-4.13,-.56])+[(-2.28,6.36,.71,1.22)],-2.28)
    wall(0,10.39,pi,[(u,s,.8,1.22) for u in (-1.38,.5,2.38) for s in (.96,3.15)]+[(.5,5.24,.61,.89)])
    wall(-3.49,0,-pi/2,[(u,s,.86,1.19) for u in (-8.91,-5.54,-3.62) for s in (.95,3.1)])
    wall(6.27,0,pi/2,[(u,1.08,.96,1.24) for u in (2.03,3.28,8.73)],6.1)
    wall(0,10.31,pi,[(-4.31,1.13,1.37,1.06)])
    wall(0,.86,0,[(5.55,1.19,.72,1)])
    for y in (-2.28,6.1):
        x = 4.68 if y<0 else 6.27
        box(x,x+.73,y-.79,y+.79,-.22,.3,'stone','#968b79')
        box(x+.73,x+1.08,y-.8,y+.8,-.28,.15,'stone','#998f7a')
    h.extrude([(-11.9,6.07),(-9.22,7.22),(-9.22,7.02),(-11.9,5.87)],-6.05,2.02,'roof_asphalt',roof)
    box(-6.07,2.04,-11.96,-11.86,5.81,6.08,'paint',cream)
    box(-5.87,1.82,-11.21,-9.34,-.59,.19,'stone','#847f74')
    box(-5.83,1.73,-11.26,-11.03,5.79,6.04,'paint',cream)
    box(-5.85,1.75,-11.29,-11.02,5.77,5.82,'paint',green)
    for z in (.31,3.24):
        box(-5.93,1.88,-11.34,-9.36,z-.19,z,'wood','#ac967a')
        box(-5.95,1.9,-11.41,-11.34,z-.23,z+.01,'paint',cream)
        for x in (-5.69,-3.62,-1.31,1.59):
            box(x-.096,x+.096,-11.23,-11.04,z+.16,z+2.72,'paint',cream)
            for t in (z,z+2.72):
                box(x-.145,x+.145,-11.28,-10.99,t,t+(.16 if t==z else (.02 if z<1 else .39)),'paint',green)
        for a,r in [(-5.69,-3.62),(-3.62,-1.31)]+([(-1.31,1.59)] if z>1 else []):
            for t in (.12,.91):
                box(a,r,-11.2,-11.08,z+t,z+t+.07,'paint',green)
            if not lod:
                for j in range(1,14):
                    x = a+(r-a)*j/14
                    box(x-.024,x+.024,-11.16,-11.12,z+.19,z+.91,'paint',cream)
        for x in (-5.69,1.59):
            box(x-.06,x+.06,-11.1,-9.36,z+.91,z+.98,'paint',green)
            if not lod:
                for j in range(10):
                    y = -10.95+j*.16
                    box(x-.023,x+.023,y,y+.05,z,z+.91,'paint',cream)
    box(-1.04,1.27,-11.82,-11.33,-.24,.155,'stone','#95897c')
    if not lod:
        for x,y,t in [(-5.9,-9.36,5.86),(1.85,-9.36,5.86),(4.68,-5.43,5.88),(-3.49,10.39,4.36),(6.27,10.31,2.91)]:
            box(x-.07,x+.07,y-.074,y+.074,.27,t,'paint',cream)
            h.tube((x+(.11 if x>0 else -.11),y-.03,.1),(x+(.11 if x>0 else -.11),y-.03,t-.05),.052,slot='metal',color=cream)
    m.add(h,yaw=-.02)
