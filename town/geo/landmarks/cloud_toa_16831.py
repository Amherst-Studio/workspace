"""Northampton solar ranch. 2024 USGS sections, 2025 MassGIS panel banks.
Amherst 1892 shows cream boards, green shutters, paired entries and garage.
Rear service openings and west sashes inferred."""
from mesh import Mesh
from math import radians, pi

NAME = 'cloud_toa_16831'
IDS = ['toa-16831']


def build(b, lod, m, pieces):
    ranch=Mesh()
    box=ranch.box
    cream,trim,green='#efeada','#f8f7ee','#153421'
    tile='#ada998'
    # Along the road, the right ridge drops before the perpendicular garage.
    def span(at,y,run,half,peak,eave,transverse=False,intersect=False):
        roof=Mesh()
        # Match the two rake undersides all the way to their shoulders.
        # Bed the upper edge 10 mm inside the 105 mm shingle assembly.
        # On the two small intersecting gables, carry the lower corners
        # out to the fascia and tuck the bottom into the main roof.
        inset=.042 if intersect else .27
        width=half-inset
        shoulder=eave+inset*(peak-eave)/half-.095
        base=eave-.25 if intersect else eave-.15
        roof.extrude([(-width,base),(width,base),(width,shoulder),
                      (0,peak-.095),(-width,shoulder)],
                     .18,run-.18,'clapboard',cream)
        for s in (-half,half):
            roof.extrude([(0,peak),(s,eave),(s,eave-.105),(0,peak-.105)],
                         0,run,'roof_asphalt',tile)
            roof.box(.02,run-.02,s-.048,s+.048,eave-.15,eave-.02,'paint',trim)
            for x in (-.04,run+.006):
                roof.extrude([(0,peak-.015),(s,eave-.015),(s,eave-.17),
                              (0,peak-.17)],x,x+.034,'paint',trim)
        ranch.add(roof,(at,y,0),pi/2 if transverse else 0)
    span(-11.6,-1.18,13.75,4.85,6.5,3.24)
    span(1.76,-1.21,4.22,3.81,6.02,3.37)
    span(-6.5,-6.14,3.45,2.07,5.62,3.42,True,intersect=True)
    span(-4.19,.01,3.85,2.04,5.58,3.43,True,intersect=True)
    span(9.31,-2.27,8.01,2.61,5.04,3.36,True)
    # Low north shed and connector.
    ranch.extrude([(1,4.98),(7.46,3.31),(7.46,3.16),(1,4.83)],1.53,7.37,'roof_asphalt',tile)
    ranch.extrude([(1.04,3.27),(7.2,3.27),(1.04,4.92)],1.735,7.2,'clapboard',cream)
    span(5.72,-.1,2.25,3.07,4.84,3.07)
    box(-2.09,-.88,-.95,-.18,5.43,7.12,'brick','#95694c')
    box(-2.16,-.81,-1.02,-.11,7.12,7.25,'concrete','#69564a')
    # Four courses with the western and dormer cutouts visible overhead.
    for x,n in [(-10.7,4),(-9.29,2),(-3.55,3),(-2.14,4),(-.73,4),(.68,4)]:
        for j in range(n):
            y=-1.68-.87*j
            z=6.5+(y+1.18)*3.26/4.85+.12
            ranch.extrude([(y-.82,z-.551),(y,z),(y,z-.063),(y-.82,z-.614)],
                          x,x+1.36,'glass','#344354')
            if not lod:
                for u in (x+.012,x+1.318):
                    ranch.extrude([(y-.81,z-.533),(y-.01,z+.005),(y-.01,z-.033),(y-.81,z-.57)],
                                  u,u+.029,'metal','#969d9d')
    # Each bay is a cut in a clapboard surface with an inner return.
    def facade(at,y,turn,L,H,bays):
        w=Mesh()
        def fill(a,c,z,h,d=0,material='clapboard',colour=cream):
            if a<c and z<h:
                w.poly([(a,d,z),(c,d,z),(c,d,h),(a,d,h)],material,colour)
        def trimbar(a,c,z,h,d=-.051,col=trim):
            w.box(a,c,d,.164,z,h,'paint',col,skip='bdu')
        last=0
        for u,width,count in bays:
            a,c=u-width/2,u+width/2
            low,high={0:(.425,2.67),-1:(.09,2.37),-2:(.54,2.69)}.get(count,(1.16,2.83))
            fill(last,a,-.97,.42,.012,'concrete','#9c988c')
            fill(last,a,.42,H)
            fill(a,c,-.97,min(low,.42),.012,'concrete','#9c988c')
            fill(a,c,.42,low)
            fill(a,c,high,H)
            last=c
            fill(a,c,low,high,.142,'glass' if count>0 else 'paint','#314345' if count>0 else trim)
            for v in (a,c):
                trimbar(v-.052,v+.052,low,high)
            trimbar(a-.084,c+.084,high-.017,high+.085,-.088)
            w.box(a-.06,c+.06,-.094,.16,low-.065,low,'stone',trim)
            if count>0:
                if turn in (0,1):
                    for v in (a-.4,c+.064):
                        trimbar(v,v+.335,low,high,-.025,green)
                        if not lod:
                            for k in range(14):
                                fill(v+.03,v+.305,low+.05+.113*k,low+.072+.113*k,-.036,'wood','#274636')
                trimbar(a,c,1.91,1.967,.028)
                for j in range(1,count):
                    v=a+j*width/count
                    trimbar(v-.05,v+.05,low+.01,high-.02,-.027)
                if not lod:
                    for j in range(count*3):
                        if j%3:
                            v=a+j*width/(count*3)
                            trimbar(v-.013,v+.013,1.965,high-.03,.071)
                    trimbar(a+.034,c-.034,2.37,2.395,.072)
            elif count==-1:
                for k in range(4):
                    l=a+.13+k*(width-.2)/4
                    for j in range(2):
                        fill(l,l+.63,1.63+j*.101,1.705+j*.101,.115,'glass','#354044')
                    if not lod:
                        for z in (.26,.88,2.1):
                            fill(l,l+.62,z,z+.26,.123,'paint','#d6d5c8')
                trimbar(u-.08,u+.08,2.99,3.19,-.18,'#35372f')
            else:
                fill(a+.12,c-.12,1.48,2.51,.11,'glass','#435351')
                for v in (u-.16,u+.16):
                    trimbar(v-.015,v+.015,1.49,2.52,.061)
                for z in (1.81,2.17):
                    trimbar(a+.12,c-.12,z,z+.03,.064)
                trimbar(c-.16,c-.1,1.31,1.49,.025,'#433627')
                if not lod:
                    for v in (u-.36,u+.03):
                        trimbar(v,v+.33,low+.11,1.25,.102,'#e0dccf')
                    for v in ((a-.18,) if count==-2 else (a-.24,c+.24)):
                        trimbar(v-.068,v+.068,2.15,2.42,-.137,'#353730')
                        fill(v-.054,v+.054,2.18,2.38,-.16,'lit_glass','#e2caa1')
        fill(last,L,-.97,.42,.012,'concrete','#9c988c')
        fill(last,L,.42,H)
        for u in (.08,L-.08):
            trimbar(u-.052,u+.052,.43,H-.06,-.031)
        ranch.add(w,(at,y,0),turn*pi/2)
    facade(-11.41,-5.65,0,13.46,3.43,[(2.19,1.05,1),(4.91,1.21,0),(9.99,3.47,4)])
    facade(2.05,-5.65,1,.94,3.44,[])
    facade(2.05,-4.71,0,3.61,3.56,[(1.8,1.27,1)])
    facade(5.66,-4.71,1,1.8,3.49,[(.92,.73,1)])
    facade(5.66,-2.91,0,1,3.19,[])
    facade(6.66,-2.91,1,.9,3.19,[])
    facade(6.66,-2.01,0,5.03,3.47,[(.77,1.04,-2),(3.02,2.92,-1)])
    facade(11.69,-2.01,1,7.51,3.465,[(1.83,.92,1),(5.59,.92,1)])
    facade(11.69,5.5,2,4.47,3.47,[(2,1.27,1)])
    facade(7.22,5.5,1,1.62,3.44,[])
    facade(7.22,7.12,2,5.51,3.38,[(2.05,2.1,2)])
    facade(1.71,7.12,3,3.61,3.49,[(1.84,1.04,1)])
    facade(1.71,3.51,2,13.12,3.305,[(2.1,1,1),(6.7,1.92,2),(10.72,1.4,1)])
    facade(-11.41,3.51,3,9.16,3.31,[(2.3,1.16,1),(6.6,1.16,1)])
    box(-7.41,-5.59,-5.97,-5.63,2.79,3.36,"clapboard",cream)
    box(-7.48,-5.52,-6.04,-5.61,2.76,2.85,"paint",trim)
    if not lod:
        for k in range(6):
            z=4.41+k*.071
            box(5.814,5.86,-1.37,-1.01,z,z+.041,"paint",trim)
        box(1.48,1.71,5.6,5.96,.98,1.6,"metal_panel","#818781")
    # Green hood on the side entry, brick risers and rail.
    ranch.extrude([(-3.45,2.82),(-1.93,3.12),(-1.93,3.04),(-3.45,2.74)],5.8,8.13,'metal_panel',green)
    for x,y,width,levels in [(-6.5,-5.65,1.77,[.015,.19,.365]),(7.37,-2.01,1.38,[.175,.335,.495])]:
        for j,z in enumerate(levels):
            toe=y-1.6+j*.31
            box(x-width/2,x+width/2,toe,toe+(.31 if j<2 else 1.14),-.78,z,'brick','#985e48')
        if not lod:
            for a in (x-width/2+.035,x+width/2-.035):
                for k in (0,2):
                    ranch.tube((a,y-1.55+k*.31,levels[k]),(a,y-1.55+k*.31,levels[k]+.81),.027,slot='metal',color='#333431')
                ranch.tube((a,y-1.55,levels[0]+.81),(a,y-.93,levels[2]+.81),.031,slot='metal',color='#333431')
    ranch.poly([(8.16,-2.86,.034),(11.25,-2.86,-.04),(11.25,-1.84,.09),(8.16,-1.84,.09)],'concrete','#9a978e')
    for x,y in [(-11.3,-5.74),(1.91,-5.74),(5.56,-4.8),(11.58,5.59)]:
        box(x-.04,x+.04,y-.04,y+.04,.04,3.43,'paint',trim)
    m.add(ranch,yaw=radians(34.24))
