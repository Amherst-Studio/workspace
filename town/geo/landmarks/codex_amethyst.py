"""Amethyst Brook Elementary School.
MEASURED municipal footprint. FOUND https://www.amherstindy.org/2026/09/29/amherst-to-celebrate-completion-of-new-elementary-school-building-with-ribbon-cutting-ceremony/
Three storeys, charcoal masonry, orange portal, lettering and corner glass.
INFERRED classroom wing and gym from Esri construction aerial.
MADE UP heights, other openings, roof equipment and hardware.
"""
import math
from mesh import Mesh
from letters import sign, width

NAME = 'codex_amethyst'
IDS = ['ma-117765_903114']
TRIM = '#dedddd'
FRAME = '#716b64'
BRICK = '#8b807d'
ORANGE = '#ff6100'


def build(b, lod, m, pieces):
    ring = b['ring']
    m.poly([(x,y,4.8) for x,y in ring], 'roof_membrane', '#a9a7a0')
    for i, (a, end) in enumerate(zip(ring, ring[1:] + ring[:1])):
        h = 12 if i in (*range(8),30,31) else 4.8
        f = Mesh()
        L = math.dist(a,end)
        yaw = math.atan2(end[1]-a[1],end[0]-a[0])
        n = int(L/3.45) if i in (1,2,3,5,7,9,11,13,16,21,23,25,30,31) else 0
        if i == 11:
            n = 9

        def face(l,r,z,t,slot,col,d=0):
            f.poly([(l,d,z),(r,d,z),(r,d,t),(l,d,t)],slot,col)

        for j in range(max(n,1)):
            left,right = j*L/max(n,1),(j+1)*L/max(n,1)
            x = (left+right)/2
            entry = (i,j) in [(11,2),(1,2),(23,4),(2,3)]
            for level in range(3 if h>5 else 1):
                base = level*4
                top = base+3.6
                col = BRICK if not level else ('#beb9b3','#cfcbc4')[j%2]
                slot = "brick" if not level else "metal_panel"
                if i == 11 and j in (3,4):
                    slot,col = "stone","#bfc0ae"
                door = entry and not level
                if not n or (i==11 and j in (1,5,7,8)) or (i==23 and j%3):
                    face(left,right,base,top,slot,col)
                    continue
                w = 1.86 if i==11 and j in (0,2) else (1.17 if door else .62 if i==11 else 1.02)
                l,r = x-w,x+w
                z = base+(.08 if door else .37 if i==11 and not j else .93)
                t = base+(3.48 if door or i==11 else 3.12)
                face(left,l,base,top,slot,col)
                face(r,right,base,top,slot,col)
                face(l,r,base,z,slot,col)
                face(l,r,t,top,slot,col)
                face(l,r,z,t,'glass','#396372',0 if lod else .16)
                if lod:
                    continue
                for u in (l,r-.07,x-.035):
                    f.box(u,u+.07,-.025,.17,z,t,'metal',FRAME,skip='bud')
                for v in (z,t-.07,base+2.18):
                    f.box(l,r,-.04,.17,v,v+.07,'metal',FRAME,skip="blr")
                # DETAIL
                if level:
                    continue
                if door:
                    # Narrow active leaves flanked by fixed lights.
                    for side in (-1,1):
                        u = x+side*.96
                        f.box(u-.045,u+.045,-.061,.15,z+.07,2.18,'metal',FRAME)
                        u = x+side*.135
                        f.box(u-.023,u+.023,-.17,.09,.84,1.27,'metal','#bab9ad')
                        u = x+side*.49
                        f.box(u-.42,u+.42,-.06,.13,.16,.32,'metal',FRAME)
                        f.box(u-.19,u+.19,-.104,.11,2,2.11,'metal','#878581')
                    f.box(x-1,x+1,-.22,.14,.04,.115,'metal','#aaa9a2')
                    f.box(l-.26,r+.26,-2.4,.01,-.65,.035,'concrete','#b2a99d')
                    f.box(l-.22,l-.085,-.09,0,1.05,1.32,'metal','#454745')
                    f.box(l-.2,l-.1,-.105,-.09,1.21,1.28,'lit_glass','#95bccc')
                else:
                    f.box(l-.06,r+.06,-.12,.02,z-.085,z,'stone','#aaa49c')
                    f.box(l-.09,r+.09,-.07,0,t,t+.075,'metal',FRAME)
                if j==0 and i in (1,2,5,7,23,31):
                    f.box(.12,.26,-.15,0,.21,3.56,'metal','#737274')
                    for v in (.47,2.86):
                        f.box(.1,.28,-.17,-.15,v,v+.052,'metal',FRAME)
        face(0,L,-1.2,0,'concrete','#89847f')
        for k in range(3 if h>5 else 1):
            face(0,L,k*4+3.6, (k+1)*4 if h>5 else h,'metal_panel',TRIM)
        f.box(0,L,-.31,-.006,h-.24,h+.05,'metal','#ffffff',skip="blr")
        if i==11:
            for k,text in enumerate(('AMETHYST BROOK','ELEMENTARY','SCHOOL')):
                sign(f,text,4.04+width(text,.30)/2,-.065,2.5-k*.47,.30,depth=.035,color='#dbd9d3',lod=lod)
            f.box(7,17,-3.2,.12,3.52,3.91,'metal',TRIM)
            f.box(6.94,17.1,-3.29,-2.98,3.82,4.44,'metal',ORANGE)
            f.box(16.63,17.1,-3.28,0,-.6,3.82,'metal',ORANGE)
            f.tube((8.25,-2.75,-.6),(8.25,-2.75,3.52),.18,slot='metal',color=TRIM)
        m.add(f,(*a,0),yaw)
    # Upper classroom block follows the angled west wing.
    west = ring[:9]+[ring[30],ring[31]]
    m.poly([(x,y,12) for x,y in west],'roof_membrane','#bab9b3')
    for a,c in zip(west[8:9],west[9:]):
        m.poly([(*a,4.8),(*c,4.8),(*c,12),(*a,12)],'metal_panel','#cbc6bf')
    m.box(24,49,-10,12,4.7,9.3,'metal_panel','#ada8a1')
    m.box(23.9,49.1,-10.1,12.1,9.28,9.56,'roof_membrane','#b3b1ab')
    m.box(21,32,-17.8,-10,4.75,6.25,'glass','#52747b')
    m.box(20.8,32.2,-18,-9.9,6.2,6.54,'metal',ORANGE)
    for x,y,z in [(-40,4,12),(-23,3,12),(35,0,9.56),(55,-3,4.8)]:
        m.box(x,x+4,y,y+2,z,z+1.23,'metal_panel','#94958e',skip='d')
