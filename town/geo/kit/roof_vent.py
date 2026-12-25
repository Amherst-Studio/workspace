# Low static box vent with an overhanging hood.
NAME='roof_vent';SIZE=(.5,.24);KIND='roof'
BODY='#4a4d50';HOOD='#5d6164';DARK='#151617'
def lod0(m):
    m.box(-.28,.28,-.28,.28,-.6,-.0,'metal',BODY,skip='du')
    m.poly([(-.28,-.28,0),(.28,-.28,0),(.28,.28,0),(-.28,.28,0)],'metal',BODY)     # flange
    m.box(-.19,.19,-.19,.19,0,.13,'paint',DARK,skip='du')                          # screened throat
    b=[(-.25,-.25,.13),(.25,-.25,.13),(.25,.25,.13),(-.25,.25,.13)]
    r=[(x,y,.17) for x,y,z in b];t=[(x*.62,y*.62,.24) for x,y,z in b]
    m.poly(b[::-1],'metal',BODY)
    for i in range(4):
        j=(i+1)%4;m.poly([b[i],b[j],r[j],r[i]],'metal',HOOD);m.poly([r[i],r[j],t[j],t[i]],'metal',HOOD)
    m.poly(t,'metal',HOOD)
def lod1(m):
    m.box(-.19,.19,-.19,.19,-.6,.13,'paint',DARK,skip='du')
    m.box(-.25,.25,-.25,.25,.13,.22,'metal',HOOD)
