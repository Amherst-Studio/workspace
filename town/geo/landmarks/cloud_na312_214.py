"""West-access curing barn with a brown roof and vertical drying boards."""
import numpy as np
from mesh import Mesh

NAME = 'cloud_na312_214'
IDS = ['na312-214']


def build(b, lod, m, pieces):
    hall = Mesh()
    trim = '#807062'
    hall.extrude([(-5,-.62),(5,-.62),(5,4.74),(.08,8.08),(-5,4.75)],-16.54,16.54,'board_batten','#655244')
    hall.extrude([(-5.22,4.74),(.08,8.22),(5.23,4.66),(5.23,4.52),(.08,8.08),(-5.22,4.6)],-16.81,16.81,'roof_asphalt','#796658')
    hall.box(-16.85,16.85,-.04,.2,8.15,8.26,'roof_asphalt','#69574c')
    for side in range(2):
        end = Mesh()
        opening(end,lod,0,4.6 if not side else 3.7,-.26 if side else .09,4.18,'slide',trim)
        end.box(-1,1,-.08,.03,5.28,6.4,'wood','#352f28')
        if not lod:
            for h in np.arange(5.3,6.4,.15):
                end.box(-1.05,1.05,-.17,-.06,h,h+.082,'wood',trim)
            for u in [-4.88,4.88]:
                end.box(u-.11,u+.11,-.11,.02,-.2,4.8,'wood',trim)
        hall.add(end,(16.54 if side else -16.54,0,0),(side-.5)*np.pi)
        run = Mesh()
        run.box(-16.56,16.56,-.09,.04,-.62,.16,'stone','#767266')
        run.box(-16.59,16.59,-.16,.02,4.55,4.76,'wood',trim)
        if not side:
            opening(run,lod,-.9,1.12,.16,2.1,'entry',trim)
        if not lod:
            for u in np.linspace(-16.44,16.44,9):
                run.box(u-.09,u+.09,-.14,.01,.12,4.58,'wood',trim)
            for j in range(16):
                x = -15.4+2.05*j
                if j==7 and not side:
                    continue
                run.box(x-.66,x+.66,-.035,.01,.48,4.3,'wood','#413931')
                for sign in [-1,1]:
                    y = x+sign*(.53 if (j+side)%4==1 else .324)
                    run.box(y-.31,y+.31,-.12,-.02,.5,4.28,'board_batten','#725c4c')
                    for z in [.88,3.75]:
                        run.box(y-.28,y+.28,-.15,-.1,z,z+.08,'wood',trim)
        hall.add(run,(0,5 if side else -5,0),side*np.pi)
    m.add(hall,yaw=np.radians(5.2))

def opening(m, lod, x, width, bottom, height, kind, frame):
    """Joinery on a local south-facing wall, with a raised outer casing."""
    left, right = x-width/2, x+width/2
    top = bottom+height
    glass = '#38464a'
    panel = kind in ('slide', 'roll')
    colour = '#77746a' if panel else '#50554d' if kind=='entry' else glass
    m.box(left,right,-.04,.01,bottom,top,'metal_panel' if panel else 'wood' if kind=='entry' else 'glass',colour)
    if lod:
        return
    for u in [left,right]:
        m.box(u-.065,u+.065,-.16,.025,bottom-.023,top+.027,'paint',frame)
    m.box(left-.1,right+.1,-.18,.014,top,top+.13,'paint',frame)
    if panel:
        if kind=='roll':
            for h in np.arange(bottom+.44,top,.44):
                m.box(left+.02,right-.02,-.062,-.035,h-.018,h+.018,'metal','#494942')
        else:
            m.box(left-.4,right+.4,-.24,-.1,top+.1,top+.21,'metal','#474742')
            for u in [left+.13,x,right-.13]:
                m.box(u-.045,u+.045,-.12,-.032,bottom+.04,top-.04,'wood',frame)
            for u in [left+.12,x+.05]:
                m.tube((u,-.085,bottom+.15),(u+width/2-.23,-.085,top-.14),.056,n=6,slot='wood',color=frame)
        m.box(left+.02,right-.02,-.14,.02,bottom-.01,bottom+.09,'metal','#414039')
    elif kind=='entry':
        m.box(left+.17,right-.17,-.068,-.035,top-.94,top-.18,'glass',glass)
        m.box(right-.24,right-.1,-.15,-.04,bottom+.97,bottom+1.02,'metal','#b9ac8c')
        m.box(left-.16,right+.16,-.72,0,-.24,bottom+.01,'concrete','#928f85')
        m.box(left-.3,left-.14,-.22,0,top-.28,top-.03,'lit_glass','#d6c59d')
    else:
        m.box(left-.11,right+.11,-.21,.01,bottom-.07,bottom,'paint',frame)
        m.box(x-.026,x+.026,-.1,-.03,bottom+.01,top-.01,'paint',frame)
        m.box(left+.01,right-.01,-.11,-.025,bottom+height*.5-.03,bottom+height*.5+.03,'paint',frame)
