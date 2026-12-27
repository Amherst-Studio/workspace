"""Hadley field barn. Measured gable, aerial green roof, designed curing shutters and sliding end doors."""
import math
from mesh import Mesh

IDS = ["ma-109759_899998"]
NAME = "cloud_ma-109759_899998"


def build(b, lod, m, pieces):
    barn = Mesh()
    wood, trim, iron = '#834838', '#c1aa83', '#383937'
    # Ridge sits south of the roofprint axis. Four small light spots on the cap.
    barn.extrude([(-5.17,5.48),(-.55,8.56),(5.12,4.90),(5.12,4.75),
                  (-.55,8.44),(-5.17,5.33)],-23.46,23.46,'roof_seam','#758774')
    barn.box(-23.5,23.5,-.7,-.4,8.49,8.6,'metal','#667869')
    for x in (-17,-8.5,0,8.5):
        barn.box(x-.21,x+.21,-.81,-.29,8.38,8.78,'metal',iron)
        barn.box(x-.3,x+.3,-.9,-.2,8.78,8.87,'metal','#c3c3af')
    for s in (-1,1):
        side = Mesh()
        h = 5.43 if s<0 else 4.86
        side.box(-23.25,23.25,0,.13,-1.2,.26,'stone','#858172',skip='lru')
        side.box(-23.25,23.25,0,.13,.26,h,'board_batten',wood,skip='lrd')
        for n in range(16):
            x=(n-7.5)*2.9
            side.box(x-1.42,x-1.29,-.075,.01,.22,h-.1,'wood','#623931')
            # Paired hinged ventilation boards in each bent.
            for dx in (-.67,.67):
                u=x+dx
                side.box(u-.34,u+.34,-.035,0,.54,h-.56,'wood','#352b26')
                if not lod:
                    depth=.18 if (n+(s>0))%5==0 else .065
                    side.box(u-.33,u+.26,-depth,-.035,.56,h-.58,'wood','#975440' if n%3 else '#884837')
                    for z in (1,h-1):
                        side.box(u-.38,u+.08,-depth-.03,-depth,z,z+.055,'metal',iron)
        side.box(-23.26,23.26,-.13,.04,h-.23,h-.045,'wood',trim)
        barn.add(side,(0,s*4.95,0),math.pi if s>0 else 0)
        end=Mesh()
        peak=-.55*s
        end.poly([(-4.95,0,.2),(4.95,0,.2),(4.95,0,5.44 if s<0 else 4.86),
                  (peak,0,8.44),(-4.95,0,4.86 if s<0 else 5.44)],'board_batten',wood)
        end.box(-4.95,4.95,0,.15,-1.2,.2,'stone','#858172',skip='lr')
        end.box(-4.7,4.7,-.19,.04,4.28,4.42,'metal',iron)
        for d in (-1,1):
            x=d*1.1
            end.box(x-1.09,x+1.09,-.11,.013,.045,4.22,'wood','#613932')
            for z in (.16,2.05,4.03):
                end.box(x-1.08,x+1.08,-.17,-.105,z,z+.13,'wood',trim)
            for u in (x-1,x+1,d*4.83):
                end.box(u-.07,u+.07,-.164,.022,.05,4.24 if abs(u)<3 else 4.83,'wood',trim)
            if not lod:
                for z in (.3,2.19):
                    end.tube((x-d,-.145,z),(x+d,-.145,z+1.73),.087,n=4,slot='wood',color=trim)
                end.box(.16*d,.21*d,-.26,-.098,.94,1.38,'metal',iron)
                end.box(x-.07,x+.07,-.21,-.102,3.83,4.44,'metal',iron)
                end.tube((x,-.24,4.37),(x,-.17,4.37),.105,slot='metal',color=iron)
            end.tube((peak,-.09,8.42),(d*5,-.09,5.39 if d*s<0 else 4.8),.115,n=4,slot='wood',color=trim)
        if not lod:
            end.extrude([(-1.35,-.35),(.075,-.35),(.075,.04),(-.2,.04),(-1.35,-.1)],
                        -2.23,2.23,'concrete','#999388')
            if s < 0:
                for x in (-2.78,2.78):
                    end.tube((x,0,3.35),(x,-.37,3.35),.038,slot='metal',color=iron)
                    end.lathe([(.11,3.04),(.11,3.18)],center=(x,-.37),slot='lit_glass',color='#efcf93')
                    end.lathe([(.29,3.16),(.07,3.31),(.055,3.37)],center=(x,-.37),slot='metal',color=iron)
        end.box(-.72,.72,-.05,.03,5.4,6.73,'wood',iron)
        for j in range(8):
            end.box(-.74,.74,-.11,-.044,5.42+j*.16,5.50+j*.16,'wood',trim)
        barn.add(end,(s*23.25,0,0),s*math.pi/2)
    m.add(barn,yaw=.0667)
