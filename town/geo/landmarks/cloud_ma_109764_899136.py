"""Long field shed. Recorded gable and headlands, designed drying shutters,
paired running doors and end vents. No use or construction date assumed.
"""
NAME='cloud_ma_109764_899136'
IDS=['ma-109764_899136']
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

    trim='#c0b6a0'
    iron='#504941'
    red='#8e493b'
    # Separate slopes, cropped to the two differently exposed wall plates.
    def roof(y):return 7.68-.632*max(-.74-y,0)-.617*max(y+.74,0)
    for a,c in [(-4.98,-.74),(-.74,4.98)]:
        slab([(x,y,roof(y)) for x,y in [(-14.32,a),(14.32,a),(14.32,c),(-14.32,c)]],
             'roof_seam','#b5afa0' if a< -1 else '#a9a8a2',.15)
        if not lod:
            for j in range(1,47):
                x=-14.32+j*.609
                slab([(u,y,roof(y)+.032) for u,y in [(x,a),(x+.023,a),(x+.023,c),(x,c)]],
                     'metal_panel','#aba89f',.04,'#969287')
        y=-4.76 if a<-1 else 4.76
        top=roof(y)-.145
        # Ventilating plank leaves alternate with the structural posts.
        sign=1 if y>0 else -1
        box(-14.14,14.14,y,y-sign*.125,-.64,top,'board_batten',red,skip='lr')
        for j in range(14):
            x=-13.13+j*2.02
            tone=('#804135','#934c3d','#884339')[j%3]
            box(x-.87,x+.87,y+sign*.008,y+sign*.052,-.12,top-.22,'wood',tone)
            if lod:continue
            for d in (-.76,-.39,0,.39,.76):
                box(x+d-.025,x+d+.025,y+sign*.05,y+sign*.079,-.12,top-.22,'wood','#6b3931')
            for z in (.27,top-1.05):
                for d in (-.89,.64):
                    box(x+d,x+d+.25,y+sign*.075,y+sign*.095,z,z+.048,'metal',iron)
        for x in (-14.07,14.07):
            box(x-.07,x+.07,y,y+sign*.085,-.4,top,'wood',trim)
    # West yard, east field. Outer lips follow the three supplied grade stations.
    for west in (True,False):
        e=Mesh()
        B=e.box
        direction=-1 if west else 1
        center=.5 if west else -.5
        a,c=center-1.8,center+1.8
        z=.04 if west else -.20
        t=z+3.76
        def fill(l,r,base,h):
            e.poly([(l,0,base),(r,0,base),(r,0,h),(l,0,h)],'board_batten',red)
        fill(-4.76,a,-.64,t)
        fill(c,4.76,-.64,t)
        fill(a,c,-.64,z)
        e.poly([(-4.76,0,t),(4.76,0,t)]+[(u,0,roof(direction*u)-.14) for u in (4.76,-.74*direction,-4.76)],'board_batten',red)
        for l,r in [(a,center-.012),(center+.012,c)]:
            B(l,r,.045,.147,z,t-.007,'wood','#874335' if west else '#78392d')
            if not lod:
                for j in range(1,8):
                    u=l+j*.223
                    B(u-.012,u+.012,.021,.05,z,t,'wood','#562c23')
                for h in (z+.12,z+1.76,t-.25):
                    B(l,r,-.035,.06,h,h+.132,'wood','#a15a46')
                e.tube((l+.09,-.01,z+.25),(r-.09,-.01,z+1.75),.065,n=4,slot='wood',color='#9e5743')
                u=center+(.12 if l>center else -.12)
                B(u-.025,u+.025,-.09,.05,z+1,z+1.38,'metal',iron)
        B(center-.035,center+.035,.11,.16,z,t,'wood',iron)
        for u in (a,c):
            B(u-.071,u+.071,-.076,.17,z-.18,t-.005,'paint',trim)
        B(center-3.5,center+3.5,-.16,.07,t,t+.17,'metal_panel',iron)
        B(center-3.58,center+3.58,-.22,.015,t+.17,t+.23,'metal_panel',trim)
        B(center-.62,center+.62,-.04,.01,5.27,6.34,'wood',trim)
        B(center-.53,center+.53,-.051,-.038,5.35,6.26,'wood','#322c27')
        if not lod:
            for j in range(9):
                h=5.4+.097*j
                B(center-.54,center+.54,-.11,-.046,h,h+.049,'wood','#8c5443')
            for u in (a+.27,center-.27,center+.27,c-.27):
                B(u-.054,u+.054,-.086,.05,t-.29,t+.06,'metal',iron)
            for u in (a+.13,c-.13):
                B(u-.06,u+.06,-.08,.05,z+.08,z+.26,'metal',iron)
            B(c+.21,c+.47,-.14,.01,2.48,2.79,'metal',iron)
            B(c+.25,c+.43,-.155,-.14,2.51,2.74,'lit_glass','#e7c792')
        grade=[.012,-.024,-.045] if west else [-.306,-.255,-.212]
        for j in (0,1):
            l=a+1.8*j
            face=[(l,-1.2,grade[j]),(l+1.8,-1.2,grade[j+1]),(l+1.8,0,z),(l,0,z)]
            e.poly([(l,-1.2,-.5),(l+1.8,-1.2,-.5),face[1],face[0]],'concrete','#968c7a')
            e.poly([face[0],face[1],face[2]],'concrete','#968c7a')
            e.poly([face[0],face[2],face[3]],'concrete','#968c7a')
        B(a,c,0,.13,z-.12,z,'concrete','#968c7a')
        for u,h,d in [(a,grade[0],-1),(c,grade[-1],1)]:
            side=[(u,-1.2,-.5),(u,0,-.5),(u,0,z),(u,-1.2,h)]
            e.poly(side[::d],'concrete','#968c7a')
        body.add(e,(direction*14.14,0,0),direction*math.pi/2)
    m.add(body,yaw=math.radians(2.50888))