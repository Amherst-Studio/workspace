"""Where the kitchen crew takes a break: a bent chair, an upturned bucket and a coffee can of butts."""
from _parts import *
NAME = 'smoke_corner'; KIND = 'prop'; LIE = True
def lod0(m):
    c = '#7d8184'
    for x in (-.55, -.15):
        rod(m, (x, -.2, 0), (x, -.18, .45), .013, c); rod(m, (x, .22, 0), (x, .26, .86), .013, c); rod(m, (x, -.18, .44), (x, .235, .44), .012, c)
    plate(m, [(-.56, -.2, .45), (-.14, -.2, .45), (-.14, .22, .44), (-.56, .22, .44)], .035, 'paint', '#6d2d2a'); plate(m, [(-.55, .225, .56), (-.15, .225, .56), (-.15, .25, .84), (-.55, .25, .84)], .03, 'paint', '#6d2d2a')
    m.lathe([(.15, 0), (.13, .36)], n=12, center=(.3, -.05), slot='metal_panel', color='#d8d6cc'); disc(m, .3, -.05, .36, .13, '#c9c7bd', 12, 'metal_panel')
    m.lathe([(.075, 0), (.075, .17)], n=10, center=(.05, -.32), slot='metal', color='#8a3b2e'); disc(m, .05, -.32, .14, .074, '#b5ab98', 10, 'concrete')
def lod1(m): plate(m, [(-.56, -.2, .45), (-.14, -.2, .45), (-.14, .22, .44), (-.56, .22, .44)], .035, 'paint', '#6d2d2a'); plate(m, [(-.55, .225, .56), (-.15, .225, .56), (-.15, .25, .84), (-.55, .25, .84)], .03, 'paint', '#6d2d2a'); m.box(-.55, -.15, -.18, -.17, 0, .44, 'metal', '#7d8184', 'ud'); m.box(.18, .42, -.17, .07, 0, .36, 'metal_panel', '#d8d6cc', 'd')
