"""Woodside paired entries. Measured three crossing ridges. Town views
1295 and 4595 show the east porches and the north bay. Other openings
inferred. Sources and grades in out/research/toa-8958.md.
"""
from mesh import Mesh
from math import radians, pi

NAME = 'cloud_toa_8958'
IDS = ['toa-8958']


def build(b, lod, m, pieces):
    h = Mesh()
    B = h.box
    white, casing, roof = '#edede9', '#e6e4dc', '#a6a195'
    glass, plinth = '#344148', '#814c40'
    # Cross wing, southern stem and main east gable.
    def gable(M, a, b, l, ridge, r, peak, pitch, base):
        e = .46 + .1*(base+1)
        M.box(a,b,l,r,base,e,'brick',plinth)
        M.extrude([(l,e),(r,e),(r,peak-(r-ridge)*pitch),
                   (ridge,peak),(l,peak-(ridge-l)*pitch)],a,b,'clapboard',white)
        for y in (l-.23,r+.23):
            z = peak-abs(y-ridge)*pitch
            M.extrude([(y,z-.05),(ridge,peak-.05),(ridge,peak+.08),
                       (y,z+.08)],a-.2,b+.2,'roof_asphalt',roof)
            M.box(a-.14,b+.14,y-.046,y+.046,z-.14,z+.015,'wood',casing)
            if not lod:
                for x in (a-.21,b+.15):
                    M.extrude([(y,z-.18),(ridge,peak-.18),(ridge,peak),
                               (y,z)],x,x+.06,'wood',casing)

    gable(h,-4.0,6.64,-.095,4.16,8.51,10.1,.643,-.5)
    stem = Mesh()
    gable(stem,-9.0,.48,-3.19,.56,4.18,8.60,.647,-.97)
    h.add(stem,yaw=pi/2)
    gable(h,-9.04,-1.04,-7.84,-4.92,-1.88,8.16,.65,-1.03)
    # Sashes built in a local elevation frame.
    def sash(x,y,z,angle=0,w=.91,height=1.59,door=False):
        f = Mesh()
        a = w/2
        f.box(-a,a,-.047,.028,0,height,'wood' if door else 'glass',
              '#364039' if door else glass)
        if not lod:
            for u in (-a,a):
                f.box(u-.06,u+.06,-.143,.009,-.02,height+.06,'wood',casing)
            f.box(-a-.105,a+.105,-.17,.02,height+.06,height+.15,'wood',casing)
            f.box(-a-.085,a+.085,-.184,.02,-.087,-.02,'wood',casing)
            if door:
                f.box(-.35,.35,-.076,-.047,.92,1.91,'glass',glass)
                for u in [-.22,.22]:
                    f.box(u-.15,u+.15,-.079,-.047,.13,.79,'wood','#4b5349')
                f.tube((.35,-.05,.94),(.35,-.16,.94),.044,n=8,slot='metal',color='#bd9952')
            else:
                f.box(-a,a,-.085,-.047,height*.47,height*.47+.055,'wood',casing)
        h.add(f,(x,y,z),angle)

    for y in [1.8,4.14,6.56]:
        sash(6.64,y,.56 if y==1.8 else 1.13,pi/2,.97,2.13 if y==1.8 else 1.7,y==1.8)
        sash(6.64,y,4.32,pi/2)
    sash(6.64,4.16,7.44,pi/2,.78,1.23)
    for z in [.94,3.96]:
        for y in [-7.72,-5.06,-2.68]:
            entry = y==-2.68 and z<1
            sash(3.19,y,.58 if entry else z,pi/2,.91,2.12 if entry else 1.49,entry)
        for x in [-2.8,1.49]:
            sash(x,-9,z)
        for y in [-6.41,-3.33]:
            sash(-9.04,y,z,-pi/2)
        for x in [-7.58,-5.5]:
            sash(x,-7.84,z)
            sash(x,-1.88,z,pi)
    for z in [1.12,4.32]:
        for x in [-2.48,.07,4.96]:
            sash(x,8.51,z,pi)
        for y in [1.42,4.12,6.83]:
            sash(-4,y,z,-pi/2)
    # Projecting two-level window facing the drive
    B(1.02,3.62,8.49,9.21,-.1,6.38,'clapboard',white)
    for z in [1.13,4.27]:
        sash(2.32,9.21,z,pi)
        sash(3.62,8.91,z,pi/2,.46)
    for z in [3.33,6.38]:
        B(.91,3.73,8.5,9.34,z,z+.14,'wood',casing)
    if not lod:
        for x,y,z in [(6.64,2.59,2.62),(3.19,-2.0,2.51)]:
            B(x,x+.16,y-.08,y+.08,z,z+.29,'metal','#413934')
            B(x+.16,x+.19,y-.06,y+.06,z+.04,z+.25,'lit_glass','#ebddb5')
        for y in [.02,8.39]:
            B(6.62,6.76,y-.063,y+.063,.53,7.23,'wood',casing)
        B(6.69,6.8,8.49,8.61,-.12,7.07,'metal',casing)
    B(1.1,1.72,3.79,4.44,9.45,10.93,'brick','#894d39')
    B(-.95,-.36,-2.64,-2.08,8.01,9.49,'brick','#a48876')

    def veranda(x,X,y,Y,top,grade,door):
        B(x,X,y,Y,top-.19,top,'wood','#918573')
        B(x,X-.06,y+.04,Y-.04,grade-.34,top-.19,'wood','#756b5e')
        cover = Mesh()
        cover.extrude([(-x,4.18),(-X-.19,3.71),(-X-.19,3.87),(-x,4.34)],y-.15,Y+.15,'roof_asphalt','#383735')
        h.add(cover,yaw=pi/2)
        B(X-.14,X+.17,y-.14,Y+.14,3.49,3.735,'wood',casing)
        for u in [y+.1,door+.73,(door+.73+Y)/2,Y-.1]:
            B(X-.16,X-.02,u-.07,u+.07,top,3.49,'wood',casing)
            if not lod:
                for z in [top+.09,3.26]:
                    B(X-.19,X+.018,u-.10,u+.10,z,z+.13,'wood',white)
        l,r = door+.81,Y-.17
        for z in [top+.11,top+.91]:
            B(X-.143,X-.037,l,r,z,z+.07,'wood',casing)
        if not lod:
            for j in range(int((r-l)/.15)):
                u = l+.05+j*.15
                if abs(u+.021-(door+.73+Y)/2) < .12:
                    continue
                B(X-.11,X-.065,u,u+.042,top+.18,top+.91,'wood',white)
            for j in range(int((Y-y)/.17)):
                u = y+.045+j*.17
                B(X-.05,X-.01,u,u+.075,grade-.18,top-.19,'wood',white)
        if not lod:
            for j in range(int((Y-y-.22)/.19)):
                u = y+.12+j*.19
                h.tube((X+.01,u-.08,top-.38),(X+.01,u+.08,top-.19),
                       .022,n=4,slot='wood',color=white)
            for u in [y+.1,Y-.1]:
                B(x,X-.1,u-.056,u+.056,3.48,3.75,'wood',casing)
        # Crossfall increases on the southern approach.
        levels = [(.37,.37),(.19,.19)] if door>0 else [
            (.415,.423),(.26,.277),(.105,.133)]
        for j,(lo,hi) in enumerate(levels):
            h.extrude([(door-.67,grade-.25),(door+.67,grade-.25),
                       (door+.67,hi),(door-.67,lo)],X+.31*j,X+.31*(j+1),
                      'concrete','#9f968a')

    veranda(6.64,8.52,.59,7.73,.55,.04,1.8)
    veranda(3.19,4.87,-3.86,-.12,.57,.02,-2.68)
    m.add(h,yaw=radians(6))
