"""Western boundary greenhouse.
MEASURED: unclassified 2024 crest and tight rounded shoulders.
FOUND: MassGIS, narrower outside span beside open field.
INFERRED: vented end panels and service access.
MADE UP: slat and rib count, latches, door finishes.
"""
from math import radians, pi
from mesh import Mesh

NAME = 'whately_west_greenhouse'
IDS = ['na312-147']


def build(b, lod, m, pieces):
    house = Mesh()
    alloy, green = '#bfc4ba', '#566862'
    # Outer field span narrows sharply just below the measured shoulders.
    profile = [(-4.67,-.38),(4.67,-.38),(4.67,1.55),(4.42,2.02),
               (4.08,2.28),(0,4.32),(-4.08,2.26),(-4.46,1.94),(-4.67,1.53)]
    house.extrude(profile,-22.05,22.05,'glass','#ccd2cb')
    house.box(-22.08,22.08,-.065,.065,4.28,4.36,'metal',alloy)
    for s in (-1,1):
        house.box(-22.06,22.06,s*4.62,s*4.75,-.41,.26,'wood','#756e5e')
        house.box(-22.07,22.07,s*4.64,s*4.78,1.36,1.48,'metal',green)
        if not lod:
            for i in range(37):
                x = -22.01+i*44.02/36
                house.box(x-.034,x+.034,4.65*s,4.72*s,.21,1.55,'metal',alloy)
                for a,bp in zip(profile[2:],profile[3:]):
                    if (a[0]+bp[0])*s>0:
                        house.tube((x,*a),(x,*bp),.039,n=6,slot='metal',color='#e2e4df')
            house.tube((-22.1,s*4.7,.4),(22.1,s*4.7,.4),.055,n=8,slot='metal',color=alloy)
    for sign in (-1,1):
        g = Mesh()
        width = 2.75 if sign==1 else 1.81
        g.box(-width/2-.1,width/2+.1,-.27,.12,-.33,.145,'concrete','#969286')
        g.box(-width/2,width/2,-.057,.01,.16,2.37,'glass','#809996')
        for x in (-width/2,0,width/2):
            g.box(x-.04,x+.04,-.14,-.03,.14,2.41,'metal',green)
        g.box(-width/2-.15,width/2+.15,-.19,.04,2.4,2.52,'metal',green)
        if not lod:
            for s in (-1,1):
                g.box(s*.05,s*(width/2-.03),-.11,-.041,.23,.58,'metal_panel',alloy)
                g.box(s*.12,s*.19,-.21,-.046,1.02,1.31,'metal','#383f39')
                for x in (1.64,3.65,4.11):
                    g.box((x-.03)*s,(x+.03)*s,-.068,.03,.07,4.28-x*.51,'metal',alloy)
                x = 2.59*s
                g.box(x-.61,x+.61,-.1,.013,.83,1.94,'metal','#424c49')
                for j in range(9):
                    z = .86+j*.118
                    g.box(x-.63,x+.63,-.17,-.07,z,z+.056,'metal',alloy)
            g.box(-.71,.71,-.092,.01,2.85,3.44,'glass','#819698')
            g.box(-.04,.04,-.115,-.06,2.84,3.46,'metal',alloy)
        house.add(g,(sign*22.05,0,0),sign*pi/2)
    m.add(house,yaw=radians(75))
