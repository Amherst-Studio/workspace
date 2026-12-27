"""Northampton stepped shingle house. See research/toa-17039 for evidence.
Measured three successive ridges and west gable. Card 587 shows west
fenestration and stair. East and end bays inferred, hardware invented.
"""
from mesh import Mesh
from math import radians

NAME = 'cloud_toa_17039'
IDS = ['toa-17039']


def build(b, lod, m, pieces):
    h = Mesh()
    box = h.box
    wood, trim, sash = '#825333', '#623f30', '#efe9d9'
    tin = '#e1ddcb'

    def gable(x, y, end, half, z, pitch, cross=False):
        g = Mesh()
        e = z - half*pitch
        g.extrude([(e0, z0) for e0, z0 in [(-half,e),(0,z),(half,e),
                   (half,e-.15),(0,z-.15),(-half,e-.15)]], y,end,'roof_seam',tin)
        # Return the ends through the wall planes, including the inset
        # shoulder at the north end of the middle run. Overlap the roof
        # underside by 10 mm along the entire rake.
        span = half - .21
        shoulder = e + .21*pitch - .14
        profile = [(-span,e-.25),(span,e-.25),(span,shoulder),
                   (0,z-.14),(-span,shoulder)]
        for a,b in ((y+.17,y+.43),(end-.62,end-.11)):
            g.extrude(profile,a,b,'wall_shingle',wood)
        for a in (-half,half):
            g.box(y+.03,end-.03,a-.04,a+.04,e-.22,e-.05,'wood',trim)
        if not lod:
            for a in (y,end):
                for side in [-1,1]:
                    g.tube((a,0,z-.05),(a,side*half,e-.06),.09,n=6,color=trim)
        if cross:
            h.add(g,(0,x,0))
        else:
            h.add(g,(x,0,0),radians(90))

    # West elevation runs from the low rear wing toward the road.
    def elevation(x,y,yaw,width,eave,base,openings,finish=wood):
        g = Mesh()
        g.poly([(0,0,-1.49),(width,0,-1.49),(width,0,base),(0,0,base)],'brick','#ae7569')
        def panel(a,b,bottom,top):
            if b>a+.002 and top>bottom+.002:
                g.poly([(a,0,bottom),(b,0,bottom),(b,0,top),(a,0,top)],'wall_shingle',finish)
        last=0
        for c,w,rows in openings:
            l,r=c-w/2,c+w/2
            panel(last,l,base,eave)
            bottom=base
            for z,height in rows:
                t=z+height
                panel(l,r,bottom,z)
                door=height>2
                depth = 0 if lod else .12
                g.poly([(l,depth,z),(r,depth,z),(r,depth,t),(l,depth,t)],
                       'wood' if door else 'glass',trim if door else '#344851')
                if not lod:
                    for u in [l,r]:
                        g.box(u-.046,u+.046,-.045,.14,z,t,'wood',sash)
                    for u in (z,t):
                        g.box(l-.065,r+.065,-.09,.14,u-.05,u+.05,'wood',sash)
                    if door:
                        g.box(l+.1,r-.1,.07,.1,z+1,t-.12,'glass','#425462')
                        g.box(r-.16,r-.08,.001,.09,z+.89,z+.96,'metal','#bc995e')
                    else:
                        g.box(l,r,.03,.11,z+height*.49,z+height*.49+.047,'wood',sash)
                        if w>1.1:
                            g.box(c-.04,c+.04,.005,.12,z,t,'wood',sash)
                bottom=t
            panel(l,r,bottom,eave)
            last=r
        panel(last,width,base,eave)
        for u in (.07,width-.07):
            g.box(u-.05,u+.05,-.062,.006,base,eave,'wood',trim)
        h.add(g,(x,y,0),radians(yaw))

    two=[(1.6,1.48),(4.56,1.49)]
    pair=[(1.42,1.25),(4.41,1.17)]
    rear=[(1.32,1.16),(3.84,1.14)]
    entry=[(.62,2.1),(3.84,1.14)]
    gable(.31,-13.16,-2.42,4.51,9.94,.68)
    gable(-.3,-2.79,5.29,3.84,8.98,.69)
    gable(-1.03,5.02,12.82,3.12,7.6,.66)
    gable(-5.3,-5.28,-1.73,2.92,9.03,.65,True)
    elevation(-3.9,12.53,-90,7.46,5.59,.57,[(1,.74,rear),(2.48,.96,entry),(6.49,.71,rear)],'#937962')
    elevation(-3.91,5.07,-90,7.74,6.36,.78,[(.78,.57,[(1.5,1.06)]),(2.43,1.49,pair),(4.99,1.48,[(1.24,1.61),(4.41,1.17)]),(6.95,.64,pair)])
    elevation(-3.89,-2.67,-90,10.21,6.96,1.02,[(6.33,.49,[(2,.91)]),(8.61,.91,two)])
    elevation(-5.03,-2.67,-90,5.26,7.19,.86,[(2.63,.92,two)])
    for y,x,yaw in [(-7.93,-5.03,0),(-2.67,-3.89,180)]:
        elevation(x,y,yaw,1.14,7.2,.86,[(.56,.78,two)])
    elevation(-3.89,-12.88,0,8.41,6.96,1.02,[(1.63,.9,two),(4.3,1,two),(6.91,.9,two)])
    elevation(4.52,-12.88,90,10.21,6.96,1,[(1.73,.96,two),(7.66,.93,two)])
    elevation(5.38,-6.24,90,1.89,5.93,1,[(.95,1.32,pair)])
    for a,b1 in [(-6.57,-6.24),(-3.90,-4.35)]:
        q=[(4.5,a),(5.38,b1)]
        if a>b1:q.reverse()
        h.poly([(u,v,z) for (u,v),z in zip(q+q[::-1],[-1.49,-1.49,5.95,5.95])],'wall_shingle',wood)
    box(4.4,5.49,-6.62,-3.84,5.91,6.11,'roof_seam',tin)
    elevation(3.28,-2.67,90,7.39,6.38,.83,[(1.4,.95,pair),(3.9,1.31,pair),(6.1,.8,pair)])
    elevation(1.83,4.72,90,7.81,5.59,.5,[(1.6,.8,rear),(4,.87,rear),(6.34,.9,rear)])
    elevation(1.83,12.53,180,5.73,5.59,.45,[(1.4,.83,rear),(4,.9,rear)])
    for x,y,w,z in [(4.52,-2.67,1.24,6.96),(3.28,4.72,1.45,6.38)]:
        elevation(x,y,180,w,z,.89,[])
    # Exposed shoulders between the successive roof runs.
    for x1,x2,y,bottom,top in [(-3.9,4.51,-2.68,5.86,6.96),(-3.9,3.28,4.74,5.15,6.26)]:
        h.poly([(x2,y,bottom),(x1,y,bottom),(x1,y,top),(x2,y,top)],'wall_shingle',wood)
    # Lower service deck at the far end.
    box(-.26,5.59,12,15.49,-1.48,-.98,'concrete','#908880')
    for x,y,z in [(.97,-9.55,10.88),(.61,1.6,9.92)]:
        box(x-.32,x+.32,y-.45,y+.45,z-2.35,z,'brick','#94503d')
        box(x-.37,x+.37,y-.5,y+.5,z,z+.13,'concrete','#978a79')
    # Three distinct arrays on the west slopes in the spring ortho.
    for x,z,p,y,n in [(.31,9.94,.68,-12.3,4),(-.3,8.98,.69,-1.95,6),(-1.03,7.6,.66,6,6)]:
        for j in range(n):
            a=y+j*1.07
            h.poly([(x+u,v,z+p*u+.086) for u,v in [(-2.4,a),(-.44,a),(-.44,a+1.03),(-2.4,a+1.03)]],'glass','#263746')
    # Open stair over the downhill return.
    box(-5.32,-3.87,9.36,10.88,.46,.615,'wood','#a18a73')
    for x in (-5.22,-4.04):
        box(x-.06,x+.06,10.66,10.78,-1.48,1.56,'wood',trim)
        h.tube((x,9.36,1.57),(x,6.46,.05),.05,n=6,color=sash)
        h.tube((x,9.36,1.57),(x,10.79,1.57),.05,n=6,color=sash)
        h.tube((x,9.55,.46),(x,6.44,-1.07),.111,n=6,color=trim)
        for j in (0,5,10):
            y=9.36-.29*j
            box(x-.047,x+.047,y-.05,y+.05,.43-.152*j,1.57-.152*j,'wood',sash)
    for x in (-5.22,-4.04):
        box(x-.061,x+.061,6.43,6.54,-1.48,-.88,'wood',trim)
    for j in range(10):
        box(-5.28,-3.98,9.07-.29*j,9.36-.29*j,.385-.152*j,.468-.152*j,'wood','#a48e74')
    # Level at the bottom riser, blending into the crossfall toward
    # the drive. Close the perimeter below the lowest surveyed corner.
    xs = (-5.32, -4.66, -3.96)
    rows = [[(x,y,z) for x,z in zip(xs,heights)] for y,heights in (
        (4.59, (-1.030,-.965,-.895)),
        (5.66, (-1.054,-1.038,-.995)),
        (6.46, (-1.057,-1.057,-1.057)))]
    def concrete(vertices):
        h.poly(vertices,'concrete','#958e84')
    for front,back in zip(rows,rows[1:]):
        for j in range(2):
            concrete([front[j],front[j+1],back[j+1]])
            concrete([front[j],back[j+1],back[j]])
    rim = rows[0]+[rows[1][2]]+rows[2][::-1]+[rows[1][0]]
    foot = [(x,y,-1.42) for x,y,z in rim]
    for j in range(len(rim)):
        concrete([foot[j-1],foot[j],rim[j],rim[j-1]])
    concrete([foot[j] for j in (6,4,2,0)])
    if not lod:
        box(-4.16,-3.92,8.96,9.12,2.32,2.64,'metal',trim)
        box(-4.19,-4.15,8.99,9.09,2.37,2.55,'lit_glass','#f4dda1')
        for y in (-.58,2.62):
            box(-4,-3.91,y-.39,y+.39,-.77,.42,'glass','#394044')
            box(-4.04,-3.91,y-.47,y+.47,.42,.49,'wood',sash)
        for y in (-12.74,4.94):
            h.tube((-4.01,y,-.42),(-4.01,y,6.31),.064,n=8,color=trim)
    m.add(h,yaw=radians(23))
