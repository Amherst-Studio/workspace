"""Red barn with lower cross roof and drive shed.
Plan from the town ring. https://gis.amherstma.gov/images/cards/5261.pdf
lists one-storey barn and frame sheds. Pale pitched roof and red edges
from town aerials. Doors, sash, hardware, hayloft and finishes designed.
"""
from math import atan2, pi
from mesh import Mesh

NAME = 'south_roundabout_barn'
IDS = ['toa-336']
RED, DARK, CREAM = '#984238', '#682e29', '#e9debf'
IRON, PANE, STONE = '#353330', '#334549', '#817567'


def build(b, lod, m, pieces):
    barn = Mesh()
    box = barn.box

    def roof(x1,x2,y1,y2,eave,top,color):
        mid = (y1+y2)/2
        for y in (y1,y2):
            barn.extrude([(mid,top),(y,eave),(y,eave-.14),(mid,top-.14)],
                         x1,x2,'roof_seam',color)
            box(x1-.015,x2+.015,y-.04,y+.04,eave-.19,eave,'paint',CREAM)
            if not lod:
                x=x1+.27
                while x<x2-.12:
                    barn.extrude([(mid-.02,top+.028),(y+.014,eave+.028),(y+.014,eave-.02),
                                  (mid-.02,top-.02)],x,x+.022,'metal','#89958f')
                    x+=.61
        box(x1-.02,x2+.02,mid-.13,mid+.13,top-.06,top+.066,'metal','#727c77')

    def side(x,y,yaw,length,h,holes,peak=None,col=RED):
        s=Mesh()
        def slab(u,w,base,cap,out,c,slot='wood',inner=0):
            s.box(u-w/2,u+w/2,-out,-inner,base,cap,slot,c,skip='b' if w<length-.15 else 'blr')
        def siding(a,b,z,t):
            if b>a and t>z:
                s.poly([(a,0,z),(b,0,z),(b,0,t),(a,0,t)],'board_batten',col)
        def brace(a,z,b,t):
            s.poly([(a,-.136,z),(b,-.136,t),(b,-.136,t+.115),
                    (a,-.136,z+.115)],'paint',CREAM)

        s.box(0,length,-.023,.12,-1.2,.14,'stone',STONE,skip='blrd')
        start=0
        for u,w,z,t,kind in holes:
            left,right=u-w/2,u+w/2
            siding(start,left,.14,h)
            siding(left,right,.14,z)
            siding(left,right,t,h)
            start=right
            sash=kind=='sash'
            slab(u,w+.03,z,t,-.11,PANE if sash else DARK,
                 'glass' if sash else 'board_batten',-.17)
            for edge in (left,right):
                slab(edge,.115,z,t,.077,CREAM,inner=-.14)
            slab(u,w+.18,t-.045,t+.1,.1,CREAM,inner=-.14)
            slab(u,w+.14,z-.063,z+.038,.13,CREAM if sash else STONE,inner=-.14)
            if sash:
                slab(u,.042,z+.04,t-.05,-.038,CREAM,inner=-.11)
                if not lod:
                    for f in (.33,.66):
                        a=z+f*(t-z)
                        slab(u,w-.12,a,a+.037,-.031,CREAM,inner=-.107)
                continue
            if kind in ('slide','pair') and z>.3:
                slab(u,w+.22,-.7,z-.055,.122,STONE,'stone')
                slab(u,w+.28,z-.148,z-.061,.183,'#aea18b','concrete',.12)
            if kind=='slide':
                slab(u,w*1.83,t+.13,t+.22,.18,IRON,'metal',-.01)
                for dx in (-.38,.38):
                    slab(u+dx*w,.09,t-.19,t+.18,.203,IRON,'metal',.06)
            if kind=='walk':
                slab(u,.62,1.19,1.91,-.064,CREAM,inner=-.11)
                slab(u,.53,1.24,1.86,-.044,PANE,'glass',-.071)
                slab(u,.035,1.24,1.86,-.015,CREAM,inner=-.048)
                slab(u,1.42,-.55,z-.035,.81,STONE,'concrete')
                slab(u,1.48,-.57,(z-.035)/2,1.14,'#988c7a','concrete',.79)
                slab(u+.73,.2,1.74,2.08,.18,IRON,'metal')
                slab(u+.73,.15,1.8,2.02,.215,'#ffd697','lit_glass',.15)
                slab(u-.34,.105,.85,1.13,-.063,IRON,'metal',-.11)
                slab(u-.284,.219,.958,1.001,.05,'#b2a277','metal',-.076)
                slab(u-.34,.04,.896,.926,-.042,'#beaf91','metal',-.064)
                if not lod:
                    for a in (.34,1.98):
                        slab(u+.431,.084,a,a+.14,-.068,'#918873','metal',-.11)
                    slab(u,.81,.26,.395,-.087,'#7c6853','metal',-.11)
                    slab(u,.52,1.535,1.57,-.022,CREAM,inner=-.038)
                    slab(u+.73,.31,2.06,2.114,.25,IRON,'metal')
                continue
            slab(u,.097,z+.04,t-.05,.09,CREAM,inner=-.11)
            for a,b in ((left+.06,u-.05),(u+.05,right-.06)):
                slab((a+b)/2,b-a,z+.16,z+.28,.104,CREAM,inner=-.108)
                slab((a+b)/2,b-a,t-.33,t-.21,.104,CREAM,inner=-.108)
                brace(a,z+.28 if a<u else t-.445,b,t-.445 if a<u else z+.28)
                if not lod:
                    for k in (z+.42,t-.5):
                        slab(a+.18 if a<u else b-.18,.34,k,k+.066,.15,IRON,'metal',-.11)
                    j=b-.11 if a<u else a+.11
                    s.tube((j,-.168,1),(j,-.168,1.31),.026,n=8,slot='metal',color=IRON)
                    for k in (1,1.31):
                        s.tube((j,.1,k),(j,-.18,k),.024,n=8,slot='metal',color=IRON)
        siding(start,length,.14,h)
        for a in (.071,length-.071):
            s.box(a-.071,a+.071,-.059,0,.14,h-.145,'wood',CREAM,skip='blrdu')
        if holes and max(item[3] for item in holes)>h:
            s.box(2.4,length,-.064,0,h-.145,h,'wood',CREAM,skip='blru')
        else:
            s.box(0,length,-.064,0,h-.145,h,'wood',CREAM,skip='blru')
        if peak:
            u=length/2
            if length == 4.72:
                # Offset ridge over the link, meeting the high edge of the shed.
                apex = 2.52 if yaw==0 else 2.20
                left,right = (2.74,3.12) if yaw==0 else (3.12,2.74)
                s.poly([(0,0,h),(length,0,h),(length,0,right),
                        (apex,0,peak),(0,0,left)],'board_batten',col)
            else:
                s.poly([(0,0,h),(length,0,h),(u,0,peak)],'board_batten',col)
            if peak>6:
                slab(u,1.85,h+.09,h+1.82,.05,CREAM)
                slab(u,1.64,h+.2,h+1.71,.08,DARK,'board_batten')
                slab(u,.084,h+.2,h+1.71,.12,CREAM,inner=.06)
                if not lod:
                    for dx in (-.62,.62):
                        for z in (h+.46,h+1.44):
                            slab(u+dx,.37,z,z+.068,.135,IRON,'metal',.07)
            else:
                slab(u,.87,h+.19,h+.89,.062,CREAM)
                slab(u,.74,h+.25,h+.82,.082,IRON)
                if not lod:
                    for i in range(4):
                        slab(u,.72,h+.28+i*.14,h+.34+i*.14,.129,col,inner=.078)
        barn.add(s,(x,y,0),yaw)

    # Tall hay barn. The yard faces southeast.
    roof(-10.41,2.26,-2.88,7.52,4.56,7.96,'#b8c3b8')
    side(-10.15,-2.61,0,12.15,4.61,
         [(1.42,1.06,1.32,2.62,'sash'),(5.37,3.85,.71,3.85,'slide'),
          (8.71,1.04,.35,2.5,'walk'),(10.86,.93,1.32,2.62,'sash')])
    side(2,-2.61,pi/2,9.86,4.61,
         [(3.08,1.22,1.43,2.62,'sash'),(6.78,1.22,1.43,2.62,'sash')],7.82)
    side(2,7.25,pi,12.15,4.61,[(u,1.28,1.58,2.59,'sash') for u in (2.05,6.1,10.15)])
    side(-10.15,7.25,-pi/2,9.86,4.61,[(4.93,3.1,.44,3.46,'pair')],7.82)
    # Low link and the wider implement bay at the drive.
    shed='#805043'
    # The east bay is a lean-to, falling about 24 cm per metre.
    side(6.44,-7.24,0,6.55,1.43,[(1.4,1.84,.15,2.14,'pair'),
                                  (4.55,1.28,.67,1.28,'sash')],col=shed)
    side(12.99,-7.24,pi/2,6.2,1.43,[(3.1,1.64,.68,1.23,'sash')],col=shed)
    side(12.99,-1.04,pi,6.55,1.43,[(2.18,1.37,.65,1.22,'sash')],col=shed)
    side(6.44,-1.04,-pi/2,6.2,2.94,[],col=shed)
    for y, reverse in [(-7.24,False),(-1.04,True)]:
        for left,right in ((6.44,12.99),) if reverse else ((6.44,6.92),(6.92,8.76),(8.76,12.99)):
            low=2.14 if left==6.92 else 1.43
            cap=lambda x: 3.07-.237*(x-6.44)
            pts=[(left,y,low),(right,y,low),(right,y,cap(right)),(left,y,cap(left))]
            barn.poly(pts[::-1] if reverse else pts,'board_batten',shed)
    cross=Mesh()
    cross.extrude([(6.36,3.21),(13.19,1.59),(13.19,1.46),(6.36,3.08)],
                  .86,7.47,'roof_seam','#89918e')
    cross.box(.85,7.48,13.15,13.24,1.42,1.59,'paint',CREAM)
    for a,h in ((1.51,2.73),(6.53,3.15)):
        cross.extrude([(4.24,4.68),(a,h),(a,h-.14),(4.24,4.54)],
                      2.24,7.49,'roof_asphalt','#7c807e')
    barn.add(cross,yaw=-pi/2)
    side(1.72,-7.24,0,4.72,2.67,[(2.3,1.7,1.04,2.18,'sash')],4.60)
    side(6.44,-2.42,pi,4.72,2.67,[(1.75,1,1.12,2.03,'sash')],4.60)
    side(1.72,-2.61,-pi/2,4.63,2.67,[(2.55,1.02,.27,2.37,'walk')])
    if not lod:
        for x in (-9.94,1.65):
            barn.tube((x,7.36,.16),(x,7.36,4.44),.067,n=8,slot='metal',color=IRON)
        box(-2.68,-2.36,-2.77,-2.61,1.18,1.63,'metal','#72766e')
        barn.tube((-2.52,-2.69,-.6),(-2.52,-2.69,1.18),.04,n=8,slot='metal',color=IRON)
    m.add(barn,yaw=atan2(.7103,.7039))
