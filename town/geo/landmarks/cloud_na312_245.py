"""Dark field shed below the curved track. Measured ridge south of centre.
Inferred vent banks, pale replacement end boards and staggered sliding leaves."""
from mesh import Mesh

NAME = 'whately_track_shed'
IDS = ['na312-245']


def build(b, lod, m, pieces):
    barn = Mesh()
    box = barn.box
    shadow, timber = '#302e29', '#716356'
    barn.extrude([(-4.70,-.32),(4.75,-.32),(4.75,4.48),(-.86,8.25),(-4.70,5.59)],
                 -18.26,18.27,'board_batten',timber)
    barn.extrude([(-5.81,4.81),(-.86,8.21),(4.98,4.32),(4.98,4.51),
                  (-.86,8.4),(-5.81,5.0)],-18.53,18.53,'roof_seam','#454649')
    box(-18.55,18.55,-1,-.72,8.33,8.48,'metal','#696766')
    for s in (-1,1):
        x=s*18.3
        box(x-.08*s,x+.07*s,-2.65,1.55,-.12,4.31,'wood',shadow)
        box(x-.06*s,x+.26*s,-4.44,3.72,4.34,4.53,'metal','#3b3934')
        for y in ((-3.24,.12) if s>0 else (-2.57,-.54)):
            box(x+.05*s,x+.18*s,y,y+2,-.08,4.24,'board_batten','#857263')
            if not lod:
                for h in (.27,2.07,3.94):
                    box(x+.17*s,x+.24*s,y,y+2,h,h+.13,'wood','#524a41')
                box(x+.18*s,x+.31*s,y+.93,y+1.03,.93,1.41,'metal',shadow)
        for y in (-2.1,-.74,.62):
            box(x-.09*s,x+.06*s,y,y+.73,5.15,6.19,'wood',shadow)
            if not lod:
                for k in range(5):
                    box(x+.05*s,x+.12*s,y,y+.73,5.18+.2*k,5.26+.2*k,'wood',timber)
    for y,s,h in [(-4.7,-1,5.5),(4.75,1,4.4)]:
        for k in range(12):
            a=-18.19+k*3.03
            box(a,a+.15,y-.02*s,y+.14*s,-.25,h-.09,'wood','#534b40')
            if lod:
                continue
            for u in (a+.39,a+1.66):
                box(u,u+.97,y-.04*s,y+.04*s,.5,h-.32,'wood',shadow)
                box(u+.11,u+1.04,y+.03*s,y+.14*s,.57,h-.36,'board_batten',
                    ['#78685b','#665749','#827060'][k%3])
                for z in (.8,h-1):
                    box(u+.08,u+1.08,y+.13*s,y+.19*s,z,z+.09,'wood','#584c40')
        box(-18.29,18.29,y-.06*s,y+.2*s,.25,.45,'wood','#453d34')
        box(-18.33,18.33,y-.06*s,y+.19*s,h-.25,h,'wood','#54473c')
    m.add(barn,yaw=.04107278)
