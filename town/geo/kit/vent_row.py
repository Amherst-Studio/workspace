# Four small roof stacks with hooded tops on one rectangular curb, 2.2 m long. z=0 is the roof surface; the curb reaches 0.4 m below it.
NAME='vent_row';SIZE=(2.2,.7);KIND='unit'
CURB='#6e7377';STACK='#8b9096'
XS=(-.82,-.27,.27,.82)
def lod0(m):
    m.box(-1.1,1.1,-.35,.35,-.4,.12,'metal',CURB)
    for x in XS:
        m.lathe([(.12,.10),(.12,.52),(.22,.56),(.22,.60),(0.,.70)],n=10,center=(x,0),slot='metal',color=STACK)
def lod1(m):
    m.box(-1.1,1.1,-.35,.35,-.4,.12,'metal',CURB,skip='d')
    for x in XS:
        m.lathe([(.12,.10),(.12,.62),(0.,.70)],n=4,center=(x,0),slot='metal',color=STACK)
