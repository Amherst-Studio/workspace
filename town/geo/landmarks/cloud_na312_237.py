"""Field barn. Dark aerial roof, measured asymmetric ridge. Inferred tobacco
drying shutters and sliding doors opening toward the eastern track."""
from mesh import Mesh

NAME = 'whately_long_curing_barn'
IDS = ['na312-237']


def build(b, lod, m, pieces):
    shell = Mesh()
    box = shell.box
    wood, rail, tin = '#655446', '#433c32', '#34373a'
    shell.extrude([(-4.85,-.4),(4.8,-.4),(4.8,4.62),(-.84,8.15),(-4.85,5.59)],
                  -23.26,23.22,'board_batten',wood)
    shell.extrude([(-5.83,4.94),(-.84,8.13),(5.03,4.44),(5.03,4.62),
                   (-.84,8.31),(-5.83,5.12)],-23.48,23.49,'roof_seam',tin)
    box(-23.51,23.51,-.96,-.72,8.26,8.38,'metal','#4a4947')
    for side in [-1,1]:
        end=23.24*side
        box(end,end+.08*side,-2.63,1.91,-.25,4.64,'wood','#312e29')
        for y in (-2.53,-.32):
            box(end+.06*side,end+.16*side,y,y+2.15,-.06,4.5,'board_batten','#76604a')
            if not lod:
                for h in (.24,2.15,4.2):
                    box(end+.15*side,end+.22*side,y,y+2.15,h,h+.13,'wood',rail)
                shell.tube((end+.21*side,y,.4),(end+.21*side,y+2.1,4.2),.075,n=4,slot='wood',color=rail)
        box(end,end+.23*side,-4.38,3.71,4.65,4.8,'metal',rail)
        box(end,end+.09*side,-1.45,-.21,5.56,6.68,'wood','#242422')
        if not lod:
            for j in range(6):
                box(end+.09*side,end+.16*side,-1.45,-.21,5.58+j*.18,5.67+j*.18,'wood',wood)
    for y,h in ((-4.85,5.45),(4.8,4.48)):
        s=1 if y>0 else -1
        for j in range(15):
            x=-23.21+3.09*j
            box(x,x+.14,y-.03*s,y+.12*s,-.21,h,'wood',rail)
            if lod:
                continue
            for k in range(3):
                a=x+.33+.94*k
                box(a,a+.55,y-.02*s,y+.06*s,.43,h-.25,'wood','#362e27')
                box(a+.07,a+.59,y+.05*s,y+.15*s,.56,h-.31,'wood',('#796555','#645449','#705948')[(j+k)%3])
        for z in (.25,h*.52,h-.16):
            box(-23.28,23.25,y-.04*s,y+.17*s,z,z+.11,'wood',rail)
    m.add(shell,yaw=.03869036)
