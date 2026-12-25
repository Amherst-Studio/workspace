# Tuscan porch column, 0.26 at the foot, tapering with entasis: square plinth, torus, necking, echinus, abacus.
NAME='column_tuscan';SIZE=(.36,2.6);KIND='column'
def lod0(m):
    m.box(-.18,.18,-.18,.18,0,.075,'paint','trim',skip='d')
    m.lathe([(.15,.075),(.172,.105),(.162,.14),(.138,.155),(.13,.185),          # torus and fillet
             (.131,.75),(.126,1.3),(.118,1.85),(.107,2.38),                                 # shaft, swelling low down
             (.122,2.4),(.107,2.42),(.11,2.465),(.142,2.495),(.155,2.53)],n=14)                          # astragal, neck, echinus
    m.box(-.17,.17,-.17,.17,2.53,2.6,'paint','trim')
def lod1(m):
    m.box(-.17,.17,-.17,.17,0,.13,'paint','trim',skip='d')
    m.lathe([(.138,.13),(.114,2.48)],n=6)
    m.box(-.16,.16,-.16,.16,2.48,2.6,'paint','trim')
