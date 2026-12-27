"""Cottage and Triangle office court.
MEASURED B24 three intersecting gables, skew north arm, cupola and chimney.
FOUND gis.amherstma.gov/images/cards/248.pdf south windows, white siding and return ramp.
INFERRED ramp rise, court entries. MADE UP east service bays, downpipes and fixtures.
"""
import math
import numpy as np
from mesh import Mesh

NAME='cloud_toa_10153'
IDS=['toa-10153']
TRIM='#efece2'
BOARD='#deddd5'
SHINGLE='#82817d'
GLASS='#3b4245'
WOOD='#997552'


def build(b,lod,m,pieces):
    a=math.radians(-16.85)
    c,s=math.cos(a),math.sin(a)
    p=np.array(b['ring'])@[[c,-s],[s,c]]
    q=Mesh()
    # The little western corner of the south gable is an open entry porch.
    for i,(l,r) in enumerate(zip(p,np.roll(p,-1,axis=0))):
        if i in (7,8):continue
        if i==9:l=np.array([.37,-34.72])
        if i==6:r=np.array([.37,-34.72])
        dx,dy=r-l
        L=math.hypot(dx,dy)
        w=Mesh()
        def quad(u,v,y,lo,hi,mat,col):
            w.poly([(u,y,lo),(v,y,lo),(v,y,hi),(u,y,hi)],mat,col)
        quad(0,L,0,-.82,.23,'concrete','#99958a')
        quad(0,L,0,.23,3.19,'clapboard',BOARD if i%2 else '#d9d8d0')
        w.box(.095,L-.095,-.09,.02,2.9,3.13,'wood',TRIM)
        if not lod:
            for x in ([.071] if i in (1,2,5) else [L-.071] if i in (3,6) else [.071,L-.071]):
                w.box(x-.07,x+.07,-.067,.016,.16,2.897,'wood',TRIM)
        def sash(x,width=.87,door=None):
            u,v=x-width/2,x+width/2
            z=door if door is not None else 1.01
            top=z+2.11 if door is not None else 2.35
            quad(u,v,-.023,z,top,'glass' if door is None else 'paint',GLASS if door is None else '#324540')
            if lod:return
            for k in (u,v):
                w.box(k-.046,k+.046,-.154,.018,z-.048,top+.057,'wood',TRIM)
            for h in (z,top):
                w.box(u-.07,v+.07,-.183,.026,h-.041,h+.041,'wood',TRIM)
            if door is None:
                w.box(u,v,-.093,-.012,1.63,1.697,'wood',TRIM)
                w.box(u-.086,v+.086,-.211,.019,.913,.97,'stone','#b6b3ac')
            else:
                w.box(u+.12,v-.12,-.063,-.017,z+.86,z+1.94,'glass','#556468')
                w.box(v-.166,v-.122,-.155,-.04,z+.81,z+1.15,'metal','#ccb17d')
                w.box(u-.32,u-.14,-.16,.02,z+1.69,z+1.99,'metal','#49483f')
                w.box(u-.301,u-.162,-.18,-.1,z+1.72,z+1.92,'lit_glass','#f9edc9')
                w.box(u-.09,v+.09,-.24,.04,z-.076,z-.01,'metal','#b7b5ac')
        if i==9:
            for x in (2.47,4.21,7.03,8.83):sash(x,.77)
        elif i==5:
            for j in range(9):sash(1.67+j*2.12,.73)
        elif i==6:
            sash(2.11)
            sash(7.51,1.02,.32)
        elif i==3:
            sash(4.96,1.04,.11)
            for x in [1.73,7.41,9.48,11.69,13.71,16.17,18.48]:sash(x)
        elif i==2:
            for x in [1.88,4.22,8.6,10.6,12.6,15.2,19.7,22,24.3,29.6,32.2]:sash(x)
            for x,h in [(6.29,.134),(17.43,-.062),(27.01,-.066)]:
                sash(x,1.09,h)
                w.box(x-.74,x+.74,-.52,.03,h-.32,h-.03,'concrete','#b4b1a9')
        elif i==1:
            for x in (2.86,7.91,10.32,12.66,15.07,17.4,19.6):sash(x)
            sash(5.34,1.03,-.018)
            w.box(4.64,6.07,-.59,.02,-.39,-.04,'concrete','#b5b0a7')
        elif i==10:
            for x in (2.9,6.5,10.2,13.6,19.7,22.6,26.3,29.1,35.2,38.4,42.1,45.3,51,54,57.1,61):
                sash(x,.81)
            for x,h in [(16.8,-.343),(32.2,-.472),(48.3,-.438)]:
                sash(x,1.03,h)
                w.box(x-.75,x+.75,-.63,.03,-.78,h-.027,'concrete','#aaa59c')
            if not lod:
                for x in [5,21,37,53]:
                    w.box(x-.68,x+.68,-.94,.03,-.76,.53,'metal_panel','#aaa99d')
                    for j in range(8):
                        w.box(x-.59,x+.59,-.981,-.93,-.22+.084*j,-.18+.084*j,'metal','#505452')
        elif i==11:
            for j in range(12):sash(1.71+2.48*j)
        else:
            for x in (2.21,4.7,7.02,9.47):sash(x)
        if not lod and L>13:
            w.tube((.21,-.132,-.51),(.21,-.132,3.06),.064,slot='metal',color=TRIM)
        q.add(w,(*l,0),math.atan2(dy,dx))

    # Long ridge turns into the northern roof at its measured diagonal.
    def slope(vertices):
        q.poly(vertices,'roof_asphalt',SHINGLE)
        for u,v in zip(vertices,vertices[1:]+vertices[:1]):
            if u[2]<3.3 or v[2]<3.3:
                q.poly([(*u[:2],u[2]-.16),(*v[:2],v[2]-.16),v,u],'wood',TRIM)
    A=(.04,-32.16,3.04)
    B=(-1.64,-34.97,3.02)
    C=(6.11,-34.97,5.99)
    D=(12.08,-34.97,3.02)
    E=(12.08,30.08,3.02)
    F=(6.11,24.78,5.99)
    slope([A,(6.11,-32.16,5.99),F,(.04,25.73,3.04)])
    slope([C,D,E,F])
    slope([B,C,(6.11,-32.16,5.99),(-1.64,-32.16,3.02)])
    q.poly([(-1.64,-32.16,2.86),(.39,-32.16,2.86),(.39,-34.97,2.86),(-1.64,-34.97,2.86)],'wood',TRIM)
    q.poly([(-1.64,-34.95,2.86),(.39,-34.95,2.86),(.39,-34.95,3.70),(-1.64,-34.95,2.98)],'clapboard',BOARD)
    q.poly([(-1.64,-32.19,2.86),(-1.64,-32.19,3.01),(.39,-32.19,3.74),(.39,-32.19,2.86)],'wood',TRIM)
    q.poly([(.37,-34.72,3.09),(11.84,-34.72,3.09),(6.11,-34.72,5.98),(.37,-34.72,3.77)],'clapboard',BOARD)
    # Underside of the deeper porch rake.
    q.poly([(.37,-34.97,3.633),(.37,-34.67,3.633),(6.11,-34.67,5.83),(6.11,-34.97,5.83)],'wood',TRIM)
    q.poly([(.04,-32.18,3.03),(.04,-32.18,3.66),(6.11,-32.18,5.98)],'wood',BOARD)
    if not lod:
        for x,y,h in [(-6.8,-21.5,5.4),(-4.5,-21.5,5.4),(8.66,-13.1,4.76),(8.66,-17.6,4.76)]:
            q.tube((x,y,h-.21),(x,y,h+.51),.062,n=8,slot='metal',color='#777777')
            q.tube((x,y,h+.45),(x,y,h+.53),.09,n=8,slot='metal',color='#aba9a3')
    # Court arm and its valley against the west side of the ridge.
    slope([(-20.22,-26.14,3.06),(.04,-26.14,3.06),(6.11,-20.22,5.98),(-20.22,-20.22,5.98)])
    slope([(-20.22,-20.22,5.98),(6.11,-20.22,5.98),(.04,-14.18,3.06),(-20.22,-14.18,3.06)])
    q.poly([(-19.96,-14.4,3.12),(-19.96,-25.92,3.12),(-19.96,-20.22,5.91)],'clapboard',BOARD)
    slope([(-20.79,22.96,3.06),(.04,19.69,3.06),F,(-19.88,28.92,6.01)])
    slope([(-19.88,28.92,6.01),F,E,(-19,34.83,3.03)])
    q.poly([(-18.79,34.57,3.12),(-20.53,23.16,3.12),(-19.66,28.86,5.93)],'clapboard',BOARD)
    # Louvered lantern and brick stack seen against the parking lot.
    q.box(5.24,6.96,5.17,6.91,5.48,7.19,'clapboard',TRIM)
    for j in range(4):
        w=Mesh()
        w.poly([(-1.06,-1.06,7.16),(1.06,-1.06,7.16),(0,0,8.63)],'roof_asphalt',SHINGLE)
        if not lod:
            for k in range(8):
                w.box(-.53,.53,-.915,-.83,6.27+.093*k,6.32+.093*k,'wood','#797974')
        q.add(w,(6.1,6.04,0),j*math.pi/2)
    q.box(9.73,10.68,9.62,10.85,3.54,7.89,'brick','#a66e50')
    q.box(9.65,10.76,9.55,10.92,7.88,8.01,'stone','#aaa298')
    # South porch and two sloping runs. The lower path returns to the marked approach.
    q.box(-1.41,.39,-34.75,-32.12,-.32,.304,'wood',WOOD)
    for y in [-34.63,-32.25]:
        q.box(-1.41,-1.27,y-.07,y+.07,-.38,3.04,'wood',TRIM)
    q.box(8.14,9.45,-37.18,-34.73,-.69,.021,'wood',WOOD)
    # Each section stores elevations along the outer and inner deck edges.
    lower=[(-1.40,-.198,-.136),(-.19,-.111,-.045),(1,-.047,-.010),
           (2,-.026,0),(4,.007,.007),(8.14,.021,.021)]
    upper=[(-1.40,.302,.302),(-.19,.302,.302),(8.14,.021,.021)]
    for y,sections in [(-35.95,upper),(-37.18,lower)]:
        for j,((x,h,g),(u,k,t)) in enumerate(zip(sections,sections[1:])):
            deck=[(x,y,h),(u,y,k),(u,y+1.2,t),(x,y+1.2,g)]
            # Split the entry along its diagonal to accommodate the crossfall.
            bottom=[(a,b,z-.14) for a,b,z in deck]
            for i in (1,2):
                q.poly([deck[0],deck[i],deck[i+1]],'wood',WOOD)
                q.poly([bottom[i+1],bottom[i],bottom[0]],'wood',WOOD)
            for i in ([0,2,3] if not j else [0,2]):
                n=(i+1)%4
                q.poly([bottom[i],bottom[n],deck[n],deck[i]],'wood',WOOD)
            if j:
                q.tube((x,y,h+.94),(u,y,k+.94),.048,n=6,slot='wood',color=WOOD)
        for x in np.linspace(-.18,8.12,7):
            h=np.interp(x,*np.array(sections).T[:2])
            q.box(x-.047,x+.047,y-.045,y+.045,-.68,h+.94,'wood',WOOD)
            q.box(x-.06,x+.06,y+1.006,y+1.132,-.61,h-.09,'wood',WOOD)
    q.tube((-1.4,-37.18,.742),(-.19,-37.18,.829),.048,n=6,slot='wood',color=WOOD)
    q.box(-1.43,-1.35,-37.22,-37.14,-.48,.759,'wood',WOOD)
    # Guard the turn, with no rail across the lower approach.
    for x,y in [(-1.34,-35.95),(9.38,-37.12),(9.38,-34.8)]:
        q.box(x-.053,x+.053,y-.053,y+.053,-.62,1.28 if x<0 else 1.01,'wood',WOOD)
    q.box(-1.39,-.17,-35.99,-35.91,1.18,1.25,'wood',WOOD)
    q.box(-1.38,-1.31,-35.94,-34.64,1.17,1.24,'wood',WOOD)
    q.box(9.34,9.42,-37.15,-34.77,.91,.98,'wood',WOOD)
    q.box(8.11,9.39,-37.2,-37.12,.9,.97,'wood',WOOD)
    q.box(8.1,9.33,-34.84,-34.76,.89,.965,'wood',WOOD)
    if not lod:
        for x in np.linspace(-1.22,7.91,46):
            h=np.interp(x,*np.array(lower).T[:2])
            q.box(x-.018,x+.018,-37.205,-37.15,h-.03,h+.946,'wood',WOOD)
        for x in [-1.28,-.63]:
            q.box(x-.055,x+.055,-35.88,-35.76,-.48,.28,'wood',WOOD)
    q.box(-1.38,-1.31,-34.59,-32.21,1.15,1.23,'wood',WOOD)
    if not lod:
        for y in np.linspace(-34.51,-32.34,12):
            q.box(-1.377,-1.34,y-.021,y+.021,.27,1.18,'wood',WOOD)
    q.box(-15,-3.72,-14.4,-13.16,-.49,.085,'wood',WOOD)
    # Two tapered treads make three equal rises to the level court deck.
    grade=[(-5.87,-.319),(-4.795,-.253),(-3.72,-.206)]
    for step in (1,2):
        y=-11.94-.61*(step-1)
        for (l,g),(r,h) in zip(grade,grade[1:]):
            a0=g+(.085-g)*step/3
            a1=h+(.085-h)*step/3
            tread=Mesh()
            tread.extrude([(l,-.53),(r,-.53),(r,a1),(l,a0)],-y,-y+.61,'concrete','#aba292')
            q.add(tread,yaw=-math.pi/2)
    if not lod:
        for x in np.linspace(-14.94,-5.94,8):
            q.box(x-.042,x+.042,-13.26,-13.17,.05,1.04,'wood',TRIM)
        q.box(-15,-5.88,-13.29,-13.14,1.01,1.08,'wood',TRIM)
    m.add(q,yaw=a)
