"""University Drive apartments. See evidence note for gallery and card.
Measured offset end wings, paired pitched roofs, tall southern membrane.
Observed south bay sequence and west stair stacks. East and north inferred.
"""
import math
from mesh import Mesh

NAME = 'cloud_ma_114984_902843'
IDS = ['ma-114984_902843']
RED, BROWN, PALE = '#af5348', '#c2a687', '#d8d3c8'
WHITE, DARK, ROOF = '#f3efea', '#273040', '#545359'


def panel(w, a, b, lo, hi, colour, depth=0, slot='clapboard'):
    if b-a > .001 and hi-lo > .001:
        w.poly([(a,depth,lo),(b,depth,lo),(b,depth,hi),(a,depth,hi)],slot,colour)


def facade(w, edge, length, lod):
    # Bay centres follow the parking elevation. Gabled projections above
    # the first floor alternate pairs of sashes with wider triples.
    front = edge == 15
    rear = edge == 7
    end = edge in (0,4,10,12)
    if front:
        bays = [2.1,5,8.1,11.3,14.3,17.55,20.7,24,27.2,30.6,34,37,39.5]
    elif rear:
        bays = [length*(k+.5)/13 for k in range(13)]
    elif edge in (13,17,5,9):
        bays = [length*(k+.5)/(round(length/3.5)) for k in range(round(length/3.5))]
    elif end:
        bays = [length/2]
    else:
        bays = []
    # Opening through the plinth at the low western walk.
    foundation = [(0,4.345),(5.655,length)] if front else [(0,length)]
    for a,b in foundation:
        panel(w,a,b,-1.46,.16,'#999288',slot='concrete')
    for story,(base,top) in enumerate(((.16,3.62),(3.62,6.62),(6.62,9.8))):
        colour = RED if story and (front or rear or edge in (17,9,5)) else BROWN
        u = 0
        for k,c in enumerate(bays):
            projected = (front and k in (3,5,8,12) or rear and k in (1,4,7,10)) and story
            door = front and story==0 and k in (1,10)
            n = 3 if end or ((front or rear) and k in (0,2,6,7,9,11)) else 2
            width = 2.06 if end else 1.96 if n==3 else 1.31
            l,r=c-width/2,c+width/2
            sill = (-.638 if k==1 else .239) if door else base+(.93 if not story else .61)
            head = 2.91 if door else sill+(1.91 if end else 1.68)
            panel(w,u,l,base,top,colour)
            panel(w,l,r,base,sill,colour)
            panel(w,l,r,head,top,colour)
            u=r
            d = -.59 if projected else 0
            if projected:
                w.box(c-1.22,c+1.22,d,.015,base,top,'clapboard',PALE,'fbu' if story==1 else 'fbdu')
                for a,b in ((c-1.22,l),(r,c+1.22)):
                    panel(w,a,b,base,top,PALE,d)
                panel(w,l,r,base,sill,PALE,d)
                panel(w,l,r,head,top,PALE,d)
                if not lod:
                    for x in (c-1.19,c+1.19):
                        w.box(x-.042,x+.042,d-.045,d+.06,base,top,'paint',WHITE,'bdu')
                if story==2:
                    w.poly([(c-1.22,d,top),(c+1.22,d,top),(c,d,11.04)],'clapboard',PALE)
                    roof=Mesh()
                    for s in (-1,1):
                        roof.extrude([(0,11),(1.42*s,9.57),(1.42*s,9.72),(0,11.15)],-2.25,.84,'roof_asphalt',ROOF)
                        if not lod:
                            w.tube((c+s*.045,-.93,11.015),(c+1.42*s,-.93,9.63),.119,n=6,color=WHITE)
                    w.add(roof,(c,0,0),math.pi/2)
            if door:
                # Crossfall at the walk follows the three supplied grade
                # samples. Blend to a level threshold within the landing.
                low, high = (-.701,-.649) if k==1 else (.188,.219)
                A,B=(l-.15,-1.19,low),(r+.15,-1.19,high)
                C,D=(r+.15,.13,sill),(l-.15,.13,sill)
                for tri in ((A,B,C),(C,D,A)):
                    w.poly(tri,'concrete','#afaca7')
                for p,q in ((A,B),(B,C),(D,A)):
                    w.poly([(*p[:2],-1.4),(*q[:2],-1.4),q,p],'concrete','#999288')
                w.box(l-.24,r+.24,-1.15,.07,3.02,3.24,'metal',WHITE)
            if lod:
                panel(w,l,r,sill,head,DARK,d)
                continue
            panel(w,l,r,sill,head,DARK,d+.12,'glass')
            for x in (l,r):
                w.box(x-.052,x+.052,d-.044,d+.13,sill-.05,head+.05,'paint',WHITE,'b')
            for z in ((head,) if door else (sill,head)):
                w.box(l,r,d-.068,d+.135,z-.048,z+.048,'paint',WHITE,'b')
            for j in range(1,n):
                x=l+width*j/n
                w.box(x-.033,x+.033,d+.025,d+.126,sill,head,'paint',WHITE,'bdu')
            z=sill+2.1 if door else head-.79
            w.box(l,r,d+.009,d+.115,z-.026,z+.026,'paint',WHITE,'b')
            if door:
                w.box(c-.18,c+.18,-.9,-.62,2.96,3.05,'lit_glass','#f9ecc7')
                w.box(l-.02,r+.02,-.12,.08,sill-.018,sill+.009,'metal','#979697')
                for x in (c-.11,c+.11):
                    w.tube((x,-.09,sill+.75),(x,-.09,sill+1.32),.024,n=8,color=WHITE)
                    for z in (.76,1.31):
                        w.tube((x,-.09,sill+z),(x,.13,sill+z),.02,n=6,color=WHITE)
                for x in (l-.26,r+.26):
                    w.box(x-.075,x+.075,-.16,.02,sill+1.86,sill+2.22,'metal',DARK)
                    w.box(x-.056,x+.056,-.18,-.15,sill+1.90,sill+2.18,'lit_glass','#ffeece')
                w.box(r+.28,r+.41,-.1,.01,sill+1.05,sill+1.31,'metal',DARK)
        panel(w,u,length,base,top,colour)
    for z in (.14,3.57,9.62):
        runs=[(0,4.30),(5.70,33.30),(34.70,length)] if front and z<1 else [(0,length)]
        for a,b in runs:
            w.box(a,b,-.055,.01,z,z+.13,'paint',WHITE,'blr')
    if not lod:
        for x in (.06,length-.06):
            w.box(x-.053,x+.053,-.078,.011,.12,9.76,'paint',WHITE,'bdu')
        if front:
            for x,h in ((5,-.638),(34,.239)):
                for u in (x-.51,x+.51):
                    w.box(u-.047,u+.047,-.17,.015,h+1.92,h+2.07,'metal',DARK)
        if rear:
            for x in (2.8,16,25.4,37.9):
                w.box(x-.2,x+.2,-.08,.01,2.73,3.12,'metal',DARK)
                for j in range(4):
                    w.box(x-.18,x+.18,-.13,-.07,2.78+j*.08,2.815+j*.08,'metal',BROWN)
        if length>7:
            w.box(.21,.31,-.13,-.018,.07,9.72,'metal','#514842')
            w.box(.2,.32,-.33,-.03,.05,.21,'metal','#514842')


def build(b,lod,m,pieces):
    ring=b['ring']
    for j,(p,q) in enumerate(zip(ring,ring[1:]+ring[:1])):
        w=Mesh()
        facade(w,j,math.dist(p,q),lod)
        m.add(w,(*p,0),math.atan2(q[1]-p[1],q[0]-p[0]))
    m.poly([(*p,9.79) for p in ring],'roof_membrane',ROOF)
    deck=Mesh()
    # Stations perpendicular to the diagonal block. The ends turn almost
    # twelve degrees. The ridges drift relative to the facade between them.
    def strip(a,b,slot='roof_asphalt',colour=ROOF):
        for p,q,r,s in zip(a,a[1:],b,b[1:]):
            deck.poly([p,q,s,r],slot,colour)
    south=[(-28,-9.6,-5),(-19,-8.7,-3.86),(21.6,-10.1,-5.67),(33.4,-7.65,-3.34)]
    north=[(-36,6.94,2.53),(-21.35,9.55,5.21),(20.2,7.55,3.15),(32.4,10,5.66)]
    for side,stations in ((1,north),(-1,south)):
        outer=[(x,y,9.69) for x,y,c in stations]
        crest=[(x,c,12.77) for x,y,c in stations]
        inner=[(x,c-side*2.78,10.75) for x,y,c in stations]
        # Anchor gable triangles to the actual staggered ends.
        for k,edge in ((0,10 if side>0 else 12),(-1,4 if side>0 else 0)):
            def local(p):
                a=math.radians(16.65)
                x,y=p
                return (x*math.cos(a)-y*math.sin(a),x*math.sin(a)+y*math.cos(a))
            left,right=map(local,ring[edge:edge+2])
            mid=tuple((a+b)/2 for a,b in zip(left,right))
            end=[(*left,9.75),(*right,9.75),(*mid,12.77)]
            crest[k]=end[2]
            outer[k],inner[k]=end[:2] if (k==0)==(side>0) else end[1::-1]
            deck.poly(end,'clapboard',BROWN)
            if not lod:
                for a in end[:2]:
                    deck.tube(a,end[2],.11,n=6,color=WHITE)
        if side>0:
            strip(inner,crest)
            strip(crest,outer)
        else:
            strip(outer,crest)
            strip(crest,inner)
        for p,q in zip(outer,outer[1:]):
            deck.tube(p,q,.105,n=5,color=WHITE)
    deck.box(-28.3,30,-3,2.65,9.62,10.76,'roof_membrane','#d9d7ce','d')
    # Raised white service spine behind the parking-side shingles
    spine=Mesh()
    spine.box(-15.6,15.6,-1.94,1.94,10.69,12.81,'roof_membrane','#e4e1d7','d')
    if not lod:
        for k in range(8):
            x=-12+k*3.38
            spine.box(x-.45,x+.45,1.42,1.82,12.79,13.13,'metal','#a7a499')
        for x in (-23,-20,25,27):
            deck.box(x-.47,x+.47,-.48,.48,10.74,11.22,'metal_panel','#b3b3ad')
            deck.tube((x,0,11.2),(x,0,11.27),.32,n=10,color=DARK)
    deck.add(spine,(3.4,-3.03,0),-.044)
    m.add(deck,yaw=math.radians(-16.65))
