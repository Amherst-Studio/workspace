"""Hawkins Meadow, northwest. Measured profiles and operator photos in out/research/toa-16707.md."""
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

    face(0,length,-.64,.23,0,'concrete','#887e73')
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

NAME = 'hawkins_west'
IDS = ['toa-16707']


def build(b,lod,m,pieces):
    global FAR
    FAR = bool(lod)
    a=Mesh()
    # Facing the lawn from the west. Continuous two-storey colonnade
    # between the brick wings, with a low gabled stoop on each flank.
    wall(a,-33.59,-6.14,0,19.29,[(2.33,-.91),(6.18,1.84),(13.19,1.86),(17.29,1.82)],[10.06],6.06)
    wall(a,14.25,-6.24,0,19.22,[(1.85,1.87),(5.97,1.83),(13.32,1.88),(17.02,-.87)],[9.40],6.05)
    wall(a,-14.3,-4.56,0,28.55,[(1.47,-.78),(4.56,1.85),(10.31,1.92),(13.13,-.74),
        (15.41,-.74),(18.17,1.89),(23.94,1.85),(27.09,-.78)],[7.09,21.44],6.23)
    wall(a,-14.3,-6.14,math.pi/2,1.58,[],[],6.06)
    wall(a,14.25,-4.56,-math.pi/2,1.68,[],[],6.06)
    for x,y in [(-23.53,-6.14),(23.65,-6.24)]:
        landing(a,x,y,1.81,-.163 if x<0 else -.165)
        pediment(a,x,y,2.03,4.02,4.81,2.09)
    for x in [-7.21,7.14]:
        landing(a,x,-4.56,1.71,-.154 if x<0 else -.145)
    a.box(-9.24,9.16,-6.65,-4.57,5.91,6.04,'paint',WHITE)
    for x in [-9.04,-5.36,-1.81,1.74,5.29,8.98]:
        a.box(x-.103,x+.103,-6.36,-6.15,-.26,5.93,'paint',WHITE)
        if not FAR:
            a.box(x-.142,x+.142,-6.39,-6.12,5.72,5.91,'paint',WHITE)
    # End walls beside the highway and the pool lot.
    wall(a,-33.59,5.50,-math.pi/2,11.64,[(2.83,-.88),(8.76,-.88)],[],6.05,True)
    wall(a,33.47,-6.24,math.pi/2,11.76,[(2.82,-.91),(8.92,-.91)],[],6.06,True)
    wall(a,-14.73,5.5,math.pi,18.86,[(1.75,1.74),(5.43,1.8),(7.4,-.83),(10.67,-.83),
         (13.12,1.78),(16.95,1.8)],[8.94],6.06,True)
    wall(a,33.47,5.52,math.pi,18.71,[(1.97,1.84),(5.31,1.81),(7.97,-.84),(11.12,-.84),
         (13.97,1.82),(17.12,1.8)],[9.52],6.06,True)
    wall(a,14.76,7.10,math.pi,29.49,[(1.98,1.85),(5.85,-.82),(9,-.82),(12.58,1.82),
         (16.84,1.85),(20.36,-.84),(23.5,-.84),(27.52,1.84)],[7.44,21.94],6.08,True)
    wall(a,-14.73,7.10,-math.pi/2,1.6,[],[],6.04)
    wall(a,14.76,5.52,math.pi/2,1.58,[],[],6.04)
    for x,y,d,grade in [(-23.67,5.5,2.85,-.049),(-7.18,7.1,2.87,-.050),
                        (7.32,7.1,2.85,-.105),(23.95,5.52,2.91,-.200)]:
        landing(a,x,y,d,grade,True)
    hips(a,-33.97,-14.55,-6.54,5.91,8.48,(1,0))
    hips(a,-14.55,14.49,-4.96,7.48,8.53,(0,0))
    hips(a,14.49,33.88,-6.61,5.9,8.48,(0,1))
    a.extrude([(-6.7,6.06),(-6.7,6.18),(-3.86,6.51),(-3.86,6.39)],-9.31,9.23,'roof_asphalt',TILE)
    a.box(-.51,.49,6.48,7.78,-.31,9.32,'brick',BRICK)
    a.box(-.55,.53,6.44,7.82,9.32,9.46,'concrete','#817d77')
    if not FAR:
        for x,y in [(-33.4,-6.23),(-14.56,-6.23),(14.46,-6.33),(33.26,-6.33),(-14.46,7.18),(14.52,7.18)]:
            a.box(x-.05,x+.05,y-.05,y+.05,.09,5.93,'paint',WHITE)
        # Fascia returns at each offset in the staggered ridgeline.
        for x in [-14.545,14.485]:
            a.box(x-.043,x+.043,-4.8,5.6,5.75,6.07,'wood','#a49b8a')
    m.add(a,yaw=math.pi/2-.0874)
