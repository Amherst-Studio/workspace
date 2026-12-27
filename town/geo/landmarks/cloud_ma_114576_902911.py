"""Stadium, inner row next to the narrow range. West-facing coloured bank."""
import math
import numpy as np
from mesh import Mesh

NAME = 'cloud_ma_114576_902911'
IDS = ['ma-114576_902911']


def build(b, lod, m, pieces):
    outline = np.array(b['ring'])
    clay = '#ac8065'
    siding = '#c7bcb1'
    trim = '#948679'
    # From the northern field toward the cross drive.
    west = [(1,'#4e8fb0')]*8 + [(2,'#a92d44')]*7 + [(2,'#3474a1')]*4
    west += [(1,p) for p in (clay,clay,'#d16424',clay,'#dd6320','#db581d')]
    east = [(2,'#98705a')]*4+[(2,'#437ea8')]*3+[(2,'#ad9380')]*11
    north = [(1,clay),(1,'#ae8163'),(1,clay),(1,clay),(1,'#a4795e'),(1,clay)]
    south = [(1,'#ad7754'),(1,clay),(1,'#ac784e'),(1,clay),(1,clay),(1,'#a36a49')]
    grades = [[-9,-5,-3,-1,0,1,2,2,2,2,1,-1,-2,-3,-3,-3,-2],
              [-2,-1,-2,-2],[-2,-2,-2,-1,0,0,1,1,2,2,1,1,0,-1,-3,-5,-8],
              [-8,-7,-8,-9]]
    for side,row in enumerate((west,south,east,north)):
        start = outline[side]
        dx,dy = outline[(side+1)%4]-start
        length = math.hypot(dx,dy)
        f = Mesh()
        def block(a,b,outer,inner,bottom,top,paint,material='metal'):
            f.box(a,b,-outer,-inner,bottom,top,material,paint,skip='b')
        f.box(0,length,-.005,.088,-.25,2.605,'metal_panel',siding,skip='lrdu')
        block(-.095,length+.095,.112,-.042,2.578,2.678,trim)
        gap = .16 if side%2 else 3.18
        step = (length-2*gap)/sum(w for w,c in row)
        x = gap
        for size,paint in row:
            bay = size*step
            a,bay_end = x+.172,x+bay-.172
            c = x+bay/2
            x += bay
            h = .01*np.interp(c/length,np.linspace(0,1,len(grades[side])),grades[side])+.043
            block(a,bay_end,.167,-.022,h-.17,h,'#968c7e','concrete')
            f.poly([(a,-.045,h),(bay_end,-.045,h),(bay_end,-.045,2.23),(a,-.045,2.23)],'metal',paint)
            if lod:
                continue
            for jamb in (a,bay_end):
                block(jamb-.052,jamb+.052,.112,-.016,h-.04,2.27,siding)
                block(jamb-.023,jamb+.023,.129,.109,h+.005,2.26,trim)
            block(a-.08,bay_end+.08,.114,.012,2.205,2.265,'#544b45')
            block(a+.036,bay_end-.036,.089,.035,h+.006,h+.058,trim)
            for z in np.arange(h+.085,2.18,.08):
                f.poly([(a,-.058,z),(bay_end,-.058,z),(bay_end,-.045,z+.017),(a,-.045,z+.017)],'metal',paint)
            block(bay_end-.213,bay_end+.016,.14,.044,h+.7,h+.765,'#bfbdb0')
            block(bay_end-.15,bay_end-.102,.159,.125,h+.648,h+.729,'#413930')
            block(c-.047,c+.047,.039,0,2.335,2.405,'#ddd7cc')
        if side%2:
            f.poly([(0,0,2.626),(length,0,2.626),(length/2,0,2.763)],'metal',siding)
            for t in (-.135,length+.135):
                f.tube((t,-.246,-.23),(t,-.246,1.34),.075,n=8,color='#dc4022')
            if side == 3 and not lod:
                for j in (3,4):
                    u = gap+j*step
                    block(u-.113,u+.113,.061,.001,1.04,1.59,'#e3e2df','paint')
                t = gap+5*step
                f.tube((t,-.102,-.15),(t,-.102,.87),.029,slot='metal',color='#998e7d')
        elif not lod:
            for j in np.arange(.12,gap,.31):
                for t in (j,length-j):
                    block(t-.021,t+.021,.051,-.01,-.087,2.56,'#aa9b8a')
            if side==2:
                # Single blue and white sign on the return at the field entrance.
                for t in (length-.98,):
                    block(t-.218,t+.218,.079,.023,1.12,1.82,'#eee9da','paint')
                    block(t-.206,t+.206,.089,.067,1.19,1.39,'#344b5d','paint')
        m.add(f,(*start,0),math.atan2(dy,dx))

    # Work off the actual four corners. A very shallow broken slope,
    # fractionally lower on the drive with the signs.
    sw,se,ne,nw = outline[[1,2,3,0]]
    axis = (nw-sw)/np.linalg.norm(nw-sw)
    across = np.array([axis[1],-axis[0]])
    for j,(s,n,z) in enumerate(((sw,nw,2.683),(se,ne,2.644))):
        sign = 2*j-1
        foot = s+.1*sign*across-.11*axis
        head = n+.1*sign*across+.11*axis
        r0,r1 = (sw+se)/2-.11*axis,(nw+ne)/2+.11*axis
        corners = [(*r0,2.764),(*foot,z),(*head,z),(*r1,2.764)]
        m.poly(corners[::sign],'roof_seam','#dcd8ce')
        for i,k in ((0,1),(3,2)):
            a,b1 = np.array(corners[i]),np.array(corners[k])
            m.tube(a-[0,0,.047],b1-[0,0,.047],.069,n=4,slot='metal',color=trim)
        if not lod:
            for t in np.linspace(.008,.992,81):
                m.tube((*(r0+t*(r1-r0)),2.764),(*(foot+t*(head-foot)),z),
                       .021,n=4,slot='metal',color='#aaa69e')
