"""Farmhouse. Survey section defines the break over the enclosed east porch.
Town photograph from SE shows pale shingles, narrow upper sash, masonry stack,
screen entrance and stair. West, north and obscured openings are inferred.
"""
from mesh import Mesh
from math import radians

NAME = 'cloud_toa_16672'
IDS = ['toa-16672']
WHITE, WALL, GLASS = '#eeeae1', '#e8e7e3', '#354442'
TIN, DARK = '#fffbf2', '#535658'


def build(b, lod, m, pieces):
    h = Mesh()
    def box(a,b,c,d,e,f,col=WHITE,slot='paint'):
        h.box(a,b,c,d,e,f,slot,col)

    # transverse profile in x,z, extruded along the local north axis
    def run(section, south, north, colour, slot):
        t = Mesh()
        t.extrude([(-x,z) for x,z in section],south,north,slot,colour)
        h.add(t,yaw=radians(90))

    def roof(points,s,n,col,mat):
        for (a,z),(b,w) in zip(points,points[1:]):
            def strip(y,Y,d,C,S):
                run([(a,z),(b,w),(b,w+d),(a,z+d)],y,Y,C,S)
            strip(s+.065,n-.065,-.115,col,mat)
            for y in (s,n-.065):
                strip(y,y+.065,-.17,WHITE,'paint')
            if not lod and mat=='roof_seam':
                for k in range(1,20):
                    y=s+(n-s)*k/20
                    strip(y,y+.022,.026,'#dedad2','metal')
        for x,z in (points[0],points[-1]):
            box(x-.044,x+.044,s+.069,n-.069,z-.18,z-.016)

    box(-3.79,3.79,-9.19,9.18,-.85,.48,'#787773','block')
    box(-3.79,3.79,-3.29,6.49,.48,4.76,WALL,'wall_shingle')
    run([(-3.79,4.76),(-3.79,4.83),(.07,7.98),(3.79,4.94),(3.79,4.76)],-3.29,6.49,WALL,'wall_shingle')
    roof([(-4.16,4.64),(.07,8.10),(4.16,4.76)],-3.57,6.81,TIN,'roof_seam')
    run([(-3.79,.48),(-3.79,3.48),(-1.04,5.32),(1.65,3.53),(3.79,3.07),(3.79,.48)],-9.19,-3.29,WALL,'wall_shingle')
    roof([(-4.1,3.4),(-1.04,5.44),(1.65,3.65),(4.1,3.12)],-9.49,-3.28,DARK,'roof_asphalt')
    h.extrude([(6.49,.48),(9.18,.48),(9.18,2.99),(6.49,3.65)],-3.79,3.79,'wall_shingle',WALL)
    h.extrude([(6.49,3.63),(9.46,2.90),(9.46,3.04),(6.49,3.77)],-4.06,4.06,'roof_asphalt',DARK)
    box(-.56,.17,1.45,2.16,7.46,9.57,'#ad7766','brick')
    box(-.62,.23,1.39,2.22,9.47,9.68,'#be8777','brick')

    def sash(x,y,angle,width,lo,hi,door=False):
        t=Mesh()
        def part(a,b,c,d,z,Z,C=WHITE,S='paint'):
            t.box(a,b,c,d,z,Z,S,C)
        r=width/2
        part(-r,r,-.042,.012,lo,hi,GLASS,'glass')
        for a in (-r-.072,r):
            part(a,a+.072,-.136,.013,lo,hi+.075)
        part(-r,r,-.13,.01,hi,hi+.075)
        if door or not lod: part(-r-.09,r+.09,-.178,.01,lo-.065,lo)
        mid=(lo+hi)/2
        if not lod: part(-r+.002,r-.002,-.09,-.035,mid-.026,mid+.026)
        if not lod:
            part(-.014,.014,-.076,-.04,lo+.39 if door else lo,hi)
            for z in ((lo+mid)/2,(hi+mid)/2):
                part(-r,r,-.072,-.04,z-.013,z+.013)
            if door:
                part(-r+.008,r-.008,-.079,-.04,lo+.01,lo+.39,'#646863')
                part(r-.11,r-.074,-.17,-.07,lo+.89,lo+1.11,'#554734','metal')
        h.add(t,(x,y,0),radians(angle))

    sash(1.95,-9.19,0,1,.55,2.66,True)
    sash(3.04,-9.19,0,.71,1.04,2.64)
    for x in (-2.62,-.52):
        sash(x,-9.19,0,.85,1.17,2.65)
    sash(-1,-9.19,0,.72,3.46,4.43)
    sash(2.23,-3.29,0,.64,4.45,5.65)
    for y in (-8.3,-7.04,-5.78,-4.52,7.33,8.55):
        sash(3.79,y,90,.89,1.06,2.63)
    for y in (-1.65,1.72,4.84):
        sash(3.79,y,90,.81,1.25,2.84)
    sash(3.79,4.55,90,.54,3.25,4.55)
    for y in (-7.5,-4.88,-1.88,1.25,4.83,7.9):
        sash(-3.79,y,-90,.84,1.19,2.68)
    for x in (-2.63,-1.37,1.37,2.63):
        sash(x,9.18,180,.88,1.14,2.65)
    for x in (-1.43,1.43):
        sash(x,6.49,180,.76,4.75,6.09)
    for x in (-3.79,3.79):
        for y,z in [(-9.14,3.06),(-3.25,4.78),(6.45,4.78),(9.13,2.97)]:
            box(x-.048,x+.048,y-.055,y+.055,.47,z)
        if not lod:
            for y in (-3.18,6.37):
                X=x*1.027
                box(X-.052,X+.052,y,y+.09,-.42,4.59,'#bdbdb4','metal')
                box(min(x,X)-.05,max(x,X)+.05,y-.01,y+.10,4.59,4.66)
    for j in range(3):
        box(1.17,2.73,-10.39-.31*j,-9.19 if j==0 else -10.08-.31*j,-.32,.49-.172*j,'#9d9990','concrete')
    for x in (1.22,2.68):
        for y,z in [(-9.38,1.44),(-10.32,1.44),(-10.95,1.09)]:
            box(x-.023,x+.023,y-.023,y+.023,.095 if y < -10.5 else .45,z,'#545853','metal')
        for y,Y,z,Z in [(-9.38,-10.32,1.44,1.44),(-10.32,-10.95,1.44,1.09)]:
            h.tube((x,y,z),(x,Y,Z),.028,n=6,slot='metal',color='#545853')
    m.add(h,yaw=radians(7.12))
