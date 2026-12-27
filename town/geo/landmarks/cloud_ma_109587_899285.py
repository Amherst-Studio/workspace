"""Five-bay farmhouse. Town tour p44 bottom for the east porch,
lidar for the lower west runs. Unseen service openings inferred."""
from math import pi
from mesh import Mesh

NAME = 'common_five_bay'
IDS = ['ma-109587_899285']


def build(b,lod,m,pieces):
    a = Mesh()
    B = a.box
    chalk, white, tin = '#fffdf7', '#fffef6', '#f7fbff'

    def volume(x,X,y,Y,e):
        B(x,X,y,Y,-.42,.28,'stone','#877869')
        B(x,X,y,Y,.28,e,'clapboard',chalk)

    volume(4.5,11.25,-5.27,7.44,5.55)
    volume(.08,4.5,-5.24,7.43,2.87)
    volume(-11.58,.08,-5.01,2.7,2.76)
    volume(-14.5,-11.58,-5.02,2.71,2.71)
    volume(.24,2.51,-6.84,-5.24,2.75)

    def gable(s,x,X,y,r,Y,e,z,color):
        s.extrude([(y,e-.08),(r,z),(Y,e-.08)],x,X,'clapboard',chalk)
        p = [(y-.43,e-.31),(r,z-.02),(Y+.53,e-.38)]
        s.extrude(p+[(k,h+.155) for k,h in reversed(p)],x-.29,X+.29,'roof_seam',color)
        for u in (x-.28,X+.11):
            s.extrude(p+[(k,h-.139) for k,h in reversed(p)],u,u+.17,'wood',white)
    # Main transverse seam roof and the lower perpendicular ell.
    g = Mesh()
    gable(g,-5.27,7.44,-11.25,-8.06,-4.5,5.75,8.36,tin)
    a.add(g,yaw=pi/2)
    if not lod:
        # Raised seams turn down toward the street eave.
        for j in range(23):
            y = -5.36+.57*j
            a.tube((8.06,y,8.5),(11.68,y,5.6),.019,n=5,slot='metal',color='#97a4ae')
        for y in (-5.22,7.38):
            B(11.24,11.34,y-.075,y+.075,.29,5.33,'wood',white)
        for y in (-3.08,5.28):
            a.tube((13.86,y,-.32),(13.86,y,3.03),.055,n=8,slot='metal',color=white)
    B(4.5,11.25,-5.27,7.44,5.55,5.69,'clapboard',chalk)
    B(11.24,11.64,-5.42,7.61,5.34,5.52,'paint',white)
    # Fold the last part of the ell ridge down under the transverse eave.
    # Clip both pitches at exactly the same points as the triangular end cap.
    south,ridge,north = (-5.44,2.885),(-1.8,5.895),(3.23,2.815)
    def cut(edge):
        t = (5.895-5.04)/(5.895-edge[1])
        return (4.55,-1.8+t*(edge[0]+1.8),5.04)
    left,right = cut(south),cut(north)
    peak = (3.02,*ridge)
    west = -11.58
    faces = [[(west,*south),(4.55,*south),left,peak,(west,*ridge)],
             [(west,*ridge),peak,right,(4.55,*north),(west,*north)],
             [peak,left,right]]
    # Close the gable and hip down to the wall cap. The end of the
    # lower west gable shares the same station as this taller gable.
    for face in faces:
        a.poly(face,'roof_seam','#737678')
    rim = [(west,*south),(4.55,*south),left,right,(4.55,*north),
           (west,*north),(west,*ridge)]
    for j,q in enumerate(rim):
        p = rim[j-1]
        if p[:2] != q[:2]:
            a.poly([(*p[:2],2.76),(*q[:2],2.76),q,p],'clapboard',chalk)
    a.poly([(west,-5.44,2.76),(west,3.23,2.76),(4.55,3.23,2.76),
            (4.55,-5.44,2.76)],'wood',white)
    a.extrude([south,ridge,north,(3.23,2.655),(-1.8,5.735),(-5.44,2.725)],
              -11.87,west,'roof_seam','#737678')
    gable(a,-14.5,-11.58,-5.02,-1.7,2.71,2.89,4.28,'#84817e')
    B(-14.5,-11.58,-5.02,2.71,2.71,2.86,'clapboard',chalk)
    # Northern return rises into the main slope with a clipped north corner.
    a.poly([(-.12,2.48,3.04),(4.59,-1.64,5.21),(4.59,4.15,5.21),(-.12,7.64,3.04)],'roof_seam','#87847e')
    a.poly([(-.12,7.64,3.04),(4.59,4.15,5.21),(4.59,7.64,3.04)],'roof_seam','#87847e')
    a.poly([(-.12,2.48,3.04),(4.59,-1.64,3.04),(4.59,-1.64,5.21)],'clapboard',chalk)
    a.poly([(4.59,-1.64,3.04),(4.59,7.64,3.04),(4.59,4.15,5.21),
            (4.59,-1.64,5.21)],'clapboard',chalk)
    a.poly([(-.12,2.48,3.04),(-.12,7.64,3.04),(4.59,7.64,3.04),
            (4.59,-1.64,3.04)],'wood',white)
    B(-.12,4.97,2.35,7.64,2.83,3.04,'wood',white)
    gable(a,.24,2.51,-6.84,-5.61,-4.41,2.89,3.73,'#767679')
    B(.247,2.503,-6.84,-5.24,2.75,2.86,'clapboard',chalk)

    def panes(x,y,z,angle=pi/2,w=.96,h=1.73):
        s = Mesh()
        u = w*.5
        s.box(-u,u,-.083,.01,0,h,'wood',white)
        s.box(-u+.084,u-.084,-.095,-.08,.081,h-.081,'glass','#3b474b')
        if not lod:
            for j in (-u,u-.08):
                s.box(j+.003,j+.077,-.147,-.081,.005,h-.005,'paint',white)
            s.box(-u-.044,u+.044,-.208,.01,-.06,0,'wood',white)
            s.box(-u-.03,u+.03,-.154,.005,h,h+.066,'wood',white)
            s.box(.08-u,u-.08,-.15,-.091,h*.48,h*.52,'paint',white)
            for j in (-1,1):
                t = j*(w-.168)/6
                s.box(t-.011,t+.011,-.128,-.095,.089,h-.089,'wood','#d1cbbd')
            for j in (1,2,4,5):
                t = .08+j*(h-.16)/6
                s.box(.089-u,u-.089,-.121,-.085,t-.012,t+.012,'wood','#d1cbbd')
        a.add(s,(x,y,z),angle)

    for y in (-3.52,-1.47,1.08,3.78,5.81):
        panes(11.25,y,3.46)
        if y!=1.08:
            panes(11.25,y,.83)
    for y,angle in [(-5.27,0),(7.44,pi)]:
        for z in (.91,3.49):
            for x in (6.12,9.72):
                panes(x,y,z,angle,.9,1.62)
        panes(8.03,y,6.04,angle,.78,1.16)
    for x in (-10.13,-7.49,-3.54,-1.66):
        panes(x,-5.01,1.03,0,.86,1.28)
    for x in (-12.87,-8.5,-4.9,-1.91):
        panes(x,2.71 if x<-11 else 2.7,1.09,pi,.89,1.22)
    panes(2.31,7.43,.97,pi)
    panes(-14.5,.88,1.07,-pi/2,.88,1.28)
    B(-14.62,-14.49,-3.94,-2.81,.19,2.45,'paint',white)
    B(-14.65,-14.61,-3.86,-2.89,.22,2.33,'wood','#79796c')
    B(-14.68,-14.64,-3.74,-3.01,1.18,2.26,'glass','#384746')
    # Retain the sampled outer edge and fit three rises to the sill.
    for j,z in enumerate((-.062,.074,.21)):
        B(-15.26+j*.254,-15.006+j*.254,-4.11,-2.62,-.33,z,'stone','#908779')
    # Very shallow porch hip. White skirt breaks at the middle stair.
    B(11.24,13.69,-2.94,5.16,-.32,.32,'wood','#a69a87')
    B(11.19,14,-3.23,5.43,2.95,3.09,'paint',white)
    p = [(11.18,-3.23,3.09),(14,-3.23,3.09),(14,5.43,3.09),(11.18,5.43,3.09)]
    l,r = (11.18,-.92,3.56),(11.18,3.1,3.56)
    for f in [(p[0],p[1],l),(p[1],p[2],r,l),(p[2],p[3],r)]:
        a.poly(f,'roof_asphalt','#565658')
    for y in (-2.81,.11,2.13,5.02):
        B(13.38,13.57,y-.094,y+.094,.31,2.97,'wood',white)
        B(13.31,13.64,y-.164,y+.164,2.77,2.93,'paint',white)
    for y,Y in [(-2.9,.22),(2.02,5.12)]:
        B(13.37,13.59,y,Y,.32,1.2,'clapboard',chalk)
        B(13.3,13.65,y-.03,Y+.03,1.2,1.29,'paint',white)
    for y in (-2.82,5.01):
        B(11.25,13.37,y-.09,y+.09,.32,1.2,'clapboard',chalk)
        B(11.25,13.3,y-.14,y+.14,1.2,1.29,'paint',white)
    B(11.25,11.57,.42,1.78,.302,.374,'stone','#a69b88')
    B(11.24,11.4,.45,1.72,.32,2.61,'paint',white)
    B(11.39,11.43,.56,1.61,.34,2.49,'wood','#cbcbc0')
    B(11.41,11.46,.68,1.49,1.17,2.37,'glass','#384047')
    B(11.44,11.49,1.068,1.101,1.18,2.36,'paint',white)
    B(11.43,11.55,1.51,1.56,1.23,1.42,'metal','#745f48')
    B(13.69,14.06,.23,2,-.33,.18,'stone','#928470')
    B(14.06,14.4,.23,2,-.33,.045,'stone','#998d7e')
    if not lod:
        for z in (1.56,1.96):
            B(11.45,11.5,.685,1.485,z,z+.032,'wood',white)
        for y in (-2.29,4.49):
            B(11.24,11.43,y-.09,y+.09,1.88,2.23,'metal','#433c32')
            B(11.42,11.49,y-.064,y+.064,1.94,2.17,'lit_glass','#e6d4a2')
    m.add(a,yaw=.04)
