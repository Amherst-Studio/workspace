"""Stadium. Second range from the woods, low roof and tan east aisle."""
import math
import numpy as np
from mesh import Mesh

NAME = 'cloud_ma_114594_902909'
IDS = ['ma-114594_902909']


def build(b, lod, m, pieces):
    rim = np.array(b['ring'])
    wall = '#c1b7a9'
    trim = '#887d71'
    # East from the cross drive. The north end of this aisle has a fluted
    # blank return, then a run of light curtains with one dark repair.
    beige = '#b19a86'
    coffee = '#a47351'
    azure = '#417aa2'
    east = [coffee]*4+[azure]*2+[beige]*3+[coffee]+[beige]*8
    west = ([azure]*8+['#ae3349']*7+[azure]*4+
            ['#ec6424',coffee,'#ec6424','#ec6424',coffee,'#ec6424'])
    levels = ([-8,-5,-3,-1,-1,0,0,1,1,1,0,0,-1,-3,-3,-5,-6],
              [-6,-7,-8,-10],[-10,-7,-5,-3,-1,1,2,3,3,3,3,2,2,1,-1,-2,-4],
              [-4,-6,-7,-8])
    for edge in range(4):
        f = Mesh()
        a = rim[edge]
        u,v = rim[(edge+1)%4]-a
        n = math.hypot(u,v)
        f.box(0,n,0,.17,-.24,2.56,'metal_panel',wall,skip='lrdu')
        f.box(-.08,n+.08,-.12,.08,2.55,2.658,'metal',trim)
        if edge == 0:
            sizes = [1]*8+[2]*11+[1]*6
            colors = west
            inset = 3.07
        elif edge == 2:
            sizes = [2]*18
            colors = east
            inset = 3.02
        else:
            sizes = [1]*6
            colors = [coffee]*6 if edge==3 else ['#ad805c']*6
            inset = .065
            f.poly([(0,0,2.61),(n,0,2.61),(n/2,0,2.744)],'metal',wall)
            for s in (-.1,n+.1):
                f.tube((s,-.21,-.25),(s,-.21,1.33),.069,n=7,color='#dd4125')
                if not lod:
                    for h in (1.04,1.23):
                        f.tube((s,-.21,h),(s,-.21,h+.021),.075,n=7,color='#eba948')
        unit = (n-inset*2)/sum(sizes)
        x = inset
        for units, color in zip(sizes,colors):
            width = units*unit
            l,r = x+.16,x+width-.16
            mid = x+width/2
            z = np.interp(mid/n,np.linspace(0,1,len(levels[edge])),levels[edge])*.01+.038
            x += width
            f.box(l,r,-.146,.058,z-.19,z,'concrete','#928777',skip='b')
            f.poly([(l,-.034,z),(r,-.034,z),(r,-.034,2.23),(l,-.034,2.23)],'metal',color)
            if lod:
                continue
            for j in (l,r):
                f.box(j-.073,j+.073,-.126,.027,z-.024,2.535,'metal_panel',wall)
                f.box(j-.018,j+.018,-.132,-.121,z+.01,2.28,'metal','#a59785')
            f.box(l-.05,r+.05,-.103,.014,2.213,2.286,'metal',trim)
            f.box(l,r,-.079,-.029,z,z+.044,'metal','#625243',skip='d')
            for h in np.arange(z+.079,2.21,.087):
                f.poly([(l,-.046,h),(r,-.046,h),(r,-.034,h+.016),(l,-.034,h+.016)],'metal',color)
            f.box(r-.229,r-.01,-.143,-.049,z+.703,z+.767,'metal','#bcb4a2')
            f.box(r-.19,r-.12,-.169,-.134,z+.657,z+.725,'metal','#554937')
            f.box(mid-.04,mid+.04,-.045,.01,2.364,2.424,'paint','#e3ded0')
        if not lod and edge%2==0:
            for j in np.arange(.085,inset,.294):
                for t in (j,n-j):
                    f.box(t-.023,t+.023,-.054,.014,-.06,2.54,'metal','#9d8e7c')
            for t in (inset-.065,n-inset+.065):
                f.box(t-.047,t+.047,-.134,-.012,-.096,2.57,'metal',trim)
        if edge==3 and not lod:
            for j in (1,3):
                t = j*unit+inset
                f.box(t-.109,t+.109,-.046,.019,1.18,1.58,'paint','#e2dcd0')
        m.add(f,(*a,0),math.atan2(v,u))
    # Two uninterrupted spans, no cowls on this range.
    roof = Mesh()
    for sign in (-1,1):
        x = sign*4.77
        low = 2.65 if sign>0 else 2.675
        P = [(0,-30.71,2.754),(x,-30.71,low),(x,30.71,low),(0,30.71,2.754)]
        roof.poly(P[::sign],'roof_seam','#d7d3c9')
        for y in (-30.71,30.71):
            roof.tube((0,y,2.71),(x,y,low-.044),.068,n=4,slot='metal',color=trim)
        if not lod:
            for y in np.arange(-30.35,30.6,.762):
                roof.tube((0,y,2.754),(x,y,low),.023,n=4,slot='metal',color='#adaaa2')
    roof.box(-.075,.075,-30.72,30.72,2.741,2.771,'metal','#c3bfb8')
    m.add(roof,yaw=-.1006)
