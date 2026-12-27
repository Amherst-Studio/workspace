"""Long barn beside hoop houses. Surveyed gable, invented service bays and end shutters."""
from mesh import Mesh

NAME = 'sunderland_north_barn'
IDS = ['na312-063']


def build(b, lod, m, pieces):
    barn = Mesh()
    wall, rail = '#77695b', '#524b42'
    # Roof runs from the southwestern yard to the north turning area.
    barn.extrude([(-5.08,5.03),(-.08,8.18),(5.08,4.98),(5.08,4.85),
                  (-.08,8.05),(-5.08,4.9)], -23.25,23.25,'roof_seam','#879aa0')
    barn.box(-23.28,23.28,-.18,.02,8.10,8.22,'metal','#9daaaa')
    for end in (-1,1):
        g = Mesh()
        g.poly([(-4.8,-23,5.07),(4.8,-23,5.07),(.08*end,-23,8.13)],'wood',wall)
        g.box(-4.78,4.78,-23,-22.86,4.5,5.07,'board_batten',wall)
        for x in (-4.78,2.05):
            g.box(x,x+2.73,-23,-22.85,-1.2,4.5,'board_batten',wall)
        g.box(-2.1,2.1,-22.84,-22.7,-1.24,4.55,'wood','#534841')
        g.box(-4.44,4.44,-23.16,-22.96,4.54,4.69,'metal','#424447')
        if not lod:
            for x in (-2.12,-.06,2):
                g.box(x,x+.12,-23.07,-22.83,0,4.48,'wood',rail)
            for x in (-1.96,.09):
                for z in (.16,2.2,4.18):
                    g.box(x,x+1.88,-22.945,-22.83,z,z+.14,'wood','#928779')
            g.box(-.62,.62,-23.05,-22.98,5.42,6.39,'metal','#353434')
            for i in range(6):
                z=5.48+i*.15
                g.box(-.59,.59,-23.13,-23.04,z,z+.07,'wood','#998a76')
        barn.add(g,yaw=end*1.57079633)
    # West wall uninterrupted. Two sliding panels on equipment side.
    barn.box(-22.98,22.98,4.62,4.8,-1.25,5.08,'board_batten',wall)
    for a,c in [(-22.98,-15),(-11,7),(11,22.98)]:
        barn.box(a,c,-4.8,-4.62,-1.25,5.12,'board_batten',wall)
    for x in (-13,9):
        barn.box(x-2,x+2,-4.8,-4.62,3.85,5.12,'board_batten',wall)
        barn.box(x-2.06,x+2.06,-4.61,-4.45,-1.22,3.89,'metal_panel','#585854')
        barn.box(x-2.22,x+6.18,-4.98,-4.77,3.96,4.11,'metal',rail)
        for dx in (-2.07,1.93):
            barn.box(x+dx,x+dx+.14,-4.88,-4.6,0,3.94,'wood',rail)
        if not lod:
            barn.box(x-1.78,x-1.68,-4.74,-4.6,1,1.46,'metal','#bbb6aa')
    for s in (-1,1):
        barn.box(-23.21,23.21,4.76*s,5.09*s,4.83,5.01,'metal','#606a68')
        if not lod:
            for j in range(46):
                x=-22.75+j
                if s < 0 and (-15<x<-11 or 7<x<11):
                    continue
                barn.box(x,x+.23,4.79*s,4.855*s,.32,4.74,'wood',
                         ('#675b4e','#8d806e','#7d7262')[j%3])
            for x in (-22.82,22.82):
                barn.tube((x,s*4.95,.22),(x,s*4.95,4.93),.077,slot='metal',color='#777f7b')
    m.add(barn,yaw=1.229358)
