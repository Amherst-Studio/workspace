"""West-facing red brick ranch, inset open porch and offset north wing."""
from mesh import Mesh
NAME='cloud_toa_9092'
IDS=['toa-9092']

def build(b,lod,m,pieces):
    a=Mesh()
    white='#e8e6de'
    siding='#dbdcd6'
    roof='#554f4c'
    brick='#592d23'
    def box(x,X,y,Y,z,Z,c=white,s='paint'):
        a.box(x,X,y,Y,z,Z,s,c)
    def room(x,X,y,Y,h):
        box(x,X,y,Y,-1.1,-.09,'#847e75','concrete')
        box(x,X,y,Y,-.09,h,siding,'clapboard')
    def plane(x,X,y,Y,z,Z):
        q=[(x,y,z),(X,y,Z),(X,Y,Z),(x,Y,z)]
        p=[(u,v,w-.12) for u,v,w in q]
        a.poly(q,'roof_asphalt',roof)
        a.poly(p[::-1],'paint',white)
        for j in range(4):
            a.poly([p[j-1],p[j],q[j],q[j-1]],'paint',white)
    def gable(y,x,r,X,z,h,Z,base,sign):
        q=[(x,y,base),(X,y,base),(X,y,Z),(r,y,h),(x,y,z)]
        a.poly(q if sign<0 else q[::-1],'clapboard',siding)
    room(-5.95,2.45,-9.69,-1.92,2.22)
    room(-5.92,5.01,-1.92,5.03,2.21)
    plane(-6.26,-1.64,-10,5.27,2.23,4.61)
    plane(-1.64,2.76,-10,-1.92,4.61,2.24)
    plane(-1.64,5.3,-1.92,5.26,4.61,2.63)
    gable(-9.69,-5.95,-1.64,2.45,2.27,4.49,2.287,2.22,-1)
    gable(5.03,-5.92,-1.64,5.01,2.285,4.49,2.59,2.21,1)
    a.poly([(-1.64,-1.92,4.49),(2.45,-1.92,2.287),(2.45,-1.92,2.21),(5.01,-1.92,2.21),(5.01,-1.92,2.59)],'clapboard',siding)
    box(2.36,2.45,-9.68,-1.93,2.22,2.29,siding)
    box(4.91,5.01,-1.91,.84,2.21,2.59,siding)
    box(-5.92,-5.84,1.28,5.02,2.21,2.285,siding)
    box(-5.95,-5.86,-9.68,-6.01,2.22,2.27,siding)
    # Lower north return, ridge displaced to west. Cross gable to east.
    room(-2.55,5.37,5.03,8.74,2.33)
    plane(-2.76,-.64,4.97,9,2.53,3.84)
    plane(-.64,5.6,4.97,9,3.84,2.5)
    gable(8.74,-2.55,-.64,5.37,2.54,3.72,2.43,2.33,1)
    box(-2.55,-2.48,5.04,8.73,2.33,2.54,siding)
    box(5.29,5.37,6.18,8.73,2.33,2.43,siding)
    room(5.01,9.37,.84,5.03,2.38)
    room(5.37,9.37,5.03,6.18,2.38)
    a.extrude([(.84,2.38),(6.18,2.38),(3.48,3.99)],5.01,9.37,'clapboard',siding)
    a.extrude([(.58,2.22),(3.48,3.99),(6.44,2.22),(6.44,2.38),(3.48,4.15),(.58,2.38)],-.34,9.65,'roof_asphalt',roof)
    box(-2.03,-1.28,-.71,.42,4,5.41,'#907365','brick')
    box(-2.1,-1.21,-.78,.49,5.41,5.53,'#a19a8f','stone')
    # Porch follows edge 14, open to grade
    box(-5.99,-5.91,-6.01,1.28,-.09,2.28,brick,'brick')
    box(-7.13,-5.97,-6.01,1.28,-.5,-.045,'#9a958c','concrete')
    plane(-7.39,-4.81,-6.24,1.51,2.34,3.04)
    box(-7.23,-7.07,-6.15,1.41,2.12,2.27)
    for y in [-5.91,1.14]:
        if lod:
            box(-7.19,-7.105,y-.12,y+.12,-.09,2.15)
            continue
        for j in [y-.105,y+.105]:
            box(-7.19,-7.105,j-.024,j+.024,-.09,2.15)
        for k in range(1,8):
            box(-7.17,-7.12,y-.1,y+.1,k*.26,k*.26+.035)
    def sash(x,y,w,z,h):
        l,r=y-w/2,y+w/2
        box(x-.04,x,l,r,z,z+h,'#34393a','glass')
        for u in [l,r]:
            box(x-.1,x+.01,u-.036,u+.036,z-.04,z+h+.04)
        for v in ([z,z+h] if lod else [z,z+h*.5,z+h]):
            box(x-.09,x-.03,l,r,v-.03,v+.03)
        box(x-.16,x-.02,l-.07,r+.07,z-.08,z)
    sash(-5.92,3.39,.87,.58,1.28)
    sash(-5.95,-6.86,.91,.56,1.27)
    for y in [.25,-3.02,-4.17]:
        sash(-5.99,y,.86,.81,1.19)
        for j in [-1,1]:
            if (y==-3.02 and j<0) or (y==-4.17 and j>0): continue
            box(-6.08,-6,y+j*.66-.15,y+j*.66+.15,.79,2.03,'#302f2c')
    if not lod:
        for k in range(14):
            z=.06+k*.15
            box(-5.942,-5.915,1.32,5.02,z,z+.017,'#babbb4')
        for k in range(22):
            z=.01+k*.095
            box(-6.002,-5.985,-5.99,1.26,z,z+.008,'#724538')
    m.add(a,yaw=.27)
