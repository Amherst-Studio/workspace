"""Mount Toby Friends Meeting. MEASURED four separate 3DEP ridges.
FOUND https://mounttobyfriends.org/ and MassGIS aerial (see research).
INFERRED a glazed entrance in the link. MADE UP sash divisions, finishes and hardware.
"""
import math
import os
import shapely as sh
from kit import module
from mesh import Mesh

joinery = module(os.path.join(os.path.dirname(__file__), "cloud_na312_066.py"))
gable, valley, half = joinery.gable, joinery.valley, joinery.half

NAME = "mount_toby_meetinghouse"
IDS = ["na312-074"]


def build(b, lod, m, pieces):
    shift = (-.873,-.156)
    p, mat = joinery.frame(b,55.9,shift)
    # The small north gable sits below the hall. A still lower
    # transverse lobby joins the detached-looking southeast room.
    v = list(p.exterior.coords)
    end = sh.Polygon([v[14],v[15],v[0],v[1]])
    room = sh.Polygon(v[6:12])
    passage = sh.Polygon(v[5:7]+v[11:13])
    hall = sh.Polygon(v[1:6]+v[12:15])
    faces = gable(hall,(0,.410,3.71),(0,-.407,7.16))
    faces += gable(end,(0,.399,3.04),(0,-.407,6.42))
    faces += gable(room,(.415,0,9.15),(-.407,0,2.78))
    faces += gable(passage,(.386,0,7.47),(-.436,0,.42))
    joinery.roof(m,faces,mat,shift,'roof_seam','#999994','clapboard','#b4ac97')
    def tall(*places):
        return [(x,1.53,.51,1.58,'pair') for x in places]
    bays = {
        0:tall(1.65,4.5), 2:tall(2.5,5.75,9,12.25,15.5,18.75,22,25.25),
        3:tall(3.1,9.5), 5:[(2.15,1,0,2.1,'door'),(4.7,1.14,.85,1.15,'light')],
        7:tall(2.1,5.95,9.8), 8:tall(3.05,8.55), 9:tall(1.9,4.5,7.1,9.7),
        11:[(1.28,.8,.49,1.6,'light'),(3.3,1.94,0,2.1,'double'),(5.32,.8,.49,1.6,'light')],
        12:tall(1.8,4.9,8,11.1,14.2,17.3),14:tall(1.45,4.55),15:tall(2,7)}
    for i in range(16):
        joinery.elevation(m,b,i,lod,'clapboard','#b4ac97' if i!=11 else '#958b77',
                          '#ede8d5','#62483a',bays.get(i,[]))
    if lod:
        return
    hall_trim = Mesh()
    for y in (-2,10.6):
        hall_trim.box(-13,14.4,y-.085,y+.085,2.63,2.76,'metal','#85877b')
        for x in (-12.8,14):
            hall_trim.tube((x,y,.04),(x,y,2.7),.065,n=8,slot='metal',color='#797b72')
    hall_trim.box(-13.13,14.38,4.25,4.47,5.39,5.51,'metal','#b6b4a8')
    hall_trim.box(-4.75,-3.15,-6.98,-3.63,2.39,2.51,'roof_seam','#87877c')
    for y in (-6.82,-3.8):
        hall_trim.box(-3.5,-3.33,y-.08,y+.08,.05,2.39,'wood','#dad4bd')
    m.add(hall_trim,yaw=math.radians(55.9))
