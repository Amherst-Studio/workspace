"""Whately yard. Two laser-measured crossing gables, pale aerial roof.
Inferred ribbed cladding, overhead doors toward apron, west service entry."""
from mesh import Mesh

NAME = 'whately_cross_workshop'
IDS = ['na312-233']


def build(b, lod, m, pieces):
    yard = Mesh()
    wall, roof, edge = '#a59e89', '#b7beb6', '#4e5855'
    # South run, ridge displaced toward the south eave
    yard.extrude([(-11.038,-.42),(-1.17,-.42),(-1.17,4.02),
                  (-6.94,7.65),(-11.038,5.04)],-19.17,17.95,'metal_panel',wall)
    yard.extrude([(-11.38,4.78),(-6.94,7.62),(-.89,3.83),(-.89,4.01),
                  (-6.94,7.80),(-11.38,4.96)],-19.4,18.15,'roof_seam',roof)
    wing = Mesh()
    wing.extrude([(-17.97,-.42),(-2.067,-.42),(-2.067,5.86),
                  (-9.16,8.22),(-17.97,5.37)],-6.86,11.15,'metal_panel','#b2aa96')
    wing.extrude([(-18.24,5.24),(-9.16,8.18),(-1.73,5.7),(-1.73,5.88),
                  (-9.16,8.36),(-18.24,5.42)],-6.9,11.38,'roof_seam','#d1d1c4')
    yard.add(wing,yaw=1.57079632679)
    box=yard.box
    box(-19.42,18.18,-7.09,-6.8,7.76,7.86,'metal',edge)
    box(9.02,9.3,-6.92,11.4,8.3,8.4,'metal',edge)
    for x in (-14,-7,.1,7,14):
        box(x-2.18,x+2.18,-11.12,-11,-.15,4.2,'metal',edge)
        box(x-2,x+2,-11.16,-11.1,.04,4,'metal_panel','#d6d1bd')
        if not lod:
            for h in range(1,8):
                box(x-2,x+2,-11.19,-11.15,h*.5,h*.5+.034,'metal','#918e7e')
            for k in (-1.35,-.45,.45,1.35):
                box(x+k-.35,x+k+.35,-11.21,-11.15,2.08,2.4,'glass','#354446')
            box(x-.22,x+.22,-11.27,-11.15,.78,.84,'metal',edge)
    box(-19.27,-19.14,-5,-3.6,-.15,2.54,'metal',edge)
    box(-19.31,-19.26,-4.86,-3.74,0,2.4,'paint','#5e716a')
    box(-19.35,-19.3,-4.75,-3.85,1.23,2.2,'glass','#2e3939')
    if not lod:
        for y in (-3,2,7):
            box(17.91,18.04,y-1.6,y+1.6,.04,3.85,'metal',edge)
            box(18,18.08,y-1.44,y+1.44,.1,3.68,'metal_panel','#d5d0c1')
        for x in (4,7,10,13,16):
            box(x-.95,x+.95,11.14,11.23,2.6,3.92,'metal',edge)
            box(x-.8,x+.8,11.21,11.26,2.74,3.8,'glass','#405355')
            box(x-.04,x+.04,11.24,11.3,2.7,3.9,'paint',wall)
        box(-19.93,-19.16,-5.2,-3.4,2.55,2.68,'metal',edge)
        box(-19.88,-19.15,-5.1,-3.5,-.38,.02,'concrete','#837e73')
    m.add(yard,yaw=.09761636)
