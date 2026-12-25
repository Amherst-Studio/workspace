# Which old buildings still stand

The verdict for each of the 130 records in `batches/still-standing.md` is in `still-standing.json`. No record was changed.

| Verdict | Records | Confidence |
|---|---|---|
| Standing | 110 | 34 high, 75 medium, 1 low |
| Gone, nothing built on the ground | 10 | 9 high, 1 medium |
| Replaced by a new building | 9 | 9 high |
| Unknown | 1 | low |

**The missing outlines were mostly a gap in the map: 110 of the 130 buildings are still mapped.**

## How it was decided

- The main source for "standing" is the state's roof outlines (MassGIS Building Structures, last updated May 2026, reviewed against aerial photos of spring 2025). Buildings that are taken down are removed from that layer.
- OpenStreetMap was read on 25 December 2026. Many of its outlines here were copied from the state layer in 2013, so agreement between the two is not two independent sources. That is why most "standing" verdicts are medium.
- "Gone" and "replaced" each rest on the missing state outline and a second source: a notice, a dated page, a campus map or a new building on the ground.
- The repository holds no scan for these 130 records, so the 2015 scan could not be opened. The heights in the Amherst records show that those buildings were measured at some time.
- Anything taken down after spring 2025 could be missed unless a page reports it.

## Gone or replaced

| Id | What it was | Footprint | Verdict | What is there now |
|---|---|---|---|---|
| toa-10772 | Power Plant Boiler House | 2198 m² | gone | parking lot |
| toa-10542 | University Apartments | 1268 m² | gone | parking lot |
| toa-10751 | French Hall Greenhouses | 1177 m² | gone | parking lot |
| toa-16913 | temporary college dormitory | 895 m² | replaced | Greenway residence halls |
| toa-3518 | Animal Isolation Lab | 720 m² | gone | parking lot |
| toa-10581 | Munson Hall Annex | 549 m² | gone (medium) | nothing mapped |
| toa-4555 | Brooks Tobacco Barn | 501 m² | gone | collapsed by 2011 |
| toa-3512 | West Experiment Station | 488 m² | replaced | rebuilt beside the Physical Sciences Building |
| toa-10572 | University Apartments garage | 428 m² | gone | parking lot |
| toa-10808 | Draper Hall Annex | 424 m² | replaced | Sustainable Engineering Laboratories |
| toa-10743 | Horse Barn | 404 m² | gone | rebuilt at the Agricultural Learning Center |
| toa-10811 | Hatch Laboratory | 344 m² | gone | building site |
| toa-9476 | former veterans club | 298 m² | gone | empty lot |
| toa-10787 | Plant Pathology Lab | 265 m² | replaced | CNS Research and Education Greenhouse |
| toa-10406, 10356, 10418, 10439, 10433 | Lincoln Apartments | 310-408 m² each | replaced | Fieldstone |

## Look at these before acting

- **toa-10808** is called Draper Hall in the records but is only its low annex. Draper Hall itself stands.
- **toa-16789** (Amherst Farmers Supply): the state layer has the whole building. A mapper who surveyed it in July 2026 kept only the western third.
- **toa-3683**: the state layer has nothing, OpenStreetMap still has an outline from 2013, and no notice was found.
- **toa-10581**: Munson Annex is on the 2016 campus map index and not on the 2026 one. No demolition notice was found.
- **toa-10751**: the university library page that says "torn down" was read only as a search result, because the page itself was behind a bot check. The same goes for the page on toa-3518, which asks for a login.

## Also gone, outside the list

The same comparison was run on the other unprotected records of 250 m² and more, and on the two housing sites. `still-standing-extra.json` has 74 more records that look gone or replaced:

- the North Village Apartments (51 blocks and 10 small outbuildings), now University Village
- six more Lincoln Apartments blocks, now Fieldstone
- toa-3522 the old Worcester Dining Commons, now a parking lot beside the new Worcester Commons
- toa-10678 Hills House, now partly the Newman Catholic Center
- toa-8981, toa-16992 and toa-17027, social dormitories of Amherst College
- toa-16895, the second temporary college dormitory
- toa-15261, which fits the Hickory Ridge clubhouse (medium)

## Replacement buildings worth modelling, largest first

Footprints are from OpenStreetMap. The last column is the plain record that already stands at the place.

| Building | Footprint | Floors | Record |
|---|---|---|---|
| University Village townhouses, 15 blocks mapped | 9757 m² in all, 621-730 m² each | not stated | several `ma-` records |
| Fieldstone Slate | 6142 m² | 5 | ma-115540_904285 |
| Fieldstone Artisan | 2958 m² | 4 | none |
| Worcester Commons | 2636 m² | 3 | ma-115601_905255 |
| CNS Research and Education Greenhouse | 2280 m² | not stated | none |
| Sustainable Engineering Laboratories | 1963 m² | 3 | ma-115302_905221 |
| Physical Sciences Building | 1765 m² | 3 | none |
| Newman Catholic Center | 1200 m² | 2 | none |
| Greenways, Amherst College | 1063 m² | not stated | ma-116353_902529, ma-116326_902551 |
| Nicholas Biondi Hall | 516 m² | not stated | ma-116406_902532 |
| Ford Hall | 504 m² | not stated | ma-116367_902578 |
| West Experiment Station, rebuilt | 501 m² | 2 | ma-115466_905263 |

Lee Hall, the fourth Greenway hall, is about 508 m².
