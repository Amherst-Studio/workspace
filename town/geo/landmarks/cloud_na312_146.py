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
    # East apron is 1.85 m below the median, west crown about 1 m above.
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
        a.box(23.56,23.73,c-2.31,c+2.31,-1.79,2.21,'metal_panel','#575b56')
        a.box(23.58,24.05,c-2.4,c+2.4,-2.02,-1.8,'concrete',base)
        for y in (c-2.37,c+2.37):
            a.box(23.57,23.84,y-.09,y+.09,-1.86,2.25,'metal',steel)
        if lod:
            continue
        for j in range(8):
            z = -1.73+j*.48
            a.box(23.72,23.77,c-2.26,c+2.26,z,z+.43,'metal_panel','#80867d')
        for y in (c-2.64,c+2.64):
            a.tube((24,y,-2.1),(24,y,-.73),.09,slot='metal',color='#c28e3b')
        a.box(23.59,23.96,c-.32,c+.32,2.6,2.78,'metal','#363733')
        a.box(23.79,23.93,c-.27,c+.27,2.55,2.61,'glass','#f0dabc')
        a.box(23.75,23.83,c-.22,c+.22,-.83,-.76,'metal','#2f3433')
    a.box(-23.69,-23.61,-.63,.63,1.14,3.32,'wood','#585448')
    if not lod:
        a.box(-23.81,-23.67,.41,.48,2.02,2.22,'metal',steel)
        a.box(-24.13,-23.59,-.76,.76,.89,1.13,'concrete',base)
        for end in (-1,1):
            for j in range(7):
                z = 3.58+j*.15
                a.box(end*23.6,end*23.76,-.86,.86,z,z+.095,'metal','#514e43')
    m.add(a,yaw=-.095)
