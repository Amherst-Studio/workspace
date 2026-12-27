"""Small yellow office by the east side of the parking court."""
from math import pi, radians
from mesh import Mesh

IDS = ['ma-111514_900077']
NAME = 'hadley_yellow_office'


def build(b, lod, m, pieces):
    office = Mesh()
    box = office.box
    butter, ivory, umber = '#e5dfce', '#edebe5', '#735d59'
    panes, oak, frame = '#273139', '#b5966a', '#d6d4cc'
    # The left front wall stands slightly forward. Only the canopy continues
    # past it in the middle, with open space underneath.
    for x,r,f in [(-5.86,-1.58,-4.085),(-1.58,6,-3.49)]:
        box(x,r,f,4.31,-.48,.62,'block','#716452')
        office.extrude([(f,.62),(4.31,.62),(4.31,3.82),(.26,6.19),
                        (f,6.19-(.26-f)*.58)],x,r,'clapboard',butter)
    for x,r,f in [(-6.15,-1.59,-4.48),(-1.59,2.32,-5.14),(2.32,6.28,-4.48)]:
        edge=6.32-(.26-f)*.58
        for l,h,z,t in [(f,.26,edge,6.32),(.26,4.65,6.32,3.77)]:
            office.extrude([(l,z),(h,t),(h,t-.07),(l,z-.07)],x,r,'roof_asphalt',umber)
            office.extrude([(l,z-.07),(h,t-.07),(h,t-.215),(l,z-.215)],x,r,'paint',ivory)
        box(x+.015,r-.015,f-.055,f,edge-.245,edge-.08,'metal',ivory)
    box(-1.66,-1.02,.02,.7,5.88,7.32,'brick','#7f473a')
    box(-1.71,-.97,-.03,.75,7.32,7.43,'brick','#693d33')
    office.tube((-4.2,-1.12,5.39),(-4.2,-1.12,6.15),.055,n=8,slot='metal',color='#514c48')

    def pair(x,y,yaw=0,sill=1.58,w=.69,h=1.45):
        q=Mesh()
        q.box(-w,w,-.045,.01,sill,sill+h,'glass',panes)
        for t in [-w,0,w]:
            q.box(t-.046,t+.046,-.155,-.037,sill,sill+h,'paint',frame)
        q.box(-w-.085,w+.085,-.19,.01,sill-.09,sill,'paint',ivory)
        q.box(-w-.072,w+.072,-.16,.01,sill+h,sill+h+.09,'paint',ivory)
        if not lod:
            for l,r in [(-w+.046,-.046),(.046,w-.046)]:
                q.box(l,r,-.088,-.045,sill+h*.48,sill+h*.51,'wood',frame)
                q.box(l,r,-.081,-.045,sill+h-.065,sill+h,'wood',frame)
                q.box(l+.018,l+.052,-.07,-.045,sill+.03,sill+h-.07,'paint','#949896')
        office.add(q,(x,y,0),yaw)
    pair(-3.82,-4.09)
    pair(3.95,-3.5)
    pair(-5.87,.98,-pi/2,1.64,.58,1.24)
    pair(6.01,-1.49,pi/2,1.55,.6,1.39)
    pair(6.01,2.25,pi/2,1.55,.6,1.39)
    pair(-3.92,4.32,pi,1.4,.61,1.27)
    pair(-1.26,4.32,pi,1.75,.53,.96)
    pair(3.8,4.32,pi,1.4,.61,1.27)

    # Two square supports and a storm door behind the stair.
    for x in [-1.39,2.12]:
        box(x-.066,x+.066,-5.09,-4.96,-.36,3.07,'paint',ivory)
        box(x-.093,x+.093,-5.12,-4.93,2.88,3.06,'wood',ivory)
    box(-1.51,2.24,-5.09,-4.89,2.98,3.11,'wood',ivory)
    box(-.2,.74,-3.55,-3.48,.84,2.94,'wood','#65564b')
    box(-.106,.646,-3.59,-3.55,1.02,2.82,'glass','#36383c')
    for x in [-.246,.786]:
        box(x-.046,x+.046,-3.68,-3.49,.84,2.94,'paint',ivory)
    box(-.32,.86,-3.69,-3.48,2.94,3.055,'paint',ivory)
    box(-.31,.85,-3.74,-3.48,.80,.84,'metal',frame)
    box(.61,.68,-3.71,-3.54,1.77,1.9,'metal','#a59673')
    box(.12,.41,-3.64,-3.47,3.10,3.22,'metal','#453f36')
    box(.15,.38,-3.65,-3.52,3.055,3.10,'glass','#eedfbc')
    for j in range(5):
        y = -6.12+j*.296
        box(-.34,.88,y,-3.5,-.3 if j==0 else j*.16,(j+1)*.16,
            'concrete' if j<2 else 'wood','#938779' if j<2 else '#927459')
        if not lod:
            box(-.355,.895,y-.02,y+.045,(j+1)*.16-.035,(j+1)*.16+.012,'wood',oak)
    for x in [-.312,.852]:
        for y,z in [(-5.79,1.12),(-4.9,1.61),(-3.78,1.61)]:
            box(x-.04,x+.04,y-.04,y+.04,-.31,z,'wood','#856548')
        office.extrude([(-5.89,1.04),(-4.91,1.58),(-3.7,1.58),(-3.7,1.67),
                        (-4.91,1.67),(-5.89,1.13)],x-.055,x+.055,'wood',oak)
    if not lod:
        for x,y in [(-5.8,-4.49),(5.94,-4.49),(-5.8,4.64),(5.94,4.64)]:
            box(x-.042,x+.042,y-.04,y+.04,-.44,3.61 if y>0 else 3.39,'metal',ivory)
        for x,y in [(-5.78,-4.1),(5.92,-3.51),(-5.78,4.32),(5.92,4.32)]:
            box(x-.068,x+.068,y-.038,y+.038,.61,3.91 if y<0 else 3.78,'paint',ivory)
        box(-2.88,-2.64,-4.23,-4.08,.89,1.15,'metal','#564d43')
        box(-2.80,-2.74,-4.2,-4.14,-.23,.89,'metal','#72685b')
        box(1.31,1.68,4.29,4.49,.83,1.39,'metal','#75766d')
        box(1.45,1.52,4.35,4.42,-.4,.83,'metal','#545751')
        for x in [-5.87,6.01]:
            for j in range(9):
                box(x-.062,x+.062,-.07,.59,4.32+j*.062,4.36+j*.062,'wood',ivory)
    m.add(office,yaw=radians(-151))
