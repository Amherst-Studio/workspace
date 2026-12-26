# Hadley building review

All eight records were unprotected and had no existing landmark. The eight meshes passed the geometry and triangle checks. The neighbour check found zero overlaps. Seven models met the 90% scan target. The last site lost a wing after the survey.

## Measurements

Match is the share of scored 2015 roof cells within 0.75 m after removing the median height offset. The two triangle counts are for near and far views. Sides counts the principal directions with useful photographic evidence, out of four. A partial view can count. A roof alone or a glimpse around a corner does not. Each building links to observations, invented details and colour measurements.

Seven sites have ground-level references. I compared the revised renders with the photographs and used the colour tool on patches with comparable lighting. The notes give differences in lightness and hue. The tool accepts differences up to 10 and 5 respectively. Missing measurements usually mean the only white reference was overexposed or in different light. The last site has only a provisional roof comparison.

| Building | Match | Offset (m) | Sides | Near | Far | Views |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| [Nursing home](../../geo/out/research/ma-113290_901759.md) | 99% | +0.01 | 1 | 19,525 | 1,453 | [street](ma-113290_901759-street.png) · [three-quarter](ma-113290_901759-three.png) · [back](ma-113290_901759-back.png) · [top](ma-113290_901759-top.png) |
| [Office supply store](../../geo/out/research/ma-114079_901680.md) | 98% | −0.02 | 1 | 2,176 | 329 | [street](ma-114079_901680-street.png) · [three-quarter](ma-114079_901680-three.png) · [back](ma-114079_901680-back.png) · [top](ma-114079_901680-top.png) |
| [Two-storey offices](../../geo/out/research/ma-113614_901621.md) | 96% | 0.00 | 2 | 2,798 | 524 | [street](ma-113614_901621-street.png) · [three-quarter](ma-113614_901621-three.png) · [back](ma-113614_901621-back.png) · [top](ma-113614_901621-top.png) |
| [Regional wildlife offices](../../geo/out/research/ma-114246_901465.md) | 93% | −0.01 | 2 | 7,280 | 938 | [street](ma-114246_901465-street.png) · [three-quarter](ma-114246_901465-three.png) · [back](ma-114246_901465-back.png) · [top](ma-114246_901465-top.png) |
| [Charity store](../../geo/out/research/ma-112705_900956.md) | 98% | −0.05 | 2 | 2,297 | 330 | [street](ma-112705_900956-street.png) · [three-quarter](ma-112705_900956-three.png) · [back](ma-112705_900956-back.png) · [top](ma-112705_900956-top.png) |
| [Courtyard school](../../geo/out/research/ma-110071_899522.md) | 97% | 0.00 | 3 | 6,832 | 872 | [street](ma-110071_899522-street.png) · [three-quarter](ma-110071_899522-three.png) · [back](ma-110071_899522-back.png) · [top](ma-110071_899522-top.png) |
| [T-shaped elementary school](../../geo/out/research/ma-110507_900778.md) | 99% | −0.02 | 2 | 6,861 | 898 | [street](ma-110507_900778-street.png) · [three-quarter](ma-110507_900778-three.png) · [back](ma-110507_900778-back.png) · [top](ma-110507_900778-top.png) |
| [Federal record in open fields](../../geo/out/research/ma-112183_899469.md) | 60% | −0.05 | 0 | 1,109 | 173 | [street](ma-112183_899469-street.png) · [three-quarter](ma-112183_899469-three.png) · [back](ma-112183_899469-back.png) · [top](ma-112183_899469-top.png) |

## Evidence and remaining visual issues

### Nursing home · `ma-113290_901759`

The lobby photo shows white rails, round columns, a shallow arch and room air conditioners. The scan separates the tall south wing. Unseen room windows remain repetitive and the low southeast projection is indistinct in the aerial.

### Office supply store · `ma-114079_901680`

The local Staples photograph shows white lettering above sliding doors, pale piers and a ribbed red band. The high northwest box and roof units follow the scan. Loading doors are invented and the long side walls may be too plain.

### Two-storey offices · `ma-113614_901621`

The listing shows an arched glass lobby, two dark window bands, striped corners and tan screens. I left the sign blank and estimated the doors obscured by trees. The arch is shallower in the model and the rear repeats the front glazing.

### Regional wildlife offices · `ma-114246_901465`

The agency photograph shows both pond-facing wings and the diagonal gabled portal. The model has recessed corners and white letters. The piers and window groups are simplified, the back is inferred and some roof equipment differs from the scan.

### Charity store · `ma-112705_900956`

Daylight and evening views support pale block, blue letters, a red shield and red belt. The newer aerial supports a straight north wall. The projecting entrance, second sign and loading shutter remain uncertain.

### Courtyard school · `ma-110071_899522`

District photographs show a stack, blue panels and posts, steps and long rows of pale windows. I revised the canopy position after seeing the wider view. The forecourt grade is missing and the window count is approximate.

### T-shaped elementary school · `ma-110507_900778`

The municipal public safety label conflicts with the district photographs and playground. The paired entrance gables, circular light, sign and piers match the school. The repeated bays, rear elevations and roof fittings are estimates.

### Federal record in open fields · `ma-112183_899469`

**LOOKS UNPROVEN.** The aerials show a brown gable with a lower east return and pale west canopy. The record gives no specific use. All walls and openings are invented. The rear view has strong roof glare. See the footprint change below.

## Change to the federal footprint

The southern cross wing and connector appear in 2015 laser returns and in the 2019 aerial. They are absent in both the 2023 and 2025 aerials. The model leaves the drive clear and retains the surveyed roof pitches on the standing range.

The standard comparison counts 6,107 matching cells out of 10,160. Splitting the same grid at local northing −14.5 m in the model frame puts 4,042 cells in the removed section. On the surviving side, 6,107 of 6,118 cells match (99.8%). This separate diagnostic uses the full comparison’s offset. The table keeps the original score.

## Review conditions

I inspected the street, three-quarter, back, top and close views in CPU Blender. I turned temporary copies toward the inferred or photographed approaches for review. The compiled meshes retain their map orientation. Ground seating remains unverified because `engine/seat.py` could not load `Unity/Assets/StreamingAssets/Amherst/routes.bin` and the supplied ground table lacked these profiles. The renders use level ground.
