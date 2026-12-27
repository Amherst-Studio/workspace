"""Central small hoop house. Profile from non-ground lidar. Film and hardware inferred. See the matching research note for evidence and inference."""
NAME = "cloud_na312_225"
IDS = ["na312-225"]
from mesh import Mesh
import math

def build(b,lod,m,pieces):
    tunnel=Mesh()
    # Across the film, from the rolled southern skirt to the north.
    arc=[(-2.45,1.23),(-2.21,1.62),(-1.85,2.03),(-1.48,2.33),
         (-1,2.57),(-.54,2.69),(.04,2.74),(.59,2.72),(1.08,2.66),
         (1.53,2.5),(1.95,2.23),(2.27,1.82),(2.45,1.32)]
    profile=[(-2.45,-.2),*arc,(2.45,-.2)]
    tunnel.extrude(profile,-15.26,15.26,'paint','#b3bbb6',smooth=True)
    for s in (-1,1):
        tunnel.box(-15.3,15.3,s*2.43,s*2.52,.08,.21,'wood','#706859')
        tunnel.box(-15.31,15.31,s*2.43,s*2.53,1.17,1.29,'metal','#797f78')
        x=s*15.26
        tunnel.box(x,x+s*.055,-.87,.87,0,2.07,'metal_panel','#7b8a82')
        if lod: continue
        for y in (-.9,0,.9):
            tunnel.box(x+s*.05,x+s*.15,y-.043,y+.043,0,2.18,'wood','#857860')
        for y in (-.46,.46):
            tunnel.box(x+s*.055,x+s*.08,y-.34,y+.34,.95,1.96,'glass','#698285')
        tunnel.box(x+s*.04,x+s*.18,-1.06,1.06,2.08,2.21,'wood','#837965')
        tunnel.box(x+s*.09,x+s*.18,.13,.17,.78,1.07,'metal','#454843')
        tunnel.box(x+s*.02,x+s*.09,-.4,.4,2.26,2.52,'metal','#565e5b')
    if not lod:
        for j in range(21):
            x=-15.21+1.521*j
            for (y,z),(v,w) in zip(arc,arc[1:]):
                tunnel.tube((x,y,z+.014),(x,v,w+.014),.026,n=6,slot='metal',color='#959d96',caps=False)
    m.add(tunnel,yaw=.0515)
