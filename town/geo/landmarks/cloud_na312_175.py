"""Whately field barn. Long silver roof, full-height shuttered drying bays."""
import numpy as np
from mesh import Mesh

IDS = ['na312-175']
NAME = 'cloud_na312_175'


def build(b, lod, m, pieces):
    barn = Mesh()
    trim = '#92897a'
    wood = '#766756'
    barn.extrude([(-5.24,-.75),(5.24,-.75),(5.24,5.24),(-.12,8.74),(-5.24,5.35)],-19.62,19.62,'board_batten',wood)
    barn.extrude([(-5.51,5.32),(-.12,8.89),(5.5,5.2),(5.5,5.06),(-.12,8.75),(-5.51,5.18)],-19.91,19.91,'roof_seam','#a5acaf')
    barn.box(-20,20,-.25,.01,8.8,8.94,'metal','#929da0')
    for side in [0,1]:
        wall = Mesh()
        wall.box(-19.66,19.66,-.1,.04,-.65,.25,'concrete','#827e75')
        wall.box(-19.66,19.66,-.13,.03,5.08,5.26,'wood',trim)
        if not lod:
            for u in np.linspace(-19.58,19.58,11):
                wall.box(u-.07,u+.07,-.125,.01,.22,5.1,'wood',trim)
            for j in range(30):
                x = -18.93+1.305*j
                opened = j in ([3,9,10,22] if side else [1,7,13,23,28])
                wall.box(x-.46,x+.46,-.032,.012,.67,4.77,'wood','#37312a' if opened else '#695b4b')
                wall.box(x-.43,x+(.03 if opened else .43),-.11,-.025,.71,4.73,'board_batten',wood)
                for h in [1.1,4.26]:
                    wall.box(x-.4,x-.09,-.14,-.09,h,h+.07,'metal','#484740')
        barn.add(wall,(0,5.24 if side else -5.24,0),side*np.pi)
        end = Mesh()
        opening(end,lod,0,4.25,.12,4.33,'slide',trim)
        opening(end,lod,0,1.05,5.86,1.21,'window',trim)
        if not lod:
            for u in [-4.95,4.95,-3,3]:
                end.box(u-.08,u+.08,-.1,.02,-.36,5.35,'wood',trim)
            end.box(-5.25,5.25,-.1,.02,5.22,5.36,'wood',trim)
        barn.add(end,(-19.62 if side else 19.62,0,0),np.pi*(.5+side))
    m.add(barn,yaw=np.radians(-4.2))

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
