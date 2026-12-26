# Hadley building review

All eight records were unprotected and had no existing landmark. The eight meshes passed the geometry and triangle checks. The neighbour check found zero overlaps. Seven models met the 90% scan target. The last site lost a wing after the survey.

## Measurements

Match is the share of scored 2015 roof cells within 0.75 m after removing the median height offset. The two triangle counts are for near and far views. Each building links to its research note.

| Building | Match | Offset (m) | Near | Far | Views |
| --- | ---: | ---: | ---: | ---: | --- |
| [Nursing home](../../geo/out/research/ma-113290_901759.md) | 99% | +0.01 | 12,579 | 905 | [street](ma-113290_901759-street.png) · [three-quarter](ma-113290_901759-three.png) · [back](ma-113290_901759-back.png) · [top](ma-113290_901759-top.png) |
| [Office supply store](../../geo/out/research/ma-114079_901680.md) | 98% | −0.02 | 2,526 | 295 | [street](ma-114079_901680-street.png) · [three-quarter](ma-114079_901680-three.png) · [back](ma-114079_901680-back.png) · [top](ma-114079_901680-top.png) |
| [Two-storey offices](../../geo/out/research/ma-113614_901621.md) | 96% | 0.00 | 6,382 | 632 | [street](ma-113614_901621-street.png) · [three-quarter](ma-113614_901621-three.png) · [back](ma-113614_901621-back.png) · [top](ma-113614_901621-top.png) |
| [Regional wildlife offices](../../geo/out/research/ma-114246_901465.md) | 93% | −0.01 | 7,588 | 914 | [street](ma-114246_901465-street.png) · [three-quarter](ma-114246_901465-three.png) · [back](ma-114246_901465-back.png) · [top](ma-114246_901465-top.png) |
| [Charity store](../../geo/out/research/ma-112705_900956.md) | 98% | −0.05 | 2,430 | 280 | [street](ma-112705_900956-street.png) · [three-quarter](ma-112705_900956-three.png) · [back](ma-112705_900956-back.png) · [top](ma-112705_900956-top.png) |
| [Courtyard school](../../geo/out/research/ma-110071_899522.md) | 97% | 0.00 | 6,998 | 694 | [street](ma-110071_899522-street.png) · [three-quarter](ma-110071_899522-three.png) · [back](ma-110071_899522-back.png) · [top](ma-110071_899522-top.png) |
| [T-shaped elementary school](../../geo/out/research/ma-110507_900778.md) | 99% | −0.02 | 6,126 | 674 | [street](ma-110507_900778-street.png) · [three-quarter](ma-110507_900778-three.png) · [back](ma-110507_900778-back.png) · [top](ma-110507_900778-top.png) |
| [Federal record in open fields](../../geo/out/research/ma-112183_899469.md) | 60% | −0.05 | 1,109 | 173 | [street](ma-112183_899469-street.png) · [three-quarter](ma-112183_899469-three.png) · [back](ma-112183_899469-back.png) · [top](ma-112183_899469-top.png) |

## Evidence and remaining visual issues

### Nursing home · `ma-113290_901759`

The scan separates the taller south wing and hexagonal lobby. The east loop and white roofs persist. Brick, glazing, posts and doors are invented. The repeated room windows look too uniform, and the low southeast projection is unclear in the newer aerial.

### Office supply store · `ma-114079_901680`

The project map identifies Staples. The parking layout suggests a west entrance. The clipped corner, high northwest box and roof units follow the scan. The red lettering, display glazing and loading doors are estimates. The long side walls look sparse.

### Two-storey offices · `ma-113614_901621`

The curved crown follows a measured cross section above the central walk. The office use comes from the record. I invented the brick piers, green canopy and window grid. The rear has less variation than a real service elevation might have.

### Regional wildlife offices · `ma-114246_901465`

The agency photo confirms the pond-side gable, dark opening, brick and ribbon windows. Panel fields follow the aerial. I inferred the other facades. The corner recesses are shallower than in the photo. The largest scan differences are near the roof equipment, angled block and inner wall line.

### Charity store · `ma-112705_900956`

The map label supports Salvation Army lettering. The aerial shows a dark roof, paved east approach and a straight north wall where the scan has a small projection. I used the newer wall. The display bays, signs, loading shutter and muted colours need photographic verification.

### Courtyard school · `ma-110071_899522`

The open court, high gym, classroom bar and lower gable follow the scan. The district photo supports pale window strips, brick and blue posts. I inferred the unseen elevations. The entrance needs a better grade reference for the steps and the gym wall is plain.

### T-shaped elementary school · `ma-110507_900778`

The municipal public safety label conflicts with the district photo and playground. The paired entrance gables, round accent and brick piers match the school. I used this exterior. Window spacing, rear walls and roof fittings are approximations. The classroom wings look repetitive.

### Federal record in open fields · `ma-112183_899469`

The newer aerials show a brown gable with a lower east return and pale west canopy. The record gives no specific use. Wall panels, doors, glazing and canopy height are invented. The long east side remains plain. See the footprint change below.

## Change to the federal footprint

The southern cross wing and connector appear in 2015 laser returns and in the 2019 aerial. They are absent in both the 2023 and 2025 aerials. The model leaves the drive clear and retains the surveyed roof pitches on the standing range.

The standard comparison counts 6,107 matching cells out of 10,160. Splitting the same grid at local northing −14.5 m in the model frame puts 4,042 cells in the removed section. On the surviving side, 6,107 of 6,118 cells match (99.8%). This separate diagnostic uses the full comparison’s offset. The table keeps the original score.

## Review conditions

I inspected the street, three-quarter, back, top and close views in CPU Blender. I turned temporary copies toward the inferred or photographed approaches for review. The compiled meshes retain their map orientation. Ground seating remains unverified because `engine/seat.py` could not load `Unity/Assets/StreamingAssets/Amherst/routes.bin` and the supplied ground table lacked these profiles. The renders use level ground.
