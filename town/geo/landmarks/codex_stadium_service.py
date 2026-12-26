"""Stadium Facilities Building south of the scoreboard and parking court.
MEASURED USGS 2024 flat deck, seven fans and stack.
FOUND Esri World Imagery, white roof and dark service paths.
INFERRED north entrance from approach. MADE UP block walls, openings and hardware.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))
from old_campus_common import face, bx, wall, W, turned, lamp, louvre

NAME = 'codex_stadium_service'
IDS = ['toa-9628']
DETAIL = True


def detail(f,L,side,entries,windows):
    for x in windows:
        for a in (x-.8,x+.71):
            bx(f,a,a+.09,-.05,.05,1.65,2.56,TRIM,'metal')
        bx(f,x-.88,x+.88,-.12,.14,1.59,1.687,'#aa9f89','concrete')
        bx(f,x-.92,x+.92,0,.07,2.524,2.68,'#c9c4b6','concrete')
        bx(f,x-.035,x+.035,-.18,-.05,1.7,2.51,TRIM,'metal')
    for x in entries:
        pair = side in ('east','north')
        r = 1.04 if pair else .535
        for a in (x-r-.07,x+r-.02):
            bx(f,a,a+.09,-.19,.055,.06,2.22,TRIM,'metal')
        bx(f,x-r-.11,x+r+.11,-.2,.1,2.173,2.29,TRIM,'metal')
        bx(f,x-r+.012,x+r-.012,-.21,.14,.065,.1,'#aaa69c','metal')
        bx(f,x-r-.28,x+r+.28,0,1.22,-.19,.075,'#b8b2a7','concrete')
        for a in ([-.52,.52] if pair else [0]):
            bx(f,x+a-.32,x+a+.02,-.2,-.12,1.98,2.065,'#87857d','metal')
            h = x+a+(.3 if a<=0 else -.3)
            f.tube((h,-.012,.98),(h,-.012,1.39),.021,slot='metal',color='#b5b6b2')
            for z in (1,1.36):
                f.tube((h,-.012,z),(h,.22,z),.023,slot='metal',color='#b5b6b2')
        lamp(f,x+r+.38,2.36)
        if side=='north' and x in (31,79):
            bx(f,x-1.65,x+1.65,-.03,1.28,2.79,2.93,'#813542','metal_panel','')
            for k in (-1,1):
                a = x+k*1.28
                f.tube((a,-.03,2.39),(a,-1.13,2.8),.038,slot='metal',color=TRIM)
    for x in range(6,int(L),12):
        if all(abs(x-a)>1.65 for a in entries+windows):
            bx(f,x,x+.042,0,.026,-.12,3.14,'#716b62','block')
    if side=='south':
        for x in [7,21,45,78,96,102]:
            louvre(f,x,1.68,1.31,2.41)
        for x in (53,53.5,54):
            bx(f,x,x+.41,0,.23,1.08,1.71,'#797b75','metal')
            f.tube((x+.2,-.1,.03),(x+.2,-.1,1.1),.043,slot='metal',color=TRIM)
    if side=='east':
        for x in (5.9,9.5):
            f.tube((x,-1.41,0),(x,-1.41,1.08),.085,slot='metal',color='#c19b42')


TRIM = '#645d57'
LEAF = '#78333f'
DECK = '#e4deda'
PAD = '#79845a'


def facade(f,L,side,lod):
    # Distances are measured along each elevation from its left corner.
    entries = {'north':[12.3,31,55,79,97.6], 'south':[34.8,51,66.8],
               'east':[7.7], 'west':[5.4]}[side]
    windows = {'north':[26.8,29,33.2,35.4,74.7,76.9,81.1,83.3],
               'south':[30,37.3,39.6,70,72.3],'east':[], 'west':[9,11.1]}[side]
    openings = [W(x,1.52,1.68,2.53,frame=TRIM,bars=(1,0),head=None,sill=False)
                for x in windows]
    for x in entries:
        pair = side=='north' or side=='east'
        openings.append(W(x,2.08 if pair else 1.07,.08,2.18,door=True,leaf=LEAF,
                          depth=.24,frame=TRIM,glass='#344349'))
    wall(f,L,-.85,3.6,'#bcb4a3',openings,lod,'block')
    bx(f,0,L,0,.09,3.15,3.6,'#aba494','concrete')
    bx(f,0,L,0,.13,3.59,3.76,'#cdcac1','metal')
    if not lod and DETAIL:
        detail(f,L,side,entries,windows)


def draw(m,b,lod,pieces):
    ring = [(-55,-7.73),(55,-7.73),(55,7.73),(-55,7.73)]
    for i,side in enumerate(['south','east','north','west']):
        face(m,ring[i],ring[(i+1)%4],lambda f,L:facade(f,L,side,lod))
    m.box(-55,55,-7.73,7.73,3.56,3.66,'roof_membrane',DECK,skip='dlrfb')
    def mat(a,b,c,d):
        m.box(a,b,c,d,3.66,3.69,'roof_membrane',PAD,skip='d')
    mat(-37.9,37.9,-1.32,-.52)
    mat(37.9,55,1.85,2.65)
    for j in range(-3,4):
        x = j*12.3
        mat(x-1.7,x+1.7,-.52,2.65)
        m.box(x-.76,x+.76,.18,1.72,3.69,4.22,'metal_panel','#a29f95')
        m.box(x-.82,x+.82,.11,1.79,4.22,4.38,'metal_panel','#e8e7e1')
        if not lod:
            m.tube((x,1.34,4.38),(x,1.34,4.46),.28,n=12,slot='metal',color='#505351')
    m.box(-15.8,-14.4,2.1,3.8,3.65,5.61,'block','#857c6d')
    m.box(-15.91,-14.29,1.99,3.91,5.61,5.8,'metal','#514f48')


draw.angle = -3.92
build = turned(draw)
