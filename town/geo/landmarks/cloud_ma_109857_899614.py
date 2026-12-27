"""Russell Street paired storefronts, north face on edge 3.
MEASURED spring 2024 membrane, north brow, east gable and flue.
FOUND https://s10.localdatacdn.com/ma/hadley/3381058/original/7cqQIHS0W0.jpg
Two doors, dissimilar display windows, siding, narrow gutter and fascia.
INFERRED bay widths and steps. MADE UP service doors and utilities.
"""
import math
from mesh import Mesh

NAME = 'cloud_ma_109857_899614'
IDS = ['ma-109857_899614']
SIDING = '#e6e3da'
SASH = '#574438'
NAVY = '#24354a'
CAP = '#edeadf'
IRON = '#292b30'


def build(b, lod, m, pieces):
    a = Mesh()
    box = a.box
    # Along the street x runs east. The storefront is set back under the brow.
    box(-8.56, 8.56, -6.215, 4.48, -.38, .29, 'concrete', '#938b7e')
    box(-8.56, 8.56, -6.215, 4.23, .29, 3.18, 'clapboard', SIDING)
    a.extrude([(-6.3,3.18),(4.32,3.18),(4.32,3.87),(-6.3,3.60)],
              -8.58, 4.23, 'roof_membrane', '#dfddd3')
    wing = Mesh()
    wing.extrude([(-8.74,3.17),(-5.73,4.71),(-3.87,3.76),(-3.87,3.17)],
                 -6.32,4.24,'clapboard',SIDING)
    wing.extrude([(-8.86,3.14),(-5.73,4.69),(-3.79,3.71),(-3.79,3.83),
                  (-5.73,4.81),(-8.86,3.26)],-6.4,4.31,'roof_asphalt','#655f59')
    a.add(wing,yaw=math.pi/2)
    box(5.53,5.93,-3.9,-3.49,4.52,5.68,'brick','#875f49')
    box(5.48,5.98,-3.95,-3.44,5.68,5.82,'concrete','#aca393')
    a.extrude([(4.14,3.20),(6.21,3.20),(5.54,4.22),(4.14,4.41)],
              -8.61,8.61,'roof_asphalt','#55534f')
    box(-8.63,8.63,4.46,6.22,3.13,3.20,'wood','#804639')
    box(-8.66,8.66,6.205,6.3,3.11,3.235,'metal',CAP)
    for x in (-4.23,4.28):
        a.extrude([(6.01,3.45),(6.17,3.45),(5.77,4.05),(5.59,4.05)],x-1.36,x+1.36,'paint','#626d7a' if x<0 else '#c6c6be')
    # Viewed from the north, west is on the right. The contextual photo
    # places the restaurant there. Keep thresholds tied to their own grades.
    bays = [(-8.15,-5.03,.76,2.69),(-4.8,-3.62,.32,2.69),(-3.4,-.4,.76,2.69),
            (.98,3.28,1,2.49),(3.46,4.62,.36,2.49),(4.83,7.68,1,2.49)]
    last=-8.56
    for i,(l,r,s,h) in enumerate(bays):
        door=i in (1,4)
        if l>last:
            box(last,l,4.23,4.48,.29,3.15,'clapboard',SIDING)
        last=r
        box(l,r,4.23,4.48,.29,s,'clapboard',SIDING)
        box(l,r,4.23,4.48,h,3.15,'clapboard',SIDING)
        box(l+.04,r-.04,4.25,4.31,s+.04,h-.04,'glass','#395161' if i<3 else '#52646a')
        for x in (l+.04,r-.04):
            box(x-.04,x+.04,4.29,4.52,s,h,'wood',SASH)
        for z in (s,h-.08):
            box(l+.08,r-.08,4.3,4.52,z,z+.08,'wood',SASH)
        mid=(l+r)/2
        if door:
            col=NAVY if i==1 else '#676765'
            box(l+.09,r-.09,4.32,4.38,s+.02,s+.55,'paint',col)
            for x in (l+.15,r-.15):
                box(x-.08,x+.08,4.32,4.38,s+.55,s+1.85,'paint',col)
            box(l+.09,r-.09,4.32,4.38,s+1.85,s+2.04,'paint',col)
            box(l-.02,r+.02,4.32,4.62,s-.04,s+.01,'metal','#aaa595')
            box(mid-.86,mid+.86,4.48,5.79,-.28,s,'concrete','#b1aa99')
            box(mid-.86,mid+.86,5.79,6.10,-.29,s-.17,'concrete','#aba390')
            for x in (mid-.79,mid+.79):
                for y,z in ((4.67,s),(5.69,s),(6.06,s-.17)):
                    box(x-.024,x+.024,y-.024,y+.024,z-.03,z+.91,'metal',IRON)
                a.tube((x,4.64,s+.91),(x,5.69,s+.91),.029,n=6,slot='metal',color=IRON)
                a.tube((x,5.69,s+.91),(x,6.18,s+.68),.029,n=6,slot='metal',color=IRON)
            if not lod:
                for x in (mid-.126,mid+.126):
                    box(x-.012,x+.012,4.31,4.34,s+.55,s+1.85,'wood',col)
                for j in range(1,3):
                    z=s+.55+j*1.3/3
                    box(l+.23,r-.23,4.317,4.355,z,z+.023,'wood',col)
                for side in (-1,1):
                    for j in range(1,8):
                        x=mid+side*.79
                        y=4.67+j*.1275
                        box(x-.011,x+.011,y-.012,y+.012,s,s+.9,'metal',IRON)
                # Projecting lever below the deadbolt on the right stile.
                for z in (s+.92,s+1.11):
                    a.tube((l+.17,4.373,z),(l+.17,4.458,z),.042,n=10,
                           slot='metal',color='#bd9e62')
                a.tube((l+.17,4.45,s+.92),(l+.34,4.49,s+.9),.021,n=8,
                       slot='metal',color='#e2cd93')
                box(mid-.15,mid+.15,5.05,5.37,3.073,3.13,'metal',IRON)
                box(mid-.117,mid+.117,5.076,5.344,3.05,3.073,'lit_glass','#e4dcc9')
                if i==1:
                    box(l+.09,l+.245,4.473,4.59,h+.05,h+.237,'metal','#9d251c')
                    box(l+.11,l+.223,4.59,4.62,h+.116,h+.184,'paint','#e64733')
                    # Sconce mounted on the transom with a flared cap and finial.
                    box(mid-.055,mid+.055,4.31,4.61,h-.21,h-.14,'metal',IRON)
                    for z,r0,r1,d,slot,c in [
                            (h-.37,.026,.095,.096,'metal',IRON),
                            (h-.274,.095,.128,.181,'lit_glass','#ccbd9e'),
                            (h-.093,.156,.031,.088,'metal',IRON)]:
                        a.tube((mid,4.68,z),(mid,4.68,z+d),r0,r1,n=6,slot=slot,color=c)
                    for j in range(6):
                        t=j*math.pi/3
                        def pole(r,z):
                            return (mid+r*math.cos(t),4.68+r*math.sin(t),z)
                        a.tube(pole(.094,h-.28),pole(.128,h-.083),.011,n=5,slot='metal',color=IRON)
                for j in (-1,1):
                    x=mid+j*.22
                    box(x-.17,x+.17,4.38,4.398,s+.13,s+.44,'wood',col)
        elif not lod:
            box(l-.03,r+.03,4.45,4.61,s-.06,s,'metal',CAP)
            if i<3:
                for j in range(10):
                    z=h-.12-j*.044
                    box(l+.09,r-.09,4.312,4.326,z,z+.028,'wood','#946f49')
    box(last,8.56,4.23,4.48,.29,3.15,'clapboard',SIDING)
    # Two short exhausts interrupt the west edge of the membrane.
    for y,h in ((-3.1,4.35),(-5.86,4.42)):
        box(-8.26,-7.83,y-.21,y+.21,3.54,3.79,'metal','#88837a')
        a.tube((-8.04,y,3.78),(-8.04,y,h),.12,n=8,slot='metal',color='#a0988c')
        box(-8.25,-7.84,y-.2,y+.2,h,h+.08,'metal',IRON)
    for x in (-6.25,1.25):
        box(x-.59,x+.59,-6.27,-6.205,.04,2.26,'metal',IRON)
        box(x-.5,x+.5,-6.29,-6.27,.05,2.18,'metal_panel','#807c71')
        box(x-.7,x+.7,-6.94,-6.21,-.31,.05,'concrete','#aca99b')
        if not lod:
            box(x-.64,x+.64,-6.72,-6.2,2.32,2.43,'metal',SASH)
            box(x+.3,x+.45,-6.36,-6.29,1,1.05,'metal',IRON)
    if not lod:
        for j in range(12):
            x=-8.2+j*1.48
            box(x-.021,x+.021,6.18,6.32,3.10,3.25,'metal','#d1ccc1')
        for x in (-8.44,.02,8.46):
            box(x-.085,x+.085,4.48,4.57,.27,3.14,'paint',CAP)
        for x in (-8.56,8.56):
            side=1 if x>0 else -1
            for y in (-4.87,-3.51):
                box(x,x+side*.08,y-.48,y+.48,1.91,2.6,'metal',SASH)
                for j in range(8):
                    z=1.97+j*.074
                    box(x+side*.08,x+side*.12,y-.41,y+.41,z,z+.032,'metal','#79776d')
        box(-3.5,-2.6,-6.43,-6.21,.85,1.71,'metal','#727776')
        for x in (-3.32,-2.82):
            a.tube((x,-6.32,1.7),(x,-6.32,3.41),.035,n=8,slot='metal',color=IRON)
    for x in (-8.38,8.43):
        box(x-.055,x+.055,-6.365,-6.19,-.17,3.24,'metal','#989892')
    m.add(a,yaw=math.radians(2.11))
