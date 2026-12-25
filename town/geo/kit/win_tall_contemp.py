# Tall fixed light of a contemporary building: dark aluminium frame with one low transom bar, deep outer lip and a thin metal sill. 0.9 x 2.4.
NAME='win_tall_contemp';SIZE=(.9,2.4);KIND='window'
W,H=SIZE
FR='#2b2e31';GL='#2a3943'
def lod0(m):
    w=W/2;o=.055;s=.045;t=.6
    for k in(-1,1):m.box(k*w,k*(w+o),-.09,0,0,H,'metal',FR,skip='bdu')             # projecting surround
    m.box(-w-o,w+o,-.09,0,H,H+o,'metal',FR,skip='b')
    m.box(-w-o,w+o,-.09,0,-o,0,'metal',FR,skip='b')
    m.extrude([(-.09,-o-.03),(-.12,-o-.035),(-.12,-o-.022),(-.09,-o)],-w-o-.015,w+o+.015,'metal','#5a5e62')
    for k in(-1,1):m.box(k*(w-s),k*w,-.04,0,0,H,'metal',FR,skip='bdu'+('r' if k>0 else 'l'))  # inner glazing frame
    for z0,z1 in((0,s),(t-s/2,t+s/2),(H-s,H)):m.box(-w+s,w-s,-.04,0,z0,z1,'metal',FR,skip='blr')
    for z0,z1 in((s,t-s/2),(t+s/2,H-s)):m.poly([(-w+s,-.022,z0),(w-s,-.022,z0),(w-s,-.022,z1),(-w+s,-.022,z1)],'glass',GL)
def lod1(m):
    w=W/2;o=.055
    m.box(-w-o,w+o,-.06,0,-o,H+o,'metal',FR,skip='b')
    for z0,z1 in((.045,.578),(.622,H-.045)):m.poly([(-w+.045,-.066,z0),(w-.045,-.066,z0),(w-.045,-.066,z1),(-w+.045,-.066,z1)],'glass',GL)
