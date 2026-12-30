# Public interiors

The visitor sees the street through the entrance. The room origin is the center of the open jamb, in map meters. Positive local Y runs into the room. The room kit leaves the opening empty. In Unity, a `walk` entry declares either `hinge` or `sliding` in `access.doorType`. The leaf lives on the room root and the controller follows the player's existing world position. The tower elevator and unconverted rooms still use their existing access modes.

## Evidence and interpretation

| Site | Sources and constraints | Design choices to verify in the player |
|---|---|---|
| Antonio’s | [Shop gallery](https://antoniospizza.com/locations/amherst/) and [town design review](https://www.amherstma.gov/ArchiveCenter/ViewFile/Item/8257). The south opening uses the measured recess on toa-9591. | Tiled display, glass counter, red frame, warm local light. Counter length, furnishings and prep area are inferred. |
| CVS | [Downtown photographs](https://www.loc8nearme.com/massachusetts/amherst/cvs/435252/gallery/) and [permit B20210441](https://www.amherstma.gov/ArchiveCenter/ViewFile/Item/12904). The permit specifies two sets of automatic doors at the **rear**. | Front opening on toa-9718. Verify the rear vestibule separately. Product placement and aisle intervals are interpreted from photographs. |
| Home Depot | [Store 8452](https://www.homedepot.com/l/Hadley/MA/Hadley/01035/8452) and [Hadley gallery](https://www.loc8nearme.com/massachusetts/hadley/home-depot/788916/). Use the western glazed bay of the surveyed main entrance. | Orange racks, overhead numbered signs, steel roof and strip lighting. Department positions are approximate. Leave a cart bay near the door. |
| Walmart | [Store 2683](https://www.walmart.com/store/2683-hadley-ma) and [Mountain Farms site plan](https://dyknfksv5ixrq.cloudfront.net/wp-content/uploads/2016/06/Fact-Sheet_Hadley1.pdf). The game shell has a projecting entrance with two side bays. | Stock, register positions and apparel layout are inferred. The primary playable entrance is on the side of the vestibule. |
| Cinemark | [Landlord plan](https://spinosoreg.com/wp-content/uploads/2026/12/2026-11-01-HSM-WEB.jpg), [mall listing](https://hampshiremall.com/store/cinemark-theatres/) and [photo gallery](https://restaurantguru.com/Cinemark-At-Hampshire-Mall-and-XD-Hadley). | Approach through the common mall vestibule. Check lobby and auditorium proportions, seats and acoustic wall returns. Screen content is original. |
| Amherst Town Hall | [Town directory](https://www.amherstma.gov/321/Town-Buildings), [counter](https://www.amherstma.gov/DocumentCenter/View/55324/Central-Services-Counter-Info) and [entrance](https://www.amherstma.gov/DocumentCenter/View/56993/Presentation-to-SP-May-2021#page=60). | First-floor public lobby study only. Counter positions are inferred. The actual modeled west landing is about 31 cm inside the simplified footprint. No dimensioned plan verified. |
| Jones Library | [Existing conditions, plan and photo keys](https://www.joneslibrary.org/DocumentCenter/View/11872/Historical-and-Photographic-Documentation---Jones-Library-September-21-2025-PDF#page=53). | Pre-expansion Amity Street entrance, public ground-floor study. Check the glazed vestibule, walnut stair, returns desk and sight lines toward the atrium. Upper levels remain separate work. |

Lighting studies guide placement of practical lamps and daylight. Their proportions are not measurements. The game captures local HDR reflections with the existing box-projected Unity reflection probes. No third-party photos or panorama textures are bundled.

## Checks

The public doorway checks compare the room with the exterior actually used for the site. The simplified parcel outlines still supply the fallback where no detailed exterior is available.

| Site | Independent geometry checked |
|---|---|
| Town Hall and Jones | The locked near meshes in `world.bin` contain stone treads tagged −19 and −6. The upper surfaces are at 2.020 m and 5.831 m in world space. Check both sides of the original central door panels and the full landing below them. |
| Cinemark | The new opening cuts through the existing mall wall. Its distances from the wall at the left jamb, center and right jamb are −0.095, −0.006 and +0.084 m. All three must be within 0.10 m. The opening is a game design choice. |
| Home Depot | The full-width header spans a glazed bay with sidelights. Compare its center and ends with the detailed façade and ensure the moving opening fits inside. Slice the landmark 0.5 m below grade to recover the closed wall circuit beneath the glazing. |
| Walmart | The two original leaf frames share a 2.00 m header in a 3.60 m glazed bay. The 2.10 m moving opening differs from this header by 0.05 m per side. |

For the stores with missing parcel heights, take the lowest median of 4 m laser scan patches with at least 16 returns inside the room. For Cinemark use the lowest overlapping surveyed wing elevation from `src/hadley.json` relative to the 3DEP entrance grade. Also test the entire footprint against the projected modeled roof and metal caps. These checks assess game fit. They do not establish as-built ceiling elevations.

The checker reads stock world files from `Unity/Assets/StreamingAssets/Amherst` in the workspace. For a separately staged build, set `AMHERST_WORLD_DIR` to its corresponding directory. It checks the files against `asset-lock.json`. Missing or mismatched assets fail the affected checks.

Generate the rooms from this directory using Python with numpy, shapely and Pillow. Run a shade bake after changes to geometry. For example, with both repositories checked out at compatible revisions:

```sh
python rooms/antonios.py
blender -b --factory-startup --python-exit-code 1 -P render.py -- bake antonios
python check_public.py
python check.py antonios cvs homedepot walmart cinemark townhall library
python ../../Unity/tools/rooms19/pack.py . ../geo --only antonios
```

The public-room check tests fixed triangles, the connected walking surface and the Home Depot cart bay. The existing checker also checks budgets, shading, furnishings and survey fit. A player built with tests enabled accepts `-amherstTest -detail -rooms19Probe -doorwayProbe`. Verify both directions, attempts at adjacent walls, closed hours, two people at one opening, moving hand contact, and cart release and retrieval. Run the separate car boarding probe with `-amherstTest -detail -board52Probe`.
