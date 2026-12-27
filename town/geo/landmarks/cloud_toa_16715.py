"""Hawkins Meadow, northeast. Measured profiles and operator photos in out/research/toa-16715.md."""
from mesh import Mesh
import math

WHITE = '#e6e4da'
BRICK = '#d9a56b'
TILE = '#837566'
INK = '#29272b'


def wall(m, x, y, yaw, length, bays, doors, height, rear=False):
    """Bays in local frontage order. Negative widths denote single sash."""
    w = Mesh()
    def face(l, r, z, t, depth, slot, col):
        if r-l > .001 and t-z > .001:
            w.poly([(l,depth,z),(r,depth,z),(r,depth,t),(l,depth,t)],slot,col)

    face(0,length,-1.38,.23,0,'concrete','#887e73')
    for level,(z,t) in enumerate([(.23,3.26),(3.26,height)]):
        openings = [(a,abs(b),1.14+level*2.75,2.61+level*2.75,b<0)
                    for a,b in bays if all(abs(a-d)>1.45 for d in doors) or level]
        if not level:
            openings.extend((d,1.12,.72,2.86,True) for d in doors)
        prev = 0
        for a,b,s,h,single in sorted(openings):
            l,r = a-b/2,a+b/2
            assert l>=prev and r<=length
            face(prev,l,z,t,0,'brick',BRICK)
            face(l,r,z,s,0,'brick',BRICK)
            face(l,r,h,t,0,'brick',BRICK)
            prev = r
            door = s < 1
            face(l,r,s,h,.14 if not FAR else -.01,'wood' if door else 'glass',
                 INK if door else ('#475561' if level else '#34404c'))
            if FAR:
                continue
            for j in [l,r]:
                w.box(j-.049,j+.049,-.048,.15,s+.04,h-.04,'paint',WHITE)
            for k in [s,h]:
                w.box(l,r,-.075,.16,k-.04,k+.04,'paint',WHITE)
            if door:
                w.box(l-.065,r+.065,-.115,.02,h+.044,h+.101,'paint',WHITE)
                if rear:
                    w.box(a-.395,a+.395,.085,.109,1.82,2.72,'glass','#526271')
                    for j in [-.14,.14]:
                        w.box(a+j-.016,a+j+.016,.043,.085,1.82,2.72,'paint',WHITE)
                    for k in [2.12,2.42]:
                        w.box(a-.395,a+.395,.05,.077,k-.015,k+.015,'paint',WHITE)
                for j in [a-.23,a+.23]:
                    for k in ([1.02] if rear else [1.02,1.55,2.08]):
                        w.box(j-.17,j+.17,.108,.155,k,k+.4,'wood','#383338')
                w.box(a+.42,a+.47,.005,.16,1.64,1.79,'metal','#bd955b')
                w.box(a+.76,a+.92,-.21,.02,2.27,2.53,'lit_glass','#efd8ae')
                w.box(a+.75,a+.95,-.24,.02,2.53,2.6,'metal',INK)
                if not rear:
                    w.poly([(a-.75,-.055,h),(a+.75,-.055,h),(a,-.055,h+.43)],'paint',WHITE)
            else:
                w.box(l,r,.072,.126,(s+h)/2-.026,(s+h)/2+.026,'paint',WHITE)
                w.box(l-.07,r+.07,-.13,.018,s-.102,s-.04,'brick','#985643')
                if not single:
                    w.box(a-.038,a+.038,.05,.115,s,h,'paint',WHITE)
                if not rear and b>1.1:
                    for j in [l-.21,r+.21]:
                        w.box(j-.15,j+.15,-.065,.01,s,h,'wood',INK)
                if b>1.5 and (rear or level and a>length/2):
                    w.box(a-.38,a+.38,-.31,.01,s-.44,s-.05,'metal_panel','#b6a283')
        face(prev,length,z,t,0,'brick',BRICK)
    m.add(w,(x,y,0),yaw)


def deck_screen(p, half, depth):
    # Recess the dark backing behind the white apron and open lattice (photo 017).
    p.box(-half+.14, half-.14, -depth+.14, -.01, -.48, .55,
          'wood', '#706961' if FAR else '#403b39')
    p.box(-half, half, -depth, -.005, .55, .72, 'paint', WHITE)
    if FAR:
        return

    def screen(x, y, length, angle):
        panel = Mesh()
        def strip(l, r, z, t, inset):
            panel.poly([(l,inset,z),(r,inset,z),(r,inset,t),(l,inset,t)], 'paint', WHITE)
        count = round(length/.105)
        for j in range(count):
            u = length*(j+.5)/count
            strip(u-.019, u+.019, -.22, .55, 0)
        for j in range(8):
            z = .51-.1*j
            strip(0, length, z-.018, z+.018, .012)
        p.add(panel, (x,y,0), angle)

    edge = half-.07
    screen(-edge, -depth+.07, 2*edge, 0)
    for side in [-1,1]:
        screen(side*edge, -depth+.07 if side>0 else -.01, depth-.08, side*math.pi/2)
        a = side*edge
        p.box(a-.043,a+.043,-depth+.027,-depth+.113,-.38,.55,'paint',WHITE)


def landing(m, x, y, depth, grade, rear=False):
    """Four treads and a fifth equal rise to the retained landing."""
    p = Mesh()
    half = 1.74 if rear else 1.85
    if rear:
        deck_screen(p, half, depth)
    else:
        p.box(-half,half,-depth,-.005,-.48,.72,'concrete','#b5aaa0')
    width = .61 if rear else 1.48
    rise = (.72-grade)/5
    for j in range(4):
        p.box(-width,width,-depth-1.12+.28*j,-depth-.84+.28*j,
              -.42,grade+(j+1)*rise,'concrete','#b9b3aa',skip='bd')
    for side in [-1,1]:
        a = side*(half-.055)
        b = side*(width-.055)
        toe_rail = 1.61-4*rise
        p.box(a-.055,a+.055,-depth,-.018,1.57,1.65,'paint',WHITE)
        p.box(min(a,b)-.04,max(a,b)+.04,-depth-.05,-depth+.05,1.56,1.67,'paint',WHITE)
        p.tube((b,-depth,1.61),(b,-depth-1.12,toe_rail),.047,
               n=4 if FAR else 6,color=WHITE,caps=False)
        p.box(b-.056,b+.056,-depth-1.17,-depth-1.07,grade-.15,toe_rail+.05,'paint',WHITE,skip='d')
        p.box(b-.061,b+.061,-depth-.06,-depth+.06,.48,1.72,'paint',WHITE,skip='d')
        p.box(a-.045,a+.045,-.12,-.03,.72,1.57,'paint',WHITE,skip='du')
        if FAR:
            continue
        p.box(b-.074,b+.074,-depth-.074,-depth+.074,1.72,1.78,'paint',WHITE)
        for j in range(13):
            v = -depth+j*(depth-.16)/12
            p.box(a-.025,a+.025,v-.024,v+.024,.72,1.59,'paint',WHITE)
        for j in range(1,8):
            v = -depth-j*.14
            p.box(b-.024,b+.024,v-.022,v+.022,.72-(1+j//2)*rise,1.61-.5*j*rise,'paint',WHITE)
        if rear:
            # Close the wide return on each side of the narrow service stair.
            for j in range(1,9):
                u = b+(a-b)*j/9
                p.box(u-.025,u+.025,-depth-.024,-depth+.024,.72,1.56,'paint',WHITE)
    p.box(-.63,.63,-.038,.17,.715,.754,'concrete','#b1a498')
    m.add(p,(x,y,0),math.pi if rear else 0)


def pediment(m,x,y,d,e,r,half):
    for side in [-1,1]:
        a=x+side*(min(half-.32,1.65))
        m.box(a-.103,a+.103,y-d+.39,y-d+.60,.64,e-.02,'paint',WHITE)
        if not FAR:
            for z in [.72,e-.17]:
                m.box(a-.145,a+.145,y-d+.35,y-d+.64,z,z+.17,'paint',WHITE)
    m.poly([(x-half,y-d,e),(x+half,y-d,e),(x,y-d,r)],'clapboard','#d2c8b8')
    m.box(x-half,x+half,y-d+.01,y-.01,e-.14,e-.012,'paint',WHITE)
    for a,b,z,t in [(x-half,x,e,r),(x,x+half,r,e)]:
        m.poly([(a,y-d,z),(b,y-d,t),(b,y,t),(a,y,z)],'roof_asphalt',TILE)
        m.poly([(a,y-d-.02,z-.13),(b,y-d-.02,t-.13),(b,y-d-.02,t),(a,y-d-.02,z)],'paint',WHITE)


def hips(m,left,right,front,back,peak,ends):
    # Lap the central roof 30 mm over each wing. This separates the opposed
    # gable returns and their fascia while keeping the roof closed.
    if ends == (0,0):
        left -= .03
        right += .03
    mid=(front+back)/2
    e=peak-(back-front)*.202
    a,b=left+(back-front)/2*ends[0],right-(back-front)/2*ends[1]
    corners=[(left,front,e),(right,front,e),(right,back,e),(left,back,e)]
    u,v=(a,mid,peak),(b,mid,peak)
    for j,top in enumerate([[v,u],[v],[u,v],[u]]):
        p,q=corners[j],corners[(j+1)%4]
        vertical = (j==1 and not ends[1]) or (j==3 and not ends[0])
        m.poly([p,q]+top,'clapboard' if vertical else 'roof_asphalt', '#d3cbbb' if vertical else TILE)
        m.poly([(*p[:2],e-.17),(*q[:2],e-.17),q,p],'paint',WHITE)

NAME = 'hawkins_east'
IDS = ['toa-16715']


def build(b,lod,m,pieces):
    global FAR
    FAR = bool(lod)
    a=Mesh()
    # North to south along the west walk. Two tall cross gables in the inset middle.
    wall(a,-33.53,-6.21,0,19.25,[(2,-.88),(6,1.88),(13.4,1.84),(17.4,1.8)],[9.85],5.96)
    wall(a,14.21,-6.32,0,19.39,[(1.9,1.89),(5.8,1.87),(13.4,1.86),(17.45,-.87)],[9.43],5.96)
    wall(a,-14.28,-4.76,0,28.49,[(1.28,-.79),(4.12,1.91),(10.28,1.9),(13.04,-.79),
            (15.47,-.79),(18.27,1.9),(24.3,1.91),(27.23,-.79)],[7.11,21.49],5.98)
    wall(a,-14.28,-6.21,math.pi/2,1.45,[],[],5.95)
    wall(a,14.21,-4.76,-math.pi/2,1.56,[],[],5.95)
    for x,y in [(-23.68,-6.21),(23.64,-6.32)]:
        landing(a,x,y,1.78,-.113 if x<0 else -.133)
        pediment(a,x,y,1.94,3.94,4.74,2.17)
    for x in [-7.17,7.21]:
        landing(a,x,-4.76,1.61,-.054 if x<0 else -.128)
        pediment(a,x,-4.76,1.94,5.91,7.12,2.33)
    # Two-window ends, four raised service decks on the woods side.
    wall(a,-33.53,5.5,-math.pi/2,11.71,[(2.7,-.9),(8.8,-.9)],[],5.97,True)
    wall(a,33.6,-6.32,math.pi/2,11.68,[(2.6,-.9),(8.9,-.9)],[],5.97,True)
    for x,y,l,c in [(-14.58,5.5,18.95,8.79),(33.6,5.36,18.86,10.04)]:
        wall(a,x,y,math.pi,l,[(2,1.8),(5.62,1.8),(c-1.57,-.77),(c+1.57,-.77),(13.49,1.82),(16.95,1.8)],[c],5.94,True)
        landing(a,x-c,y,2.82,.001 if x-c<0 else -.056,True)
    wall(a,14.74,6.99,math.pi,29.32,[(1.98,1.89),(5.99,-.85),(9.2,-.85),(12.55,1.89),
            (16.37,1.89),(20.15,-.82),(23.34,-.82),(27.24,1.87)],[7.59,21.72],5.96,True)
    wall(a,-14.58,6.99,-math.pi/2,1.49,[],[],5.95)
    wall(a,14.74,5.36,math.pi/2,1.63,[],[],5.95)
    for x in [-6.98,7.15]:
        landing(a,x,6.99,2.81,-.042 if x<0 else -.062,True)
    hips(a,-33.92,-14.43,-6.61,5.83,8.41,(1,0))
    hips(a,-14.43,14.48,-5.17,7.26,8.42,(0,0))
    hips(a,14.48,33.98,-6.66,5.76,8.39,(0,1))
    a.box(-.56,.45,6.03,7.54,-.4,9.25,'brick',BRICK)
    a.box(-.6,.49,6,7.57,9.25,9.4,'concrete','#76716d')
    if not FAR:
        for x,y in [(-33.3,-6.28),(-14.5,-6.29),(14.4,-6.4),(33.3,-6.4),(-14.35,7.07),(14.52,7.07)]:
            a.box(x-.052,x+.052,y-.046,y+.046,.08,5.83,'paint',WHITE)
        # Fascia returns at each offset in the staggered ridgeline.
        for x in [-14.425,14.475]:
            a.box(x-.043,x+.043,-4.8,5.6,5.75,6.07,'wood','#a49b8a')
    m.add(a,yaw=-math.pi/2-.0344)
