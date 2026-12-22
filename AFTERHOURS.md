# Daybreak and Afterhours production handoff

[Open Daybreak](Amherst%20Daybreak.app) · [Watch native footage](output/daybreak-film/cherry.mp4) · [Controls](output/daybreak-cast/controls.png) · [Earlier Afterhours build](Amherst%20Afterhours.app)

## First pass in Afterhours

The director owns the live Unity project, asset packaging and GPU runs. Each art or map specialist prepares small, isolated changes. Independent QA reviews native gameplay and captures before acceptance. Keep a signed earlier app and the matching data before taking changes. Follow [the storage guide](ASSET-STORAGE.md) for inactive material. The active project, data and new release remain local.

| Owner | Verified in the current cycle | Next review |
| --- | --- | --- |
| Character art | Three full skeletal adults, material import and [skin checks](output/afterhours-study/mesh-report.json) | Side-light on hair, facial expressions and eye edges |
| Avatar runtime | Both hands on the wheel, walking, running, improved foot planting, seated and idle motion | Entry and exit still cut instantly. Defer full transitions until the map work is accepted. |
| Vehicle art | Two player cars with movable steering and six local models. [Parked and moving checks](output/afterhours-cast/review/vehicles.jpg) | Review the staged door, grille and plate improvements at the curb on Main Street. |
| Rendering | Better jacket detail, glass, GT wheels, contact shadows and less camera ghosting | Repeat wet shade, narrow street camera passes and temporal checks as visibility changes. |
| Performance | [Native drive test](scripts/verify-window.sh) compares wall intervals against delayed graphics timings, loading and garbage collection | Diagnose the worst intervals by subsystem before changing distance or texture quality. |
| Data and rights | [Notices](Unity/Assets/StreamingAssets/CastNotices.txt) and source manifests. Surveyed Wildwood lamp locations | Validate the six fixture positions and the nearby tree with the parking and walking checks. |
| Map review | [Four revised buildings](output/maple-study/installed.json), including the angled Emily Lane garage | Check the Cherry Lane garage and front path at town building 4592 against the town landbase and withheld elevation points. |
| Independent QA | [56 native 1080p views](output/afterhours-cast/review/coverage.json), [415-frame check](output/afterhours-film/review/film.json) | Recheck vehicle transitions and the same camera positions after each change. Compare ordinary play to the original console footage. |

## Follow-up in Daybreak

- Map review confirmed alignment of the [house and garage](output/daybreak-houses/bay.png), 164 roof samples, [rear deck](output/daybreak-houses/deck6021.png) and five close views of tree roots. The data in [scripts/daybreak](scripts/daybreak) preserves the earlier and revised 4592 comparison inputs. The optional trim patch under `.cache/afterhours-map/` addresses two short downpipes and a gutter that crosses the siding. It has no native validation yet.
- Vehicle art confirmed the door shading correction, grille slats and new plates in [downtown traffic](output/daybreak-main/hill.png). The plate text repeats by model. Check two bins close to parked bumpers during the next pass.
- The school specialist verified six static fixtures including [the walkway lamps](output/daybreak-school/wild-windows.png). [The ground test](output/daybreak-study/school.log) covers the parking bases that parked cars obscure in the pictures. Nighttime light emission is unfinished.
- Independent QA found no more grass crossing the three sampled sidewalks. The [outbound asphalt spur](output/daybreak-walk/outbound.png) needs a tapered edge and [the drains](output/daybreak-walk/circle.png) need connected verge strips. Keep the spur recorded by the survey. Check the actual end of the paved area before changing its length.

Keep the map at metre scale. Continue from Cherry Lane through the school routes and Puffer’s Pond, validating street profiles, curb transitions, crossings, traffic controls and building placement against dated evidence. Preserve uncertainty about inferred details. Complete map review before the wider NPC, interaction, traversal and mission passes. Save the major handling revision for last.
