"""Thoreau House. Measured deck and stair heads, UMass photo of north
undercroft. Inferred bay counts, thresholds and plant per research note."""
import math
from mesh import Mesh

NAME = 'cloud_toa_10479'
IDS = ['toa-10479']
BRICK, CAST, FRAME = '#b66e46', '#f2dca3', '#3d322c'
GRADE = [1.38,1.25,1.14,1.40,1.39,1.11,1.15,.99,.82,.50,-.10,-.79,-.69,
         -.99,-1.11,-.90,-.99,-1.15,-1.30,-1.28,-1.35,-1.19,-1.19,.02,-.01,.20,.15,1.38]


def build(b, lod, m, pieces):
    ring = b['ring']
    m.poly([(x,y,12.07) for x,y in ring], 'roof_membrane', '#817054')
    for i,(x,y) in enumerate(ring):
        X,Y = ring[(i+1)%28]
        L = math.hypot(X-x,Y-y)
        f = Mesh()
        box = f.box
        head = i in (0,1,2,9,10,11)
        H = 14.61 if head else 12.07
        g,h = GRADE[i], GRADE[(i+1)%28]
        base = min(g,h)-.29
        if i==26: base = -.13
        def face(a,b,z,t,depth,slot,color):
            f.poly([(a,depth,z),(b,depth,z),(b,depth,t),(a,depth,t)],slot,color)
        face(0,L,base,H,0,'concrete' if head else 'brick',CAST if head else BRICK)
        face(0,L,base,min(g,h)+.19,-.009,'concrete','#978877')
        box(0,L,-.04,.16,H-.02,H+.14,'metal','#82796e')
        if i in (1,10):
            box(.04,L-.04,.01,6.20,12.04,H-.01,'concrete',CAST)
            box(0,L,0,6.22,H-.008,H+.02,'roof_membrane','#cbc7bb')
        if head:
            for z in (2.55,5.48,8.41,11.34,14.27):
                face(0,L,z,z+.033,-.012,'concrete','#837665')
        def light(cx,w,z,t,door=False):
            a,b = cx-w/2,cx+w/2
            face(a,b,z,t,-.024,'glass','#37434b')
            if lod: return
            for j in (a,b):
                box(j-.05,j+.05,-.16,-.015,z,t,'metal',FRAME)
            if not door: box(a-.056,b+.056,-.2,-.01,z-.1,z,'concrete',CAST)
            box(a-.05,b+.05,-.16,-.01,t,t+.07,'metal',FRAME)
            if w>1:
                box(cx-.035,cx+.035,-.09,-.03,z,t,'metal',FRAME)
                face(a+.05,cx-.04,t-.27,t-.04,-.031,'paint','#c7c2b3')
            if door:
                for j in (cx-.14,cx+.14):
                    box(j-.018,j+.018,-.19,-.078,z+.86,z+1.23,'metal','#ddd8cd')
                box(a,b,-.09,-.04,z+.012,z+.20,'metal',FRAME)
                box(b+.2,b+.41,-.22,0,t-.2,t+.12,'paint','#eceadf')
        bays = {4:10,7:6,13:7,17:2,22:2,26:10}
        if i in bays:
            n = bays[i]
            for k in range(n):
                cx = (k+.5)*L/n
                for z in (3.67,6.60,9.53):
                    light(cx,1.76 if k%3!=1 else 1.26,z,z+1.53)
                    if k%3==1 and k<n-1: light(cx+1.47,.41,z,z+1.53)
                if i in (13,17): light(cx,1.64,.27,1.85)
                if i in (4,7,26):
                    floor = 1.62 if i==4 else 1.28 if i==7 else [.48,.55,.6,.65,.62,.83,1.6,1.6,1.6,1.6][k]
                    light(cx,2.38,floor+.26,2.85)
                    box(k*L/n,k*L/n+.24,-.68,.01,base,3.06,'concrete',CAST)
            if i in (4,7,26):
                box(0,L,-.78,.01,2.99,3.22,'concrete',CAST)
        if i in (8,12,21,24,27,3):
            for z in (3.72,6.65,9.58): light(L*.5,.56,z,z+1.45)
        if i in (1,10,22):
            sill = {1:1.24,10:-.52,22:.085}[i]
            center = 4.25 if i==22 else L/2
            light(center,2.04,sill,sill+2.14,True)
            box(center-1.38,center+1.38,-1.34,.02,base,sill,'concrete',CAST)
            box(0,L,-1.51,.02,sill+2.42,sill+2.65,'concrete',CAST)
            if i!=1:
                for j in (-1.22,1.22):
                    box(center+j-.08,center+j+.08,-1.24,-1.08,base+.02,sill+2.43,'concrete',CAST)
            if i==22:
                # Descent west alongside landing, level exit to the east.
                for j in range(7):
                    r = center-1.38-j*.32
                    box(r-.32,r,-1.34,0,base,sill-.16*(j+1),'concrete',CAST,skip='rd')
                for y0 in (-1.29,-.08):
                    f.tube((.63,y0,-.10),(2.88,y0,1.01),.035,slot='metal',color='#dadbd6')
                    for j in (0,3,6):
                        x0 = 2.71-j*.32
                        f.tube((x0,y0,sill-.17*(j+1)),(x0,y0,.93-j*.16),.034,slot='metal',color='#dadbd6')
            if not lod:
                for j in (-.78,.78):
                    f.tube((center+j,-.67,sill+2.37),(center+j,-.67,sill+2.43),.105,slot='paint',color='#f5f1e6')
            if head:
                for z in (4.48,7.41,10.34): light(L*.51,.46,z,z+1.55)
                for j in range(9):
                    face(L*.46,L*.55,12.61+j*.11,12.68+j*.11,-.034,'metal',FRAME)
        m.add(f,(x,y,0),math.atan2(Y-y,X-x))
    for x,y,w,d,h in [(20.4,-5.8,1.35,1.6,.82),(-11.4,-7.5,.78,.75,.54),(-14,4,.6,.6,.47)]:
        m.box(x,x+w,y,y+d,12.06,12.07+h,'metal_panel','#a8a59b')
        m.box(x-.05,x+w+.05,y-.05,y+d+.05,12.07+h,12.15+h,'metal','#69645c')
