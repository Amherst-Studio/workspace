"""Montague Road duplex and attached service wings, North Amherst.

MEASURED: west wing, long lower middle ridge, taller road-end house and
cross roof, ground falls toward the paved western approach.
FOUND: MassGIS aerials show the three connected masses and a pale metal
roof on the far west wing. State inventory point AMH.26 is at the road
end of the footprint. No exact name or current elevation was verified.
INFERRED: roadside entrance, cream house trim, muted red on the west
service wing, and simple clapboard on the connecting wing.
MADE UP: exact sash positions, garage doors, lighting and entry hood.
"""
from math import radians
from pathlib import Path
import sys

from mesh import Mesh

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, q, wall

NAME = 'cloud_survey_45_toa_5422'
IDS = ['toa-5422']
HOUSE = '#cec5a8'
WING = '#bcb4a0'
SERVICE = '#9e6255'
TRIM = '#e2ddcf'
ASPHALT = '#77796e'
METAL = '#a3b0b0'


def side(mesh,a,b,top,color,lod,sashes=(),door=None,barn=False,base=-1.26,fascia=True):
    def draw(part,length):
        openings=[
            W(length*f,w,z,z+1.36,bars=(0,1),frame=TRIM,sill=False,head=None,depth=.15)
            for f,w,z in sashes
        ]
        if door is not None:
            openings += [W(length*door,1.04,.26,2.36,door=True,sill=False,
                           frame=TRIM,leaf='#53604e',head=None,depth=.19)]
        if barn:
            openings += [W(length*f,2.67,-.25,2.32,bars=(0,0),sill=False,
                           frame=TRIM,head=None,depth=.15) for f in (.32,.73)]
        slot='board_batten' if barn or color==SERVICE else 'clapboard'
        wall(part,length,base,top,color,openings,lod,slot)
        if lod:
            return
        if fascia:
            bx(part,.017,length-.017,0,.31,top-.19,top,TRIM,'wood')
        for f,w,z in sashes:
            x=length*f
            for h in (z-.055,z+1.36):
                bx(part,x-w/2-.07,x+w/2+.07,0,.065,h,h+.055,TRIM,'wood')
        if door is not None:
            x=length*door
            bx(part,x-.70,x+.70,0,.54,-.18,.04,'#a4a094','stone')
            bx(part,x-.64,x+.64,0,.36,.04,.24,'#a6a199','stone')
            bx(part,x-.87,x+.87,0,.66,2.63,2.80,TRIM,'wood')
            bx(part,x-.87,x+.87,0,.66,2.80,2.87,ASPHALT,'roof_asphalt')
            bx(part,x+.76,x+.89,0,.13,2.10,2.31,'#41473b','metal')
        if barn:
            for f in (.32,.73):
                x=length*f
                q(part,x-1.25,x+1.25,-.23,2.27,-.12,'#b5b1a0','wood')
                for z in (.27,.78,1.29,1.80):
                    q(part,x-1.25,x+1.25,z,z+.027,-.108,'#888777','wood')
    face(mesh,a,b,draw)


def quad(mesh,p,slot,color):
    mesh.poly([p[0],p[1],p[2]],slot,color)
    mesh.poly([p[0],p[2],p[3]],slot,color)


def gable(mesh, a, r, b, color):
    mesh.poly([a,b,r], 'clapboard',color)


def build(record,lod,mesh,pieces):
    m=Mesh()

    # Light west roof. Ridge turns slightly relative to the house farther east.
    sw,se,ne,nw=(-24.91,-6.61,3.71),(-6.41,-5.51,3.70),(-6.62,1.94,3.79),(-25.30,.31,3.66)
    wr,er=(-25.09,-3.57,6.17),(-6.52,-1.39,6.09)
    quad(m,[sw,se,er,wr],'roof_seam','#b1b9b7')
    quad(m,[wr,er,ne,nw],'roof_seam',METAL)
    gable(m,nw,wr,sw,SERVICE)
    gable(m,se,er,ne,SERVICE)
    side(m,nw[:2],sw[:2],3.66,SERVICE,lod,((.17,.86,.61),(.79,.85,.60)))
    side(m,sw[:2],se[:2],3.70,SERVICE,lod,barn=True)
    side(m,ne[:2],nw[:2],3.66,SERVICE,lod,((.20,.87,.72),(.49,.88,.69),(.78,.87,.65)))
    side(m,se[:2],(-6.60,-2.39),3.70,SERVICE,lod)

    # Shallow north lean-to where the white wing meets the middle roof.
    p=[(-16.51,.98),(-6.63,1.94),(-6.73,4.65),(-16.66,3.92)]
    quad(m,[(*p[0],4.11),(*p[1],4.18),(*p[2],3.02),(*p[3],3.02)],
         'roof_seam','#858d8b')
    side(m,p[2],p[3],3.02,SERVICE,lod,((.31,.89,.69),(.74,.88,.65)))
    side(m,p[1],p[2],3.02,SERVICE,lod,fascia=False)
    m.poly([(*p[1],3.02),(*p[2],3.02),(*p[1],4.18)],'board_batten',SERVICE)
    q0,q1=p[3],p[0]
    side(m,q0,q1,3.02,SERVICE,lod)
    m.poly([(*q0,3.02),(*q1,3.02),(*q1,4.11)],'board_batten',SERVICE)

    # Long connector with aligned eaves, and a small north shed.
    sw,se,ne,nw=(-6.60,-2.39,3.70),(9.07,-1.43,3.73),(7.82,4.30,3.90),(-6.73,5.25,3.85)
    wr,er=(-6.67,1.47,5.55),(8.46,1.44,5.55)
    quad(m,[sw,se,er,wr],'roof_asphalt','#84837a')
    quad(m,[wr,er,ne,nw],'roof_asphalt',ASPHALT)
    gable(m,nw,wr,sw,WING)
    side(m,nw[:2],sw[:2],3.70,WING,lod,fascia=False)
    m.poly([(*nw[:2],3.70),sw,nw],'clapboard',WING)
    gable(m,se,er,ne,WING)
    # The wing bends where it meets the house. Span the original roof
    # junction rather than leaving the two end sections disconnected.
    house_low=(8.89,-3.29,4.08)
    house_high=(11.04,1.11,6.97)
    house_north=(12.50,4.05,4.63)
    quad(m,[se,house_low,house_high,er],'roof_asphalt','#818076')
    quad(m,[er,house_high,house_north,ne],'roof_asphalt',ASPHALT)
    for u,v in ((se,house_low),(house_north,ne)):
        edge=min(u[2],v[2])
        side(m,u[:2],v[:2],edge,WING,lod,fascia=False)
        m.poly(list(dict.fromkeys([(*u[:2],edge),(*v[:2],edge),v,u])),
               'clapboard',WING)
    side(m,sw[:2],se[:2],3.70,WING,lod,((.13,.93,.67),(.29,.98,.66),(.73,.95,.68),(.86,.96,.69)),door=.51)
    side(m,ne[:2],nw[:2],3.85,WING,lod,((.11,1.01,.75),(.57,.93,.73),(.81,.91,.72)))
    p=[(2.95,4.65),(7.81,4.30),(8.01,7.53),(2.81,7.91)]
    quad(m,[(*p[0],3.99),(*p[1],3.94),(*p[2],3.18),(*p[3],3.18)],
         'roof_asphalt','#858578')
    for i in (1,2,3):
        side(m,p[i],p[(i+1)%4],3.18,WING,lod)
    m.poly([(*p[1],3.18),(*p[2],3.18),(*p[1],3.94)],'clapboard',WING)
    m.poly([(*p[3],3.18),(*p[0],3.18),(*p[0],3.99)],'clapboard',WING)

    # Taller road-end house with the cross gable over its south bay.
    sw,se,ne,nw=(8.89,-3.29,4.08),(24.01,-4.76,3.73),(24.61,3.53,4.36),(12.50,4.05,4.63)
    wr,er=(11.04,1.11,6.97),(24.33,.97,6.85)
    sb,eb=(9.98,-1.71,4.62),(24.18,-1.70,4.67)
    quad(m,[sw,se,eb,sb],'roof_asphalt','#828075')
    quad(m,[sb,eb,er,wr],'roof_asphalt','#828075')
    quad(m,[wr,er,ne,nw],'roof_asphalt',ASPHALT)
    m.poly([sw,wr,nw],'roof_asphalt','#818075')
    for u,v in zip((se,eb,er),(eb,er,ne)):
        m.poly(list(dict.fromkeys([(*u[:2],3.73),(*v[:2],3.73),v,u])),
               'clapboard',HOUSE)
    side(m,se[:2],ne[:2],3.73,HOUSE,lod,((.17,.91,.82),(.78,.98,.82)),door=.48)
    side(m,ne[:2],nw[:2],4.36,HOUSE,lod,((.18,.94,.94),(.47,1.02,.87),(.77,.94,.87)))
    m.poly([(*ne[:2],4.36),(*nw[:2],4.36),nw],'clapboard',HOUSE)
    side(m,nw[:2],sw[:2],4.08,HOUSE,lod,((.43,1.04,.92),))
    m.poly([(*nw[:2],4.08),(*sw[:2],4.08),nw],'clapboard',HOUSE)

    a,b,c=(13.11,-3.62),(20.19,-4.40),(17.06,-5.11)
    sl,sr=(12.74,5.39),(20.20,5.04)
    rz=(16.73,1.33,7.46)
    quad(m,[(*c,6.26),rz,(*sl,5.17),(*a,3.86)],'roof_asphalt',ASPHALT)
    quad(m,[(*c,6.26),(*b,3.79),(*sr,5.26),rz],'roof_asphalt','#828075')
    m.poly([(*sl,5.17),rz,(*sr,5.26)],'roof_asphalt','#888679')
    side(m,sw[:2],a,3.85,HOUSE,lod,((.45,1.0,.83),))
    side(m,a,c,3.78,HOUSE,lod,((.48,.89,.90),))
    side(m,c,b,3.78,HOUSE,lod,((.54,.95,.92),))
    side(m,b,se[:2],3.73,HOUSE,lod,((.52,.94,.90),))
    m.poly([(*a,3.78),(*c,3.78),(*c,6.26),(*a,3.86)],'clapboard',HOUSE)
    m.poly([(*c,3.78),(*b,3.78),(*b,3.79),(*c,6.26)],'clapboard',HOUSE)
    m.box(15.06,15.72,-.13,.51,6.25,7.54,'brick','#817064','d')
    m.box(14.98,15.80,-.21,.59,7.54,7.65,'stone','#928a7a','d')
    mesh.add(m,yaw=radians(-13))
