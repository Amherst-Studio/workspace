# Batch newer-2: what stands where old buildings were taken down

The old records at these places were removed on 25 December 2026, following `town/review/still-standing.md`. What stands there today is still a plain box in the game. Same rules and method as `newer.md`: ids that start with `ma-` are records, so model them under that id; those that start with `map` are indexes in `buildings` of `src/map.json` without a record, so give them `cloud_extra_<short name>` with a literal `origin` and an outline file. Ground heights at every corner: `town/geo/scan/ground-newer-2.json`. Pictures in `town/review/newer-2/`.

| Id | Name | Footprint | Centre x, y | Other records under it |
|---|---|---|---|---|
| ma-115540_904285 | Fieldstone Slate | 6221 m² | -915, 615 | none |
| map 26464 | Fieldstone Artisan | 2956 m² | -893, 730 | toa-12683 (11 m²) |
| map 26465 | Newman Catholic Center | 1198 m² | -572, 305 | none |
| ma-115601_905255 | Worcester Commons | 2627 m² | -830, -360 | none |
| ma-115302_905221 | Sustainable Engineering Laboratories | 2046 m² | -1128, -322 | none |
| ma-116353_902529 | Greenways, first part | 635 m² | -46, 2357 | none |
| ma-116326_902551 | Greenways, second part | 616 m² | -73, 2336 | none |
| ma-116406_902532 | Nicholas Biondi Hall | 692 m² | 8, 2353 | none |
| ma-116367_902578 | Ford Hall | 507 m² | -31, 2308 | none |
| ma-115466_905263 | West Experiment Station, rebuilt | 472 m² | -965, -367 | none |
| ma-114806_906319 | University Village block | 554 m² | -1638, -1414 | none |
| ma-114899_906331 | University Village block | 708 m² | -1545, -1428 | none |
| ma-114883_906407 | University Village block | 624 m² | -1561, -1504 | none |
| ma-114795_906394 | University Village block | 601 m² | -1650, -1489 | none |
| ma-114964_906421 | University Village block | 320 m² | -1481, -1518 | none |
| ma-115042_906358 | University Village block | 588 m² | -1403, -1456 | none |
| ma-115133_906444 | University Village block | 733 m² | -1312, -1543 | none |
| map 26540 | University Village block | 623 m² | -1605, -1498 | none |
| map 26542 | University Village block | 623 m² | -1522, -1514 | none |
| map 26543 | University Village block | 621 m² | -1592, -1425 | none |
| map 26544 | University Village block | 621 m² | -1506, -1441 | none |
| map 26545 | University Village block | 624 m² | -1418, -1527 | none |
| map 26547 | University Village block | 625 m² | -1359, -1475 | none |
| map 26548 | University Village block | 621 m² | -1365, -1513 | none |
| map 26549 | University Village block | 731 m² | -1455, -1452 | none |
| map 26550 | University Village block | 729 m² | -1311, -1470 | none |

- Work from the top down; the first four count most, because players drive past them.
- University Village is one kind of townhouse block, repeated. Write one generator, use it for every block, and vary colours, porches, steps and what stands outside. If a `ma-` record and a `map` outline are the same block, model it once and say which one you used.
- The two parts of Greenways are one building.
- Mostly there is no scan from after they were built: take storeys, height and materials from public pages (text only), say for each fact where it comes from, and list what is invented.
- Records marked hand-made are never removed, covered or changed.
