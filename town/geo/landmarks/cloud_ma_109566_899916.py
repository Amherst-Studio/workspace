"""West Street Greek Revival. Three ridge lines and stack from 2024 USGS.
East and south taken from Hadley Historical Commission March 2025 p17 right.
https://www.hadleyma.org/sites/g/files/vyhlif651/f/uploads/west_street_walking_tour_3-21-2025.pdf
Inferred sash divisions, porch depth and foundation. Hidden elevations left plain.
"""
from mesh import Mesh
from math import pi

NAME = 'west_flush_gable'
IDS = ['ma-109566_899916']


def build(b, lod, m, pieces):
    h = Mesh()
    white, casing = '#f0eee7', '#e6e4dc'
    # Detached roof profiles follow the two step-downs in the long ell.
    for a,c,s,n,y,peak,low,high,color in [
        (-18.08,-7.55,-1.92,4.68,.82,5.54,3.79,3.14,'#afb3af'),
        (-7.55,1.07,-2.93,4.68,.04,6.32,4.43,3.86,'#96968e'),
        (1.07,13.93,-6.21,4.68,-1.19,9.76,6.74,6.39,'#eff1ed')
    ]:
        h.box(a+.02,c-.02,s+.02,n-.02,-1.42,.47,'stone','#aaa59a')
        h.extrude([(s,.45),(n,.45),(n,high-.1),(y,peak-.1),(s,low-.1)],
                  a,c,'clapboard',white)
        for side,z in [(s,low),(n,high)]:
            e = side + (-.42 if side==s else .26)
            f = z+(e-side)*(z-peak)/(side-y)
            h.extrude([(e,f-.16),(y,peak-.16),(y,peak),(e,f)],a-.18,c+.325,'roof_seam',color)
            h.box(a-.2,c+.34,e-.05,e+.05,f-.22,f-.015,'wood',casing)
            h.extrude([(e,f-.21),(y,peak-.21),(y,peak-.04),(e,f-.04)],c+.32,c+.38,'wood',casing)
            for x in [a+.1,c-.1]:
                h.box(x-.09,x+.09,side-.055,side+.055,.43,z-.12,'wood',casing)
    h.box(7.94,8.93,-2.28,-.56,8.93,11.12,'brick','#995e46')
    h.box(7.85,9.02,-2.37,-.47,11.11,11.26,'stone','#625e59')
    # Narrow south return and the low covered side entrance
    h.box(1.10,6.57,-6.42,-6.18,-.34,6.41,'clapboard',white)
    h.box(6.57,10.36,-7.74,-6.15,3.18,3.43,'wood',casing)
    h.extrude([(-7.87,3.43),(-6.17,3.43),(-6.17,4.03),(-7.87,3.59)],6.45,10.48,'roof_seam','#eff1ed')
    h.box(6.58,10.35,-7.72,-6.17,-.4,.147,'stone','#999387')
    for x in [6.76,10.17]:
        h.box(x-.09,x+.09,-7.66,-7.48,-.32,3.2,'wood',casing)

    def light(x,y,z,angle,width=.86,height=1.69):
        w = width/2
        u = Mesh()
        u.box(-w-.073,w+.073,-.082,.02,-.085,height+.09,'wood',casing)
        u.box(-w,w,-.098,-.076,0,height,'glass','#899492')
        if not lod:
            for side in [-w,w]:
                u.box(side-.042,side+.042,-.178,-.068,-.02,height+.04,'wood',white)
            u.box(-w-.11,w+.11,-.213,-.062,-.07,.01,'wood',casing)
            u.box(-w-.08,w+.08,-.181,-.059,height-.01,height+.08,'wood',casing)
            for f in [1/6,2/6,.5,4/6,5/6]:
                t = .033 if f==.5 else .012
                u.box(-w+.01,w-.01,-.14,-.09,height*f-t,height*f+t,'wood',white)
            for a in [-w/3,w/3]:
                u.box(a-.012,a+.012,-.123,-.095,.01,height-.01,'wood',white)
        h.add(u,(x,y,z),angle)

    for y in [-4.97,-1.95,1.68]:
        light(13.93,y,3.89,pi/2)
        if y < 0:
            light(13.93,y,1.08,pi/2)
    for y in [-1.63,-.75]:
        light(13.93,y,7.08,pi/2,.68,1.21)
    for x in [2.65,5.41,8.52,12.14]:
        side = -6.42 if x<6.57 else -6.21
        light(x,side,3.89,0)
        if x != 8.52:
            light(x,side,1.08,0)
    # The walk terminates beneath this hood. Guide p17 shows a narrow
    # glazed strip beside the evergreen, with most of the entry occluded.
    h.box(7.84,9.22,-6.29,-6.18,.145,2.38,'wood',white)
    h.box(7.95,9.11,-6.315,-6.26,.148,2.273,'wood','#737877')
    h.box(7.98,8.23,-6.33,-6.30,.68,2.24,'glass','#687070')
    for x in [7.88,9.18]:
        h.box(x-.072,x+.072,-6.47,-6.25,.143,2.35,'wood',casing)
    h.box(7.78,9.28,-6.49,-6.24,2.32,2.42,'wood',casing)
    h.box(7.87,9.19,-6.51,-6.22,.14,.162,'stone','#a29c94')
    # Bearing shelf and solid flush tympanum back the raking moulds
    h.box(13.875,14.18,-2.28,-.10,8.35,8.438,'wood',casing)
    h.extrude([(-2.23,8.412),(-.15,8.412),(-1.19,8.74)],
              13.915,14.105,'wood',white)
    # Shallow pediment mould over the paired attic lights
    for side in [-1,1]:
        h.tube((14.11,-1.19,8.74),(14.11,-1.19+side*1.04,8.41),
               .058,n=6,slot='wood',color=casing)
    # Gable belt, wide corner boards, transom and paired pilasters
    h.box(13.91,14.16,-6.48,4.89,6.17,6.39,'wood',casing)
    h.box(13.92,14.22,-6.5,4.92,6.38,6.47,'wood',white)
    h.box(13.9,14.01,1.09,2.27,.28,2.39,'wood','#666d6b')
    h.box(13.91,14.02,1.04,2.32,2.4,2.72,'glass','#475353')
    for y in [.92,2.44]:
        h.box(13.92,14.18,y-.13,y+.13,.27,2.84,'wood',casing)
        h.box(13.91,14.23,y-.16,y+.16,.26,.54,'wood',white)
    for y in [.43,2.93]:
        h.box(13.9,14.22,y-.086,y+.086,1.9,2.19,'metal','#494742')
    h.box(13.9,14.31,.61,2.75,2.75,2.96,'wood',casing)
    h.box(13.86,14.92,.55,2.81,-.26,.28,'stone','#968e80')
    # Narrow vertical lights beside the storm door, horizontal divisions above
    for y in [1.055,2.305]:
        h.box(13.99,14.115,y-.044,y+.044,.67,2.35,'glass','#626968')
    if not lod:
        for y in [1.38,1.68,1.98]:
            h.box(14,14.037,y-.014,y+.014,2.395,2.73,'wood',casing)
        for z in [.47,1.32]:
            for y in [1.44,1.92]:
                h.box(14,14.043,y-.19,y+.19,z,z+.69,'wood','#596261')
    m.add(h,yaw=.0395)
