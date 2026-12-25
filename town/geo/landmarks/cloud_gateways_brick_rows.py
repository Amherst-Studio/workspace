"""The self-storage rows behind the three-storey hotel on Russell Street (Route 9), Hadley, beside Mountain Farms: three gabled twins
(ma-113074_901017, ma-113048_900995, ma-113021_900974) in a line, and a long narrow lean-to behind them (ma-113035_900969).
Every main feature with its source: records/facts/route9-storage-rows.json. The file keeps its old name; the rows are not of brick.

READ: the sign of the hotel in a newspaper picture also advertises a self-storage business, and directories give it the hotel's address.
SEEN (state aerials 2019, 2021, 2023): red-brown shingles like the hotel's, a pale vent strip on the ridge, white gutters and rakes, pale walls;
 four small red-brown doors side by side in the west end of the twins; a pale grey metal roof on the lean-to; gravel lanes along both long sides.
MEASURED (2015 public laser scan), one line of numbers for each row in ROWS: twins 30 m long and 8.9 m deep, ridges 4.77 to 4.84 m, slope .42 on
 both sides; lean-to 73 m long and only 2.8 m deep, 3.05 m at the front and 2.87 m at the back.
MEASURED (record): the outlines, which are the edges of the roofs.
INFERRED: walls .2 m inside the roof edges; roll-up doors on both long sides of the twins, because the lanes pass there; doors of the lean-to only
 on its high side, because bushes grow right behind it; door colour of the long sides after the west ends.
GUESSED: width of the long-side doors (bays of 3.3 m divide all four lengths evenly), upright metal boards on the walls, lamps, plain east ends.
SEAT: the models keep the heights of the scan; the game ground is lower by .14, .00, .05 and .16 m.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_gateways import *

NAME='cloud_gateways_brick_rows'
# id: angle, seat, plan, bays, ridge height or height in the middle, slope
ROWS={'ma-113074_901017':(40,-.14,'gable',9,4.84,.419),'ma-113048_900995':(40,.0,'gable',9,4.77,.417),
      'ma-113021_900974':(40,-.05,'gable',9,4.82,.417),'ma-113035_900969':(41.35,-.16,'lean',22,2.96,.065)}
IDS=list(ROWS);SEAT={k:v[1] for k,v in ROWS.items()}
WAL='#dcd8cd';TR='#eceae4';RF='#7d4a42';GREY='#b4b5b3';DOR='#84503f';FL=.12

def draw(m,b,lod,pieces):
    A,seat,plan,n,zr,k=ROWS[b['id']];R=square(uv(b['ring'],A));g=ground(b['id'],R,seat);tw=plan=='gable'
    U0,U1=min(p[0] for p in R),max(p[0] for p in R);V0,V1=min(p[1] for p in R),max(p[1] for p in R);e=.2
    rf=Body((U0,U1,V0,V1),[(0,k,zr),(0,-k,zr)] if tw else [(0,k,zr)],slot='roof_asphalt' if tw else 'roof_seam',color=RF if tw else GREY,trim=TR,thick=.18);zf=rf.z
    Z=tile(R,[('row',(U0+e,U1-e,V0+e,V1-e),0,dict(bodies=[rf]))],('eave',0,dict(open=True,bodies=[rf])))
    bay=(U1-U0)/n;C=[U0+bay*(i+.5) for i in range(n)]
    def look(z,nb,L,s,p0,p1):
        X=along(s,p0);o=[]
        if s=='N' or (s=='S' and tw):o=[roll(X(c),2.45,FL,2.25 if tw else 2.2,DOR,6) for c in C]
        elif s=='W' and tw:o=[roll(X(v),1.25,FL,2.2,DOR,6) for v in (-2.55,-.85,.85,2.55)]
        def dress(f,L,o):
            if lod:return
            for v in o:                                                    # white metal frame round every door, handle and lock
                a,c,z1=v['x0'],v['x1'],v['z1']
                for p,r in ((a-.1,a),(c,c+.1)):bx(f,p,r,0,.03,FL-.3,z1,TR,'metal','bd')
                bx(f,a-.1,c+.1,0,.03,z1,z1+.1,TR,'metal','b')
            a,c=f.ends
            for x in (a,c-.12):bx(f,x+.002,x+.118,0,.03,-.5,min(at(f.top,.1),at(f.top,L-.1,False))-.2,TR,'metal','bd')
            if s in 'NS' and o:
                for c in C[1::3 if tw else 4]:pack(f,X(c)+bay/2,2.38 if tw else 2.42)
            elif tw:pack(f,L/2,3.1)
        return dict(color=WAL,slot='metal_panel',ops=o,base=None,extra=dress)
    stand(m,Z,lod,-1.4,look,cope=TR,g=g)
    if lod:return
    if tw:
        ridgecap(m,U0+.02,U1-.02,0,zr,k,shade(RF,.88))
        for s_ in (1,-1):                                                  # the pale strip of the ridge vent, short of both ends as in the aerials
            P=[(U0+4.3,s_*.17,zr-.17*k+.07),(U1-1.9,s_*.17,zr-.17*k+.07),(U1-1.9,0,zr+.09),(U0+4.3,0,zr+.09)];m.poly(P if s_<0 else P[::-1],'metal','#e3d9cf')
        for v,o_ in ((V1,1),(V0,-1)):gutter(m,U0+.05,U1-.05,v,zf(0,v)-.03,o_,TR)
    else:
        gutter(m,U0+.05,U1-.05,V0,zf(0,V0)-.03,-1,TR)
        for i in range(n*2+1):                                             # standing seams of the metal roof
            u=min(max(U0+bay*i/2,U0+.03),U1-.03);m.poly([(u-.02,V0+.02,zf(0,V0)+.04),(u+.02,V0+.02,zf(0,V0)+.04),(u+.02,V1-.02,zf(0,V1)+.04),(u-.02,V1-.02,zf(0,V1)+.04)],'roof_seam','#a3a4a2')

def build(b,lod,m,pieces):
    d=lambda *a:draw(*a);d.angle=ROWS[b['id']][0];turned(d)(b,lod,m,pieces)
