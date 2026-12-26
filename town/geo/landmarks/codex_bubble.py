"""The Bubble, inflated season.
MEASURED footprint only. FOUND https://umassathletics.com/facilities
Winter practice dome, white membrane. INFERRED hip curves and seam spacing.
MADE UP height (absent in spring scan), airlock hardware and plant details.
"""
import math
from mesh import Mesh

NAME = 'codex_bubble'
IDS = ['ma-114494_903477']


def build(b, lod, m, pieces):
    shell = Mesh()
    n = 8 if lod else 18
    for i in range(n):
        def level(j):
            a = j * math.pi / (2*n)
            x = 36.55 * math.cos(a)
            return x, x+24.5, -.2+22.4*math.sin(a)
        x,y,z = level(i)
        u,v,h = level(i+1)
        for sign in (-1,1):
            for end in (False,True):
                def point(a,b,c,t):
                    return (-sign*t*a,sign*b,c) if end else (sign*a,sign*t*b,c)
                count = 1 if lod else (12 if end else 22)
                for k in range(count):
                    l,r = 2*k/count-1, 2*(k+1)/count-1
                    p = [point(x,y,z,l), point(x,y,z,r), point(u,v,h,r), point(u,v,h,l)]
                    if end and i == n-1:
                        p = [point(x,y,z,l),point(x,y,z,r),point(0,v,h,0)]
                    shell.poly(p,'roof_membrane','#e8e6e6' if k%2 else '#ebe9e9')
    def lock(origin_x,y,w,length,angle):
        f = Mesh()
        f.box(-w,w,0,length,-.7,3.24,'metal_panel','#d5d5d0',skip='fu')
        f.box(-w-.08,w+.08,-.1,length,3.24,3.39,'roof_membrane','#d9d9d1' if angle else '#ebeae7')
        for a,c in [(-w,-1),(1,w)]:
            f.box(a,c,0,.25,-.7,2.2,'metal_panel','#d5d5d0',skip='ulrd')
        f.box(-w,w,0,.25,2.2,3.24,'metal_panel','#d5d5d0',skip='udlr')
        f.box(-1,1,.19,.24,-.6,2.2,'metal','#626466')
        if not lod:
            for a in (-.95,0,.95):
                f.box(a-.04,a+.04,.025,.195,.04,2.16,'metal','#adb2b3')
            for a in (-.47,.47):
                f.box(a-.41,a+.41,.164,.2,.44,2.06,'glass','#41545a')
                f.box(a-.15,a+.15,.099,.17,1.96,2.04,'metal','#838685')
                x = a*.32
                f.tube((x,-.06,.86),(x,-.06,1.37),.019,slot='metal',color='#c7c9c9')
                for h in (.9,1.33):
                    f.tube((x,-.06,h),(x,.18,h),.02,slot='metal',color='#afb3b3')
            f.box(-.993,.993,-.1,.21,.01,.056,'metal','#afaead')
            f.box(-.994,.994,-.06,.2,2.12,2.23,'metal','#969996')
            f.box(-.28,.28,-.14,.02,2.52,2.69,'metal','#373b41')
            f.box(-.23,.23,-.15,-.08,2.54,2.63,'lit_glass','#fff1cd')
            f.box(-1.5,1.5,-1.3,.03,-.58,.018,'concrete','#a7a59b')
        shell.add(f,(origin_x,y,0),angle)
    lock(24.2,-75.4,2.46,15,0)
    lock(50,55,3.8,15,math.pi/2)
    for j in range(6):
        y = -5+j*6
        shell.box(39,46,y,y+4,-.45,2.65,'metal_panel','#b5b4ad')
        shell.box(35,40,y+.7,y+3.3,.5,2,'metal','#96958f')
    if not lod:
        for side in (-1,1):
            shell.box(side*36.46,side*36.64,-61,61,-.6,.28,'metal','#a6a6a0')
            for k in range(-10,11):
                shell.box(side*36.56,side*36.7,k*5.54-.09,k*5.54+.09,.16,.45,'metal','#646866')
    m.add(shell,(-.85,0,0),-.0678)
