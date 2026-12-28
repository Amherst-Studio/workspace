"""Houses and the repair garage in the south-west."""
from fill import *
def build(P):
    P.keep([(-619.6, 1588), (-616.2, 1588), (-616.2, 1622), (-619.6, 1622)], 'the drive between two houses')
    rest(P, (-620,1583,-533,1830))

def detail(P):
    # Garage apron. A trench cuts through the worn line from tyres to bollard.
    def apron(u, v):
        return turn(-590.45, 1802.65, 173.5, u, v)

    P.strip('paint_yellow', [apron(.85, 0), apron(0, 0), apron(0, 4.65)], .10, wear=.48)
    P.patch(*apron(.5, 5.3), 173.5, 2.2, 1.2, seal=False)
    P.strip('paint_yellow', [apron(0, 5.95), apron(0, 8.3), apron(1.65, 8.3)], .10, wear=.62)
