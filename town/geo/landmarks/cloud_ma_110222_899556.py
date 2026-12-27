"""Middle corridor cross gable with a square hipped entrance porch."""
from math import pi
from mesh import Mesh
NAME='middle_crossbuck'
IDS=['ma-110222_899556']

def build(b,lod,m,pieces):
    ivory='#e6e2df'
    wall='#e3ded8'
    slate='#39321d'
    shutter='#182c49'
    def gable(x,X,y,Y,r,h,e,E,turn=0):
        q=Mesh()
        q.box(x,X,y,Y,-1.08 if turn else -.97,.14 if turn else .16,'stone','#817a71')
        q.extrude([(y,.14 if turn else .16),(Y,.14 if turn else .16),(Y,E),(r,h),(y,e)],x,X,'board_batten',wall)
        for a,z,d in ((y,e,-.24),(Y,E,.24)):
            toe=z+(h-z)*d/(r-a)
            profile=[(a+d,toe),(r,h),(r,h+.125),(a+d,toe+.125)]
            q.extrude(profile,x-.21,X+.21,'roof_asphalt',slate)
            q.box(x-.19,X+.19,a-.08,a+.08,z-.16,z+.01,'paint',ivory)
            for end in (x-.19,X+.19):
                q.extrude([(i,j-.13) for i,j in profile],end-.033,end+.033,'paint',ivory)
        if not lod:
            for end in (x,X):
                for i in range(1,int((Y-y)/.315)):
                    u=y+i*.315
                    top=h+(u-r)*((e-h)/(y-r) if u<r else (E-h)/(Y-r))
                    q.box(end-.032,end+.032,u-.023,u+.023,.19,top-.08,'wood','#ebe6df')
        m.add(q,yaw=turn)
    gable(-9.62,1.2,-3.25,3.98,.14,6.47,3.74,3.87)
    gable(3.27,8.89,-2.37,4.3,.27,7,4.94,4.02)
    # After rotation local y runs west. The south face is the low x cap.
    gable(-6.17,5.28,-5.7,1.06,-2.34,7.27,4.48,4.5,pi/2)
    m.box(-1.56,-1.02,-6.18,-3.24,-.89,4.13,'board_batten',wall)
    m.box(-1.6,-1.01,-6.21,-3.28,4.11,4.23,'paint',ivory)
    for x,y,z in [(-3.42,.12,8.17),(3.64,.17,8.49)]:
        m.box(x-.31,x+.31,y-.32,y+.32,5.58,z,'brick','#945a43')
        m.box(x-.38,x+.38,y-.39,y+.39,z-.23,z-.07,'brick','#7f4d3d')
        if not lod:
            for u in (x-.16,x+.16):m.box(u-.09,u+.09,y-.11,y+.11,z,z+.075,'metal','#49433e')
    def sash(x,y,z,w,h,angle=0,blind=True,double=False):
        s=Mesh()
        a=w/2
        s.box(-a-.09,a+.09,-.083,.045,-.1,h+.09,'paint',ivory,skip='b')
        s.box(-a,a,-.099,-.08,0,h,'glass','#3d4851')
        east = x == 8.89
        if east:
            # Single upper sash, paired lower lights with one central divider.
            s.box(-a+.01,a-.01,-.137,-.091,.48*h,.52*h,'wood',ivory)
            if double:
                s.box(-.047,.047,-.15,-.088,.008,h-.008,'wood',ivory)
                s.box(-a-.19,a+.19,-.32,.016,h+.14,h+.215,'wood','#f1e9dc')
        if not lod:
            s.box(-a-.15,a+.15,-.21,-.075,h+.03,h+.16,'wood','#e7dfcf')
            s.box(-a-.13,a+.13,-.19,-.074,-.12,-.04,'wood',ivory)
        if not lod and not east:
            s.box(-a+.01,a-.01,-.126,-.092,.49*h,.52*h,'wood',ivory)
            s.box(-.014,.014,-.118,-.09,.012,h-.012,'wood',ivory)
            for j in (.25,.75):
                s.box(-a+.02,a-.02,-.115,-.092,j*h-.013,j*h+.013,'wood',ivory)
        if blind:
            for d in (-1,1):
                u=d*(a+.37)
                s.box(u-.24,u+.24,-.122,.02,-.03,h+.04,'wood',shutter)
                if not lod:
                    for j in (.03,h*.49,h-.07):
                        s.box(u-.245,u+.245,-.158,-.117,j,j+.08,'wood','#364056')
                    for j in [k for k in range(1,int(h/.075)) if abs(.075*k-.49*h)>.11]:
                        s.box(u-.19,u+.19,-.14,-.12,j*.075,j*.075+.024,'wood','#182844')
        m.add(s,(x,y,z),angle)
    sash(8.89,.86,1.12,1.65,1.64,pi/2,True,True)
    sash(8.89,.86,4.23,1.19,1.5,pi/2)
    for z,H in ((.19,.75),(2.96,1.06)):
        for d in (-1,1):
            m.tube((8.916,.86+d*.69,z),(8.916,.86-d*.69,z+H),.049,n=4,slot='wood',color=ivory)
        for y in (.15,1.57):m.box(8.865,8.979,y-.035,y+.035,z-.018,z+H+.018,'paint',ivory)
    for x in (.09,3.66):sash(x,-6.17,1.03,.93,1.69)
    sash(2.15,-6.17,4.45,.86,1.27,blind=False)
    for x in (-7.85,-4.92,-2.67):sash(x,-3.25,.97,.97,1.46,blind=False)
    for x in (-7.32,-3.64):sash(x,3.98,.95,.91,1.56,pi,False)
    sash(2.18,5.28,1.1,1.2,1.57,pi)
    sash(2.22,5.28,4.47,.9,1.2,pi,False)
    sash(7.25,4.3,1.09,.89,1.67,pi,False)
    sash(-9.62,.19,1.12,1.08,1.64,-pi/2,False)
    sash(-9.62,.23,4.14,.81,1.12,-pi/2,False)
    # Shallow return over the entrance, behind the porch hip.
    m.extrude([(-4.98,4.13),(-2.66,4.13),(-2.66,5.43),(-3.82,6.28),(-4.98,5.43)],3.61,5.81,'board_batten',wall)
    for y in (-5.14,-2.5):
        m.extrude([(y,5.32),(-3.82,6.29),(-3.82,6.41),(y,5.44)],3.52,5.98,'roof_asphalt',slate)
    sash(5.81,-3.82,4.21,.84,1.14,pi/2)
    sash(7.35,-2.37,1.04,.93,1.54)
    # The covered entry returns against the east wall of the transverse wing.
    # Recess the step between the corner posts, clear of the driveway.
    m.box(5.68,8.81,-5.4,-2.34,-.42,.39,'wood','#948270')
    for left,right in ((5.68,6.4),(8,8.81)):
        m.box(left,right,-5.67,-5.4,-.42,.39,'wood','#948270')
    m.box(5.68,5.81,-4.81,-3.43,.38,2.72,'wood',ivory)
    m.box(5.79,5.85,-4.68,-3.56,.39,2.59,'wood','#625044')
    m.box(5.84,5.88,-4.56,-3.68,1.33,2.46,'glass','#384048')
    m.box(5.84,5.94,-3.74,-3.65,1.17,1.25,'metal','#c4a76e')
    for x,y in ((8.61,-5.46),(8.61,-2.57),(5.96,-5.46)):
        m.box(x-.14,x+.14,y-.14,y+.14,-.52,.86,'wood',ivory)
        m.tube((x,y,.86),(x,y,2.96),.118,.092,n=8,slot='wood',color=ivory)
        for z in (.88,2.84):m.box(x-.153,x+.153,y-.153,y+.153,z,z+.105,'wood','#efe6da')
    if not lod:
        for y in (-5.46,-2.57):
            sign=1 if y < -4 else -1
            m.tube((8.61,y,2.53),(8.61,y+sign*.51,2.94),.062,n=4,slot='wood',color=ivory)
        m.box(6.12,6.28,-3.97,-3.8,2.69,2.96,'metal','#534835')
        m.box(6.14,6.26,-3.94,-3.83,2.57,2.69,'glass','#efdfc0')
    m.box(5.61,8.9,-5.77,-2.28,2.95,3.14,'wood',ivory)
    corners=[(5.46,-5.91,3.14),(9.04,-5.91,3.14),(9.04,-2.14,3.14),(5.46,-2.14,3.14)]
    peak=(7.24,-4.03,4)
    for a,d in zip(corners,corners[1:]+corners[:1]):
        m.poly([a,d,peak],'roof_asphalt','#ae854f')
        m.tube(a,peak,.041,n=5,slot='metal',color='#937860')
        m.tube(a,d,.066,n=4,slot='wood',color=ivory)
    m.poly(corners[::-1],'wood',ivory)
    # South walk at y=-6.00, measured centre grade -0.056 m.
    m.box(6.4,8,-5.70,-5.40,-.28,.24,'stone','#a1998d')
    m.box(6.4,8,-6.00,-5.70,-.31,.09,'stone','#a1998d')
