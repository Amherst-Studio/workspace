# Batch newer: buildings the records do not have

These stand in `src/map.json` (OpenStreetMap) but not in the town's records or the 2015 scan, so the game still shows them as plain boxes with flat windows. Model them the way `cloud_extra_student_center.py` and `cloud_extra_isenberg_hub.py` were made, with an outline file each, as in `town/review/college-2/student-center-outline.json`. Name them `cloud_extra_<short name>`, use the outline's centre rounded to a decimetre as a literal `origin` in the script instead of the origin of an old record, and put pictures in `town/review/newer/`.

`town/geo/scan/ground-newer.json` has the game's ground height at every corner of each outline; use it for the seat, steps and doors.

| Index in `buildings` | Name in the map | Footprint | Centre x, y | Old records under it | Records within 25 m |
|---|---|---|---|---|---|
| 26503 | Computer Science Laboratories | 2290 m² | -1276, -600 | none | toa-3556 |
| 25734 | Physical Sciences Building | 1772 m² | -961, -405 | toa-4016 (8 m²) | toa-4422, toa-4419, toa-4016, toa-3512, ma-115466_905263, toa-3542 |
| 1147 | George N. Parks Minuteman Marching Band Building | 1091 m² | -1290, 37 | none | toa-10744, toa-10743, toa-10730, toa-10724 |
| 26498 | Lyceum | 677 m² | -424, 2081 | toa-8962 (159 m²) | toa-11960, toa-8962, toa-17047 |
| 25668 | none | 887 m² | -744, 2287 | toa-16938 (174 m²) | toa-19443, toa-16938 |
| 25667 | none | 707 m² | -794, 2376 | toa-16857 (3 m²) | toa-16857, toa-16842 |
| 8844 | Balise Subaru of Hadley | 2855 m² | -3627, 4167 | ma-112757_900792 (305 m²) | ma-112779_900796, ma-112757_900792, ma-112817_900802 |
| 25824 | none | 708 m² | -3124, 4235 | none | ma-113303_900670 |
| 25730 | none | 370 m² | -359, 1502 | toa-9647 (69 m², hand-made) | toa-9689, toa-9659, toa-9647, toa-12269, toa-9591, toa-9583 |

- There is no scan to measure against. Take heights, storeys, materials and shape from public pages (text only), and say for each fact where it comes from. If nothing gives the height, infer it from the number of storeys.
- First make sure that the building is finished and open today. If it is under construction, model it finished only when it opens within a few months, and say so.
- An old record under it goes into the outline's `gone` list only when a public page shows that the old building was removed. **Records marked hand-made are never removed, covered or changed**: if an outline touches one, leave that building out and report it.
- Unnamed ones: find out what they are first. The two long ones south-west of Amherst College may be student halls of about 2016.
- The rest as always: `town/CLOUD.md`, no large blank walls, invented detail listed as invented, no logos, owner names, sale data or house numbers, commit and push after each, one pull request at the end, not merged by you.
