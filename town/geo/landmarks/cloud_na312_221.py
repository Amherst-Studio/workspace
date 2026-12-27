"""Pond-side works. Four scan profiles plus a north lean-to.
Light sheet roofs from above. Inferred loading openings and wall colours."""
from mesh import Mesh

NAME = 'whately_pond_works'
IDS = ['na312-221']


def build(b, lod, m, pieces):
    shop = Mesh()
    box = shop.box
    oxide, lintel = '#766859', '#454847'

    def span(left,right,south,north,ridge,top,slope,colour):
        low=top-slope*(ridge-south)
        high=top-slope*(north-ridge)
        shop.extrude([(south,-.67),(north,-.67),(north,high-.12),
                      (ridge,top-.12),(south,low-.12)],left,right,'metal_panel',oxide)
        shop.extrude([(south-.32,low-.35),(ridge,top-.16),(north+.27,high-.31),
                      (north+.27,high-.15),(ridge,top),(south-.32,low-.19)],
                     left-.17,right+.15,'roof_seam',colour)
        box(left-.2,right+.17,ridge-.13,ridge+.13,top-.05,top+.06,'metal','#737972')

    span(-24.64,-18.91,-4.31,4.21,-.72,5.64,.49,'#818684')
    span(-19.31,-.94,-11.17,2.416,-5.04,7.83,.51,'#b7bcb2')
    span(-.943,17.69,-3.807,6.58,.5,7.55,.59,'#959c93')
    span(17.68,24.56,-3.806,6.60,.26,8.54,.59,'#a6a99c')
    shop.extrude([(6.56,-.44),(11.1,-.44),(11.1,2.66),(6.56,3.88)],
                 -.68,5.77,'metal_panel','#898473')
    shop.extrude([(6.4,3.87),(11.37,2.56),(11.37,2.72),(6.4,4.03)],
                 -.87,5.95,'roof_seam','#676f6d')
    for x,y,w,h in [(-15,-11.17,4,4),(-7,-11.17,4,4),(3,-3.807,4.6,4.2),
                    (11,-3.807,4.6,4.2),(21,-3.806,5,5)]:
        l,r=x-w/2,x+w/2
        box(l-.15,r+.15,y-.09,y+.03,-.26,h+.13,'metal',lintel)
        box(l,r,y-.15,y-.08,-.12,h,'metal_panel','#aba792')
        if not lod:
            for j in range(1,9):
                box(l+.025,r-.025,y-.19,y-.13,j*h/9,j*h/9+.04,'metal','#787665')
            for u in (-1.35,-.45,.45,1.35):
                box(x+u-.35,x+u+.35,y-.21,y-.12,2.25,2.62,'glass','#394345')
            box(x-.43,x+.43,y-.31,y-.05,h+.16,h+.29,'metal','#ded5ba')
    box(-24.76,-24.62,-2.4,.96,-.33,3.51,'wood',lintel)
    box(-24.81,-24.74,-2.27,.83,-.21,3.38,'board_batten','#938777')
    if not lod:
        for x in (-17,-14,-11,-8,-5):
            box(x,x+1.48,2.39,2.51,1.79,3.05,'metal',lintel)
            box(x+.1,x+1.38,2.49,2.54,1.9,2.94,'glass','#3b4b4b')
        for y in (-2,1,4):
            box(24.54,24.66,y,y+1.44,2.36,3.76,'metal',lintel)
            box(24.63,24.7,y+.1,y+1.34,2.47,3.65,'glass','#37484a')
        box(.61,1.93,11.08,11.21,-.27,2.23,'metal',lintel)
        box(.71,1.83,11.19,11.27,-.14,2.13,'paint','#696959')
    m.add(shop,yaw=-.0548469)
