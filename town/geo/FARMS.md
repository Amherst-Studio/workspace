# Farm buildings in Amherst and Hadley

Barns, tobacco sheds, greenhouses, halls and storage rows without a model of their own. The town's records call most of them "house" and give them the style and year of the house on the same lot, so the house kit drew them as barracks with rows of windows.

| File | Does |
| --- | --- |
| `engine/farm.py` | Decides from measured data which record is a farm building, and of which kind. Prints the counts; `--ids tobacco` lists one kind. |
| `engine/farmbuild.py` | Draws each kind, near and far. |
| `engine/compile.py` | Asks `farm.kind()` first. Every other record takes the house route as before. |

Protected records and buildings with a model of their own keep priority. The original Hadley survey is described below the Amherst section.

## Amherst agricultural buildings

The Amherst pass checks the whole building inventory. It requires the agricultural or horticultural land designation and an unstyled large structure with a nearly rectangular, four-corner survey. Named buildings, homes, stairs, porches, decks, holes, protected records, authored models and sites less than 10 m from the street are excluded. Amherst gets its own groups and colours so the Hadley generator keeps its earlier choices.

The current selection covers 38 existing buildings in 13 cells. Every one has the same packed origin, wall ring and replacement anchors as the Sprint 33 data. The sample pack uses 61,908 near and 1,314 far triangles. It adds no ground collision outlines. Alternate roof details, board colours and ventilator positions come from the existing seeded farm kit. The new buildings have no added lean-tos or swinging door leaves projecting into the yard.

| Exterior | Count | Evidence |
| --- | ---: | --- |
| Ventilated drying shed | 9 | Single gables with roof-fit confidence of at least 0.9, high eaves, 8.5–12 m widths and length at least 2.3 times the width. [West fields](https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/Massachusetts_Aerial_Imagery_2025_CIR/MapServer/tile/17/48458/39124) and [east fields](https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/Massachusetts_Aerial_Imagery_2025_CIR/MapServer/tile/17/48459/39139) show isolated long roofs. |
| Timber barn | 2 | The same roof tests on shorter, steeply pitched buildings. [North](https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/Massachusetts_Aerial_Imagery_2025_CIR/MapServer/tile/17/48455/39132) and [south](https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/Massachusetts_Aerial_Imagery_2025_CIR/MapServer/tile/17/48499/39142). |
| Farm hall | 1 | A wide, low-pitch gable [beside a longer shed](https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/Massachusetts_Aerial_Imagery_2025_CIR/MapServer/tile/17/48457/39123). |
| Hoop greenhouse | 26 | [Western rows](https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/Massachusetts_Aerial_Imagery_2025_CIR/MapServer/tile/19/193822/156494), [northern pair](https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/Massachusetts_Aerial_Imagery_2025_CIR/MapServer/tile/19/193817/156496) and [southern group](https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/Massachusetts_Aerial_Imagery_2025_CIR/MapServer/tile/19/193995/156547) show repeated roof ribs. Only aligned pairs or groups separated by 1–8 m aisles qualify. Each tunnel follows its measured footprint and uses an estimated 3.6 m arch because these roofs lack a fitted height. |

On the Amherst tunnels the opaque roof film dips 45 mm at midspan between hoops. The frame bands share edges with the film to avoid flicker. The near view includes screened sides, rolled curtains, framed doors and louvres. These are inferred details. The far view keeps the arch, shaded sides and closed doors. The Hadley greenhouse kit is unchanged.

These are exterior interpretations of the survey and MassGIS spring 2025 colour-infrared images. The imagery does not establish what a building stores, what farmers grow or whether any structure remains in use.

Run from the workspace root with the normal restored town data and the full staging shell directory selected. The first command tests selection, unchanged outlines, road clearance and reproducibility. The last command refreshes the selected shells. Pack the complete town afterward. A sample pack alone would omit the rest of the valley.

```sh
town/geo/run.sh py town/geo/engine/test_farm.py
town/geo/run.sh py town/geo/engine/farm.py --amherst | xargs town/geo/run.sh py town/geo/engine/compile.py --out "${SHELLS:?set the staging shell directory}"
```

## Reviewed barns

Two buildings in the second aerial check now use the barn builder despite their parcel’s residential style. The classifier still skips protected records and any building with an authored model. The roof and wall details use the same survey and seeded choices as the other barns.

| Record | Evidence from [MassGIS spring 2025 colour infrared](https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery) and measured roofs | Near / far triangles |
| --- | --- | --- |
| ma-111099_904418 | [Farmyard and silo](https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/Massachusetts_Aerial_Imagery_2025_CIR/MapServer/tile/17/48466/39110), joined wings and a gambrel roof | 788 / 106 |
| ma-112340_906565 | [Two joined gables](https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/Massachusetts_Aerial_Imagery_2025_CIR/MapServer/tile/18/96914/78231) beside a track and long agricultural outbuildings | 546 / 86 |

These are exterior interpretations. Current use is unknown. The third record, ma-109930_899587, could also be a workshop. Its generated model is unchanged. On the Sprint 32 records, the two changes bring the number of generated barns from 13 to 15. Authored buildings have taken over some of the original sample since the checks below.

## Original counts

| Kind | All | Over 200 m² and longer than 25 m |
| --- | --- | --- |
| Tobacco shed | 181 | 154 |
| Greenhouse | 73 | 43 |
| Storage rooms | 24 | 24 |
| Barn | 21 | 21 |
| Hall | 20 | 20 |
| Equipment shed | 11 | 11 |
| Grain bin, water tank, salt dome | 6, 3, 1 | 0 |
| Really a house, shop or school | the rest | 593 |
| Total | 340 farm buildings | 866 |

The order for this work spoke of about 980 long buildings; 866 have no model of their own and are not protected.

## How often the sorter is wrong

Checked by eye against the 2023 public aerials of MassGIS (looked at only, no picture kept), judging each building before reading the sorter's answer. Buildings drawn at random from the 866.

- First 40: **8 wrong.** Seven farm or municipal buildings left as a house or shop, and one barn called a hall. Two rules were added afterwards; the same 40 now give 6.
- Another 40, not seen before: **3 wrong.** All three are barns left as a house (ma-109930_899587, ma-111099_904418, ma-112340_906565), because their records carry a house style.
- In neither check was a house turned into a barn. The sorter leans that way on purpose: a missed barn looks as it did before, a wrongly converted house would be new damage.

## Where each thing comes from

**Measured** (outlines, `records/hadley-heights.json`, `records/roofs.json`): outline, length, eaves, ridge, roof kind and its parts, ground height along every wall, distance to the street and to neighbours. Two single slopes that lean together are read as one gable measured in halves (five buildings, seen on the aerial).

**Read** (text only):
- [Connecticut barns, survey entry 4492](https://connecticutbarns.org/find/details/id-4492) and [entry 21137](https://connecticutbarns.org/find/details/id-21137): long, low, windowless; frames every 15 feet; every second board hinged at the top and tilted out at the foot by one long cleat, or hinged at the side; less often horizontal boards hinged at their upper edge; one or two pairs of hinged doors in the gable ends; gable roof; concrete piers.
- [Wikipedia, Tobacco barn](https://en.wikipedia.org/wiki/Tobacco_barn): ventilators on the roof are common.

**Inferred**: roof colours from what the aerials show in general (white and grey metal, dark shingles, green, a few rusty). The open side of an equipment shed faces the other buildings of the farm. Greenhouses wider than 12.5 m have several arches. Barns with a pitch under 26° are drawn as steel or post-frame halls, some with the open curtain sides of a cow barn. Storage rows closer than 130 m, and greenhouses closer than 45 m, belong together and share colours.

**Invented**, from a fixed seed per id: wall colour (weathered grey and brown, dark red on 44 of the 181 tobacco sheds), which way the boards hinge, how many bays stand open, door pattern, a door ajar, missing boards, replaced or rusty roof sheets, ridge ventilator, the lean-to on 23 of the 181 tobacco sheds, hatches, curtains, light strips. Weathered grey and dark red come from the order; the pages above do not name colours.

Neighbours of one kind within 260 m avoid sharing a wall colour or a roof while there is a choice. No windows, porches, chimneys, condensers, meters or gutters on any of them.

## Results

All 12,034 buildings were compiled twice, from `main` and from this branch, and every array in the files compared byte by byte. **340 differ, and they are exactly the 340 farm buildings. No ordinary house changed.**

| Triangles of the 340 (median) | Before | After |
| --- | --- | --- |
| Near shell | 705 | 534 |
| Near, with kit pieces | 5,539 | 534 |
| Far shell | 108 | 38 |

Without kit pieces, 88 of them have a heavier near shell than before and 26 a heavier far shell, mostly greenhouses and barns of several parts. The whole compile takes 15 minutes on four cores, as before.

- `cloud/houses_gate.sh`: 260 shells, 0 failed; scan match of the 200 houses unchanged, one farm building 5 points better, none worse.
- `test_roofs.py` and `test_walls.py`: 0 failed. `cloud/check.sh`: READY.
- `lib/check.py`: all 340 pass. Over the whole town 52 shells fail, the same 52 as on `main`.

Pictures: `town/review/houses/farms-eye.jpg` (14 m or more away), `farms-road.jpg` (eye height, far enough back to see the whole building) and `farms-above.jpg`, each with 24 buildings before and after. They were drawn at random with a fixed seed, leaving out 60 looked at while working; two of the 24 (toa-4601, ma-112341_906391) had been seen in an earlier trial. Nothing was changed after looking at them.

## Open

- Other barns with a house style in the record can still appear as houses. Buildings under 200 m² or shorter than 25 m are mostly left alone, because many of them are houses.
- Silos are drawn only where the record has a round outline of its own. Those beside ma-111099_904418 and the dairy farms, seen on the aerial, have none and are missing.
- ma-109308_894235, a range of about 155 by 102 m, is called a barn but is a range of glasshouses.
- ma-113379_898299, a building of 47 by 20 m in the records, was gone on the 2023 aerial. The laser scan shows only ground there too. Whoever keeps the records should take it out; it is still drawn as before.
- Solar panels on some barn roofs are not drawn.
- Not looked at inside the game: the pictures come from `cloud/houses_render.py`, which copies the game's light and materials.
