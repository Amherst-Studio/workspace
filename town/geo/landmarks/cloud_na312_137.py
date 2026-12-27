"""Whately, stepped roadside farmhouse and service ell.
MEASURED: spring scan, two different gables, shed extension and low back roof.
FOUND: MassGIS 2023/25, road to west, pale back roof and southern apron.
INFERRED: west front, domestic sash and yard access.
MADE UP: bay positions, door colours, lights, utility trim.
"""
from math import radians, pi
from mesh import Mesh

NAME = 'whately_stepped_ell'
IDS = ['na312-137']


def build(b, lod, m, pieces):
    house = Mesh()
    trim, glass, iron = '#e1dbcb', '#405463', '#465155'
    # West gable, offset central ridge and its shallow south return.
    def wing(x0,x1,section,base,tint,cover):
        body = [(section[0][0],base),(section[-1][0],base)]
        house.extrude(body+[(y,z-.12) for y,z in reversed(section)],
                      x0,x1,'clapboard',tint)
        for (a,h),(c,k) in zip(section,section[1:]):
            house.extrude([(a,h),(c,k),(c,k-.14),(a,h-.14)],
                          x0-.09,x1+.09,'roof_seam',cover)
    wing(-16.97,-6.72,[(-6.02,3.94),(-.65,7.28),(3.41,4.87)],
         -.6,'#bcb8a8','#aba89e')
    wing(-6.79,6.29,[(-1.51,4.55),(1.1,6.61),(4.83,3.94)],
         -.76,'#b0ad9d','#a8a497')
    wing(-6.90,-2.00,[(-4.31,3.66),(-1.48,4.53)],
         -.67,'#bab5a5','#989389')
    wing(5.22,14.46,[(-1.5,2.88),(5.91,2.31)],
         -1.23,'#a09b8d','#cfcebf')
    wing(14.43,16.99,[(-1.5,1.78),(5.91,1.64)],
         -1.21,'#a29d8e','#b3b1a8')

    def wall(x,y,angle,width,sill,windows,doors,top):
        w = Mesh()
        w.box(.015,width-.015,-.054,.015,-1.25,sill-.055,'stone','#817d74')
        w.box(-.035,width+.035,-.13,.018,top-.13,top,'wood',trim)
        for u in (.075,width-.075):
            w.box(u-.056,u+.056,-.08,.012,sill-.04,top-.10,'wood',trim)
        for u,z in windows:
            w.box(u-.48,u+.48,-.056,.01,z,z+1.27,'glass',glass)
            if lod:
                continue
            for a in (-.49,.49):
                w.box(u+a-.046,u+a+.046,-.139,-.025,z-.026,z+1.3,'wood',trim)
            for h in (z+.60,z+1.26):
                w.box(u-.53,u+.53,-.15,-.042,h,h+.078,'wood',trim)
            w.box(u-.57,u+.57,-.20,.022,z-.08,z+.016,'wood','#cbc6b8')
            w.box(u-.018,u+.018,-.092,-.045,z+.02,z+1.25,'wood',trim)
        for u in doors:
            w.box(u-.51,u+.51,-.068,.01,sill,sill+2.1,'wood','#475953')
            w.box(u-.72,u+.72,-.51,.03,min(-.12,sill-.43),sill-.01,'concrete','#969087')
            if lod:
                continue
            for dx in (-.54,.54):
                w.box(u+dx-.049,u+dx+.049,-.16,-.02,sill,sill+2.15,'wood',trim)
            w.box(u-.64,u+.64,-.22,.012,sill+2.09,sill+2.21,'wood',trim)
            w.box(u-.36,u+.36,-.08,-.06,sill+1.1,sill+1.93,'glass',glass)
            for z in (1.07,1.47,1.9):
                w.box(u-.38,u+.38,-.123,-.07,sill+z,sill+z+.05,'wood',trim)
            w.box(u+.36,u+.42,-.17,-.06,sill+.91,sill+1.08,'metal',iron)
            w.box(u+.76,u+.93,-.23,.02,sill+1.76,sill+2.01,'lit_glass','#ddc79b')
        house.add(w,(x,y,0),angle)

    wall(-16.97,3.41,-pi/2,9.43,.72,[(1.53,1.42),(7.86,1.42),
         (3.32,4.12),(6.05,4.12)],[4.63],3.74)
    wall(-16.97,-6.02,0,10.07,1.02,[(u,1.74) for u in (1.9,5.0,8.12)],[],3.8)
    wall(-6.72,3.41,pi,10.25,.68,[(u,1.52) for u in (2.6,6.8)],[],4.72)
    wall(-6.9,-4.31,0,4.9,.84,[(1.24,1.56)],[3.43],3.48)
    wall(-2,-1.51,0,7.22,.38,[(1.6,1.2),(5.35,1.2)],[],4.39)
    wall(5.27,4.83,pi,11.99,.39,[(u,1.31) for u in (2.2,5.5,9.5)],[],3.8)
    wall(5.29,-1.5,0,9.17,-.44,[(2.1,.36),(7.86,.36)],[5],2.73)
    wall(14.46,5.91,pi,9.19,-.5,[(3.33,.27),(7.82,.27)],[],2.16)
    wall(16.99,-1.5,pi/2,7.41,-.74,[(5.1,.08)],[2.2],1.49)
    if not lod:
        for x,y,z in [(-16.6,-6.12,3.76),(-2.3,-4.4,3.46),(13.9,6.01,2.17)]:
            house.tube((x,y,-.18),(x,y,z),.061,slot='metal',color=trim)
        house.box(12,12.48,5.9,6.09,.41,1.04,'metal','#858982')
    m.add(house,yaw=radians(-3.9))
