# Ground-level air-conditioning condenser: 0.85 m cabinet on a 0.08 m concrete slab, louvred front, fan shroud with a dark grille and hub on top. The wall is at y=0 behind it; z=0 is the ground.
NAME='ac_condenser';SIZE=(.95,1.0);KIND='unit'
CASE='#d9dad4';DARK='#2a2e31';HUB='#8c9196';SLAB='#9e9b94'
def shroud(m,n=20):
    m.lathe([(.31,.93),(.31,.99),(.26,1.0)],n=n,center=(0,-.425),slot='metal_panel',color=CASE)   # fan shroud
def lod0(m):
    m.box(-.475,.475,-.92,0,0,.08,'concrete',SLAB,skip='b')                 # slab
    m.box(-.425,.425,-.85,0,.08,.93,'metal_panel',CASE)                    # cabinet
    for z in(.22,.33,.44,.55,.66,.77):                                      # louvres on the front
        m.box(-.33,.33,-.858,-.85,z,z+.025,'metal_panel',DARK,skip='b')
    shroud(m)
    m.lathe([(.27,.935),(0,.935)],n=20,center=(0,-.425),slot='metal',color=DARK)                  # grille
    m.lathe([(.05,.935),(.05,.97),(0,.985)],n=12,center=(0,-.425),slot='metal',color=HUB)         # hub
def lod1(m):
    m.box(-.475,.475,-.92,0,0,.08,'concrete',SLAB,skip='b')
    m.box(-.425,.425,-.85,0,.08,.93,'metal_panel',CASE)
    for z in(.28,.58):m.poly([(-.33,-.856,z),(.33,-.856,z),(.33,-.856,z+.11),(-.33,-.856,z+.11)],'metal_panel','#7d8082')
    shroud(m,8)
