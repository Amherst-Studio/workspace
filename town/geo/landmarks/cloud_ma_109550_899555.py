"""Esselon Café. Ridge, stepped rear roof, tall false front and patio slope measured in 2024.
Found five panels, curved lamps, entry ramp, deep awning and red patio screens in the exterior gallery
https://restaurantguru.com/Esselon-Cafe-Northampton-Massachusetts
Inferred side bays, ramp profile and canopy framing. Invented service door, pipes and vents.
"""
from math import atan2, pi
from mesh import Mesh
from letters import sign

NAME = 'esselon_cafe'
IDS = ['ma-109550_899555']
CREAM, TRIM, IRON = '#ecdece', '#412927', '#28252a'
RED, HEM = '#9a3436', '#b82f2c'
GLASS, SILL = '#52616d', '#aca79f'


def build(b, lod, m, pieces):
    a = Mesh()
    box = a.box
    def rod(p,q,r=.032):
        a.tube(p,q,r,n=8,slot='metal',color=IRON)
    # Nested gables. Each roof skin, gable end and ceiling follows its measured section.
    def gable(section,front,rear):
        part=Mesh()
        part.extrude([(x,z-.16) for x,z in section]+[(x,2.46) for x,z in section[::-1]],
                     -front,-rear,'stucco',CREAM)
        part.extrude(section+[(x,z-.16) for x,z in section[::-1]],-front-.09,-rear+.13,
                     'roof_seam','#b7b6b0' if front>0 else '#9f9e9a')
        a.add(part,yaw=-pi/2)
    gable([(-6.33,3.81),(-5.12,3.88),(0,4.91),(3.16,3.97),(4.1,4.09)],9.45,-5.78)
    gable([(-3.31,3.12),(.1,3.99),(3.42,3.06)],-5.57,-13.45)
    # The rear wing starts behind the dogleg on the yard side.
    box(-3.22,3.32,-13.36,-5.42,-.55,2.46,'stucco','#c2aa8d')
    box(-6.33,3.33,-5.42,9.48,-.58,2.46,'stucco',CREAM)
    box(3.33,5.74,-3.94,-1.56,-.56,3.12,'stucco','#b59c82')
    box(3.33,4.08,-1.56,8.1,-.52,3.85,'stucco',CREAM)
    box(-6.33,-3.22,-5.78,-5.42,-.57,2.46,'stucco',CREAM)
    # North storefront. Each opening has its own set-back plane.
    def face(l,r,z,t):
        box(l,r,9.48,10.38,z,t,'stucco',CREAM,'lrf')
    landing=.414
    face(-6.33,3.1,-.57,landing)
    face(-6.33,3.1,2.86,6.29)
    for l,r in [(-6.33,-5.66),(-2.95,-2.28),(-.94,-.24),(2.45,3.1)]:
        face(l,r,landing,2.86)
    for x in (-6.33,3.1):
        a.poly([(x,9.48,-.57),(x,10.38,-.57),(x,10.38,6.29),(x,9.48,6.29)][::1 if x>0 else -1],'stucco',CREAM)
    box(-6.4,3.17,9.37,10.46,6.29,6.4,'metal',TRIM)
    box(-6.32,3.09,9.38,9.48,3.8,6.29,'stucco','#ad9279','b')
    # Scanned high west return, and short east return of the false front.
    box(-6.49,-6.28,7.24,9.48,3.68,6.3,'stucco',CREAM)
    box(-6.54,-6.23,7.21,9.37,6.3,6.42,'metal',TRIM)
    box(2.98,3.13,8.28,9.48,3.86,6.27,'stucco',CREAM)
    box(2.96,3.15,8.26,9.37,6.27,6.38,'metal',TRIM)
    # Side panel and return lamp above the ramp.
    box(3.1,3.15,9.51,10.25,4.9,5.96,'paint',TRIM)
    box(3.15,3.16,9.55,10.21,4.95,5.91,'paint','#d6c9ac')
    if not lod:
        rod((3.16,9.85,5.59),(3.68,9.85,5.98),.025)
        rod((3.68,9.85,5.98),(3.87,9.85,5.83),.025)
        a.lathe([(.16,5.72),(.04,5.84),(0,5.86)],12,(3.87,9.85),'metal',IRON)
    for l,r in [(-5.66,-2.95),(-2.28,-.94),(-.24,2.45)]:
        door=l==-2.28
        z=landing if door else .81
        if not door:
            face(l,r,landing,z)
        box(l,r,10.12,10.18,z,2.86,'glass',GLASS,'lrud')
        for u in [l,r] if door else [l,(l+r)/2,r]:
            box(u-.055,u+.055,10.1,10.42,z-.02,2.9,'wood',TRIM)
        for h in [z,2.79,2.58 if door else 2.42]:
            box(l+.055,r-.055,10.09,10.44,h,h+(.012 if door and h==z else .07),'wood',TRIM)
        if door:
            box(l+.06,r-.06,10.18,10.28,z+.012,.89,'wood','#77543c')
            for u in (l+.13,r-.13):
                box(u-.06,u+.06,10.18,10.29,.88,2.58,'wood','#855c40')
            if not lod:
                for h in (.89,2.43):
                    box(l+.19,r-.19,10.18,10.31,h,h+.11,'wood','#72503c')
                box(l+.25,l+.29,10.29,10.4,1.3,1.59,'metal',IRON)
                box(l+.12,l+.35,10.25,10.31,1.26,1.63,'metal','#9b886c')
                box(-1.83,-1.4,10.25,10.39,2.53,2.635,'metal',IRON)
        elif not lod:
            box(l-.08,r+.08,10.3,10.49,z-.08,z-.01,'stone',TRIM)
    if not lod:
        # The interior row of downlights sits under the soffit.
        for x in (-5.35,-3.52,-1.61,.3,2.13):
            a.tube((x,10.81,3.29),(x,10.81,3.33),.086,n=10,slot='lit_glass',color='#fff4df')
        box(-2.26,-.96,10.41,10.57,landing,landing+.012,'metal','#9c9482')
        box(-1.87,-1.3,10.2,10.26,2.32,2.41,'wood','#79523b')
    # Five framed panels and their individual projecting goosenecks.
    for j in range(5):
        x=-5.28+1.83*j
        box(x-.79,x+.79,10.38,10.43,4.9,5.96,'paint',TRIM)
        box(x-.74,x+.74,10.43,10.44,4.95,5.91,'glass','#6b95a2')
        if not lod:
            path=[(x,y,z) for y,z in ((10.44,5.6),(10.73,5.88),(10.99,6.08),(11.16,6.08),(11.28,5.96),(11.28,5.85))]
            for p,q in zip(path,path[1:]):
                rod(p,q,.023)
            a.lathe([(.18,5.74),(.17,5.78),(.055,5.87),(0,5.88)],12,(x,11.28),'metal',IRON)
            a.lathe([(0,5.73),(.18,5.74)],12,(x,11.28),'lit_glass','#edd5ad')
    # Hip corners of the projecting fabric hood, above the entrance landing.
    high=[(-6.33,9.4),(-6.33,10.38),(3.1,10.38),(3.1,9.4)]
    low=[(-7.36,8.2),(-7.36,12.05),(4.13,12.05),(4.13,8.2)]
    for j in range(3):
        panel=[(*low[j],3.57),(*high[j],4.52),(*high[j+1],4.52),(*low[j+1],3.57)]
        a.poly(panel,'paint',RED)
        a.poly([(x,y,z-.05) for x,y,z in panel[::-1]],'paint',HEM)
    box(-7.36,4.13,11.97,12.05,3.27,3.57,'paint',HEM)
    for x in (-7.36,4.05):
        box(x,x+.08,8.2,11.97,3.27,3.57,'paint',HEM)
    box(-6.35,3.12,10.38,11.97,3.32,3.42,'paint','#dfcfb0')
    if not lod:
        sign(a,'esselon cafe',4.14,10.16,3.32,.206,pi/2,.014,'paint','#f6e4c0','serif')
        sign(a,'esselon cafe',-1.61,12.06,3.315,.225,pi,.016,'paint','#f6e4c0','serif')
        for x in (-5.35,-3.52,-1.61,.3,2.13):
            box(x-.095,x+.095,11.25,11.44,3.3,3.32,'lit_glass','#f3e4be')
    # Four rises to the centre of the surveyed stair foot. Front is +Y.
    rise=(landing+.172)/4
    box(-2.44,-.78,10.38,11.96,-.42,landing,'concrete',SILL)
    for j in range(3):
        top=landing-(j+1)*rise
        y=11.96+j*.32
        box(-2.44,-.78,y,y+.32,-.4,top,'concrete',SILL,'f')
        if not lod:
            box(-2.46,-.76,y+.28,y+.325,top-.03,top+.005,'stone','#bfbbb2')

    # Blend from a level landing to the measured transverse fall, then
    # follow the pavement for another 390 mm. Each twisted bay is triangulated.
    stations=[(-.78,landing,landing),(5.86,-.050,-.134),(6.25,-.058,-.141)]
    def section(x,lo,hi):
        return [(x,10.48,lo),(x,11.96,hi)]
    for left,right in zip(stations,stations[1:]):
        p,q=section(*left)
        r,t=section(*right)
        a.poly([p,r,t],'concrete',SILL)
        a.poly([p,t,q],'concrete',SILL)
        for u,v in [(p,r),(t,q)]+([(r,t)] if right==stations[-1] else []):
            a.poly([(*u[:2],-.43),(*v[:2],-.43),v,u],'concrete',SILL)
    def deck(x,y):
        # Same diagonal as the walking surface.
        u=(x+.78)/6.64
        v=(y-10.48)/1.48
        return landing-(landing+.050)*u-.084*min(u,v)
    for y in (10.59,11.88):
        count=4 if lod else 6
        for j in range(count):
            x=-.73+6.54*j/(count-1)
            z=deck(x,y)
            rod((x,y,z-.04),(x,y,z+.95))
        bend=-.78+6.64*(y-10.48)/1.48
        for h in ((.95,) if lod else (.15,.53,.95)):
            for l,r in ((-.77,bend),(bend,5.84)):
                rod((l,y,deck(l,y)+h),(r,y,deck(r,y)+h))
    bottom=landing-3*rise
    for x in (-2.4,-.82):
        if x < -2:
            rod((x,10.36,landing+.92),(x,11.94,landing+.92))
        rod((x,11.94,landing+.92),(x,12.86,bottom+.92))
        rod((x,12.86,bottom-.04),(x,12.86,bottom+.92))
        rod((x,11.93,landing-.04),(x,11.93,landing+.92))
    # East dining enclosure with roll-down curtains on a low masonry plinth.
    roof=Mesh()
    roof.extrude([(4,4.22),(7.38,2.82),(7.38,2.71),(4,4.11)],-8.16,4.02,'paint','#6a5043')
    a.add(roof,yaw=-pi/2)
    box(4.08,7.19,-1.56,8.1,-.52,.32,'brick','#876052')
    for j in range(5):
        y=-1.56+j*1.932
        box(7.06,7.19,y,y+1.932,.32,1.26,'paint',HEM,'fb')
        box(7.07,7.15,y,y+1.932,1.26,2.62,'glass','#3f3c3c','fb')
        box(7.04,7.22,y-.05,y+.05,.26,2.88,'metal_panel',RED)
    box(7.04,7.22,8.05,8.15,.26,2.88,'metal_panel',RED)
    box(7.18,7.34,-1.6,8.15,2.61,2.79,'paint',HEM)
    box(5.74,5.84,-3.94,-1.56,-.49,3.32,'paint',HEM)
    box(4.08,5.74,-3.94,-1.56,3.12,3.39,'paint',HEM)
    for y in (-1.56,8.02):
        box(4.08,7.06,y,y+.08,.32,2.73,'paint',HEM)
        cap=Mesh()
        cap.extrude([(4.08,2.73),(4.08,4.06),(7.17,2.8),(7.17,2.73)],-y-.08,-y,'paint',HEM)
        a.add(cap,yaw=-pi/2)
    # Four small roof penetrations and a larger rear exhaust hood.
    box(-.92,.48,-11.4,-10.2,3.65,4.78,'metal_panel','#94928a')
    box(-1.03,.59,-11.5,-10.1,4.78,5.07,'metal','#c4c5bd')
    for x,y,z,t,r in [(-1.2,5.43,4.54,5.53,.13),(-.91,-1.3,4.61,5.38,.1),
                       (-.3,-4.38,4.66,5.76,.23),(-2.06,-9.7,3.22,4.56,.19)]:
        a.tube((x,y,z),(x,y,t-.12),r,n=8,slot='metal',color='#9c9c94')
        a.tube((x,y,t-.12),(x,y,t),r+.06,n=8,slot='metal',color='#696862')
    if not lod:
        for j in range(5):
            box(-.85,.4,-11.45,-11.4,4.12+j*.12,4.19+j*.12,'metal',IRON)
        for j in range(1,5):
            y=-1.56+j*1.932
            box(7.2,7.235,y-.025,y+.025,.38,2.61,'paint',HEM)
        for x in (-2.38,-.84):
            box(x-.07,x+.07,11.8,11.96,landing,landing+.07,'metal',IRON)
        # Seam binding and end brackets on the entrance canvas.
        for x in [-6.2,-4.35,-2.53,-.70,1.13,2.97]:
            rod((x,10.38,4.53),(x,12.05,3.58),.009)
        for x in (-6.24,3.04):
            rod((x,10.38,2.93),(x,11.81,3.37))
        box(-7.37,4.14,12.05,12.08,3.55,3.58,'paint','#be8076')
    # Yard and service alley
    box(-1.82,-.77,-13.41,-13.36,-.12,1.99,'metal_panel','#6e6054')
    box(-2,-.62,-13.7,-13.36,-.51,-.12,'concrete',SILL)
    if not lod:
        for x in (-1.84,-.77):
            box(x-.04,x+.04,-13.46,-13.34,-.13,2.05,'metal',TRIM)
        box(-1.84,-.77,-13.44,-13.32,1.99,2.05,'metal',TRIM,'u')
        for x in (-3.06,3.04):
            box(x,x+.11,-13.52,-13.34,-.39,3.02,'metal','#756958')
        for h in range(7):
            box(.8,1.69,-13.46,-13.34,1.41+h*.09,1.46+h*.09,'metal',TRIM)
        box(-1.81,-.8,-13.59,-13.34,2.14,2.27,'metal',IRON)
        box(-1.04,-.94,-13.52,-13.4,.84,.94,'metal',IRON)
        for y in (-4.9,7.83):
            box(-6.5,-6.32,y,y+.13,-.42,3.74,'metal',TRIM)
        box(-6.45,-6.32,-2.4,-1.8,.86,1.68,'metal','#736d62')
    m.add(a,yaw=atan2(1.54,15.73))
