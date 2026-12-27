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

    # Road-side terrain triangles clipped in this frame before rotation.
    ground = [
        (2.33657,-10.50128,-1.33575),(2.0804,-10.85,-1.34296),
        (2.81129,-10.85,-1.33575),(5.64,-10.85,-1.34971),
        (5.64,-9.99578,-1.35544),(5.64,-9.49,-1.34705),
        (3.07942,-9.49,-1.32529),(.05766,-10.85,-1.16594),
        (-.64299,-9.49,-.92924),(-1.64201,-10.85,-1.00659),
        (.95988,-9.49,-1.07952),(-4.36541,-9.49,-.6722),
        (-5.36443,-10.85,-.79876),(-2.25616,-10.85,-.96344),
        (-4.10758,-9.49,-.68586),(-5.07895,-9.49,-.48823),
        (-5.64,-9.57585,-.36783),(-5.64,-10.85,-.72771),(-5.64,-9.49,-.34858)]
    faces = [[0,1,2],[0,2,3,4],[0,4,5,6],[0,7,1],[8,9,7,0,10],
             [10,0,6],[11,12,13,14],[14,13,9,8],[15,16,17,12,11],[16,15,18]]
    paved = [(x,y,z+.009) for x,y,z in ground]
    boundary=set()
    for face in faces:
        for j in range(1,len(face)-1):
            w.poly([paved[i] for i in (face[0],face[j],face[j+1])],'concrete','#88847d')
        for a,d in zip(face,face[1:]+face[:1]):
            if (d,a) in boundary:
                boundary.remove((d,a))
            else:
                boundary.add((a,d))
    for a,d in sorted(boundary):
        p,q=paved[a],paved[d]
        w.poly([(*p[:2],-1.81),(*q[:2],-1.81),q,p],'concrete',coal)

    # A compressible lower seal follows the sloping threshold. Keep the
    # left frame on the less steep part of the rise and raise its lintel.
    from numpy import interp
    lip=sorted((x,z) for x,y,z in paved if y==-9.49)
    def bottom(x):
        return float(interp(x,*zip(*lip)))-.035

    for x,col,half,head in [(-3.58,'#1f3956',1.38,1.22),(0,'#bd9026',1.51,1.06),(3.76,'#962127',1.51,1.06)]:
        box(x-1.68,x+1.68,-9.496,-9.14,-1.7,1.31,coal)
        def panel(a,d,y,c,top):
            cuts=[a]+[k for k,z in lip if a<k<d]+[d]
            for u,v in zip(cuts,cuts[1:]):
                w.poly([(u,y,bottom(u)),(v,y,bottom(v)),(v,y,top),(u,y,top)],'metal_panel',c)
        panel(x-half,x+half,-9.52,edge,head)
        panel(x-.53,x+.53,-9.53,col,head-.003)
        for u in [x-half-.04,x+half+.04]:
            box(u-.045,u+.045,-9.59,-9.45,bottom(u)-.055,head+.09)
        box(x-half-.09,x+half+.09,-9.595,-9.44,head-.005,head+.10)
        if not lod:
            for j in range(-12,13):
                u=x+j*half/12.7
                box(u-.005,u+.005,-9.536,-9.515,bottom(u),head-.01,'#8e8b84','metal')
    for x in [-1.88,1.88]:
        box(x-.24,x+.24,-9.493,-9.15,-1.74,1.3,coal,'concrete')
        box(x-.08,x+.08,-9.57,-9.45,.27,.56,coal,'metal')
        box(x-.044,x+.044,-9.59,-9.52,.33,.5,edge,'lit_glass')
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
