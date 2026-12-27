"""Common foursquare. Tour p43 east and south, scan hip and ell.
North and west fenestration, stair finish and rear door inferred."""
from math import pi
from mesh import Mesh

NAME = 'common_hipped_vestibule'
IDS = ['ma-109571_899351']


def build(b,lod,m,pieces):
    a = Mesh()
    B = a.box
    siding, trim, roof = '#eeeade', '#fffdf3', '#777570'

    def house(x,X,y,Y,e):
        B(x,X,y,Y,-.55,.43,'stone','#938677')
        B(x,X,y,Y,.43,e,'clapboard',siding)
        for k in ((x,X) if x>2 else ([x] if x< -10 else [])):
            for j in (y,Y):
                B(k-.062,k+.062,j-.062,j+.062,.44,e-.018,'paint',trim)

    def hip(x,X,y,Y,e,u,v,V,z):
        p = [(x,y,e),(X,y,e),(X,Y,e),(x,Y,e)]
        l,r = (u,v,z),(u,V,z)
        for f in [(p[0],p[1],l),(p[1],p[2],r,l),(p[2],p[3],r),(p[3],p[0],l,r)]:
            a.poly(f,'roof_asphalt',roof)
        B(x,X,y,Y,e-.17,e,'paint',trim)

    house(2.06,10.27,-4.99,4.9,6.03)
    hip(1.83,11.12,-5.71,4.99,6.18,6.36,-1.86,-.3,9.68)
    house(.91,2.06,2.72,4.9,2.77)
    B(.79,2.12,2.61,5,2.77,2.95,'roof_asphalt',roof)
    # Low ell behind the two-storey block, clipped at the inside corner.
    house(-12.11,-2.06,-3.95,4.62,3.195)
    house(-2.06,2.06,-3.96,2.72,3.16)
    house(-.68,2.06,-5, -3.96,2.89)
    B(-.75,2.13,-5.17,-3.78,2.87,3.02,'roof_asphalt',roof)
    a.extrude([(-4.21,3.2),(-.38,5.66),(3.02,3.46),(3.02,3.21)],-12.105,2.052,'clapboard',siding)
    p = [(-4.26,3.12),(-.38,5.66),(2.92,3.47)]
    a.extrude(p+[(y,z+.15) for y,z in reversed(p)],-12.36,2.12,'roof_asphalt',roof)
    a.extrude([(2.74,3.41),(4.83,3.1),(4.83,3.27),(2.74,3.61)],-12.33,-2,'roof_asphalt',roof)
    B(-12.2,2.1,-4.23,-4.08,2.99,3.15,'paint',trim)
    B(-1.99,2.07,2.64,2.92,2.83,3.53,'clapboard',siding)

    def light(x,y,z,angle=pi/2,w=.92,h=1.68,blind=False):
        s = Mesh()
        u = w/2
        s.box(-u,u,-.075,.01,z,z+h,'wood',trim)
        s.box(.07-u,u-.07,-.09,-.07,z+.07,z+h-.07,'glass','#41474a')
        if not lod:
            for j in (-u,u-.065):
                s.box(j+.005,j+.06,-.16,-.071,z+.01,z+h-.01,'paint',trim)
            s.box(-u-.055,u+.055,-.213,0,z-.062,z,'paint',trim)
            s.box(-u-.044,u+.044,-.174,.01,z+h,z+h+.074,'wood',trim)
            s.box(-u+.06,u-.06,-.148,-.082,z+.49*h,z+.53*h,'paint',trim)
            if blind:
                s.box(-u+.073,u-.073,-.102,-.09,z+.55*h,z+h-.08,'paint','#aca999')
        a.add(s,(x,y,0),angle)

    for y in (-3.12,-.24,2.68):
        light(10.27,y,4.01,blind=y<0)
    light(10.27,-3.12,1.08)
    light(10.27,3.17,1.08)
    for z in (1.07,4.02):
        for x in (3.19,7.72):
            light(x,-4.99,z,0,blind=x<4)
        for x in (2.8,5.64,8.34):
            light(x,4.9,z,pi)
        if z>3:
            for y in (-3.47,3.45):
                light(2.06,y,z,-pi/2)
    for x in (-10.37,-7.15,-3.56):
        light(x,-3.95,1.09,0,.84,1.32)
    for x in (-10,-5.14):
        light(x,4.62,1.18,pi,.9,1.24)
    light(-12.11,2.25,1,-pi/2,.92,1.42)
    light(-12.11,-.4,3.62,-pi/2,.69,.92)
    B(-12.22,-12.1,-2.41,-1.24,.4,2.58,'paint',trim)
    B(-12.24,-12.21,-2.31,-1.34,.42,2.48,'wood','#72746b')
    B(-12.26,-12.23,-2.25,-1.4,1.53,2.38,'glass','#495456')
    for i in range(3):
        B(-13.06+i*.31,-12.75+i*.31+(.025 if i==2 else 0),-2.62,-1.03,-.44,(.125,.267,.41)[i],'stone','#8a857b')
    # East porch, glazed around three sides above the skirt.
    B(10.26,12.23,-2.42,2.14,-.51,.5,'brick','#865742')
    B(10.26,12.23,-2.42,2.14,.5,3.03,'clapboard',siding)
    hip(10.03,12.57,-2.7,2.43,3.16,10.44,-.49,.08,3.94)
    for y in (-1.47,1.23):
        light(12.23,y,1.35,pi/2,1.39,1.48)
    for y,angle in [(-2.42,0),(2.14,pi)]:
        for x in (10.81,11.72):
            light(x,y,1.34,angle,.89,1.48)
    B(12.22,12.38,-.75,.49,.49,2.84,'paint',trim)
    B(12.37,12.41,-.65,.39,.51,2.69,'wood','#a29d91')
    B(12.4,12.43,-.58,.32,1.31,2.62,'glass','#384044')
    B(12.42,12.46,-.6,.34,1.89,1.94,'paint',trim)
    B(12.407,12.53,-.58,-.53,1.37,1.62,'metal','#423d31')
    B(12.23,12.88,-.91,.65,-.52,.49,'concrete','#938b82')
    for i in range(3):
        B(12.88+i*.32,13.2+i*.32,-.91,.65,-.5,.33-i*.165,'stone','#898277')
    for y in (-.89,.63):
        for x,z in [(12.82,.48),(13.68,-.005)]:
            B(x-.026,x+.026,y-.026,y+.026,z,z+.93,'metal','#403d37')
        a.tube((12.82,y,1.39),(13.79,y,.86),.033,n=8,slot='metal',color='#403d37')
    if not lod:
        for y in (-1.47,1.23):
            B(12.32,12.368,y-.025,y+.025,1.43,2.75,'paint',trim)
        for y in (-.89,.63):
            for j in range(1,5):
                x = 12.82+.168*j
                B(x-.015,x+.015,y-.015,y+.015,.33-int((x-12.88)/.32)*.165,1.39-.092*j,'metal','#403d37')
        B(12.43,12.51,.18,.28,1.5,1.71,'metal','#746a51')
        B(10.255,10.68,2.3,3.05,4.12,4.5,'metal_panel','#979181')
        for j in range(5):
            B(10.67,10.7,2.35,3,4.14+j*.06,4.17+j*.06,'metal','#434946')
        for x in (2.23,10.02):
            a.tube((x,-5.09,-.19),(x,-5.09,6.04),.072,n=8,slot='metal',color=trim)
    m.add(a,yaw=.005)
