# Cellar bulkhead: two steel leaves on a sloped concrete frame, 1.5 m wide, reaching 1.7 m out from the wall; the top meets the wall at 0.85 m. The wall is at y=0; z=0 is the ground.
NAME='bulkhead_door';SIZE=(1.5,1.7);KIND='door'
CONC='#9d9a92';STEEL='#5d6468';TOP=.85;OUT=1.7;LOW=.06;T=.06
def frame(m):
    for s in(-1,1):m.extrude([(0,0),(-OUT,0),(-OUT,LOW),(0,TOP)],min(s*.70,s*.75),max(s*.70,s*.75),'concrete',CONC)
def lod0(m):
    frame(m)
    for a,b in((-.70,-.02),(.02,.70)):
        m.extrude([(0,TOP),(-OUT,LOW),(-OUT,0),(0,TOP-T)],a,b,'metal',STEEL)               # leaves
    for s in(-1,1):m.box(s*.30,s*.42,-OUT-.03,-OUT,.02,.05,'metal',STEEL,skip='b')        # pulls
def lod1(m):
    frame(m)
    m.extrude([(0,TOP),(-OUT,LOW),(-OUT,0),(0,TOP-T)],-.70,.70,'metal',STEEL)
