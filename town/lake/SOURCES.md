# Sources and their terms

| What | Source | Terms |
|---|---|---|
| Ground, 1 m bare earth (`dem.npy`) | [USGS 3D Elevation Program](https://www.usgs.gov/3d-elevation-program/about-3dep-products-services), `3DEPElevation` image service | public domain; credit to USGS asked, not required |
| Laser points of 2015 (roofs, trees) | [USGS 3DEP point clouds](https://registry.opendata.aws/usgs-lidar/), public copy | US Government public domain |
| Roads | MassDOT road inventory, through MassGIS | state public record |
| Building outlines | MassGIS building structures (2-D) | state public record |
| Land cover | MassGIS 2016 land cover, **cover class only** | state public record |
| Streams and ponds | MassDEP / USGS hydrography 1:25,000 | state public record |
| Bogs and swamps | MassDEP wetlands | state public record |
| Depth contours | [MassWildlife](https://www.mass.gov/doc/dfwwyolapdf/download), survey of May 2016 | state public record |
| Park lots, trails | DCR roads and trails | state public record |
| Aerial picture of spring 2025, 15 cm | MassGIS | state public record |

MassGIS says of its data that they are [in the public domain and can be used by anyone for any purpose](https://www.mass.gov/info-details/massgis-frequently-asked-questions), and that what it creates or holds is [public record](https://www.mass.gov/info-details/gis-and-the-public-records-law) save for a few sets it licenses for internal use, which are not offered to the public. I found no separate licence text for each layer. Credit is a courtesy; the files carry one.
OpenStreetMap is not used. No account was needed. No picture, scan or raw map file is in the repository, only what the scripts made from them.

**Left out on purpose:** assessor parcels, owners, addresses, house numbers, uses of single lots. `fetch.py` never asks for those fields.
