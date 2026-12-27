"""West Street ranch. Local +x faces the common, +y follows the long ridge."""
from math import pi
from mesh import Mesh

NAME = 'cloud_ma_109556_899839'
IDS = ['ma-109556_899839']


def build(b, lod, m, pieces):
    house = Mesh()
    cream, trim, roof = '#f4e3dd', '#d6d1cb', '#c7b19c'
    wine, pane = '#430808', '#48545a'
    box = house.box
    for east, south, north in [(5.25,-8.4,4.11),(3.74,4.11,8.94)]:
        box(-4.88,east,south,north,-.48,.39,'concrete','#958e82')
        box(-4.88,east,south,north,.39,2.91,'clapboard',cream)
        box(east,east+.08,south+.13,north-.13,.38,.47,'paint',trim)
        for y in (south,north-.13):
            box(east,east+.06,y,y+.13,.43,2.95,'paint',trim)

    spine = Mesh()
    # Profile ordinate is minus east after the quarter turn.
    spine.extrude([(-5.25,2.9),(-5.25,2.935),(.15,5.015),(4.88,3.065),(4.88,2.9)],-8.4,4.11,'clapboard',cream)
    spine.extrude([(-3.74,2.9),(-3.74,3.515),(.15,5.015),(4.88,3.065),(4.88,2.9)],4.11,8.94,'clapboard',cream)
    for x,h,start,end in [(-5.62,2.88,-8.72,-4.06),(-5.62,2.88,3.43,9.25),(5.33,2.95,-8.72,9.25)]:
        spine.extrude([(x,h),(.15,5.1),(.15,4.98),(x,h-.12)],start,end,'roof_asphalt',roof)
        outer = x + (.055 if x > 0 else -.055)
        spine.extrude([(x,h-.19),(outer,h-.19),(outer,h-.02),(x,h-.02)],start-.01,end+.01,'paint',trim)
    spine.extrude([(-5.23,3.03),(.15,5.10),(.15,4.98),(-5.23,2.91)],-4.06,3.43,"roof_asphalt",roof)
    house.add(spine,yaw=pi/2)
    box(5.24,5.47,-4.1,3.47,.37,2.87,'clapboard',cream)
    box(5.23,5.47,-4.1,3.47,-.43,.37,'concrete','#958e82')
    house.extrude([(-4.1,2.87),(-4.1,3.21),(-.34,4.885),(3.47,3.21),(3.47,2.87)],.1,5.47,'clapboard',cream)
    for y in (-4.49,3.86):
        p=[(y,3.14),(-.34,4.98),(-.34,4.85),(y,3.01)]
        house.extrude(p,.07,5.84,'roof_asphalt',roof)
        house.extrude(p,5.84,5.89,'paint',trim)
    box(1.7,2.54,2.57,3.34,3.6,5.57,'brick','#985b48')
    box(1.64,2.6,2.51,3.4,5.54,5.65,'concrete','#847267')

    def sash(x,y,w,base=1.32,h=1.35,shutters=False,wide=False):
        a,c=y-w/2,y+w/2
        box(x,x+.09,a-.095,c+.095,base-.09,base+h+.1,'paint',trim)
        box(x+.09,x+.105,a,c,base,base+h,'glass',pane)
        if shutters:
            for j in (a-.54,c+.16):
                box(x,x+.09,j,j+.38,base-.08,base+h+.08,'wood',wine)
                if not lod:
                    for k in range(17):
                        z=base+k*.085
                        box(x+.09,x+.107,j+.04,j+.34,z,z+.025,'paint','#4e1110')
        if lod:
            return
        box(x+.08,x+.185,a-.14,c+.14,base-.13,base-.065,'paint',trim)
        box(x+.105,x+.14,a,c,base+h*.49,base+h*.52,'paint',trim)
        for j in ([a,c,a+.58,c-.58] if wide else [a,c]):
            box(x+.105,x+.17,j-.04,j+.04,base,base+h,'paint',trim)
        if wide:
            box(x+.106,x+.11,a+.63,c-.63,base+.77,base+h,'glass','#829293')

    sash(5.47,-.34,3.17,1.28,1.44,True,True)
    for y in (-7.57,-4.93):
        sash(5.25,y,1.08)
    sash(3.74,6.78,.92,shutters=True)
    box(5.47,5.52,-.53,-.15,4.25,4.5,'metal','#7b756e')
    if not lod:
        for j in range(4):
            box(5.52,5.56,-.53,-.15,4.25+j*.06,4.28+j*.06,'paint',trim)
    # Entry in the sheltered return. Three rises to the sill.
    box(3.74,3.82,4.26,5.42,.46,2.62,'paint',trim)
    box(3.82,3.84,4.36,5.32,.46,2.52,'wood',wine)
    box(3.84,3.88,4.46,5.22,1.52,2.4,'glass',pane)
    for j,z in enumerate((.46,.30,.14)):
        box(3.73,4.77+.32*j,4.14,5.56,z-.16 if j<2 else -.28,z,'concrete','#ada79d')
    if not lod:
        for y in (4.45,4.86):
            box(3.845,3.87,y,y+.33,.62,1.36,'wood','#683b34')
        house.tube((3.84,5.2,1.38),(3.96,5.2,1.38),.044,color='#bb9c61')
        box(3.74,3.99,4.73,4.94,2.63,2.82,'lit_glass','#efdbac')
        for y in (-8.38,8.81):
            box(-4.95,-4.87,y,y+.1,.08,2.93,'metal',trim)
    # Inferred rear and end openings.
    rear=Mesh()
    for y in (-6.9,-3.7,.4,2.1,6.9):
        rear.box(-5,-4.87,y-.66,y+.66,1.32,2.78,'paint',trim)
        rear.box(-5.01,-5,y-.57,y+.57,1.42,2.69,'glass',pane)
        rear.box(-5.05,-5.01,y-.6,y+.6,2,2.06,'paint',trim)
        if not lod:
            rear.box(-5.19,-4.91,y-.74,y+.74,1.255,1.32,'wood',trim)
            rear.box(-5.13,-5,y-.7,y+.7,2.72,2.81,'wood',trim)
            for j in (y-.65,y+.57):
                rear.box(-5.11,-5,j,j+.08,1.32,2.72,'wood',trim)
            for z0,z1 in ((1.42,2),(2.06,2.69)):
                rear.box(-5.04,-5.01,y-.017,y+.017,z0,z1,'paint',trim)
    house.add(rear)
    for y in (-8.4,8.94):
        dy=.09 if y>0 else -.09
        for x in (-2.73,1.6):
            box(x-.64,x+.64,y,y+dy,1.28,2.7,'paint',trim)
            box(x-.54,x+.54,y+dy,y+1.2*dy,1.38,2.6,'glass',pane)
    m.add(house,yaw=.042)
