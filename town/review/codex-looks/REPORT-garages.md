# Drive-in mechanics in Amherst and Hadley

The map has 22 service stops. In single-player free drive, look for a gold mechanic marker and line up with the **Service** shutter. Drive forward slowly. The sections rise onto overhead tracks and stay there while the car is inside. Stop by the lift and press **Interact** (E by default). Jo can repair the car or show how an upgrade would change the current build. The figures estimate dry-road performance on a healthy car.

Confirm the price to install a part. Cancel keeps the current setup. Choose **Leave** and reverse out. Once the car clears the driveway, the shutter lowers. Door movement and the blocker use the same travel value.

In Unity, open **Amherst → Vehicle Garage** and start a **Test drive**. Choose a **Workshop**, then **Mechanic**. This starts a disposable drive on the selected apron with $1,200 and sample damage. A regular save keeps its own wallet and vehicle history.

![The working service bays in Unity](mechanic-network.jpg)

## Coverage

| Area | Service locations |
|---|---|
| Amherst | North Amherst Motors, South Prospect Auto, Zbylut Motor Works, Boyden & Perron, Fort Hill Collision, College Street Motors, Amherst Tire Center, Reliance Auto, Auto Express Amherst |
| Hadley | Exotic on River Drive, River Drive Auto Body, Norm’s Auto Body, Z Auto Repair, Budget Auto Repair, Exotic on Russell Street, Country Nissan, Auto Express Hadley, Balise Subaru, Firestone, Jiffy Lube, Midas, Hadley Tire & Auto |

Eighteen stops use workshop models on the existing map. Zbylut uses its separate dealer service lift and preserves the showroom shutters. Three use detached service buildings created for gameplay. South Prospect retains the protected downtown building. East Street and Pine Hill retain the mixed-use parcels and homes. The addresses come from the [South Prospect operator](https://steinbeckcollision.com/contact-us/), [Z Auto Repair](https://www.z-autorepair.com/) and [Budget’s rental partner](https://www.uhaul.com/Articles/About/Budget-Auto-Repair-Expands-Reach-With-U-Haul-Partnership-31413/). The exact workshop footprints at these three addresses remain unconfirmed.

## Reproduce the drive

In a separate Unity 6000.7.0f1 batch Editor, set `AMHERST_OUTPUT` to an empty evidence folder and use `-executeMethod AmherstEditor.MechanicCheckRunner.Run`. Use `-firstBay` and `-lastBay` for an inclusive range in [directory order](../../geo/engine/mechanics.json). With graphics enabled, `-filmBay 0` records the Reliance approach and exit at 20 fps. Leave out the range to run every stop.

The Club Hatch starts stationary on each apron. Input drives the car across the threshold, stops by the lift, opens the menu and backs out. The runner checks traffic, impacts, door clearance on both crossings, intermediate panel travel and the return to closed. It submits UI actions for repair, every part category, cancel, insufficient funds, trade-ins and save readback. This tests the approach and departure at each shop. It does not drive a connecting route between towns.

## Pilot captures

![The original open service door at Reliance](approach.jpg)

![The mechanic comparing a part on the current car](mechanic.jpg)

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
| [Country Nissan](../../geo/out/research/ma-108849_899467.md) | 96% | 7,458 | 1,554 | The photographs distinguish the service intake, showroom and pedestrian entry. Roof colors and the hidden walls remain estimates. The service intake now has a moving shutter. |
| [Exotic Auto Repair](../../geo/out/research/ma-112337_907069.md) | 98% | 7,827 | 421 | One partially verified west front. The other three faces are inferred. Leave the neighboring house separate. |
| [River Drive Auto Body](../../geo/out/research/ma-110660_901998.md) | 98% | 6,251 | 403 | LOOKS UNPROVEN. Zero verified elevations. The scan supports the roof and the location of the recesses. The doors, signage and finish are inferred. |
| [Town-line tunnel](../../geo/out/research/toa-16729.md) | 100% | 6,251 | 544 | One photographed face and one mapped passage. Keep the fuel island separate. |
| [Northern wash bays](../../geo/out/research/toa-16749.md) | 100% | 4,766 | 582 | Partial evidence on one elevation. The two western positions remain unconfirmed and have visible shutters and collision. Only the other two lanes are open. |
| [Two-bay wash](../../geo/out/research/toa-16737.md) | 94% | 3,860 | 574 | One documented road elevation. P4 is the winter road view in the nearby repair shop gallery. The rear is inferred. Both lanes remain clear. |
| [Big Y Express wash](../../geo/out/research/ma-109205_899483.md) | 99% | 11,484 | 1,453 | LOOKS UNPROVEN. No verified ground-level elevation. The T roof, apron, and traffic island suggest one westbound passage. The final door treatment, signs and equipment are inferred. |

## In-game checks

Unity loaded 23 workshop, office and wash buildings in 18 cells. The game also renders Zbylut and the three separate service buildings. The game matches complete outlines against the original map before substituting these buildings. The same source defines the wash openings and the collision polygons. The two-bay wash and the two River Drive shops have paved approaches.

In the Unity Editor, open **Amherst → Vehicle Garage**, choose **Club Hatch** and start a test drive. Choose **Valley wash** for the two-bay approach or **Riverbend wash** for the western tunnel. Stop under the spray arch, hold the brake and press **E**. Driving away interrupts the cycle.

One drive through the eastern tunnel caught the car against the right wall near the exit. The final model widens the opening to 3.46 m and the geometry test requires a clear 3.10 m corridor before Unity wall thickness. The Club Hatch cleared all six entrances and exits twice with traffic after that change. All 18 models completed wash service. The visual test removed light scuffs while preserving dents and deep gouges. A separate check verified that a flat tire and engine damage remained.

## Rebuild the subset

Use a restored game checkout with the pinned map assets. From `town/geo`, set `AMHERST_GAME` to that checkout, then run the following commands.

```sh
bash run.sh py lib/landmark.py landmarks/codex_garage_college.py landmarks/codex_reliance_office.py landmarks/codex_reliance_service.py landmarks/codex_country_nissan.py landmarks/codex_river_workshops.py landmarks/codex_wash_east.py landmarks/codex_wash_west.py
bash run.sh py engine/test_garage_sites.py
bash run.sh py engine/test_mechanic_bays.py
bash run.sh py cloud/neighbours.py toa-9132 toa-9137 toa-9001 toa-8993 ma-108849_899467 ma-112337_907069 ma-110660_901998 toa-16729 toa-16749 toa-16737 ma-109205_899483
bash run.sh py engine/garage_sites.py "$TMPDIR/garages.bin"
cmp "$TMPDIR/garages.bin" "$AMHERST_GAME/Assets/StreamingAssets/Amherst/garages.bin"
cmp "$TMPDIR/mechanics.json" "$AMHERST_GAME/Assets/StreamingAssets/Amherst/mechanics.json"
```

The game integration is [Amherst-Studio/game#296](https://github.com/Amherst-Studio/game/pull/296). The subset build temporarily cuts doors in copies of the workshop meshes. Its exported door frames come from the same survey edges. The original landmarks, including the dealer office, stay intact.
