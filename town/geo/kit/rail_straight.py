# One 1.2 m run of wood porch rail: moulded cap, sub rail, bottom rail and nine square balusters.
# Balusters are spaced 1.2/9 apart so that sections laid end to end keep one even rhythm.
NAME='rail_straight';SIZE=(1.2,.9);KIND='rail'
X=.6
def lod0(m):
    m.extrude([(-.045,.855),(.045,.855),(.045,.882),(.028,.9),(-.028,.9),(-.045,.882)],-X,X,'paint','trim')  # hand rail
    m.box(-X,X,-.025,.025,.815,.855,'paint','trim',skip='u')                                                 # sub rail
    m.box(-X,X,-.03,.03,.085,.155,'paint','trim')                                                            # bottom rail
    for i in range(9):
        x=(i-4)*1.2/9;m.box(x-.019,x+.019,-.019,.019,.155,.815,'paint','trim',skip='ud')
def lod1(m):
    m.box(-X,X,-.04,.04,.815,.9,'paint','trim',skip='lr')
    m.box(-X,X,-.03,.03,.085,.155,'paint','trim',skip='lr')
    for i in(-2,-1,0,1,2):
        x=i*.24;w=.034
        m.poly([(x-w,-.019,.155),(x+w,-.019,.155),(x+w,-.019,.815),(x-w,-.019,.815)],'paint','trim')
        m.poly([(x+w,.019,.155),(x-w,.019,.155),(x-w,.019,.815),(x+w,.019,.815)],'paint','trim')
