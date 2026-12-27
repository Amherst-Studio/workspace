"""Bank barn. Measured long silver gable over a steep drop to the east yard.
Vehicle doors, ribbed siding, lights and concrete foundation inferred.
"""
from mesh import Mesh

NAME = 'whately_bank_barn'
IDS = ['na312-146']


def build(b, lod, m, pieces):
    a = Mesh()
    steel = '#a7b6b6'
    base = '#85837a'
    # The rendered terrain rises from the east yard to the west doorway.
    a.box(-23.6,23.6,-7.44,7.44,-3.05,1.12,'concrete',base)
    a.extrude([(-7.44,1.1),(7.44,1.1),(7.44,2.66),(0,6.12),(-7.44,2.66)],
              -23.62,23.62,'metal_panel','#a39d8b')
    a.extrude([(-7.7,2.54),(0,6.11),(7.7,2.54),(7.7,2.7),(0,6.28),(-7.7,2.7)],
              -23.83,23.83,'roof_seam',steel)
    for side in (-1,1):
        y = side*7.51
        a.box(-23.73,23.73,y-.08,y+.08,2.44,2.59,'metal','#636961')
        for x in (-22.97,0,22.97):
            if not lod:
                a.tube((x,y,.91 if side>0 else -.18),(x,y,2.5),.06,slot='metal',color=steel)
        for j in range(11):
            x = -21+j*4.2
            a.box(x-.07,x+.07,y-.06,y+.06,1.07,2.43,'metal','#66665c')
    for c in (-3.22,3.22):
        a.box(23.56,23.73,c-2.31,c+2.31,-1.13,2.21,'metal_panel','#575b56')
        a.box(23.58,24.05,c-2.4,c+2.4,-1.72,-1.14,'concrete',base,'r')
        # Run the concrete apron down to the yard beyond each overhead door.
        apron = Mesh()
        apron.extrude([(-24.05,-1.14),(-25.65,-1.49),(-25.65,-1.72),(-24.05,-1.72)],
                      c-2.4,c+2.4,'concrete',base)
        a.add(apron, yaw=1.5707963267948966)
        for y in (c-2.37,c+2.37):
            a.box(23.57,23.84,y-.09,y+.09,-1.2,2.25,'metal',steel)
        if lod:
            continue
        for j in range(8):
            z = -1.10+j*.41
            a.box(23.72,23.77,c-2.26,c+2.26,z,z+.37,'metal_panel','#80867d')
        for y in (c-2.64,c+2.64):
            a.tube((24,y,-1.6),(24,y,-.31),.09,slot='metal',color='#c28e3b')
        a.box(23.59,23.96,c-.32,c+.32,2.6,2.78,'metal','#363733')
        a.box(23.79,23.93,c-.27,c+.27,2.55,2.61,'glass','#f0dabc')
        a.box(23.75,23.83,c-.22,c+.22,-.19,-.12,'metal','#2f3433')
    a.box(-23.69,-23.61,-.63,.63,1.34,3.52,'wood','#585448')
    if not lod:
        a.box(-23.81,-23.67,.41,.48,2.22,2.42,'metal',steel)
        a.box(-24.13,-23.59,-.76,.76,.84,1.33,'concrete',base)
        for end in (-1,1):
            for j in range(7):
                z = 3.58+j*.15
                a.box(end*23.6,end*23.76,-.86,.86,z,z+.095,'metal','#514e43')
    m.add(a,yaw=-.095)
