"""Western outer row by the hedge. Three broad shutters facing the gate."""
import math
from mesh import Mesh

NAME = 'cloud_ma_111420_900126'
IDS = ['ma-111420_900126']
CAP = '#e4d9c5'
ROLL = '#2268aa'
SILL = '#ada99f'


def build(b, lod, m, pieces):
    ne,nw,sw,se = b['ring']
    north = [a+.46*(b-a) for a,b in zip(nw,ne)]
    south = [a+.46*(b-a) for a,b in zip(sw,se)]
    # A higher, sharper crown than either inner strip. The high gable in
    # the gate photo belongs to the long warehouse behind this row.
    for p,q,h in ((sw,nw,3.085),(se,ne,3.015)):
        def panel(t):
            return [(a+t*(c-a),b+t*(d-b),z)
                    for (a,b),(c,d),z in [(p,q,h),(south,north,3.315)]]
        def band(start,end,lift,col):
            pts = panel(start)+panel(end)[::-1]
            if p==se:
                pts.reverse()
            m.poly([(x,y,z+lift) for x,y,z in pts],'roof_seam',col)
        band(0,1,0,'#cecdc7')
        if not lod:
            for j in range(1,68):
                band(j/68,j/68+.00065,.013,'#a9a9a3')
    m.tube((*south,3.309),(*north,3.309),.036,n=8,slot='metal',color='#d6d3c9')

    profiles=([-11,-9,-7,-7],[-7,-1,1,2,1,2,3,4,5,5,6,6,7,4,0,-3,-7],
              [-7,-8,-11,-16],[-16,-15,-13,-11,-7,-6,-5,-5,-7,-8,-8,1,9,7,1,-6,-11])
    for edge,(a,c) in enumerate(zip(b['ring'],[nw,sw,se,ne])):
        end=edge%2==0
        dx,dy=c[0]-a[0],c[1]-a[1]
        L=math.hypot(dx,dy)
        bays=3 if end else 20
        step=L/bays
        wall=Mesh()
        box=wall.box
        level=profiles[edge]
        cap=3.085 if edge==1 else 3.015
        box(0,L,.012,.25,-.25,2.92,'concrete','#84817b',skip='lr')
        box(0,L,-.17,.14,2.84,cap,'metal',CAP,skip='lr' if end else '')
        if end:
            west,east=(3.085,3.015) if edge==2 else (3.015,3.085)
            wall.poly([(0,-.009,3.012),(L,-.009,3.012),(L,0,east),(L*(.46 if edge==2 else .54),-.009,3.315),(0,0,west)],'paint',CAP)
        for j in range(bays+1):
            u=step*j
            half=.176 if not end else .209
            box(max(0,u-half),min(L,u+half),-.145,.03,-.24,2.852,'paint',CAP)
            if not lod and edge==3 and j in (2,7,12,17):
                box(u-.043,u+.043,-.218,-.1,.105,2.87,'paint','#ded7ca')
                box(u-.058,u+.058,-.233,-.12,.093,.21,'metal','#948c80')
        for j in range(bays):
            u=(j+.5)*step
            t=u/L*(len(level)-1)
            k=int(t)
            z=(level[k]+(t-k)*(level[k+1]-level[k])+3)*.01
            width=step-.42 if end else step-.354
            left,right=u-width/2,u+width/2
            box(left,right,-.166,.019,-.23,z,'concrete',SILL)
            box(left,right,-.026,.016,z+.001,2.29,'metal',ROLL,skip='ubdlr')
            box(left,right,-.078,.023,2.292,2.85,'metal_panel','#f5ebdf')
            if lod:
                continue
            for rail in [left+.032,right-.032]:
                box(rail-.03,rail+.03,-.096,.018,z+.002,2.30,'metal','#1b384d')
            for k in range(1,25):
                h=z+(2.29-z)*k/25
                wall.poly([(left,-.028,h),(right,-.028,h),(right,-.045,h+.023),(left,-.045,h+.023)],'metal','#326fb1')
            for k in range(5):
                h=2.34+.103*k
                box(left,right,-.1,-.067,h,h+.017,'paint','#c7c4b9',skip='lrbd')
            box(right-.295,right-.096,-.082,-.02,1.02,1.08,'metal','#a8aba9')
            box(right-.21,right-.156,-.119,-.08,.994,1.06,'metal','#404344')
            box(u-.18,u+.18,-.067,-.024,z+.12,z+.16,'metal','#243d4b')
        if edge==2:
            u=L-.06
            wall.tube((u,-.33,-.25),(u,-.33,1.16),.081,n=16,slot='paint',color='#ffde00')
            if not lod:
                wall.tube((u,-.33,.97),(u,-.33,1.005),.083,color='#594f32')
        m.add(wall,(*a,0),math.atan2(dy,dx))
