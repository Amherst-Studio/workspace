"""Truck yard store. Measured east-rising shed roof and step, designed masonry, service bays and clerestories."""
import math
from mesh import Mesh

IDS = ["ma-110000_899782"]
NAME = "cloud_ma-110000_899782"


def build(b, lod, m, pieces):
    shop = Mesh()
    sand, belt, blue, alloy = '#baa98e', '#824930', '#3e565f', '#bec0bb'
    ring = [(3.47,1.26),(6.02,1.26),(6.02,7.96),(-4.65,7.96),
            (-4.65,-9.09),(3.47,-9.09)]
    def height(x):
        return 4.34+.071*x
    shop.poly([(x,y,height(x)) for x,y in ring],'roof_membrane','#c7c7c2')
    for i,((x,y),(u,v)) in enumerate(zip(ring,ring[1:]+ring[:1])):
        face = Mesh()
        w = math.hypot(u-x,v-y)
        a,c = height(x),height(u)
        face.box(0,w,0,.12,-1.2,.36,'concrete','#878277',skip='lru')
        face.poly([(0,0,.36),(w,0,.36),(w,0,c),(0,0,a)],'block',sand)
        face.box(0,w,-.028,.02,.41,.62,'brick',belt,skip='lr')
        face.poly([(0,-.048,a-.23),(w,-.048,c-.23),(w,-.048,c),(0,-.048,a)],'metal_panel',blue)
        face.tube((0,0,a),(w,0,c),.075,n=4,slot='metal',color=alloy,caps=False)
        # North apron and the recessed east wall serve different trucks.
        for center,width in {2:[(3,4.1)],5:[(3,3.6),(7.38,3.6)],4:[(5.7,3.48)]}.get(i,[]):
            l,r = center-width/2,center+width/2
            face.box(l,r,-.066,.03,.03,3.47,'metal_panel',blue)
            face.box(l-.19,r+.19,-.21,.05,3.44,3.64,'concrete','#afa99c')
            for t in (l-.08,r+.08):
                face.box(t-.08,t+.08,-.18,.024,.01,3.44,'metal',alloy)
                if not lod:
                    face.tube((t,-.32,-.28),(t,-.32,.96),.081,slot='metal',color='#cf8f34')
                    face.tube((t,-.32,.72),(t,-.32,.83),.085,slot='metal',color='#474338')
            if not lod:
                for j in range(1,9):
                    z=j*.379
                    face.box(l,r,-.089,-.06,z,z+.031,'metal','#2e4047',skip='lr')
                for t in (center-1.1,center,center+1.1):
                    face.box(t-.47,t+.47,-.096,-.062,1.59,1.86,'glass','#253135')
                face.box(center-.21,center+.21,-.15,-.06,.66,.7,'metal',alloy)
                for t in (l+.16,r-.16):
                    face.box(t-.095,t+.095,-.137,-.062,.15,.24,'paint','#bf5a38')
        for t in {0:[1.26],1:[1.35,3.35,5.35],2:[8.87],3:[2.2,4.7,9.3,11.8,14.3],4:[1.86]}.get(i,[]):
            z=1.24 if i==2 else 2.55
            face.box(t-.84,t+.84,-.08,.01,z,z+.85,'glass','#435961')
            face.box(t-.92,t+.92,-.16,.02,z-.09,z,'concrete','#afa599')
            if not lod:
                for dx in (-.83,-.28,.28,.83):
                    face.box(t+dx-.036,t+dx+.036,-.12,-.05,z+.012,z+.91,'metal',alloy)
                face.box(t-.88,t+.88,-.13,-.04,z+.84,z+.93,'metal',alloy)
        if i==2:
            face.box(5.97,7.09,-.1,.04,.04,2.25,'metal_panel',belt)
            face.box(6.14,6.92,-.13,-.07,1.11,2.06,'glass','#293d43')
            face.box(5.77,7.32,-.81,.06,-.25,.08,'concrete','#aba99e')
            face.box(5.44,10.16,-1.18,.04,2.58,2.76,'metal_panel',blue)
            if not lod:
                face.box(6.02,7.04,-.137,-.095,.1,.32,'metal',alloy)
                face.box(6.05,7.03,-.152,-.098,2.18,2.24,'metal',blue)
                face.box(6.77,7.01,-.19,-.13,2.16,2.25,'metal',alloy)
                for t in (5.91,7.15):
                    face.box(t-.06,t+.06,-.17,.03,.09,2.33,'metal',alloy)
                face.box(6.06,6.12,-.27,-.09,.87,1.21,'metal',alloy)
                face.box(7.38,7.61,-.16,-.01,1.63,2.03,'metal',blue)
                face.box(7.42,7.57,-.2,-.14,1.68,1.98,'lit_glass','#ffdfae')
                for t in (5.7,9.9):
                    face.tube((t,0,3.45),(t,-1.02,2.75),.037,slot='metal',color=blue)
        if i==3:
            face.box(0,w,-.21,0,3.76,3.97,'metal',alloy)
            for t in (.49,7.03,16.54):
                face.box(t-.08,t+.08,-.17,.02,-.23,3.78,'metal',blue)
        shop.add(face,(x,y,0),math.atan2(v-y,u-x))
    if not lod:
        for y in range(-8,8,2):
            x=6 if y>1 else 3.46
            shop.tube((-4.62,y,height(-4.62)),(x,y,height(x)),.021,n=4,slot='metal',color='#969a99')
    m.add(shop,yaw=.059)
