"""Three staggered decks above a downhill bank of garages."""
from mesh import Mesh
from math import radians, sqrt

NAME = 'cloud_toa_9067'
IDS = ['toa-9067']


def build(b, lod, m, pieces):
    w = Mesh()
    ivory, edge, coal = '#b0afac', '#bfbeb5', '#383633'
    def box(x,X,y,Y,z,Z,c=ivory,s='paint'):
        w.box(x,X,y,Y,z,Z,s,c)

    # The continuous low roof wraps both sides of the middle clerestory.
    box(-5.75,5.75,-9.15,9.59,-1.85,1.33,'#564f48','concrete')
    box(-5.76,5.76,-9.6,9.6,1.32,4.66,'#bebeba','board_batten')
    for width,y,Y,h,H in [(5.8,-9.64,9.64,4.63,4.78),
                          (4.27,-3.74,3.15,6,6.12),(5.8,3.12,9.64,7.32,7.45)]:
        if h>5:
            box(-width+.05,width-.05,y+.04,Y-.04,4.65,h,edge)
        box(-width,width,y,Y,h,H-.055,coal,'metal')
        box(-width,width,y,Y,H-.055,H,'#797875','roof_membrane')
    box(-.95,.95,3.26,6.39,7.44,8.67,edge)
    box(-1,1,3.21,6.44,8.67,8.75,coal,'metal')
    box(-.67,.67,3.3,4.17,8.74,9.81,edge)

    for x,col,base in [(-3.76,'#1f3956',-1.00),(0,'#bd9026',-1.24),(3.76,'#962127',-1.35)]:
        box(x-1.68,x+1.68,-9.49,-9.14,-1.7,1.31,coal)
        box(x-1.51,x+1.51,-9.52,-9.48,base,1.06,edge,'metal_panel')
        box(x-.53,x+.53,-9.53,-9.51,base+.003,1.057,col,'metal_panel')
        for u in [x-1.55,x+1.55]:
            box(u-.045,u+.045,-9.59,-9.45,-1.72,1.15)
        box(x-1.6,x+1.6,-9.595,-9.44,1.065,1.16)
        if not lod:
            for j in range(-12,13):
                u=x+j*.12
                box(u-.005,u+.005,-9.536,-9.515,base+.01,1.05,'#8e8b84','metal')
    # Concrete apron meshes follow the crossfall at the toe.
    stations = [-5.64,-3.76,-2.16,-1.60,0,1.60,2.16,3.76,5.64]
    toes = [-.79,-1.00,-1.137,-1.169,-1.234,-1.332,-1.342,-1.35,-1.35]
    sill = [-1]*3+[-1.24]*3+[-1.35]*3
    for j,(u,v) in enumerate(zip(stations,stations[1:])):
        a,b1=(u,-10.85,toes[j]),(v,-10.85,toes[j+1])
        c,d=(v,-9.49,sill[j+1]),(u,-9.49,sill[j])
        for tri in [(a,b1,c),(a,c,d)]:
            w.poly(tri,'concrete','#88847d')
        w.poly([(u,-10.85,-1.8),(v,-10.85,-1.8),b1,a],'concrete',coal)
        if j in (0,7):
            x = u if not j else v
            side = [(x,-10.85,-1.8),a,d,(x,-9.49,-1.8)] if not j else [(x,-10.85,-1.8),(x,-9.49,-1.8),c,b1]
            w.poly(side,'concrete',coal)
    for x in [-1.88,1.88]:
        box(x-.08,x+.08,-9.39,-9.13,.27,.56,coal,'metal')
        box(x-.044,x+.044,-9.42,-9.37,.33,.5,edge,'lit_glass')
    for x in (-4.05,4.05):
        box(x-.39,x+.39,-9.69,-9.59,1.82,4.22,edge)
        box(x-.3,x+.3,-9.7,-9.68,1.96,4.12,'#353832','glass')
        box(x-.4,x+.4,-9.76,-9.58,1.8,1.89)
    box(-2.22,2.22,-9.62,-9.59,1.52,4.43,coal)
    # Bowed glazing with individual vertical lights.
    for j in range(8):
        a=(j-4)*.53
        def y(t): return -9.65-(sqrt(25-t*t)-4.52)
        for z,Z,col,slot in [(1.65,1.78,edge,'metal'),(1.78,4.08,'#374045','glass'),(4.08,4.2,edge,'metal')]:
            w.poly([(a,y(a),z),(a+.53,y(a+.53),z),(a+.53,y(a+.53),Z),(a,y(a),Z)],slot,col)
        for z in (1.65,4.2):
            pts=[(a,y(a),z),(a+.53,y(a+.53),z),(a+.53,-9.61,z),(a,-9.61,z)]
            w.poly(pts if z>2 else pts[::-1],'metal',edge)
    for j in range(-4,5):
        u=j*.53
        box(u-.034,u+.034,y(u)-.05,(-9.575 if abs(j)==4 else y(u)+.05),1.64,4.16)
    box(-2.28,2.28,-10.22,-9.58,1.53,1.655,coal,'metal')
    m.add(w,yaw=radians(216.3))
