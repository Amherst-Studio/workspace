# Victorian spindle frieze, hung under a porch beam: z=0 is its TOP, it reaches down 0.35.
# Eleven beaded spindles 0.1 apart; sections laid end to end at 1.2 m keep the spacing.
NAME='frieze_spindle';SIZE=(1.2,.35);KIND='rail'
def lod0(m):
    m.box(-.6,.6,-.028,.028,-.04,0,'paint','trim')
    m.box(-.6,.6,-.028,.028,-.35,-.305,'paint','trim')
    for i in range(11):
        m.lathe([(.014,-.305),(.014,-.215),(.028,-.172),(.014,-.13),(.014,-.04)],n=5,center=((i-5)*.1,0))
def lod1(m):
    m.box(-.6,.6,-.028,.028,-.04,0,'paint','trim',skip='lr')
    m.box(-.6,.6,-.028,.028,-.35,-.305,'paint','trim',skip='lr')
    for i in range(6):
        x=-.5+i*.2;w=.028
        m.poly([(x-w,-.014,-.305),(x+w,-.014,-.305),(x+w,-.014,-.04),(x-w,-.014,-.04)],'paint','trim')
        m.poly([(x+w,.014,-.305),(x-w,.014,-.305),(x-w,.014,-.04),(x+w,.014,-.04)],'paint','trim')
