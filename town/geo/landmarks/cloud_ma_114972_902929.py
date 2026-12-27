"""University Drive tavern. See research note for evidence and gaps.
Measured long east-west gable, north lean-to and south entry porch.
Found west elevation in archived operator photograph. Other openings inferred.
"""
import math
from mesh import Mesh

NAME = 'cloud_ma_114972_902929'
IDS = ['ma-114972_902929']
GOLD, IVORY, ROCK = '#f0d065', '#f4e9d4', '#bb8660'
IRON, GLASS, ZINC = '#302f32', '#283845', '#555761'


def build(b, lod, m, pieces):
    house = Mesh()
    # Work with the long ridge on X. The shallow north service wing
    # continues past the east gable towards a separate patio building.
    for end, x, sign in [(True, -10.2, -1), (False, 7.93, 1)]:
        face = Mesh()
        # Local south-facing elevation, with zero under the circular light.
        face.box(-5.24, 5.24, 0, .25, -1.2, 1.93, 'stone', ROCK, 'blrd')
        face.poly([(-5.24,0,5.52),(5.24,0,5.52),(0,0,8.94)], 'clapboard', GOLD)
        face.box(-5.24, 5.24, 0, .23, 5.2, 5.52, 'clapboard', GOLD, 'blr')
        openings = [(-3.35,1.56),(0,2.83),(3.35,1.56)] if end else [(-2.6,2.4),(1.45,2.4)]
        start = -5.24
        for c, w in openings:
            a, d = c-w/2, c+w/2
            face.box(start,a,0,.22,1.93,5.2,'clapboard',GOLD,'bdu')
            start = d
            face.box(a,d,.145,.19,1.93,5.2,'glass',GLASS,'blru'+'d')
            if not lod:
                for u in (a,d,c):
                    face.box(u-.035,u+.035,-.025,.16,1.92,5.21,'metal',IRON,'b')
                for z in (1.95,3.8,5.16):
                    face.box(a,d,-.04,.14,z-.04,z+.04,'metal',IRON,'b')
                face.extrude([(-.69,4.95),(-.69,5.03),(0,5.71),(0,5.62)],a-.17,d+.17,'roof_seam',ZINC)
                for u in (a+.23,d-.23):
                    face.tube((u,0,4.57),(u,-.62,5.02),.024,n=6,color=IRON)
        face.box(start,5.24,0,.22,1.93,5.2,'clapboard',GOLD,'bdu')
        face.box(-5.26,5.26,-.075,.05,1.83,1.94,'metal',IRON,'b')
        for s in (-1,1):
            t=s*4.86
            face.box(t-.48,t+.48,-.23,.15,-1.18,2.95,'stone',ROCK,'bd')
            face.box(t-.42,t+.42,-.19,.16,2.95,5.42,'paint',IVORY,'b')
            face.box(t-.51,t+.51,-.27,.19,5.32,5.48,'paint','#cebaa2')
            face.poly([(0,-.1,8.43),(s*5.19,-.1,5.04),(s*5.19,-.1,5.48),(0,-.1,8.87)][::s],'paint',IVORY)
        face.tube((0,.01,7.56),(0,-.12,7.56),.59,n=24,slot='metal',color=IRON)
        face.tube((0,-.11,7.56),(0,-.14,7.56),.52,n=20,slot='glass',color=GLASS)
        if end:
            # No current tenant lettering confirmed.
            face.box(-1.85,1.85,-.12,.04,5.64,6.62,'metal','#833b36')
            face.box(-1.79,1.79,-.14,-.11,5.70,6.56,'paint',IVORY,'b')
            if not lod:
                for u in (-1.53,-.51,.51,1.53):
                    face.tube((u,0,6.65),(u,-.48,6.92),.035,n=8,color=IRON)
                    face.tube((u,-.48,6.92),(u,-.56,6.66),.038,.15,n=10,color=IRON)
                    face.box(u-.09,u+.09,-.64,-.48,6.61,6.68,'lit_glass','#fff2cb')
        house.add(face,(x,-1.49,0),sign*math.pi/2)
    for s in (-1,1):
        y=-1.49+s*5.23
        house.box(-10.2,7.93,y-.09,y+.09,-1.2,1.92,'stone',ROCK,'dulr')
        house.box(-10.2,7.93,y-.08,y+.08,1.92,5.53,'clapboard',GOLD,'dulr')
        edge=-1.49+s*5.65
        house.extrude([(-1.49,8.89),(edge,5.26),(edge,5.34),(-1.49,9.04)],-10.61,8.27,'roof_seam',ZINC)
        if not lod:
            for j in range(38):
                u=-10.52+j*.5
                house.tube((u,-1.49,9.04),(u,edge,5.34),.022,n=5,color='#383c42')
    house.box(-9.23,14.73,3.07,6.23,-1.19,4.41,'clapboard','#b79669','du')
    house.extrude([(3,5.07),(6.95,4.06),(6.95,4.25),(3,5.32)],-9.62,14.76,'roof_seam',ZINC)
    for x in (-9.23,14.73):
        house.poly([(x,3.07,4.39),(x,6.23,4.39),(x,3.07,5.23)][::1 if x>0 else -1],'clapboard','#b79669')
    for x in (-.8,2.5,5.8):
        house.box(x-1.36,x+1.36,-6.86,-6.76,1.89,4.8,'metal',IRON,'b')
        for dx in (-.65,.65):
            house.box(x+dx-.605,x+dx+.605,-6.875,-6.85,2,4.71,'glass',GLASS,'b')
        if not lod:
            house.box(x-1.33,x+1.33,-6.91,-6.84,3.69,3.76,'metal',IRON,'b')
            house.extrude([(-7.57,4.59),(-7.57,4.68),(-6.8,5.25),(-6.8,5.16)],x-1.47,x+1.47,'roof_seam',ZINC)
    # One inferred lower service access. Follow the sampled north walk
    # instead of extending the high south dining floor through the slope.
    house.box(-6.58,-5.42,6.225,6.35,-.751,1.47,'metal',IRON,'f')
    house.box(-6.51,-5.49,6.34,6.372,-.731,1.39,'metal_panel','#897d6b','f')
    house.box(-6.56,-5.44,6.31,6.47,-.757,-.724,'metal','#b0a898','f')
    # Triangles follow the surveyed crossfall, with a level door sill.
    rows = [[(x,y,z) for x,z in zip((-6.75,-6,-5.25),levels)] for y,levels in (
        (6.29,(-.735,-.735,-.735)),(6.46,(-.742,-.742,-.742)),
        (6.80,(-.799,-.782,-.768)),(7.20,(-.840,-.822,-.807)))]
    for low,high in zip(rows,rows[1:]):
        for a,b,c,d in zip(low,low[1:],high[1:],high):
            for t in ((a,b,c),(c,d,a)):
                house.poly(t,'concrete','#afa89c')
    for line in (rows[-1][::-1],[r[-1] for r in rows],[r[0] for r in rows[::-1]]):
        for a,b in zip(line,line[1:]):
            house.poly([(*a[:2],-1.15),(*b[:2],-1.15),b,a],'concrete','#948c7c')
    if not lod:
        house.box(-6.48,-5.52,6.37,6.39,-.70,-.48,'metal',ZINC,'f')
        house.box(-5.70,-5.54,6.36,6.46,.25,.31,'metal',IVORY)
        house.box(-6.22,-5.78,6.20,6.51,1.75,1.92,'metal',IRON)
        house.box(-6.15,-5.85,6.27,6.47,1.69,1.76,'lit_glass',IVORY)
        house.box(4.95,6.14,6.2,6.32,1.54,2.41,'metal',IRON)
        for k in range(8):
            z=1.61+.098*k
            house.box(5,6.09,6.31,6.42,z,z+.044,'metal','#908474')
        house.box(12.51,12.63,6.21,6.4,-.55,4.38,'metal',ZINC)
    # South double door and pediment, parking side
    porch=Mesh()
    # Game grade is +.116 to +.121 at the walk. Keep the approach
    # inside the measured canopy with a 1.5 percent rise to the doors.
    porch.extrude([(-3.49,-1.15),(.1,-1.15),(.1,.18),(-3.49,.126)],
                  -2.57,2.57,'concrete','#aba398')
    porch.box(-2.06,2.06,-.19,.04,.17,3.49,'metal',IRON,'b')
    for x in (-1.47,-.5,.5,1.47):
        porch.box(x-.436,x+.436,-.21,-.18,.32,3.35,'glass',GLASS,'b')
        if not lod:
            porch.box(x-.46,x+.46,-.26,-.2,2.28,2.37,'metal',IRON)
            porch.box(x-.46,x+.46,-.27,-.187,.18,.43,'metal','#514e4a')
    for s in (-1,1):
        x=s*2.18
        porch.box(x-.23,x+.23,-3.26,-2.8,.12,3.68,'paint',IVORY,'du')
        porch.box(x-.32,x+.32,-3.35,-2.71,.105,1.22,'stone',ROCK,'d')
        porch.extrude([(-3.57,3.36),(-3.57,3.58),(-2.65,3.58),(-2.65,3.36)],min(0,x),max(0,x),'paint',IVORY)
        if not lod:
            porch.tube((s*.15,-.34,.85),(s*.15,-.34,1.46),.028,n=8,color=IVORY)
            for z in (.88,1.43):
                porch.tube((s*.15,-.34,z),(s*.15,-.19,z),.024,n=6,color=IVORY)
        roof=Mesh()
        roof.extrude([(0,4.68),(s*2.76,3.22),(s*2.76,3.41),(0,4.87)],-3.68,.04,'roof_seam',ZINC)
        porch.add(roof,yaw=math.pi/2)
    porch.poly([(-2.45,-3.56,3.54),(2.45,-3.56,3.54),(0,-3.56,4.8)],'clapboard',GOLD)
    if not lod:
        porch.box(-1.06,1.06,-.43,-.2,.16,.183,"metal","#b5ac96")
        porch.box(1.46,1.69,-.33,-.21,1.16,1.46,"metal",IRON)
        porch.box(1.5,1.65,-.35,-.3,1.22,1.41,"paint",IVORY)
        for x in (-.48,.48):
            porch.box(x-.23,x+.23,-.32,-.24,2.12,2.25,"metal",ZINC)
        porch.box(-.48,.48,-1.99,-1.66,3.61,3.83,"lit_glass",IVORY)
    porch.box(-2.3,2.3,-3.54,-.02,3.54,3.69,"paint",IVORY,"u")
    house.add(porch,(-6.5,-6.78,0))
    m.add(house,yaw=math.radians(-5))
