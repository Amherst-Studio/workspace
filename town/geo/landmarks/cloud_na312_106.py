"""White ridge field shed. Measured gable, aerial roof tone. Timber and openings inferred."""
from mesh import Mesh

NAME = "whately_106"
IDS = ["na312-106"]


def build(b, lod, m, pieces):
    a = Mesh()
    length, w, h, pitch = 19.09, 5.2, 8.39, 0.64
    timber = "#62483a"
    eave = h-w*pitch
    a.extrude([(-w,-1.2),(w,-1.2),(w,eave-.14),(0,h-.14),(-w,eave-.14)],
              -length,length,'board_batten',timber)
    r = w+.23
    z = h-r*pitch
    skin = [(-r,z-.16),(0,h-.16),(r,z-.16),(r,z),(0,h),(-r,z)]
    a.extrude(skin,-length-.18,length+.18,'roof_seam','#e3e3da')
    for side in (-1,1):
        a.box(-length,length,side*w,side*(w+.09),eave-.39,eave-.18,'wood','#44372c')

    def strap(x, side, low, top):
        a.box(x-.055,x+.055,side*(w-.02),side*(w+.08),low,top-.2,'wood','#47362b')

    def vent(x,side,width,low,top):
        # Recessed dark joint behind vertical curing shutters.
        a.box(x-width/2,x+width/2,side*w,side*(w+.035),low,top,'wood','#312922')
        if not lod:
            for j in range(5):
                left = x-width/2+j*width/5
                a.box(left+.023,left+width/5-.02,side*(w+.03),side*(w+.072),
                      low+.06,top-.06,'wood',timber if j%2 else '#645043')

    def portal(end, center, width, floor, rise):
        left,right = center-width/2,center+width/2
        top = floor+rise
        def face(u,v,z,t,d,f,mat,color):
            a.box(end*(length+d),end*(length+f),u,v,z,t,mat,color)
        face(left,right,floor+.012,top,-.02,.06,'wood','#372b24')
        face(left-.15,right+.15,floor-.36,floor,-.01,.42,'concrete','#89857d')
        face(left-.65,right+.65,top+.08,top+.2,.02,.22,'metal','#363532')
        if lod:
            return
        for k in (left,right):
            face(k-.08,k+.08,floor-.03,top+.09,.01,.16,'wood','#887562')
        for sign in (-1,1):
            mid = center+sign*width/4
            for rail in (floor+.24,top-.26):
                face(mid-width/4+.05,mid+width/4-.05,rail,rail+.13,.06,.11,'wood',timber)
            u = center+sign*.15
            face(u-.03,u+.03,floor+1,floor+1.4,.06,.18,'metal','#a69b84')
            face(mid-.09,mid+.09,top-.14,top+.13,.06,.15,'metal','#524f48')
        face(-.56,.56,h-2.17,h-1.24,.01,.07,'wood','#2f2b25')
        for j in range(6):
            face(-.57,.57,h-2.14+j*.15,h-2.06+j*.15,.07,.16,'wood',timber)

    # Field access along the east wall, paired track doors at each end.
    # Thresholds follow the game terrain at each end.
    portal(-1, 0, 3.8, 0.05, 3.76)
    portal(1, 0, 3.8, -0.02, 3.76)
    for side in (-1, 1):
        for i in range(13):
            x = (i-6)*2.89
            vent(x, side, 1.82, .48, 4.31)
        if not lod:
            for x in (-17.9, -8.7, 8.7, 17.9):
                strap(x, side, .15, eave)

    m.add(a, yaw=1.6905)
