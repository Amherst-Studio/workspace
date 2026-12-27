# Street boxes · 78 sites

**57 ok · 21 check · 0 already on record.** All 78 have a scan from spring **2024**. No new footprint overlaps another or an existing record by more than 0.01 m². Start with the [site list](street-boxes.json) and [scan sheet](../review/street-boxes/scans.jpg). North is up. Cyan traces the outline. Orange labels mark checks. Each panel gives site number, ridge, cover and ID at its own scale.

## Review before modelling

- **21, 70, 74** have no classified roof. Ground and other returns do not establish a ridge. Height stays null.
- **8, 17, 25, 43, 51, 53, 60** have gaps or offsets at an edge or wing. The west end of 51 appears open.
- **22, 42, 47, 58, 64, 75** differ materially from the old box in extent or position.
- **55, 56, 59, 71, 73** need review for partial roof classification, canopy or uneven ground. At 56 only the lower layer provides a height estimate.

## Outlines

Matched [MassGIS Building Structures](https://services1.arcgis.com/hGdibHYSPO59RG1h/arcgis/rest/services/Building_Structures/FeatureServer/0) by shape, position and extent. Used 56 MassGIS roofprints. Where no corresponding single outline exists, used © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under ODbL. Sites 21, 70 and 74 lack a MassGIS footprint. Sites 11, 48, 49, 51 and 67 span multiple features. For 2, 3, 7, 8, 12, 24, 28, 35, 41, 45, 46, 59, 61 and 66 the state outline includes adjacent sections. OSM way tags supply the recorded uses and floor counts. No construction years were established.

Coordinates in the list reproduce the supplied centres. Records use the midpoint of the outline bounds in game metres. Area is in m². Size categories use outbuilding below 60 m² and large from 500 m². Descriptions refer to visible shape or public tags. The list compares the minimum rotated rectangle with the old box by centre distance in metres and intersection over union. Site 1 differs by 8.29 m from the box midpoint but only 0.1 m from the supplied centre, with 93% box agreement.

## Measurements

Read indexed chunks of 24 [USGS 3DEP tiles](https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/LPC/Projects/MA_Western_B24/MA_Western_1_B24/MA_Western_1_B24.vpc) from MA_Western_1_B24 in EPSG 6347. Kept returns within 8 m including the interior, excluding noise classes 7 and 18. Scans store east, north and relative height in signed centimetres. Ground is the median class 2 elevation 0.5–6 m outside.

Used the repository height routine for half-metre roof coverage and ridge in metres, normally the 98th percentile of class 6 returns with high outliers excluded. The sheet uses the scan renderer with an outline overlay and display-only height clipping. The lidar fitter accepted 56 roofs using class 6 as its roof candidates. It rejected 18 complex or poor fits. Three sites lacked a ridge and 56 was an outbuilding. No substitute fits were added.
