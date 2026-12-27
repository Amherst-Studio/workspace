"""West Street cottage. See research for the tour's west stack and north sash.
Two pitches meet below the stack. The eastern lean-to has a separate fall.
The south entry and rear utility windows are designs, not survey observations.
"""
NAME='cloud_ma_109713_899153'
IDS=['ma-109713_899153']
import math
from mesh import Mesh

def build(b, lod, m, pieces):
    body = Mesh()
    box = body.box

    def slab(points, slot, color, thickness=.15, rim=None):
        # Walk the upper face counterclockwise, then close the cut edges.
        lower = [(x,y,z-thickness) for x,y,z in points]
        body.poly(points,slot,color)
        body.poly(lower[::-1],"paint",rim or trim)
        for j,p in enumerate(points):
            body.poly([lower[j-1],lower[j],p,points[j-1]],"paint",rim or trim)

    trim,wallcoat,stone='#ebe8de','#e2dfd6','#837d72'
    door,glass,shutter='#70372c','#37434a','#242927'
    surface='clapboard'
    def elevation(at, angle, line, openings, base, bottom):
        # Coordinates along this wall increase to the viewer's right.
        wall = Mesh()
        B = wall.box
        def panel(x,z,r,t,slot,color,y=0):
            if r>x and t>z:
                wall.poly([(x,y,z),(r,y,z),(r,y,t),(x,y,t)],slot,color)
        ends = sorted({x for x,z in line} | {u for x,w,z,h,k in openings for u in (x-w/2,x+w/2)})
        for a,c in zip(ends,ends[1:]):
            if c-a<.0001: continue
            panel(a,bottom,c,base,'concrete',stone)
            z=base
            for x,w,l,h,k in sorted(openings,key=lambda o:o[2]):
                if x-w/2<(a+c)/2<x+w/2:
                    assert l>=z
                    panel(a,z,c,l,surface,wallcoat)
                    z=l+h
            for (p,r),(q,s) in zip(line,line[1:]):
                if p<=(a+c)/2<=q:
                    left,right=[r+(s-r)*(u-p)/(q-p) for u in (a,c)]
                    assert min(left,right)>z,(at,a,c,z,left,right)
                    wall.poly([(a,0,z),(c,0,z),(c,0,right),(a,0,left)],surface,wallcoat)
        for x,w,l,h,k in openings:
            a,c=x-w/2,x+w/2
            t=l+h
            if lod:
                panel(a,l,c,t,'paint',trim)
                panel(a+.065,l+.06,c-.065,t-.065,'wood' if k=='door' else 'glass',door if k=='door' else glass,-.012)
            else:
                for u in (a,c):
                    B(u-.052,u+.052,-.052,.15,l,t,'paint',trim)
                B(a-.07,c+.07,-.066,.15,t,t+.083,'paint',trim)
                B(a-.074,c+.074,-.114,.15,l-.062,l-.007,'stone' if k=='door' else 'paint',trim)
                B(a+.04,c-.04,.114,.16,l,t,'wood' if k=='door' else 'glass',door if k=='door' else glass)
                if k=='door':
                    B(a+.15,c-.15,.08,.117,l+1.09,t-.15,'glass',glass)
                    B(x-.018,x+.018,.052,.09,l+1.09,t-.15,'wood',door)
                    B(a+.15,c-.15,.043,.08,l+1.52,l+1.56,'wood',door)
                    for u in (x-.175,x+.175):
                        B(u-.117,u+.117,.08,.115,l+.14,l+.84,'wood','#8a4a39')
                    B(c-.16,c-.09,.03,.12,l+.87,l+1.05,'metal','#ae905a')
                    B(c+.22,c+.41,-.16,.01,l+1.65,l+1.94,'metal','#282522')
                    B(c+.25,c+.38,-.18,-.15,l+1.68,l+1.88,'lit_glass','#e2c085')
                else:
                    B(a+.04,c-.04,.053,.12,l+h*.49,l+h*.53,'paint',trim)
                    for u in (a+.066,c-.066):
                        B(u-.022,u+.022,.06,.12,l,t,'paint',trim)
                    for u in (x-w*.14,x+w*.14):
                        B(u-.009,u+.009,.095,.116,l,t,'paint',trim)
            if k=='pair':
                for u in (a-.22,c+.22):
                    B(u-.15,u+.15,-.065,.01,l,t,'wood',shutter)
                    if not lod:
                        for j in range(1,int(h/.064)):
                            B(u-.12,u+.12,-.079,-.06,l+j*.064,l+j*.064+.028,'wood','#333634')
        body.add(wall,at,math.radians(angle))

    charcoal='#474542'
    # Gable line at the actual wall, including the rake above the last bay.
    def main(y): return 6.69-max(0,-y-.62)*.695-max(0,y+.62)*.726+.39*max(0,y-4.7)
    def ell(y): return 4.58-.63*abs(y+1.39)
    def cover(a,c,y,r,z,finish):
        slab([(a,y,z(y)),(c,y,z(y)),(c,r,z(r)),(a,r,z(r))],'roof_asphalt',finish)
    for a,c,ys,z,tint in [(-11.34,-1.05,[-5.29,-.62,4.7,5.75],main,charcoal),
                             (-1.29,10.52,[-3.58,-1.39,2.79],ell,'#555653')]:
        for l,r in zip(ys,ys[1:]):cover(a,c,l,r,z,tint)
    def shed(y):return 2.65-.106*y
    cover(10.38,15,-3.58,2.78,shed,'#bdbcb4')
    cover(-1.29,1.23,2.6,4.2,lambda y:3.29-.09*y,'#636364')
    def sides(y,a,c,z,windows):
        north=a>c
        x= -1 if north else 1
        elevation((0,y,0),180 if north else 0,[(x*a,z-.14),(x*c,z-.14)],windows,.09,-.46)
    sides(-5.09,-11.14,-1.29,main(-5.09),[(x,.86,.83,1.42,'pair') for x in (-10,-8.15,-4.24,-2.39)]+[(-6.2,1.03,.445,2.09,'door')])
    sides(5.57,-1.14,-11.14,main(5.57),[(x,.79,.51,1.32,'pair') for x in (2.44,4.25,8,9.88)]+[(6.14,.99,.12,2.04,'door')])
    def end(x,line,openings,west=False):
        if west:line=[(-u,z) for u,z in line[::-1]]
        elevation((x,0,0),-90 if west else 90,[(y,z-.14) for y,z in line],openings,.09,-.46)
    profile=[(y,main(y)) for y in (-5.09,-.62,4.7,5.57)]
    end(-11.14,profile,[(x,.91,.83,1.4,'pair') for x in (-3.64,-1.75,2.20,3.99)]+[(x,.79,3.85,1.28,'pair') for x in (-.86,2.05)],True)
    # West chimney with corbelled shoulders.
    box(-11.74,-11.1,-1.48,.21,-.5,1.53,'brick','#6b4136')
    body.extrude([(-1.48,1.53),(.21,1.53),(-.22,2.11),(-1.05,2.11)],-11.74,-11.1,'brick','#864e3f')
    box(-11.73,-10.77,-1.05,-.22,2.11,7.7,'brick','#683e35')
    box(-11.79,-10.71,-1.11,-.16,7.7,7.83,'stone',stone)
    if not lod:
        box(-11.39,-11.11,.52,.88,.85,1.44,'metal','#706f69')
        body.tube((-11.24,.7,-.27),(-11.24,.7,1),.029,slot='metal',color=stone)
    # East cheek returns behind the lower roofs.
    end(-1.29,profile,[])
    end(-1.14,[(4.1,main(4.1)),(4.7,main(4.7)),(5.57,main(5.57))],[])
    sides(-3.4,-1.29,10.5,ell(-3.4),[(x,1.03,.82,1.31,'plain') for x in (.32,2.44,6.43,8.83)])
    sides(2.6,10.5,1.12,ell(2.6),[(x,1.04,.62,1.13,'plain') for x in (-8.22,-4.97,-3.26)])
    end(10.5,[(y,ell(y)) for y in (-3.4,-1.39,2.6)],[])
    sides(4.1,1.12,-1.14,2.92,[(0,.88,.88,1.15,'plain')])
    end(1.12,[(2.6,3.05),(4.1,2.92)],[])
    for y in (-3.4,2.6):
        sides(y,*((10.5,14.81) if y<0 else (14.81,10.5)),shed(y),[(12.8 if y<0 else -12.8,1.22,.82,1.04,'plain')])
    end(14.81,[(y,shed(y)) for y in (-3.4,2.6)],[(-1.38,1.12,.81,1.18,'plain'),(.52,.97,.77,1.23,'plain')])
    # The array is on the lower pitch. The distant rack in the field is separate.
    for j in range(9):
        x=.15+1.01*j
        slab([(u,y,ell(y)+.094) for u,y in [(x,-3.25),(x+.98,-3.25),(x+.98,-1.63),(x,-1.63)]],'glass','#283849',.101,'#aaaaa4')
    for x,y,z,n,sign in [(-6.2,-5.09,.445,3,-1),(-6.14,5.57,.12,1,1)]:
        for j in range(n):
            box(x-.86,x+.86,y-.014*sign,y+sign*(1.09+j*.307),z-(j+1)*.165 if j<n-1 else -.39,z-j*.165,'stone','#99958a')
    if not lod:
        for x in (-6.99,-5.41):
            for y,z in [(-5.16,.445),(-6.12,.445),(-6.72,.115)]:
                box(x-.038,x+.038,y-.038,y+.038,z-.06,z+.86,'wood',trim)
            body.tube((x,-5.12,1.3),(x,-6.12,1.3),.041,n=8,color=trim)
            body.tube((x,-6.12,1.3),(x,-6.76,.949),.041,n=8,color=trim)
        for x in (-10.98,-1.45):
            body.tube((x,-5.19,-.22),(x,-5.19,3.33),.048,color=trim)
    m.add(body,yaw=math.radians(7.4314))
