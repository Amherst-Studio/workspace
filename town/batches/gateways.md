# Batch gateways

Follow `town/CLOUD.md`, with this table in place of its trial batch. Ground heights: `town/geo/scan/ground-gateways.txt`. Name your scripts `cloud_gateways_<short name>.py` and put pictures in `town/review/gateways/`.

What to know about these places:

- `ma-114682_903584` is the football training building of 2014 beside McGuirk Alumni Stadium. The stands are finished models; it must fit beside them.
- `toa-10321`, `toa-10307` and `toa-10393` stand between the campus and downtown, on a walk every player takes. Check whether they were changed or replaced since 2015.
- `toa-377` is the Eric Carle Museum of Picture Book Art. Many people know it, so read its public pages with care.
- The last four are the brick rows around the finished hotel `ma-113042_901026`. They stand there today as long, nearly windowless sheds, right in front of it. They are part of one old brick site: write one builder with measured parameters, use the materials of the hotel model, and give every side a reason to exist (rooms, shops, doors, stores). Look at them together with the hotel.

| Id | Name in the records | Footprint | Scan height | Match now |
|---|---|---|---|---|
| ma-114682_903584 | none | 2602 m² | 14.6 m | 57% |
| toa-10321 | none | 549 m² | 20.1 m | 45% |
| toa-10307 | none | 567 m² | 19.7 m | 58% |
| toa-10393 | none | 808 m² | 7.8 m | 70% |
| ma-113850_901746 | none | 2120 m² | 13.0 m | 70% |
| ma-114172_901615 | none | 1058 m² | 11.2 m | 66% |
| ma-113477_900468 | none | 1039 m² | 10.6 m | 54% |
| ma-113322_900588 | none | 927 m² | 11.1 m | 67% |
| toa-377 | ERIC CARLE MUSEUM | 3394 m² | 9.3 m | 64% |
| ma-113074_901017 | none | 266 m² | 4.8 m | 95% |
| ma-113048_900995 | none | 265 m² | 4.7 m | 95% |
| ma-113021_900974 | none | 274 m² | 4.8 m | 98% |
| ma-113035_900969 | none | 204 m² | 5.3 m | 87% |

## From the trial
The first session got five buildings from 11-43% to 92-96%. Its scripts, `town/geo/landmarks/cloud_*.py`, are good examples.
- `cloud_common.py` is shared with other sessions running now. Import it, but do not edit it. Put your own helpers in one file named after this batch.
- Windows, doors, colours and trim are the weak part. If a public page describes the building, use what it says, and list what you invented. Do not copy pictures.
- Set the building on the ground: compare the ground file with the scan, and note any `seat` value you chose.
- Commit and push after each finished building, so nothing is lost if the session stops. If one will not reach 0.80, skip it and say why.
- At the end open one pull request against `main` with the before and after table. Do not merge it.
