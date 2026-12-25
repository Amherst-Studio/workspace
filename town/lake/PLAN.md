# Lake Wyola: the plan

![The strip on the 2025 aerial picture](../review/lake/plan.jpg)
White: new cells. Yellow: the drive. Red: where the old terrain ends (y -9300). Picture: MassGIS 2025, public.

## The strip
**172 cells of 144 m, 3.57 km²**: a ribbon two or three cells wide along the road, then the lake with 120 m of wood round it. 156 of them reach beyond the old terrain. Narrower is not possible without seeing the end of the wood from the road; the return loop over the gravel part of Wendell Road would cost about 58 cells (1.2 km²) more and is left out.
Around it lies a **far skirt**: coarse ground (24 m grid) with a canopy and nothing else, x 5000 to 9900, y -14600 to -9300, so that the ridges across the water are the real ones.

The lake reaches from x 6495 to 7400 and from y -13157 to -11776, middle about (6995, -12363), 51.7 ha (127.8 acres; published 128). That is 550 m east of the point named in the task.

## The way there
Inside the old map: Leverett Road or Pelham Hill Road to Shutesbury centre, near (8640, -6900). (That these roads are in the old map is inferred from its extent; the list of its roads is not in this repository.) Then, all new, **6.1 km, about 8 minutes at 45 km/h**:

| Road | Length | What the driver sees |
|---|---|---|
| Wendell Road, from (8480, -8400) | 1.8 km, paved, 6.1 m | the plateau at 378 m: houses in clearings, two or three small fields, stone walls, birch and oak wood; almost level |
| Locks Pond Road, from the fork (7991, -10029) | 3.1 km, paved, 6.1 m | a field, then nothing but wood, pines and hemlocks closing in; downhill by 120 m, at most 11 %; past South Brook; cottage lanes on the right and the first water between trunks |
| Lakeview Road, from the junction by the dam (6410, -12470) | 1.2 km, paved, 6.7 m | the dam, cottages right at the water, then the view opens over the beach to the whole lake; the park; Fiske Brook at the north end |

Side roads to drive: Randall Road to the boat ramp, Lake Drive, Shore Drive, Merrill Drive and the short cottage lanes, most of them gravel and 4 m wide.
Where a road leaves the strip (North Leverett Road, Wendell Road north and its gravel part, Lockes Village Road and others) it ends in a closed road or bends out of sight; those ends are invented and listed in `INTEGRATE.md`.

## Recorded, inferred, invented
| Recorded | Source |
|---|---|
| Ground at 1 m, water at 253.54 m | USGS 3D Elevation Program, survey of 2024 or earlier; public domain |
| Depth, eight contours from 6,164 soundings, deepest 35 ft | MassWildlife 2016, through MassGIS |
| Roads, names, surface widths, paved or gravel | MassDOT through MassGIS |
| Streams, ponds, bogs, wood by kind | MassGIS, MassDEP, USGS; land cover of 2016 |
| Outlines of 384 buildings (190 within 80 m of the water) | MassGIS building structures |
| Roof heights and shapes, tree heights | state laser scan of 2015, USGS, public domain |
| Docks, beach, paths, drives, ramp, islands | seen on the MassGIS aerial picture of 2025; traced or found by script |

MassGIS data are free to use with the source named. OpenStreetMap could not be reached from here and is not used.

**Inferred:** road centre lines smoothed, drives between road and house, kind of tree from cover class and scan, house fronts from the scan and from where the water or the road is.
**Invented:** colours, windows and doors of all cottages, every garden, what stands on docks, reeds and stones beyond what the picture shows, all signs. The three houses of `LAKE.md` follow the owner's words.

## The three houses
Their place is **one line of data** (`out/friend.json`). The default stretch is chosen by a rule (a gentle slope with room for three houses and a dock), not by comparing the description with real houses, and I will not try to find out which they are. No names, numbers or addresses are kept; no owner or assessor record is opened.

## The join
Compared with the three pieces of the game's map in the repository, the game's ground is this same survey less 95.00 m (median -95.00 in all three; spread 9 to 19 cm). The new ground therefore starts from the same numbers and is bent to the old edge over 150 m. To prove it without a step I need the edge itself: `edge/REQUEST.md`. **Until then the join is inferred, not proven.**
