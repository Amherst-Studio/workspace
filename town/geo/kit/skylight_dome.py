# Shallow glazed dome on a 1.2 m square curb, 0.31 m proud of the curb. z=0 is the roof surface; the curb reaches 0.4 m below it.
NAME='skylight_dome';SIZE=(1.2,1.2);KIND='unit'
CURB='#6e7377';BAND='#8c9296';GLASS='#a9cbd9'
def lod0(m):
    m.box(-.6,.6,-.6,.6,-.4,.25,'metal',CURB)                                              # curb 1.2 square
    m.lathe([(.52,.25),(.52,.29)],n=16,slot='metal',color=BAND)                           # metal band under the glazing
    m.lathe([(.52,.29),(.47,.36),(.40,.43),(.28,.505),(.14,.545),(0.,.56)],n=16,slot='glass',color=GLASS)
def lod1(m):
    m.box(-.6,.6,-.6,.6,-.4,.25,'metal',CURB,skip='d')
    m.lathe([(.52,.25),(.52,.29)],n=6,slot='metal',color=BAND)
    m.lathe([(.52,.29),(.44,.40),(.28,.505),(0.,.56)],n=6,slot='glass',color=GLASS)
