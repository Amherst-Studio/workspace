# Service shops and washes in Amherst and Hadley

One drive-in workshop, six shop and office exteriors and four wash buildings use their existing survey outlines. The washes have six playable lanes. The middle door at the Reliance Auto workshop is open. The other storefronts remain closed. The two unconfirmed western bays in the northern wash have shutters and solid walls. The map keeps the existing protected buildings.

## Drive into Reliance Auto

Look for the gold mechanic marker on the map. Pull into the open middle bay of the blue workshop, stop next to the lift and use **Interact** (E by default). The mechanic works on the car you drove in. Review its condition or choose a part to compare the fitted setup with a candidate. The performance numbers estimate a healthy car on a dry road. Tire compounds also show the grip trade-off on loose ground.

Confirm a quote to pay. Cancel keeps the current build. Choose **Leave** and reverse out to drive the car. This shop serves single-player free drive. The adjoining office is a separate building.

![The open service door](approach.jpg)

![The mechanic comparing a part on the current car](mechanic.jpg)

To start nearby in the Editor, open **Amherst → Vehicle Garage**, start a test drive, then choose **Mechanic**. That shortcut uses the disposable garage profile with $1,200 and sample damage. The shortcut does not add money to a regular save.

## Earlier street views in Unity

![Seven shops and offices and the western wash](garages-approaches.jpg)

![Four wash approaches and two views of a wash in progress](wash-approaches.jpg)

## Evidence by building

The roof column records the cloud study’s agreement with the elevation scan. It says nothing about the accuracy of signs, doors or wall finishes. The two least certain fronts are River Drive Auto Body and the Big Y Express wash. Each link separates visible details from estimates. Triangle counts cover the two viewing distances.

| Building | Roof | Near | Far | Evidence and limitations |
|---|---:|---:|---:|---|
| [College Street Motors](../../geo/out/research/toa-9132.md) | 99% | 6,974 | 723 | Two service bays facing the forecourt. Three faces have at least partial photo support. The back is inferred. |
| [Amherst Tire Center](../../geo/out/research/toa-9137.md) | 97% | 9,290 | 965 | Five east-facing doors, striped awning and separate entrance. Three faces have photo evidence. The rear is inferred. |
| [Reliance Auto workshop](../../geo/out/research/toa-9001.md) | 98% | 8,571 | 1,416 | Blue service building, distinct from the nearby sales office. One partially documented elevation. The exact door widths are inferred. |
| [Reliance Auto office](../../geo/out/research/toa-8993.md) | 97% | 3,416 | 860 | Signed brick gambrel. The front and side are partially documented. The rear roof and openings are estimates. |
| [Country Nissan](../../geo/out/research/ma-108849_899467.md) | 96% | 7,458 | 1,554 | The photographs distinguish the service intake, showroom and pedestrian entry. Roof colors and the hidden walls remain estimates. The service intake has a closed door. |
| [Exotic Auto Repair](../../geo/out/research/ma-112337_907069.md) | 98% | 7,827 | 421 | One partially verified west front. The other three faces are inferred. Leave the neighboring house separate. |
| [River Drive Auto Body](../../geo/out/research/ma-110660_901998.md) | 98% | 6,251 | 403 | LOOKS UNPROVEN. Zero verified elevations. The scan supports the roof and the location of the recesses. The doors, signage and finish are inferred. |
| [Town-line tunnel](../../geo/out/research/toa-16729.md) | 100% | 6,251 | 544 | One photographed face and one mapped passage. Keep the fuel island separate. |
| [Northern wash bays](../../geo/out/research/toa-16749.md) | 100% | 4,766 | 582 | Partial evidence on one elevation. The two western positions remain unconfirmed and have visible shutters and collision. Only the other two lanes are open. |
| [Two-bay wash](../../geo/out/research/toa-16737.md) | 94% | 3,860 | 574 | One documented road elevation. P4 is the winter road view in the nearby repair shop gallery. The rear is inferred. Both lanes remain clear. |
| [Big Y Express wash](../../geo/out/research/ma-109205_899483.md) | 99% | 11,484 | 1,453 | LOOKS UNPROVEN. No verified ground-level elevation. The T roof, apron, and traffic island suggest one westbound passage. The final door treatment, signs and equipment are inferred. |

## In-game checks

Unity loaded all 11 buildings in seven cells. The game matches complete outlines against the original map before substituting these buildings. The same source defines the wash openings and the collision polygons. The two-bay wash and the two River Drive shops have paved approaches.

In the Unity Editor, open **Amherst → Vehicle Garage**, choose **Club Hatch** and start a test drive. Choose **Valley wash** for the two-bay approach or **Riverbend wash** for the western tunnel. Stop under the spray arch, hold the brake and press **E**. Driving away interrupts the cycle.

One drive through the eastern tunnel caught the car against the right wall near the exit. The final model widens the opening to 3.46 m and the geometry test requires a clear 3.10 m corridor before Unity wall thickness. The Club Hatch cleared all six entrances and exits twice with traffic after that change. All 18 models completed wash service. The visual test removed light scuffs while preserving dents and deep gouges. A separate check verified that a flat tire and engine damage remained.

## Rebuild the subset

Use a restored game checkout with the pinned map assets. From `town/geo`, set `AMHERST_GAME` to that checkout, then run the following commands.

```sh
bash run.sh py lib/landmark.py landmarks/codex_garage_college.py landmarks/codex_reliance_office.py landmarks/codex_reliance_service.py landmarks/codex_country_nissan.py landmarks/codex_river_workshops.py landmarks/codex_wash_east.py landmarks/codex_wash_west.py
bash run.sh py engine/test_garage_sites.py
bash run.sh py cloud/neighbours.py toa-9132 toa-9137 toa-9001 toa-8993 ma-108849_899467 ma-112337_907069 ma-110660_901998 toa-16729 toa-16749 toa-16737 ma-109205_899483
bash run.sh py engine/garage_sites.py "$TMPDIR/garages.bin"
cmp "$TMPDIR/garages.bin" "$AMHERST_GAME/Assets/StreamingAssets/Amherst/garages.bin"
```

The game PR is [Amherst-Studio/game#271](https://github.com/Amherst-Studio/game/pull/271). It contains the matching map subset and the Play Mode checks.
