# Plumbing vent: a short open pipe with a rubber boot.
NAME='vent_stack';SIZE=(.26,.42);KIND='roof'
PIPE='#5b5f61';BOOT='#2f3133';DARK='#101011'
import math
def lod0(m):
    m.lathe([(.14,-.11),(.10,0),(.065,.09)],n=10,slot='paint',color=BOOT)
    m.lathe([(.055,-.6),(.055,.42),(.04,.42),(.04,.30)],n=10,slot='paint',color=PIPE,smooth=False)
    m.poly([(.04*math.cos(i*math.pi/5),.04*math.sin(i*math.pi/5),.30) for i in range(10)],'paint',DARK)
def lod1(m):
    m.lathe([(.14,-.11),(.06,.09)],n=5,slot='paint',color=BOOT)
    m.tube((0,0,-.6),(0,0,.42),.06,n=5,slot='paint',color=PIPE,caps=False)
    m.poly([(.06*math.cos(i*2*math.pi/5),.06*math.sin(i*2*math.pi/5),.42) for i in range(5)],'paint',DARK)
