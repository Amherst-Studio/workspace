"""South-facing spindle porch and cross gable on the Victorian house."""
from math import pi, sin, cos
from mesh import Mesh

NAME = 'west_spindle_house'
IDS = ['ma-109677_899921']


def build(b, lod, m, pieces):
    a = Mesh()
    box = a.box
    white, cream, pine = '#f3eee3','#e4e1d9','#263e34'
    # Main shingled tympanum, lower east ell, and narrow tail.
    for l,r,s,n,c,e,h in [(-12,2.02,-5.56,4.57,-.87,6.93,10.36),
                          (2.02,8.89,-2.42,4.34,.61,6.41,8.41),
                          (8.89,14.73,-1.48,4.35,.82,3.96,5.94)]:
        box(l,r,s,n,-.72,.76,'brick','#875346')
        box(l,r,s,n,.76,e-.14,'clapboard',cream)
        a.extrude([(s,e-.14),(n,e-.14),(n,e-.066),(c,h-.11),(s,e-.066)],l,r,'wall_shingle','#d4cfc3')
        for u,v,j,k in [(s-.24,c,e-.14,h),(c,n+.24,h,e-.14)]:
            a.extrude([(u,j-.16),(v,k-.16),(v,k),(u,j)],l-.31,r+.29,'roof_asphalt','#a38e60')
            for x in (l-.38,r+.287):
                a.extrude([(u+.015,j-.29),(v-.015,k-.29),(v,k-.04),(u,j-.04)],x,x+.083,'wood',white)
    box(-8.46,-7.76,-1.21,-.41,9.33,11.31,'brick','#914f3b')
    box(-8.54,-7.68,-1.29,-.33,11.31,11.49,'stone','#5a5043')
    box(6.41,6.94,.17,.78,7.64,8.96,'brick','#875442')

    # Gable over the centre of the long verandah.
    cross=Mesh()
    cross.extrude([(-7.1,3.78),(-2.02,3.78),(-2.02,6.86),(-4.56,9.04),(-7.1,6.86)],
                  2.48,6.97,'wall_shingle',cream)
    cross.extrude([(-7.32,6.62),(-4.56,9.01),(-1.8,6.62),(-1.8,6.8),(-4.56,9.19),(-7.32,6.8)],
                  2.51,7.28,'roof_asphalt','#857562')
    a.add(cross,yaw=-pi/2)
    n=12 if lod else 32
    ring=[(-4.56+.39*cos(j*2*pi/n),-7.04,7.69+.39*sin(j*2*pi/n)) for j in range(n)]
    a.poly(ring,'glass','#374549')
    for j,p in enumerate(ring):
        a.tube(p,ring[j-1],.075,n=5,caps=False,color=white)
    box(-5.11,-4.01,-7.17,-6.96,8.14,8.25,'wood',white)

    def sash(x,y,z,angle,w=.86,h=1.68,shutters=True):
        f=Mesh()
        q=f.box
        q(-w/2,w/2,-.048,.005,0,h,'glass','#3e494b')
        for sign in (-1,1):
            u=sign*(w/2+.038)
            if shutters:
                t=sign*(w/2+.29)
                q(t-.2,t+.2,-.113,.009,0,h,'wood',pine)
                if not lod:
                    for v in (.07,h*.5,h-.12):
                        q(t-.19,t+.19,-.14,-.113,v,v+.053,'wood','#385044')
            if not lod:
                q(u-.04,u+.04,-.14,.012,.036,h-.036,'wood',white)
        if not lod:
            for v in (0,h*.5,h):
                q(-w/2-.09,w/2+.09,-.155,.019,v-.036,v+.036,'paint',white)
            q(-.019,.019,-.072,-.043,.06,h-.06,'wood',white)
            q(-w/2-.14,w/2+.14,-.185,0,h+.036,h+.143,'wood',white)
        a.add(f,(x,y,z),angle)

    for y in (2.12,-2.87):
        for z in (1.42,4.59):
            sash(-12,y,z,-pi/2)
    for y,h in [(-1.81,.89),(-.87,1.17),(.07,.89)]:
        sash(-12,y,7.62,-pi/2,.69,h,False)
    for y in (-3.89,-1.33,1.22,3.31):
        box(-12.06,-12,y-.37,y+.37,.14,.55,'glass','#273332')
    for x in (-10.05,-8.94,-1.03,.09):
        sash(x,-5.56,4.55,0,.67,1.84,False)
    for x in (-5.43,-3.69):
        sash(x,-6.97,4.58,0,.77,1.73)
    for x in (-10.15,-8.63,-4.57,-.49):
        sash(x,-5.56,1.51,0,.87,1.74,False)
    for x in (-10.16,-6.64,-2.49):
        for z in (1.41,4.42):
            sash(x,4.57,z,pi)
    for x in (3.57,6.75):
        sash(x,-2.42,4.48,0,.79,1.42)
        sash(x,-2.42,1.53,0,.86,1.59,False)
        sash(x,4.34,4.39,pi,.9,1.51)
    for x in (10.25,12.98):
        sash(x,-1.48,1.37,0,.87,1.46,False)
        sash(x,4.35,1.37,pi,.87,1.46,False)
    sash(14.73,1.39,1.19,pi/2,1.19,1.71,False)
    # North lean-to rises back to the stepped walls of the house.
    a.extrude([(4.57,-.61),(6.37,-.61),(6.37,3.62),(4.57,4.15)],
              .69,7.48,'clapboard',cream)
    a.extrude([(4.34,-.60),(4.57,-.60),(4.57,4.15),(4.34,4.22)],
              2.02,7.48,'clapboard',cream)
    a.extrude([(4.31,4.18),(6.53,3.52),(6.53,3.71),(4.31,4.37)],.59,7.61,'roof_seam','#817666')
    for x in (2.11,4.15,6.29):
        sash(x,6.37,1.43,pi,.81,1.37,False)

    # Two porch runs. Square plinths carry turned posts and paired braces.
    for l,r,y,d,z in [(-11.83,2.01,-7.57,-5.56,4.02),(2.04,8.86,-4.09,-2.42,3.77)]:
        box(l,r,y,d,-.64,.77,'wood','#435049')
        box(l-.04,r+.04,y-.05,d,.77,.89,'wood',white)
        a.extrude([(y-.21,z-.15),(d,z+.32),(d,z+.49),(y-.21,z)],l-.13,r+.12,'roof_asphalt','#817564')
        box(l,r,y+.02,y+.21,z-.32,z+.012,'wood',white)
        stations=([-11.64,-9.31,-7.16,-5.01,-3.07,-1.25,1.82] if l<0 else [2.24,5.43,8.66])
        for x in stations:
            box(x-.121,x+.121,y,y+.242,.89,1.92,'wood',white)
            a.tube((x,y+.121,1.919),(x,y+.121,z-.25),.089,.072,n=6,color=white)
            if not lod:
                for h in (1.93,2.13,z-.72,z-.48):
                    a.tube((x,y+.121,h),(x,y+.121,h+.075),.126,n=8,color=white)
                for sign in (-1,1):
                    if l<x+sign*.46<r:
                        a.tube((x,y+.12,z-.91),(x+sign*.46,y+.12,z-.31),.061,n=6,color=white)
        for u,v in zip(stations,stations[1:]):
            if u==-3.07:
                continue
            for h in (1.04,1.79):
                box(u+.12,v-.12,y+.067,y+.175,h,h+.078,'wood',white)
            if not lod:
                for j in range(1,int((v-u-.26)/.145)):
                    x=u+.13+j*.145
                    a.tube((x,y+.12,1.118),(x,y+.12,1.79),.031,n=5,color=white)
        for x in stations:
            box(x-.091,x+.091,y-.046,y,-.38,.77,'wood',white)
        if not lod:
            for j in range(1,int((r-l)/.14)):
                x=l+.14*j
                if min(abs(x-u) for u in stations)<.12:
                    continue
                box(x-.019,x+.019,y-.019,y+.009,.03,.74,'wood','#647466')
        # Short return rail and corner standard visible against brick.
        box(l+.02,l+.18,y+.24,d,1.81,1.91,'wood',white)
        box(l+.01,l+.19,d-.23,d-.03,.89,z+.27,'wood',white)
        if not lod:
            for j in range(2,int((d-y)/.145)-1):
                t=y+j*.145
                box(l+.067,l+.129,t-.024,t+.024,.891,1.81,'wood',white)
        for x in (l+.07,r-.07):
            box(x-.06,x+.06,y-.059,d-.02,.02,.764,'wood',white)
    box(-2.74,-1.58,-5.63,-5.55,.89,3.27,'wood','#42513b')
    box(-2.61,-1.71,-5.66,-5.63,1.87,3.12,'glass','#2e3a36')
    for x in (-2.81,-1.51):
        box(x-.071,x+.071,-5.76,-5.51,.89,3.27,'wood',white)
    box(-2.96,-1.36,-5.81,-5.53,3.27,3.45,'wood',white)
    a.tube((-1.68,-5.63,1.89),(-1.68,-5.8,1.89),.043,n=8,color='#b09154')
    if not lod:
        for x in (-2.4,-1.92):
            box(x-.18,x+.18,-5.672,-5.63,1.05,1.73,'wood','#56614e')
        box(-2.79,-1.53,-5.82,-5.56,.894,.918,'metal','#7e765e')
    for j in range(1,6):
        box(-3.04,-1.28,-7.62-.318*j,-7.62-.318*(j-1),-.54,.89-.174*j,'stone','#92836e')
    m.add(a,yaw=.0197)
