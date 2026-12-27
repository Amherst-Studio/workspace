"""West Street tannery. Two ridges from spring 2024 USGS.
East-facing windows on the front gable, east door with sidelights and south stair from Hadley Historical Commission, March 2025 p17.
https://www.hadleyma.org/sites/g/files/vyhlif651/f/uploads/west_street_walking_tour_3-21-2025.pdf
Stair dimensions inferred. No assumed openings on unseen elevations.
"""
from mesh import Mesh

NAME = 'west_tannery'
IDS = ['ma-109532_899958']


def build(b, lod, m, pieces):
    hall = Mesh()
    red, trim, iron = '#810909', '#e5dfd3', '#3e3032'
    for left, right, south, north, axis, high, low, end in [
        (-15.28, 4.8, -7.06, 6.30, -1.02, 10.76, 6.86, 6.12),
        (4.8, 16.62, -4.78, 6.30, -.12, 8.82, 5.75, 5.10)
    ]:
        hall.box(left+.012,right-.012,south+.02,north-.02,-.95,.46,'concrete','#998b7f')
        hall.extrude([(south,.45),(north,.45),(north,end-.09),(axis,high-.09),(south,low-.09)],
                     left+.007,right,'board_batten' if left < 0 else 'clapboard',red)
        for side, height in [(south,low),(north,end)]:
            over = -.46 if side == south else .22
            y = side + over
            z = height + over*(height-high)/(side-axis)
            hall.extrude([(y,z-.15),(axis,high-.15),(axis,high),(y,z)],
                         left-.19 if left<0 else left+.01,right+.23,'roof_seam','#acb6a2')
            hall.box(left-.21,right+.24,y-.045,y+.045,z-.19,z,'wood','#aca89e')
            for x in [left+.07,right-.07]:
                hall.box(x-.08,x+.08,side-.045,side+.045,.39,height,'wood',trim)
        if left < 0 and not lod:
            for i in range(13):
                x = left+.75+i*1.54
                hall.box(x-.044,x+.044,south-.065,south+.015,.48,low-.1,'wood','#6a2230')

    def sash(at, yaw, width=.92, height=1.68, door=False):
        s = Mesh()
        w = width/2
        s.box(-w+.02,w-.02,-.044,.025,0,height,'glass','#939396' if door else '#38434a')
        if lod:
            s.box(-w-.05,w+.05,-.03,.04,-.04,height+.05,'wood',trim)
            hall.add(s,at,yaw)
            return
        for x in [-w,w]:
            s.box(x-.055,x+.055,-.16,-.03,.043,height-.043,'wood',trim)
        for z in [0,height]:
            s.box(-w-.08,w+.08,-.18,-.02,z-.05,z+.05,'wood',trim)
        if not lod:
            s.box(-w+.02,w-.02,-.094,-.05,height*.49,height*.51,'wood',trim)
            if door:
                for side in [-w+.04,w-.04]:
                    s.box(side-.034,side+.034,-.132,-.069,.015,height-.015,'metal',iron)
                s.box(-w+.035,w-.035,-.124,-.075,.825,.915,'metal',iron)
                s.box(-w+.02,w-.02,-.09,-.045,.02,.84,'wood','#302932')
                for a in [-.24,.24]:
                    s.box(a-.17,a+.17,-.107,-.085,.09,.75,'wood','#69636a')
            else:
                for x in [-w/3,w/3]:
                    s.box(x-.013,x+.013,-.074,-.045,.02,height-.02,'wood','#b5b3a9')
                for z in [.24,.76]:
                    s.box(-w+.02,w-.02,-.082,-.051,height*z-.012,height*z+.012,'wood','#b5b3a9')
        hall.add(s,at,yaw)

    east = 1.57079632679
    for y in [-3.45,3.21]:
        sash((16.62,y,.85),east)
    for y in [-1.42,1.16]:
        sash((16.62,y,5.4),east,.84,1.76)
    sash((16.62,-.12,.21),east,1.01,2.13,True)
    for y in [-.92,.68]:
        sash((16.62,y,.48),east,.38,1.81)
    hall.box(16.59,16.88,-1.32,1.08,2.34,2.49,'wood',trim)
    for y in [-1.48,1.23]:
        hall.box(16.59,16.86,y-.09,y+.09,2,2.32,'metal',iron)
    for i in range(2):
        hall.box(16.61,17.86-.33*i,-1.33+.01*i,1.1-.01*i,-.48+.47*i,.05+.16*i,'stone','#948a80',skip='l')
    # Guide p17 image 96, 304 x 222. Two white surrounds centred at
    # pixels (92,99) and (92,135) on the exposed EAST return of the taller
    # barn, aligned vertically above the left foundation end. Lower is red.
    sash((4.8,-6.12,4.95),east,.89,1.69)
    hall.box(4.79,4.94,-6.62,-5.62,1.79,3.62,'wood',trim)
    hall.box(4.925,4.96,-6.54,-5.70,1.89,3.53,'wood',red)
    # Two narrow white surrounds on south below walkway line in guide
    # (centres 105,142 and 145,141). Sills partly masked by car.
    for x in [6.15,14.1]:
        sash((x,-4.78,.67),0,.72,1.49)
    # Guide p17: pale vertical strip behind the deck rails directly above
    # the lower sash. Access inferred from landing, leaf detail unreadable.
    hall.box(13.53,14.67,-4.855,-4.75,2.925,5.095,'wood',trim)
    hall.box(13.61,14.59,-4.88,-4.84,2.94,5.02,'wood','#504148')
    for x in [13.56,14.64]:
        hall.box(x-.052,x+.052,-4.95,-4.82,2.926,5.07,'wood',trim)
    hall.box(13.46,14.74,-4.965,-4.79,5.015,5.127,'wood',trim)
    hall.box(13.52,14.68,-5.01,-4.74,2.918,2.949,'wood','#85756d')
    # South catwalk and stair descending west along low wing
    deck = '#533339'
    hall.box(11.2,15.85,-6.33,-4.76,2.68,2.93,'wood',deck)
    for x in [11.33,13.27,15.76]:
        hall.box(x-.08,x+.08,-6.32,-6.16,-.89,3.95,'wood',iron)
    for z in [3.21,3.58,3.92]:
        hall.box(11.21,15.85,-6.35,-6.27,z,z+.09,'wood',deck)
        hall.box(15.72,15.8,-6.265,-4.77,z,z+.09,'wood',deck)
    for j in range(20):
        x = 10.95-.25*j
        z = 2.766-.164*j
        hall.box(x,x+.25,-6.26,-4.89,-.69 if j==19 else z-.164,z,'wood',deck)
        if j%4 == 0 or j==19:
            for y in [-6.25,-4.95]:
                hall.box(x-.035,x+.035,y-.04,y+.04,-.74 if j==19 else z-.2,z+1.06,'metal',iron)
    for y in [-6.25,-4.95]:
        for z in [-.16,.99]:
            hall.tube((11.2,y,2.87+z),(6.2,y,-.41+z),.063,n=6,slot='metal',color=iron)
    # Skylight pair on the south pitch at photo pixels (135,90), (155,86)
    for x in [9.1,13.1]:
        # Full-depth flashing straddles the underlying 3.07 / 4.66 pitch
        hall.extrude([(-3.95,6.25),(-2.42,7.258),(-2.42,7.376),(-3.95,6.368)],
                     x-.045,x+1.045,'metal','#706e68')
        hall.extrude([(-3.9,6.37),(-2.47,7.31),(-2.47,7.39),(-3.9,6.45)],
                     x,x+1,'glass','#505658')
    m.add(hall,yaw=.0423)
