"""West nursery range. Surveyed curved house, neck and transverse headhouse.
North opening, pale ribbed skin and dark west bay from operator photo.
The 2025 dark roof takes precedence over the older oblique. See research.
"""
from mesh import Mesh
from math import atan2

NAME = 'wanczyk_west_range'
IDS = ['ma-110595_899766']


def build(b,lod,m,pieces):
    w=Mesh()
    white='#f7f7f4'
    trim='#c5c4b9'
    wood='#696455'
    roof='#636460'
    arc=[(-4.61,1.54),(-4.06,1.94),(-3.4,2.54),(-2.7,3.16),
         (-2.08,3.8),(-1.4,4.27),(-.6,4.55),(.05,4.63),
         (.7,4.52),(1.42,4.2),(2.1,3.76),(3.1,2.94),(4.61,1.97)]
    def hoop(y):
        return [(-4.61,y,-.58),*[(x,y,z-.009*y) for x,z in arc],(4.61,y,-.58)]
    front,back=hoop(-7.54),hoop(17.46)
    for j in range(len(front)-1):
        w.poly([front[j],front[j+1],back[j+1],back[j]],'roof_membrane',white)
    w.poly(front[::-1],'paint','#c5c4b5')
    w.poly(back+[(1.8,17.46,-.58),(1.8,17.46,2.87),(-1.8,17.46,2.87),(-1.8,17.46,-.58)],'paint','#b9b8aa')
    for s in (-1,1):
        x=s*1.8
        w.box(x-.1,x+.1,17.13,17.57,-.59,3,'wood',wood)
        w.box(0,x,17.02,17.16,-.48,2.9,'wood','#393b33')
        w.box(x*.94,x*.94+.065,17.15,17.21,-.48,2.84,'wood','#868471')
        w.box(s*4.56,s*4.68,-7.53,17.47,-.56,.24,'wood',wood)
        if not lod:
            for z in (.12,1.25,2.65):
                w.box(x-.12,x+.12,17.5,17.6,z,z+.07,'metal','#767a75')
    w.box(-1.86,1.86,17.07,17.58,2.86,3.02,'wood','#928876')
    w.box(-1.75,1.75,16.99,17.71,-.63,-.386,'concrete','#948f82')
    if not lod:
        for j in range(17):
            path=hoop(-7.49+j*1.557)
            for a,c in zip(path,path[1:]):
                w.tube(a,c,.034,n=5,slot='paint',color='#cbcdc6')
    # Narrow bridge leaves the re-entrant corners clear.
    w.box(-2.45,1.99,-8.76,-7.47,-.39,3.22,'wood',wood)
    w.extrude([(-8.75,3.16),(-7.5,3.48),(-7.5,3.6),(-8.75,3.28)],-2.46,2,'metal_panel',roof)
    # Asymmetric slopes with a shallow projecting centre gable above the south eave.
    for y,z in [(-17.26,3.11),(-8.54,2.91)]:
        w.extrude([(y,z),(-12.78,4.84),(-12.78,4.72),(y,z-.12)],-5.84,4.9,'roof_asphalt',roof)
        w.box(-5.86,4.92,y-.05,y+.05,z-.16,z+.02,'wood',trim)
    pivot=len(w.v)
    faces=len(w.f)
    w.extrude([(-17.11,-.31),(-8.66,-.31),(-8.66,2.98),(-12.78,4.76),(-17.11,3.12)],-5.69,-5.51,'clapboard','#908f83')
    w.box(-5.58,4.61,-8.81,-8.65,-.34,2.98,'clapboard','#888b7f')
    w.box(-5.63,4.69,-17.14,-16.94,-.32,3.09,'clapboard','#85877b')
    w.extrude([(-17.09,2.72),(-8.71,2.72),(-8.71,2.96),(-12.78,4.75),(-17.09,3.08)],4.48,4.69,'clapboard','#989a92')
    for y in (-16.975,-8.87):
        w.box(4.45,4.74,y-.15,y+.15,-.28,2.83,'wood',trim)
    w.box(3.56,3.71,-16.96,-8.8,-.24,2.78,'wood','#303632')
    w.box(3.57,4.65,-16.99,-8.81,2.67,2.79,'wood',wood)
    slab=len(w.v)
    w.box(3.54,4.84,-16.95,-8.83,-.4,.062,'concrete','#939086')
    # Edge 6 falls toward the junction with the hoop house.
    for k in range(slab,len(w.v)):
        u,v,h=w.v[k]
        if h>0:
            w.v[k]=(u,v,-.028-.009*(v+17))
    for j in range(5):
        y=-16.75+j*1.93
        w.box(3.67,3.77,y-.05,y+.05,-.18,2.69,'metal','#5c635b')
    w.box(3.72,3.83,-16.93,-8.82,2.32,2.43,'metal',trim)
    if not lod:
        for y in (-15.78,-13.85,-11.92,-9.99):
            for z in (.38,.84,1.3,1.76):
                w.box(3.71,3.752,y-.91,y+.91,z,z+.028,'metal','#51574f')
            w.box(3.725,3.81,y-.19,y+.19,.57,.63,'metal',trim)
    # Reflect the bay onto the west gable viewed across the beds.
    w.v[pivot:]=[(-1-x,y,z) for x,y,z in w.v[pivot:]]
    w.f[faces:]=[(ix[::-1],slot,col,smooth) for ix,slot,col,smooth in w.f[faces:]]
    # South apron roof. Posts sit in the narrow strip visible on the orthophoto.
    for s in (-1,1):
        x=4.3*s
        p=[(x,-17.12,3.1),(0,-17.12,3.81),(0,-15.22,3.81),(x,-15.22,3.1)]
        w.poly(p[::-s],'roof_asphalt','#575958')
    w.poly([(-4.3,-17.15,3.08),(4.3,-17.15,3.08),(0,-17.15,3.81)],'wood',wood)
    w.box(-5.45,4.12,-19.24,-17.05,2.77,2.9,'roof_seam','#807f75')
    for x in (-5.3,-2.21,.86,3.96):
        w.box(x-.078,x+.078,-19.18,-19.02,-.33,2.79,'wood','#80735e')
    if not lod:
        for j in range(20):
            x=-5.33+j*.49
            w.box(x-.035,x+.035,-19.32,-17.15,2.88,2.955,'wood','#948470')
    m.add(w,yaw=atan2(.56,9.22))
