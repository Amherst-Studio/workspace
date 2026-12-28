"""Houses and churches around the north-west streets."""
from fill import *
def build(P):
    rest(P, (-620,1280,-409,1378))

def detail(P):
    # Inferred water repair between the storefront walk joints, north of the ramps.
    x, y = -419.05, 1317.15
    if P.put('valve_box', x, y, 0, z=-.003, front=True):
        P.rect('concrete_new', x, y, 0, 1.24, 1.10, h=.0021)
        corners = [turn(x, y, 0, u, v) for u, v in
                   ((-.62, -.55), (.62, -.55), (.62, .55), (-.62, .55))]
        P.strip('joint', corners + corners[:1], .015, h=.0025)
        for side in (-1, 1):
            P.rect('paint_blue', x + side * .28, y, 0, .18, .035, h=.003, wear=.65)
