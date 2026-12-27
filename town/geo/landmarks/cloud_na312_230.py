"""South greenhouse. Five laser sections resolve the thin gabled envelope.
Aerial supports the pale cover. Frame spacing, vents and end doors inferred."""
from mesh import Mesh

NAME = 'whately_south_glasshouse'
IDS = ['na312-230']


def build(b, lod, m, pieces):
    house=Mesh()
    box=house.box
    steel,light,dark='#8b9189','#b7bab1','#566259'
    house.extrude([(-4.9,-.48),(4.9,-.48),(4.9,1.94),(0,4.49),(-4.9,1.94)],
                  -18.5,18.5,'glass','#929e92')
    house.extrude([(-4.96,1.92),(0,4.47),(4.96,1.92),(4.96,2.03),
                   (0,4.58),(-4.96,2.03)],-18.61,18.61,'glass',light)
    box(-18.66,18.66,-.09,.09,4.55,4.64,'metal',steel)
    for s in (-1,1):
        x=18.5*s
        y=4.9*s
        box(-18.56,18.56,y-.08,y+.08,-.56,.34,'concrete','#898880')
        box(-18.67,18.67,y-.11,y+.11,1.89,2.05,'metal',steel)
        box(x-.06*s,x+.09*s,-1.52,1.52,-.18,2.75,'metal',dark)
        for v in (-1.43,.04):
            box(x+.08*s,x+.17*s,v,v+1.39,-.08,2.63,'glass','#697972')
            if not lod:
                for h in (.16,.91,2.48):
                    box(x+.15*s,x+.21*s,v+.02,v+1.37,h,h+.09,'metal',light)
                box(x+.16*s,x+.25*s,v+.61,v+.7,.99,1.31,'metal',dark)
        box(x-.04*s,x+.12*s,-.87,.87,3.02,3.77,'metal',dark)
        for k in range(5):
            box(x+.1*s,x+.19*s,-.82,.82,3.07+k*.135,3.13+k*.135,'metal',steel)
        for j in range(0,21,4 if lod else 1):
            u=-18.5+j*1.85
            box(u-.04,u+.04,y-.09,y+.09,.33,1.91,'metal',steel)
            house.tube((u,0,4.6),(u,y,2.08),.056,n=5,slot='metal',color=steel)
        if not lod:
            for v in (-4,-3,-2,2,3,4):
                box(x-.05*s,x+.08*s,v-.04,v+.04,-.32,4.5-abs(v)*.51,'metal',steel)
            box(-18.55,18.55,y-.08,y+.08,1.09,1.15,'metal',steel)
    m.add(house,yaw=.016215)
