<p align="center">
  <img src="assets/GTA-Amherst.png" alt="GTA Amherst logo" width="420" />
</p>

<h1 align="center">Amherst · The Long Way Home</h1>

<p align="center">
  <em>An original, non-commercial hobby driving and walking game set in western Massachusetts.</em>
</p>

<p align="center">
  <sub><strong>Hobby project notice:</strong> Amherst Studio and GTA Amherst are an independent, non-commercial hobby project created for fun and learning. Not affiliated with, endorsed by, or connected to Rockstar Games, Take-Two Interactive, or the Town of Amherst.</sub>
</p>

Start on Cherry Lane. The first destination is the south beach at Puffer’s Pond.

## Start here

Clone [workspace](https://github.com/Amherst-Studio/workspace) with submodules to get the matching [game](https://github.com/Amherst-Studio/game) (Unity) and [tools](https://github.com/Amherst-Studio/tools) (scripts) repositories. [Follow the setup and contribution guide](CONTRIBUTING.md) for the asset download, browser build and Unity scene.

```sh
git clone --recurse-submodules https://github.com/Amherst-Studio/workspace.git amherst
cd amherst
python3 assets.py
```

The release notes below refer to local Mac apps and captures. These links require the original archive. [Game and data credits](CREDITS.md) · [Architecture notes](ARCHITECTURE.md)

## [Play Amherst LindenBrookside on Mac](Amherst%20LindenBrookside.app)

Quit other Amherst players with **⌘Q** first. The builds use the same local progress. [See the drive on Cherry Lane](output/brookside-release-cherry/drive-57.png) · [See the pond](output/brookside-release-pond/skip-follow.png) · [Read the Mac test results](scripts/field/brook/README.md)

**WASD** drives or walks. **F** gets in or out at a stop, **Shift** runs and **C** changes the camera. While parked, **B** switches cars, **K** changes paint and **N** changes the traveler. Use **Tab** to inspect the car. **T** changes the time and **Y** the weather.

For a short outing choose **M → Puffer’s Pond → Go There**. A map jump changes your saved location. Leave the car on State Street and walk down to the sand. Face the water. Press **U** once to aim, then again in the green to throw. Try for five skips on each beach. Search for **North Beach** to approach from Mill Street. **J** shows both scores. Take a postcard with **P** to advance the separate trip.

## [Previous build · Amherst LindenPond](Amherst%20LindenPond.app)

[See four native frames](output/linden-review/on-the-way.jpg) · [Compare the new house](output/hawthorn-review/house.png) · [Check out the wheels](output/linden-release-cast/wheel-coupe.png) · [Read the test report](scripts/field/linden/README.md)

Quit any other Amherst player first with **⌘Q**. The builds share progress. Pick **M → Puffer’s Pond → Go There** to start from State Street. That moves your saved location. At a stop, **F** gets you out. Follow the path down to the sand. **U** lines up a stone, then press **U** again when the marker crosses green. Reach five skips on each beach. Search **North Beach** on the map for the Mill Street approach. **J** shows both bests. The existing postcard trip still uses **P**.

Use **WASD** to drive or walk, **Shift** to run, **C** to switch camera, **T** for time and **Y** for weather. While parked, **N** cycles three adults, **B** changes car, **K** changes paint and **Tab** opens inspection. The steering now responds more gently to taps. Braking can still lock the tires. Some camera transitions show plant shimmer, and the game can still hitch.

## [Previous build · Amherst Hawthorn](Amherst%20Hawthorn.app)

Hawthorn replaced the three matching dormers on the northeast bend with a stepped roof and attached garage based on [town and elevation data](scripts/field/hawthorn/README.md). It keeps the historical model in a separate build. The replacement is also in LindenPond, with improved stair contact and longer garden visibility.

## [Previous build · Amherst Gables](Amherst%20Gables.app)

[Compare the seven houses](output/gables-review/houses.png) · [Drive on Cherry Lane](output/gables-release-shots/drive-189.png) · [Walk past 175](output/gables-release-walk/stroll-home-eye.png) · [Read the test report](scripts/field/gables/README.md)

Gables keeps each of seven Cherry Lane houses visible as you move away. They keep the same roof, window positions, garage, deck and solar panels at the old distance cutoff. Some shrubs and a garden wall still disappear. The neighboring house with three dormers still uses its earlier model in this build.

Quit any other Amherst player with **⌘Q**. Use **M → Cherry Lane → Go There** to return to the block. This changes your saved location. **WASD** drives or walks. Press **F** while stopped to exit or enter, **Shift** to run and **C** to change camera. While stopped use **N** for travelers, **B** for cars and **K** for paint. Use **T** for time and **Y** for weather.

## [Previous build · Amherst Bend](Amherst%20Bend.app)

[Drive the curve](output/bend-release-shots/drive-189.png) · [See 175 on foot](output/bend-release-walk/stroll-home-eye.png) · [Compare the paving](output/bend-study/compare.png) · [Read the test results](scripts/field/bend/README.md)

Bend keeps six more driveways and seven connecting paths visible as the terrain changes on Cherry Lane. Follow the curve around the block and look for the blue house and the mailbox on the uphill walk. The [next house study](output/bend-study/face.png) is separate from the playable build.

Quit the other Amherst player with **⌘Q** first. Select **M → Cherry Lane → Go There** to return to the block. This updates your shared save. **WASD** drives or walks. Stop and press **F** to get out or back in. Hold **Shift** to run. Press **C** to switch views. While stopped, **N** changes travelers, **B** changes cars and **K** changes paint. Use **T** for time and **Y** for weather.

## [Previous build · Amherst Streetside](Amherst%20Streetside.app)

[Walk down Cherry Lane](output/stroll-fix-film/walk.mp4) · [Look up at 175](output/stroll-fix-walk/stroll-home-eye.png) · [Compare the sidewalk](output/stroll-review/sidewalk.png) · [Read the test results](scripts/field/stroll/README.md)

Quit any other Amherst player with **⌘Q** first. The games share a save. **M → Cherry Lane → Go There** returns you to the block and updates your saved position. Stop and press **F** to get out. Follow the sidewalk past the porch with the red door, the basketball hoop and the blue house next door.

Use **WASD** to walk or drive, **Shift** to run, **C** to change cameras and **F** to get back in near the car. While stopped, use **N** for travelers, **B** for cars and **K** for paint. Try **T** to change the time or **Y** for weather.

## [Previous build · Amherst Porchlight](Amherst%20Porchlight.app)

[Walk up to 175](output/porchlight-release-film/walk.mp4) · [Compare the distant house](output/porchlight-review/north.png) · [The view in rain](output/porchlight-release-weather/home-rain.png) · [What was tested](scripts/field/porch/README.md)

Close any earlier player with **⌘Q** before opening Porchlight. It shares the same save. To come back to the starting point, use **M → Cherry Lane → Go There**. This updates your saved location. Look for the basketball hoop. The porch path begins on the garage side of 175. For the newly fitted blue house, follow Cherry Lane around the loop, keeping right at the fork. Its driveway is on your left, one before the hoop.

**WASD** moves or drives. **F** exits or enters a car. Use **Shift** to run and **C** for camera views. While stopped, **N** changes the traveler, **B** changes cars and **K** changes paint. Try **T** for the time of day and **Y** for weather.

## [Previous build · Amherst Eastbank](Amherst%20Eastbank.app)

[Walk to the front door](output/eastbank-release-film/walk.mp4) · [See both driveways](output/eastbank-release-drive/drive-176.png) · [Compare the old and new path](output/eastbank-pairs/east-walk.png) · [Property survey](scripts/field/east/README.md)

Quit the earlier player with **⌘Q** first. The games share a save. To return home, select **M → Cherry Lane → Go There**. This updates your saved location.

Start at 175 and follow Cherry Lane clockwise. Keep right at the fork about 46 m in. On the return bend, look left for the pale blue two-story house with a gray parked car. Its driveway comes just before the basketball hoop at 175. Stop close by, press **F** to get out, follow the garden path past the garage and climb the porch steps. The yard wraps around to a raised deck in back. Both doors are exterior models.

Use **WASD** to move or drive, **Shift** to run, **C** for the camera and **F** to get back in. While stopped, **N** changes traveler, **B** changes car and **K** changes paint. **T** changes the time of day and **Y** changes weather.

## [Previous build · Amherst Ridgewalk](Amherst%20Ridgewalk.app)

[Walk from the car to the entrance](output/ridge-release-film/walk.mp4) · [Drive by](output/ridge-release-drive/drive-73.png) · [Compare with Hearth](output/ridge-release-pairs/ridge-front.png) · [Rear stairs](output/ridge-release-climb/ridge-7761-034.png) · [Survey and tests](scripts/field/ridge/README.md)

Close the previous game with **⌘Q** before opening this one. Releases share your save. To return to the starting point, use **M → Cherry Lane → Go There**. This changes your saved location.

From the circle at 175, follow the road for about 48 m and turn left out of the loop. Keep slightly right where Emily Lane branches off. Stay on Cherry as it bends left. Look to the right for a white house with two dormers, a projecting bay and a low curved wall. The driveway is just beyond it, about 418 m from the start. Park on the drive and press **F**. Follow the path beside the garage to the recessed door. Both sets of stairs behind the house lead to the deck. The doors are exterior scenery.

Use **WASD** to move, **Shift** to run, **C** to change the camera and **F** to get in or out. When stopped, **N** changes your traveler, **B** switches cars and **K** changes paint. Try **T** for time of day and **Y** for weather.

## [Previous build · Amherst Hearth](Amherst%20Hearth.app)

[Walk up to the door](output/hearth-verified-film/walk.mp4) · [From the street](output/hearth-verified-views/porch-driver.png) · [Steps at dusk](output/hearth-verified-weather/steps-dusk.png) · [Before and after](output/hearth-pairs/porch-path.png) · [Evidence](scripts/field/hearth/README.md)

Close any older Amherst build with **⌘Q** first. The builds share a save. If you are elsewhere, press **M**, choose **Cherry Lane**, then **Go There**. While in the car near the starting point, press **H** to look toward 175. Press it again to face the road. The front path begins on the garage side. Follow the retaining wall by the bicycle and turn toward the stairs.

Use **WASD** to drive or walk, **F** to get out or back in, **Shift** to run and **C** to change views. Try **T** for time of day and **Y** for weather. While stopped, **N** switches travelers, **B** switches cars and **K** changes paint.

The path follows town records. The porch, planting and finish details include original interpretations. The front door is an exterior destination.

## [Play Amherst Lookout on Mac](Amherst%20Lookout.app)

[Cherry Lane drive](output/lookout-replay/drive-57.png) · [Approach from North Whitney](output/junction-lookout-views/junction-from-north.png) · [On foot](output/junction-lookout-walk/junction-foot-west-enter.png) · [West porch](output/junction-lookout-landmarks/junction-west-door.png) · [Distant view](output/junction-lookout-seam/junction-outer-west.png)

Quit other Amherst builds first with **⌘Q** because they share a save. Use **WASD** to drive or walk, **F** to get out and back in, **Shift** to run, and **C** to change views. Change time with **T** and weather with **Y**. While stopped, try **N** for a different traveler, **B** for a different car and **K** for paint.

To visit the two new corner houses, open the map with **M**, click search, type **North Whitney & Main**, press **Return** and choose **Go There**. Reverse the approach with **South Whitney & Main**. Lookout carries the four public sidewalks into the distance. The [Junction clips below](scripts/field/junction/README.md) show the same routes in the previous release. [See the Lookout checks](scripts/field/junction/LOOKOUT.md).

## [Play Amherst Junction on Mac](Amherst%20Junction.app)

[Drive across Main](output/junction-verified-ride/drive.mp4) · [Walk across North Whitney](output/junction-verified-film/walk.mp4) · [Before and after](output/junction-pairs/junction-from-north.png) · [West porch](output/junction-pairs/junction-west-main.png) · [East house](output/junction-pairs/junction-east-main.png)

Quit any other Amherst build with **⌘Q** first. These versions share a save. Press **M**, click the search field, type **North Whitney & Main**, press **Return** and choose **Go There**. Try **South Whitney & Main** for the other direction. For the best view of the two houses, stop at Main and get out with **F**. Use **WASD** to move, **Shift** to run, and **C** to change views. **T** changes the light and **Y** the weather. While stopped, **N** changes traveler, **B** changes car and **K** changes paint.

These houses follow the measured outlines and individual roof planes. Some parts of their appearance are inferred. See the [Junction notes and test results](scripts/field/junction/README.md).

## [Play Amherst Whitney on Mac](Amherst%20Whitney.app)

[Drive down Harvard Avenue](output/whitney-verified-ride/drive.mp4) · [Cross on foot](output/whitney-verified-film/walk.mp4) · [Compare the corner](output/whitney-pairs/whitney-plan.png) · [Compare the north house](output/whitney-homes/whitney-north-wide.png) · [Compare the south house](output/whitney-homes/whitney-south-wide.png)

Quit any other Amherst game with **⌘Q** first. The builds share a save. Open the map with **M**, search **Harvard & North Whitney**, press **Return** and choose **Go There**. This sets you up facing the intersection on Harvard Avenue. Type the street names in reverse order to start on North Whitney. The two rebuilt homes are across from one another just east of the crosswalk.

Drive or walk with **WASD**. **F** lets you get out and get back in nearby. Run with **Shift** and switch cameras with **C**. **T** changes the time and **Y** the weather. While stopped, use **N** to change traveler, **B** for a different car and **K** for paint.

[See how the crossing and the houses were reconstructed](scripts/field/whitney/README.md). The controls below also work in the previous releases.

## [Play Amherst Strong on Mac](Amherst%20Strong.app)

[Walk across the Wildwood exit](output/strong-verified-film/walk.mp4) · [Approach from the driver’s seat](output/strong-verified-drive/strong-coupe-sign.png) · [Compare the crossing](output/strong-pairs/strong-plan.png)

Quit other Amherst builds with **⌘Q** first. They share one save. Press **M**, choose **Wildwood Elementary**, then **Go There**. Follow the school’s west driveway toward Strong Street. The raised crossing by the school has seven bars. Keep going toward the stop sign to reach the new twelve-bar crossing with ramps at both ends.

**WASD** drives or walks. Use **F** to step out or get back in close to the car, **Shift** to run, **C** to change views, **Y** for weather, and **T** for time of day. While stopped, **N** changes traveler, **B** changes car, and **K** changes paint.

The [Strong Street notes](scripts/field/strong/README.md) distinguish the survey measurements from the reconstructed details. The last release is also available below.

## [Play Amherst Westgate on Mac](Amherst%20Westgate.app)

[Watch the crossing](output/westgate-film/walk.mp4) · [Approach the school](output/westgate-drive/ramp-in-sign.png) · [Compare the crossing](output/westgate-pairs/ramp-plan.png) · [See the ramp up close](output/westgate-pairs/ramp-west-toe.png)

Quit other Amherst copies with **⌘Q** first. They share a save. Press **M**, select **Wildwood Elementary** and choose **Go There**. Choose **Guided Ride** for the trip from Cherry Lane. Press **F** to step out. Face the four colored doors, turn right, pass the bike racks and picnic tables, then take the path between the shrubs to the raised driveway crossing.

Use **WASD** to drive or walk, **Shift** to run, **F** to get back in near the car, **C** to switch cameras, **Y** for weather and **T** for time. While stopped, **N** changes traveler, **B** switches cars and **K** changes paint.

Westgate adjusts the west driveway and its bend. Look for the seven white bars between the concrete ramps, textured warning plates and two school signs. The [evidence and checks](scripts/field/crossing/README.md) explain which features are estimated. This reconstruction concerns the crossing by the school. The separate exit at Strong Street still needs work.

## [Play Amherst Schoolyard on Mac](Amherst%20Schoolyard.app)

[Watch the west walk](output/field-final-route/walk.mp4) · [Crossing sign before and after](output/field-final-pairs/field-posts.png) · [Classroom path before and after](output/field-final-pairs/field-wing.png)

Quit other Amherst builds with **⌘Q** first. They share a save. Press **M**, select **Wildwood Elementary**, then **Go There**. Choose **Guided Ride** for the trip from Cherry Lane. Press **F** to get out. Facing the four colored doors, turn right and follow the classroom windows to the bike racks and red picnic tables. Look for the side path between the shrubs. The school stays closed.

Use **WASD** to drive or walk, **Shift** to run, **F** to get back in near the car, **C** to switch cameras, **Y** for weather and **T** for time. When stopped, **N** changes traveler, **B** switches cars and **K** changes paint.

The new west approach follows a town survey. Both driveway signs and the front glass have changed. The school lot’s thin parking stripes now hold their shape better in motion. The old driveway crossing still needs work where its painted bars meet the west sidewalk. The [release checks and limits](scripts/field/README.md) cover the native game. The recording uses a fixed step and foreground 1080p frame rate remains unverified.

## [Earlier Wildwood release](Amherst%20Wildwood.app)

[Walk up to the school](output/wildwood-final-film/walk.mp4) · [Compare the entrance loop](output/wildwood-final-pairs/wild-plan.png) · [Flagpole and path](output/wildwood-final-pairs/wild-flag.png) · [Bike racks](output/wildwood-final-compare/bike-pad.png) · [Rain](output/wildwood-final-school/wild-rain.png)

Quit older copies with **⌘Q** first because they share a save. Press **M**, choose **Wildwood Elementary**, then **Go There**. For the drive from Cherry Lane choose **Guided Ride** instead. Press **F** to step out. Follow the angled white bands to the flagpole, walk to the four colored doors, then follow the brick wall to the bike racks and picnic tables. The doors stay closed.

Drive or walk with **WASD**, run with **Shift**, change the view with **C**, weather with **Y** and time with **T**. When stopped, **N** switches travelers, **B** changes the car and **K** changes paint.

[What changed and how it was checked](scripts/wildwood/README.md) · [Source dates and assumptions](scripts/wildwood/SOURCES.md). The 1080p recording uses a fixed time step. Foreground performance with the HUD remains unmeasured in this release.

## [Play Amherst Grove on Mac](Amherst%20Grove.app)

[Watch the walk](output/grove-release-trip/walk.mp4) · [Compare the view from the next court](output/grove-release-pairs/from-3528.png) · [Front doors](output/grove-release-pairs/exit-doors.png) · [Back steps](output/grove-release-pairs/deck-3835.png) · [Across the roof](output/grove-release-pairs/exit-roof.png)

Start on Cherry Lane or visit Village Park at 497 East Pleasant Street. The apps share a save, so quit earlier copies with **⌘Q** first. Press **M** and click **Find a place, street or intersection**. Type **Grove at 497**, press **Return** and choose **Go There**. Step out with **F**, cross the parking lot and turn right on the footpath. Follow the spur on your left up the short front steps. Walk around the end of the building to see the rear decks. The doors remain closed.

Use **WASD** to walk or drive, **Shift** to run, **C** to change view, **Y** to change weather and **T** to change the time. While stopped, **N** cycles three travelers, **B** changes cars and **K** changes paint.

[Building 3515](scripts/exit-court/GROVE.md) uses its own measured outline, roof, entrances and six decks. The other two reconstructed courts remain searchable as **East Court** and **Courtyard**. The screenshots below belong to their named earlier versions.

## [Play Amherst Court Drive on Mac](Amherst%20Court%20Drive.app)

[Walk from the car to the middle door](output/drive-final-east/walk.mp4) · [Street before and after](output/drive-report/building/street.png) · [Through the lot](output/drive-report/pairs/exit-north.png) · [Rear steps](output/drive-report/building/steps.png) · [Rain](output/drive-final-east/rain.png)

Quit any earlier copy with **⌘Q** because the apps share a save. Start on Cherry Lane or press **M**, click **Find a place, street or intersection**, type **East Court**, press **Return** and click **Go There**. **F** gets you out of the car. Keep the homes on your right to find the second path and red door. Continue through the parking lot to see the repaired uphill connection. Interiors remain closed.

Use **WASD** to walk or drive, **Shift** to run and **C** to change views. **Y** changes weather and **T** changes the time. While stopped, **N** switches between three adults, **B** switches between two cars and **K** changes paint.

Court Drive includes the two earlier courts and carries the paving and markings through the south lot. [What changed and how to reproduce the tests](scripts/exit-court/README.md) covers the limits of the map evidence and the offscreen measurements. Earlier builds below describe their respective snapshots.

## [Play Amherst East Court on Mac](Amherst%20East%20Court.app)

[Walk from the convertible to the red door](output/east-final-east/walk.mp4) · [Street before and after](output/east-report/pairs/street.png) · [Rear steps](output/east-report/pairs/steps.png) · [Dusk](output/east-final-east/evening.png)

Start on Cherry Lane or go straight to the second court at 497 East Pleasant Street. Close any earlier copy with **⌘Q** first because the builds share a save. Press **M**, click **Find a place, street or intersection**, type **East Court**, press **Return** and select **Go There**. Press **F** to step out. Keep the houses to your right and take the second path to the red door. The decks are on the far side of the building. **WASD** moves, **Shift** runs, **C** changes view, **Y** changes weather and **T** changes the time of day. While stopped, **N** changes the traveler, **B** switches cars and **K** changes the paint.

This build retains the first court and adds a separate measured exterior with three entrances, six rear decks, its shared walk and the northern parking lot. The doors mark destinations outside. The south end of the paving still meets a simpler surface. See [what was measured and what was estimated](scripts/next-court/README.md).

## [Play Amherst Courtyard on Mac](Amherst%20Courtyard.app)

[Walk from the car to the front steps](output/court-take2-front/walk.mp4) · [See before and after](output/court-report/compare.jpg) · [Look across the court at dusk](output/court-take2-front/evening.png) · [Check the aerial alignment](output/park-property/registered.png)

Quit the previous copy with **⌘Q** first. The games share a save. Press **M**, click **Find a place, street or intersection**, type **Courtyard**, press **Return** and select **Go There**. Press **F** to step out. Cross the access road, then follow the fork beside the blue house. The three front doors are on your right. **WASD** moves, **Shift** runs and **C** changes the view. **T** changes the time of day and **Y** changes the weather. While stopped, use **N** to change the traveler, **B** to switch cars or **K** to change paint.

This release rebuilds one apartment exterior at 497 East Pleasant Street, with four decks, steps, path lights and a low stone wall. It also fixes a camera obstruction where the next building crosses a tile boundary. See the [measurement notes and known gaps](scripts/court/README.md).

### [Earlier Village Park build](Amherst%20Village%20Park.app)

[See the cars and travelers on Cherry Lane](output/park-final-film/cherry.mp4) · [Compare the drives](output/park-report/compare.jpg) · [Approach the crossing](output/park-final-north/drive-78.png) · [Look down the entrance](output/park-final-access/parked.png) · [Stop by the woods](output/park-final-bays/stop-west.png)

Quit the previous copy with **⌘Q** first. The builds share your save. To visit this stretch, press **M**, click **Find a place, street or intersection**, type **Village Park**, press **Return**, then choose **Go There**. Drive north toward the two crosswalks. The entrance to 497 East Pleasant is on the right. Stop and press **F** to walk along the trees.

This build includes Homeward’s Cherry Lane changes. [Read the map checks and remaining gaps](scripts/park/README.md).

### [Earlier Homeward build](Amherst%20Homeward.app)

[See 175 Cherry Lane](output/homeward-final-175/driver.png) · [Compare the roof and driveway](output/homeward-report/compare.jpg) · [Watch the gameplay clip](output/homeward-final-film/cherry.mp4) · [Open the controls](output/homeward-final-cast/controls.png)

Start at the bottom of the driveway. Press **F** to step out. Walk up with **W A S D**, try **C** for a different view, then come back to the car and press **F**. When stopped, **B** switches cars and **N** changes traveler. **Space** brakes. **T** changes the time of day and **Y** changes the weather.

Quit any older copy with **⌘Q** first. The games share your save. If you load somewhere else, press **M**, choose **Cherry Lane** and select **Go There**. The game runs locally on Apple Silicon. No editor or download is needed to play the installed build.

Homeward includes the Pavement street repairs. The garage, driveway, main roof and porch roof at 175 have been revised using the [property evidence and matched native views](scripts/homeward/README.md). The appearance remains a reconstruction. Foreground frame rate on Homeward is unverified.

### [Earlier Pavement build](Amherst%20Pavement.app)

[Watch the new gameplay clip](output/pavement-film/cherry.mp4) · [Compare Cherry Lane before and after](output/pavement-report/compare.jpg) · [View the controls](output/daybreak-cast/controls.png)

Start at 175 Cherry Lane. Take the loop toward the main stretch of Cherry Lane to see the widened bend and the reconnected sidewalk. The turn uses Amherst’s 2009 pavement outline with smooth transitions to the game road. [See the bend at sunset](output/pavement-walk/sunset-turn.png) or [see it in rain](output/pavement-walk/wet-turn.png).

Quit other Amherst players with **⌘Q** before opening it. Older versions share the same progress. To get back to your old street from an existing save, press **M**, select **Cherry Lane**, then choose **Go There**.

Try **Tab** while stopped and orbit with **Q / E** or drag. Press **Z** to zoom. **N** changes traveler, **B** switches cars and **K** changes paint. Press **F** to step out, **W A S D** to move, **Shift** to run, and **F** again within five metres to get back in. **Space** brakes. **C** changes camera. **T** and **Y** change the light and weather. Press **Esc** for the pause menu.

[Street and property checks](scripts/pavement/README.md) cover this build and its known gaps. The new clip uses fixed simulation steps. Foreground speed on this version remains unverified.

### [Earlier Daybreak build](Amherst%20Daybreak.app)

Daybreak brings the three travelers and two playable cars to a revised [Cherry Lane](output/daybreak-houses/bay.png), [Wildwood entrance](output/daybreak-school/wild-windows.png) and [Main Street](output/daybreak-main/lane361.png). The [motion check](output/daybreak-film/review/film.json) uses a fixed clock. An independent [real-time drive](output/daybreak-ride/timings.txt) averaged 59.4 updates/s at native 1920 × 1080 on the M1 Pro. Over the 1.42 km loop, all 9,047 measured intervals were within 33.33 ms. No full-town frame-rate guarantee follows from one route. See [comparison runs](output/daybreak-study/daybreak-hud.md), [remaining visual gaps](AFTERHOURS.md) and [source credits](CREDITS.md).

### Earlier Afterhours build

**[Play Amherst Afterhours on Mac](Amherst%20Afterhours.app)**   ·   [Watch the Cherry Lane drive](output/afterhours-film/cherry.mp4)   ·   [See the travelers](output/afterhours-study/travelers.jpg)   ·   [Compare the four houses](output/maple-study/houses.jpg)

Quit older copies with **⌘Q** first. The Mac builds share progress. On a new save, you start on Cherry Lane with a route to Puffer’s Pond. To return from a previous save, press **M**, choose Cherry Lane and click **Go There**.

| To do this | Use |
| --- | --- |
| Drive, steer or walk | **W A S D** or the arrows |
| Brake or run | **Space** in the car or **Shift** on foot |
| Get out or get back in | **F** close to the car |
| Change traveler, car or paint | **N**, **B** or **K** while stopped. Stay within five metres for the car and paint. |
| Look around | **Tab** while stopped. Drag or use **Q / E** to orbit and scroll or press **Z** to zoom. Press **Tab** again to go back. |
| Try a different camera, time or weather | **C**, **T** or **Y** |
| Open the map, journal or pause menu | **M**, **J** or **Esc** |

The [native controls check](output/afterhours-cast/review/coverage.json) covers both cars and all three travelers. [The moving camera test](output/afterhours-film/review/film.json) measures the recorded clip. The clip uses a fixed simulation clock. The full-speed ride has its own report below.

There are six new local vehicle models, plus the convertible and Valley GT you can drive. The GT has central steering. The convertible driver sits on the left. Entering and leaving still cuts between poses. Seated body scale is adjusted for cabin clearance. Traffic plates and distant trim are simplified. Additional scenery and people are still needed around town.

[Afterhours on the M1 Pro](output/afterhours-ride/timings.txt) averaged 57.9 updates per second on a 1,424 m drive at 1920 × 1080. Four of 8,824 wall intervals exceeded 33.33 ms, with a maximum of 67.95 ms. [Compare the three drives](output/afterhours-study/pacing.md) or [see the team handoff](AFTERHOURS.md).

### Previous Cedar build

**[Play Amherst Cedar on Mac](Amherst%20Cedar.app) · [Cherry Lane](output/cedar-final-street/road.png) · [Compare the two builds](output/cedar-study/cherry.jpg)**

Quit older copies with **⌘Q** before launching Cedar. The games share one save. Press **M** and choose **Cherry Lane → Go There**. Drive with **W A S D**, stop and press **F** to get out. **T** changes the light and **Y** changes the weather.

Around the loop, walk past the [front yard](output/cedar-final-street/drive.png) and look for the [raised decks](output/cedar-final-yards/deck6015.png), [covered pool](output/cedar-final-yards/terrace.png) and [garden doors](output/cedar-final-yards/deck6022.png). The town survey informed the structures. Details of the yards are imagined. Compare [the street in mist](output/cedar-final-street/mist.png) with the daylight view.

An [early Cedar test](output/cedar-ride/timings.txt) at 1920 × 1080 averaged 59.1 updates per second on the M1 Pro. The 1.42 km trip stalled for 844 ms near departure. Eleven updates exceeded 33.33 ms. Those numbers predate the final changes to two trees. The [final camera checks](output/cedar-final-yards/run.txt) cover the geometry and collisions. Sustained performance in this build still needs a separate run.

### Previous Main Street build

**[Play Amherst Main Street on Mac](Amherst%20Main%20Street.app) · [Driving view](output/main-final/lane361.png) · [Compare the builds](output/main-study/streets.jpg)**

Quit any older copy with **⌘Q** first. The Mac games share a save. Press **M**, search for **Amherst Books** and choose **Go There** to see the corner right away. **Guided Ride** takes you there on the road. Drive with **W A S D**, press **F** to get out when stopped, **T** for light and **Y** for weather.

Look for the new [Amherst Center bank](output/main-final/lobby.png) across the intersection. Heading east past Town Hall toward Churchill, look for the [curbside parking](output/main-final/slope.png), meters, banner lamps and paired crossings. The westbound left turn now has its own path and arrows. See the block in [evening light](output/main-final/evening.png) and [rain](output/main-final/rain.png).

The [comparison](output/main-study/streets.jpg) uses the same four camera positions in both builds. The [parking and paint check](output/main-study/street.json) and [guided route samples](output/main-study/routes.json) cover these blocks. The town records identify spaces. The parked vehicles and visual details are reconstructions. The [notes](CREDITS.md#main-street) identify the reference material and data licenses.

In the packaged game on the M1 Pro, the [281 m drive](output/main-ride/timings.txt) from [Main Street](output/main-ride/departure.png) to [South Pleasant](output/main-ride/arrival.png) averaged 59.4 fps at 1920 × 1080 with the HUD on. One of 1,782 update intervals exceeded 33.33 ms. This 30-second guided trip tests a single route. It cannot establish sustained performance elsewhere.

### Previous Arcade build

**[Play Amherst Arcade on Mac](Amherst%20Arcade.app) · [Chase camera](output/arcade-verified/chase.png) · [Compare the two builds](output/arcade-study/streets.jpg)**

Quit earlier copies with **⌘Q** before starting Arcade. They share the same save. Press **M**, search for **Town Hall**, then select **Go There** or **Guided Ride**. Use **W A S D** to drive and **F** to walk once stopped. The shelter and bike docks are on the Common side of Main Street. **T** changes the light and **Y** cycles the weather.

The [tower](output/arcade-verified/arch.png) now has recessed windows and individual stone arches. Across the map, 79 bus signs and 21 shelters mark stops in the source data. You can walk inside the [Town Hall shelter](output/arcade-verified/inside.png). The [bikes](output/arcade-verified/docks.png) are scenery. There is no bus or bike service in this build. See the same block in [daylight](output/arcade-verified/stop.png), [evening light](output/arcade-verified/evening.png) and [rain](output/arcade-verified/rain.png).

### Previous Belfry build

**[Play Amherst Belfry on Mac](Amherst%20Belfry.app) · [See Cherry Lane](output/belfry-limits/active.png) · [Compare the downtown views](output/belfry-study/streets.jpg)**

Quit earlier copies with **⌘Q** first because the Mac versions share a save. Open **Amherst Belfry**. Press **M**, pick **Cherry Lane** and choose **Go There**. Use **W A S D** to drive, **F** to step out when stopped, **G** to start or end a guided ride, **T** for light and **Y** for weather. Try **Amherst Books** in map search for the drive into town.

On the 120 Hz MacBook Pro display the game aims for 60 fps during play. After six seconds parked, it aims for 30 fps until you move or use the controls. **F3** or **fn + F3** shows ten seconds of frame times. Amber marks updates over 33.3 ms. The bottom line shows which loading task ran at the worst interval and how much time the game spent on streaming and road work. It can also show a hitch when no loading took place.

The clock and roof of Town Hall stay visible farther away. Road paint now extends two blocks beyond the foreground. Trees cast shadows using a separate set of branches in the distance. You can still see some surfaces and trees change as you approach them.

The [GPU and driving measurements](output/belfry-study/profile.md) include slow runs. In a stationary Cherry Lane view, median GPU time fell from 14.54 to 12.78 ms per frame. Driving still has hitches. Two copies were rendering near the end of the downtown test. A sustained 30 fps at 1080p across town remains unverified.

### Previous Crossroads build

**[Play Amherst Crossroads on Mac](Amherst%20Crossroads.app) · [Compare the streets as they load](output/verge-study/streets.jpg) · [Driving performance](output/verge-study/pacing.png)**

Quit any earlier copy with **⌘Q** first. The Mac versions share a save. Open **Amherst Crossroads**, press **M** and select **Cherry Lane** → **Go There**. Search for **Amherst Books** and choose **Guided Ride** to follow the 3.96 km route into town. Use **W A S D** to drive, **F** to step out while stopped, **T** for the light, **Y** for weather and **F3** or **fn + F3** for the current update rate and live block count.

Crossroads prepares terrain lighting in the background. More windows, paths and lane markings stay visible when nearby blocks load. Distant paint remains softer than the markings up close, and some landmarks still change as you approach. The [downtown drive](output/crossroads-books/timings.txt) stayed within the 30 fps update budget for all 27,002 updates at 1920 × 1080 on the M1 Pro. [How the tests work](ARCHITECTURE.md#crossroads)

### Previous Amity Street build

**[Play Amherst Amity Street on Mac](Amherst%20Amity%20Street.app) · [Downtown before and after](output/amity-study/downtown.jpg) · [Jones Library](output/amity-study/compare.jpg)**

Quit an earlier copy with **⌘Q** before opening Amity Street. The builds share one save. Press **M**, search for **Jones Library** or **43 Amity St**, then choose **Go There** to arrive across from the door or **Guided Ride** to follow the roads. **W A S D** drives, **F** exits the car when stopped, **Y** changes the weather and **T** switches the light. **F3** or **fn + F3** shows the update rate and active block count.

The game prepares large buildings in the background and reuses memory when new streets come into view. The roofs and windows of 98 downtown buildings now stay visible at a distance. Fine detail on sidewalks, road markings and some landmarks still changes at the boundary. [How loading works and how to repeat the tests](ARCHITECTURE.md#amity-street)

On a 3.96 km drive from Cherry Lane to Amherst Books on the M1 Pro, the new game averaged 78.4 updates per second at 1920 × 1080. The slowest of 27,261 updates took 25.11 ms. The 30 fps target allows 33.33 ms per update. [Compare performance with Rooflines](output/amity-study/pacing.png)

### Previous Rooflines build

**[Play Amherst Rooflines on Mac](Amherst%20Rooflines.app) · [Step across a loading boundary](Amherst-Rooflines.html) · [See the comparison](output/houseline-study/compare.jpg)**

Quit earlier copies with **⌘Q** before opening Rooflines. They share the same save. Press **M**, select **Cherry Lane** and choose **Go There** to return home. Drive with **W A S D** or choose **Puffer’s Pond** on the map and select **Guided Ride**. Press **F** while stopped to get out. **Y** changes the weather and **T** switches between daylight and sunset.

Watch the houses along East Pleasant Street and the roads in the distance. Rooflines keeps the windows, roof pitches and chimneys visible while nearby blocks load. The distant forest takes over gradually. **F3**, or **fn + F3** on some Mac keyboards, shows the live frame rate, block count and resolution. [How the game loads these streets](ARCHITECTURE.md#rooflines)

On three [1080p driving tests](output/houseline-study/pacing.txt) on the M1 Pro, Rooflines averaged 69.6 updates per second from Cherry Lane to Puffer’s Pond, 78.0 on Henry Street and 84.4 through the East Pleasant Street roundabout. None of 28,002 measured update intervals exceeded 33.33 ms. Performance elsewhere can vary.

### Previous Wayside build

**[Play Amherst Wayside on Mac](Amherst%20Wayside.app) · [Compare street views](output/wayside-study/compare.png) · [See the aerial reference](output/wayside-study/alignment.jpg)**

Quit any earlier copy with **⌘Q** before opening Wayside. The builds share your save. Press **M**, choose **Cherry Lane**, then **Go There** to return home. Drive with **W A S D**, or choose **Puffer’s Pond** on the map and select **Guided Ride**. Press **F** when stopped to get out.

Try **T** for sunset on [East Pleasant Street](output/wayside-v3/lamp-evening.png) or **Y** to change the weather. Look for the lines following the hills along [South East Street](output/wayside-south-after/drive.png). The game adds roadside poles and lights at 1,334 historical sites covering 191 streets. The wire runs and lamp designs are estimates. [How these details load and what the drives measured](ARCHITECTURE.md#wayside)

**F3** toggles the current frame rate, number of loaded blocks and window resolution. On a Mac keyboard you may need **fn + F3**.

On the [2.68 km trip from Cherry Lane to the pond](output/wayside-pond/profile.png), Wayside averaged **68.3 updates per second at 1920 × 1080** on the M1 Pro. The game replaced 154 map blocks. The longest update took 30.21 ms. These are measurements from one run with the HUD on.

### Previous Sidewalks build

**[Play Amherst Sidewalks on Mac](Amherst%20Sidewalks.app) · [See the street changes](output/publicways-study/compare.png) · [Check the aerial alignment](output/publicways-study/walks.jpg)**

Quit any earlier copy with **⌘Q** before opening Sidewalks. The builds share your save. To start at home, press **M**, choose **Cherry Lane**, then **Go There**. Press **H** while parked to look toward the house.

Sidewalks adds asphalt and concrete paths in 676 map blocks and revises the two crossings outside North Amherst Library. The game loads pavement data by block and reuses the ground heights when it draws road markings. [How the map was fitted and tested](ARCHITECTURE.md#sidewalks-and-road-markings)

### A drive to North Amherst Library

Open the map with **M**. Click search, type **8 Montague Rd** and press **Return**. Choose **Guided Ride** for the 2.21-mile drive or **Go There** for a quick visit. Press **F** when stopped. Walk under the old arch or follow the side path to the cedar entrance. The exterior is open to explore. The doors stay closed.

Steer with **W A S D** or the arrow keys. **G** starts or stops the guided ride. **Y** cycles through clear skies, overcast, rain and fog. **T** switches between daylight and sunset. **P** takes a picture.

### Driving performance

The [two library drives](output/publicways-repeat/profile.png) averaged **68.9 and 70.0 fps at 1920 × 1080** on the M1 Pro with the HUD visible. The game replaced 196 blocks on each drive from Cherry Lane to the library. No update during those changes took longer than 25.6 ms. Eight other updates across the two trips exceeded 33.3 ms, including one 96.4 ms pause. [Campus Center Way](output/publicways-study/campus.txt) ran slower in Sidewalks than in Branch. The current build can still hitch.

### Previous Branch build

**[Play Amherst Branch on Mac](Amherst%20Branch.app) · [Compare the two entrances](output/montague-study/compare.png) · [Route from Cherry Lane](output/montague-trip/route.png)**

On [two runs of Campus Center Way](output/montague-study/campus.txt), streaming and road checks peaked at 2.45 and 2.32 ms in Branch, down from 17.85 and 25.56 ms in Amherst.app. Average frame rate stayed near 89 fps.

On the [3.54 km library drive](output/montague-trip/profile.png) with the HUD on, Branch averaged **68.8 fps at 1920 × 1080** on the M1 Pro. The game replaced 196 blocks. Ten of 18,871 update intervals exceeded 33.3 ms and the longest took 45.9 ms. The [first run](output/montague-study/pacing.txt) had more garbage collections but fewer long frames. The drive can still hitch.

### Previous Valley build

**[Play Amherst Valley on Mac](Amherst%20Valley.app) · [Cherry Lane](output/pool-tour/cherry.png) · [Atkins and Quabbin before and after](output/valley-study/compare.png) · [South beach](output/pool-tour/water.png)**

Quit any older copy before opening the game. The builds share your save. Press **M** and select **Cherry Lane** → **Go There** to start at home. From the car, choose **Puffer’s Pond** → **Guided Ride** on the map. Press **G** to take the wheel. Drive with **WASD**, use **F** to get out, **T** to change the light and **Y** to change the weather.

### Driving through the valley

For a quick visit, press **M**, select **Atkins Reservoir** and choose **Go There**. Look toward the islands from the water’s edge. For the longer view, try **Quabbin Reservoir** and follow the road along Winsor Dam. The [forested hills](output/range-pooled/two-islands.png) now continue across the county line. The [reservoir reflection](output/range-pooled/basin-a.png) fades with distance.

The game prepares trees, shrubs and shore heights as it reads each block. It keeps the existing scenery until the next block is ready. In a [delayed loading test](output/pool-delay/handoffs.txt) on North Hadley Road, all 49 nearby blocks stayed active while the game held back each delivery for eight frames. The [map notes](ARCHITECTURE.md#forests-across-the-valley) explain how the scenery was placed and tested.

On the [2.68 km drive from Cherry Lane to Puffer’s Pond](output/valley-pool/profile.png), Valley kept at least 48 of the 49 nearby blocks live through [154 replacements](output/valley-pool/handoffs.txt). At 1920 × 1080 with the HUD on, the M1 Pro averaged **61.7 fps**. The 95th percentile for streaming and road checks during uploads fell from 7.66 ms in Puffer to 5.85 ms in Valley. The extra scenery still has a cost. [Puffer averaged 63.6 fps](output/valley-pool/comparison.txt) with five frames over 33.33 ms. Valley had 19 such frames out of 14,842. The longest took 42.38 ms.

### Previous Puffer build

[Play Amherst Puffer on Mac](Amherst%20Puffer.app) · [South beach](output/puffer-road/arrival.png) · [Rolling Ridge Road](output/grantwood-study/profile.png) · [Frame times along the drive](output/puffer-road/profile.png)

On the M1 Pro, the [2.68 km drive](output/puffer-road/comparison.txt) with the normal HUD at **1920 × 1080** averaged **63.6 fps**, up from 57.1 fps. Five of 15,286 frames ran over 33.3 ms, down from 97 of 13,670. The slowest frame took 41.23 ms. The [last 33 m](output/puffer-road/sections.txt) improved from 33.4 to 45.9 fps.

The game [replaced 154 tiles](output/puffer-road/handoffs.txt) across 22 boundaries. During those uploads, the 95th percentile for streaming and street checks fell from 15.445 to 7.663 ms. The first tuning pass still had [two pauses over half a second](output/puffer-full/sections.txt). Unity now [prepares 75 graphics states](output/puffer-road/run.txt) while opening. The pauses did not recur in the final run. These measurements cover one route on one computer.

On the [short approach test](output/puffer-road/sections.txt), the same 139 m took about 18 seconds. The average rose from **40.6 to 51.2 fps** and updates over 33.3 ms fell from 96 to 7. Smaller shadow maps save most of the GPU time here. The tree models and the 108 m shadow range stay the same. Fine shadows can look softer.

The [361 m section of East Pleasant](output/grantwood-study/profile.png) past Grantwood now lines up more closely with the road paint. At 66 locations held out of the fit, the median difference from the midpoint between the edge lines in the 2025 aerial fell from 79 cm to 7 cm. This measures agreement with the image. Signs and vegetation can still differ from the street today. See [methods and limits](ARCHITECTURE.md#the-drive-to-puffers-pond).

### Cherry Lane and the Wildwood drive in the Loop build

**[Play Amherst Loop on Mac](Amherst%20Loop.app) · [Drive home](output/return-final/arrival.png) · [Wildwood](output/loop-wildwood/arrival.png) · [Cherry and Emily](output/return-posts-after/intersection.png) · [Frame times along the route](output/return-final/profile.png)**

Quit any older copy first. The games share your save. If you resume away from home, press **M**, select **Cherry Lane** and choose **Go There**. In the car near home, **H** stops and turns the camera toward the house. Press it again to face the street. Use **WASD** to drive or press **F** to walk. **T** changes the light and **Y** cycles through the weather. To visit Puffer’s Pond, select it on the map and choose **Guided Ride**.

To see the new corner, open the map with **M**, search for **Cherry Lane & Emily Lane**, then choose **Guided Ride**. Continue along Emily to Sheerman Lane and turn right for the circle. The [52 additional name signs](CREDITS.md#street-names-along-the-loop) use historic survey points and mapped street names. Their exact wording and positions today are unconfirmed.

The [1.42 km round trip](output/return-final/loop.txt) on the M1 Pro averaged **57.5 fps** at 1920 × 1080 with the driving HUD. The [baseline](output/return-base/timings.txt) averaged 54.7 fps. The slowest frame fell from 50.24 to 41.62 ms. Of 8,764 frames in the current build, 21 exceeded 33.33 ms. The [same-route comparison](output/return-final/comparison.txt) and [test notes](ARCHITECTURE.md#returning-to-cherry-lane) include the missed frames. Press **F3** in the game to check performance.

The [2.85 km Wildwood run](output/loop-wildwood/comparison.txt) averaged **64.3 fps**. The longest frame was 42.98 ms, down from 115.63 ms on the earlier Drive build. Nine of 16,298 frames exceeded the 30 fps budget. At least 48 of 49 nearby tiles stayed active during [all 23 changes](output/loop-wildwood/handoffs.csv).

For the school trip, press **M**, select **Wildwood Elementary** and choose **Guided Ride** from Cherry Lane. For a shorter visit, choose **Go There**. Press **F** to get out. Follow the path along the brick wall with the school on your left and the parking spaces on your right. Keep the tennis fence on your right, curve around the ball field toward the buses and continue under the middle school’s blue canopy to Chestnut Street.

[The walk](output/schoolpath-final-outbound/run.txt) from the Strong Street entrance to Chestnut covers about 806 metres. The [rainy return](output/schoolpath-final-home/run.txt) follows the route in reverse. The [source notes](CREDITS.md#strong-street-to-chestnut-street) explain which signs and school features are estimated.

### Previous builds

**[Play Amherst Drive on Mac](Amherst%20Drive.app) · [See Cherry Lane](output/stream-wildwood/departure.png) · [See Wildwood](output/stream-wildwood/arrival.png) · [Compare performance](output/stream-wildwood/comparison.txt)**

Amherst Drive loads up to three tiles ahead and staggers work across frames. The map, camera range and 1080p resolution are unchanged. Press **F3** to check frame rate, current tile count and screen resolution.

On the [2.85 km drive to Wildwood](output/stream-wildwood/timings.txt), the M1 Pro averaged **60.4 fps** at 1920 × 1080 with the HUD on. Of 15,302 frames, 44 took longer than 33.33 ms. The slowest was 115.6 ms near Cherry Lane. In the first half second after each of 23 tile crossings, 2 of 684 frames missed that budget. See [the measurements](output/stream-wildwood/comparison.txt) and [test conditions](ARCHITECTURE.md#streaming-while-driving) before comparing this with the earlier run. Performance elsewhere can differ.

**[Play Amherst School Walk on Mac](Amherst%20School%20Walk.app) · [Compare 32 views](Amherst-Views.html#walkway-entrance) · [Open the route map](output/farmroad-study/route.jpg) · [See the school entrance in the rain](output/schoolpath-final-home/section-19.png)**

The [2.85 km test drive](output/schoolpath-ride/timings.txt) from Cherry Lane to Wildwood averaged 51.1 fps on this M1 Pro in a 1920 × 1080 window with the HUD on. 91.66% of measured intervals met the 33.33 ms budget. An older copy of the game was open during the run. The report includes the slow frames.

**[Play Amherst Quad on Mac](Amherst%20Quad.app) · [Compare 27 views](Amherst-Views.html#quad-spire) · [See the drive](output/quad-drive/arrival.png) · [See Johnson Chapel in the rain](output/quad-entry/rain.png)**

To visit the new area, open **M** and choose **Amherst College → Go There**. The car faces along the one-way lane beside Johnson Chapel. Press **F** and walk up the steps for a view over the lawn. The map search also accepts **Johnson Chapel**, **Frost Library**, **Memorial Hill** and **The Octagon**. Choose **Guided Ride** to watch the approach from your current location.

The [aerial comparison](output/quad-study/overlay.jpg) shows the paths, roads, tree positions and outlines of eleven campus buildings. The [source notes](CREDITS.md#amherst-college-and-the-main-quad) explain what comes from records and what was estimated. The models show exteriors only.

The [508 m drive](output/quad-drive/timings.txt) from South Pleasant to the chapel averaged 69.9 fps in a 1920 × 1080 window on the M1 Pro with the HUD on. Three of 3,932 intervals exceeded 33.33 ms. This measures one route.

**[Play Amherst Commons on Mac](Amherst%20Commons.app) · [Compare 25 views](Amherst-Views.html#bay-spring) · [Drive to Spring Street](output/bays-drive/arrival.png) · [See Lot 22 in the rain](output/bays-lookup/under-rain.png)**

To start downtown, press **M**, click **Find a place, street or intersection** and enter **Spring Street lot**. Select the result and choose **Go There**. The two rows face the Common. Walk toward South Pleasant to see the storefronts. For a covered drive, look up **UMass Lot 22**, cross the service lane and continue straight under the panels. You can also search for **UMass Lot 25**, **34**, **44** or **49**.

The [aerial comparisons](output/bays-plan/southwest.jpg) show the 2025 photograph on the left. On the right, blue shows the paved areas, yellow shows the markings, green shows the game’s parked cars and orange shows the roofs and supports. Several lots use older town records. The spaces beneath the panels, vehicle placement and architectural details are estimates. See the [source notes](CREDITS.md#downtown-and-campus-parking).

The [408 m Spring Street drive](output/bays-drive/timings.txt) averaged 65.7 fps in a 1920 × 1080 Mac window on the M1 Pro with the HUD on. All 2,579 measured update intervals stayed within 33.33 ms on that route. Performance across the whole map still needs verification. The [native tour](output/bays-tour/run.txt) also checked the schools, traffic lights and the walk to the pond.

**[Play Amherst Side Streets on Mac](Amherst%20Side%20Streets.app) · [Compare 24 views](Amherst-Views.html#lot-jeffrey-east) · [See the drive](output/aprons-road/arrival.png) · [Check the turn against the aerial](output/apron-study/jeffrey.jpg)**

Try the Jeffrey Lane turnaround. Press **M**, click **Find a place, street or intersection**, type **Jeffrey Lane loop**, select the result and choose **Go There**. [Follow the road](output/aprons-road/route.png) west around the grassy island, then look back down the street. You can also walk up the new front steps.

This version adds 3,983 driveways and 4,706 private walks from historic town mapping. The houses have more detailed windows, porches and foundations. Their designs, gardens, mailboxes and parked cars are interpretations. Some lots have changed since the town survey. The [325 m drive](output/aprons-road/timings.txt) with the HUD visible averaged 63.0 fps on the M1 Pro at 1920 × 1080. Of 2,003 frames, 56 exceeded 33.33 ms. A steady 30 fps throughout the game still needs verification.

**[Play Amherst Reservoirs on Mac](Amherst%20Reservoirs.app) · [Compare 29 reservoir views](Amherst-Views.html#reservoir-crest) · [See the west approach](output/waters-drive/departure.png) · [Check the aerial](output/waters-study/winsor.jpg)**

For a quick drive beside the water, press **M**, select **Quabbin Reservoir** and choose **Go There**. Follow the road between the stone walls across Winsor Dam. Try **Atkins Reservoir** for a bend through the trees closer to home. For a walk, select **Hill Reservoir** and head northwest. The game lets you drive across the dam. In-game routes do not indicate public access.

The new water layer covers 24 lakes, ponds and reservoirs. It restores 45 islands inside the playable area. Water heights, small banks, stonework and planting are estimates. The [762 m drive](output/waters-drive/timings.txt) on the M1 Pro averaged 64.8 fps at 1920 × 1080 with the HUD visible. 91.73% of frames arrived within 33.33 ms. The longest took 72.24 ms. Sustained 30 fps across town remains a target.

**[Play Amherst Four Streets on Mac](Amherst%20Four%20Streets.app) · [Explore the aerial map](Amherst-Streets.html) · [Compare 31 views](Amherst-Views.html#frontage-shared) · [Arrive at Wildwood](output/frontages-school/arrival.png)**

Try the four streets near home. From Cherry Lane, head toward Emily Lane and look for the shared driveway between two houses. Explore Sheerman Lane and Weaver Circle, or choose **Wildwood** on the map for the school run. Steer to take over a guided ride.

Across these 66 houses, driveway overlap with the [2009 town plan](https://www.arcgis.com/home/item.html?id=8ac63f8b93674729b2c7c0a3bb53ac39) rose from 22.0% to 95.2%. This compares pavement area, counting both omissions and excess. The [aerial map](Amherst-Streets.html) has separate buttons for the old pavement, new pavement and [2025 imagery](https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery). House finishes, garage layouts and parked cars are interpretations.

The [Wildwood drive](output/frontages-school/timings.txt) averaged 53.4 fps at 1920 × 1080 on the M1 Pro. 91.0% of frames arrived within 33.33 ms. A stall while stationary lasted 834 ms. The game still needs work to sustain 30 fps.

**[Play Amherst Cherry Lane on Mac](Amherst%20Cherry%20Lane.app) · [See the driving view](output/loopfront-pond/departure.png) · [Compare 20 views](Amherst-Views.html#loopfront-drive) · [Compare the driveways](output/loopfront-study/comparison.png)**

The nine driveways around the island follow the 2009 town plan, with each driveway fitted to its garage and front walk. The [aerial overlay](Amherst-Roads.html#green) shows the game on the 2025 image. The house details and landscaping are estimates.

The [1080p test drive](output/loopfront-pond/timings.txt) reached [the south beach entrance](output/loopfront-pond/arrival.png) at an average of 44.6 fps. The window spent most of the trip out of focus. Two stalls exceeded one second, both in the background. The steady 30 fps target remains open.

**[Play the East Pleasant build on Mac](Amherst%20East%20Pleasant.app) · [Watch the 51-second drive](output/pleasant-film/pleasant.mp4) · [Compare 20 views](Amherst-Views.html#pleasant-saved) · [Check the road against the aerial](output/pleasant-study/comparison.png)**

Quit an older copy before launching this build. Both copies use the same save. At the west end of Cherry Lane, turn left for Sheerman Lane and Eastman Lane or right for Harlow Drive. The new alignment extends to Grantwood Drive.

The two 1920 × 1080 window runs averaged [48.8 fps](output/pleasant-window/timings.txt) and [64.0 fps](output/pleasant-repeat/timings.txt). Their slowest 30 updates ran at 27.0 and 43.4 updates per second. Occasional hitches remain. The movie uses a fixed simulation step and omits the HUD. [See the native driving view](output/pleasant-window/arrival.png).

**[Previous Mac build](Amherst.app) · [See the 39-second drive](output/roadbed-film/garage.mp4) · [Compare the garage](Amherst-Views.html#bed-garage) · [Compare road profiles](output/roadbed/curves.png)**

Use **WASD** to drive and **F** to get out. For the quick trip from Cherry Lane, press **G** with Puffer’s Pond selected. **T** changes the time, **Y** changes the weather and **Esc** pauses the game.

To visit the Campus Center garage, press **M**, click search, type **Garage**, press **Return** and choose **Go There**. Drive forward past the marked crossing. The blue parking sign is on the right. Choose **Guided Ride** for the [2.10-mile route from Cherry Lane](output/roadbed-map/garage-route.png). The garage is an exterior model. The rooftop and interior parking spaces are closed.

The [aerial and elevation study](output/roadbed/reference.jpg) shows why Power Plant Road runs well below Campus Center Way. The [new surfaces](output/roadbed/current.txt) soften abrupt changes in slope across the map. This work leaves the driving controls unchanged. Two 1080p tests of the 319 m garage approach averaged [76.8](output/roadbed-ride/timings.txt) and [78.3 fps](output/roadbed-repeat/timings.txt) with the HUD on. The slowest stretches of 30 frames ran at 28.4 and 28.5 fps. Other routes and weather can perform differently.

**Over and under Route 116**

[Play on Mac](Amherst.app) · [Watch the 43-second drive](output/overpass-film/hadley.mp4) · [Compare the old and new roads](Amherst-Views.html#bridge-oblique) · [See the aerials and height profiles](output/gradecurve/crossings.jpg)

Press **M**, click search, type one of the names below and press **Return**. Choose **Go There** to start near the crossing, then hold **W**. Choose **Guided Ride** to follow the road from Cherry Lane to the approach.

| Search on the map | Route from home | What to look for |
| --- | --- | --- |
| [North Hadley bridge](output/overpass-map/bridge-route.png) | 2.87 mi | Drive over the bypass on the way out of Amherst. |
| [Route 116 underpass](output/overpass-map/under-route.png) | 3.99 mi | Pass below that same bridge between the rows of piers. |
| [Rocky Hill bridge](output/overpass-map/rocky-route.png) | 3.67 mi | Cross the narrower bridge farther south. |

Press **T** to change the light or **Y** to change the weather. See the bridge in [rain](output/overpass-views/rain.png) and from below in [mist](output/overpass-views/mist.png). The movie cuts from a run on North Hadley Road to a second run on Route 116. Both clips are silent, recorded from the Mac game at a fixed 30 simulation frames per second.

**East Pleasant at Triangle**

[Open the Mac game](Amherst.app) · [Drive past Kendrick Place in 43 seconds](output/rotary-drive/rotary.mp4) · [Compare the two builds](Amherst-Views.html#triangle-north) · [Check the markings against the aerial](output/stripe-study/reference.jpg)

From Cherry Lane, press **M**, click search, type **Rotary** and press Return. **Guided Ride** follows the [2.01-mile route](output/rotary-map/triangle-route.png) to the north approach. **Go There** starts you beside the circle. Stay to the right of the planted island and follow Kendrick Park toward downtown. The five-story brick building with a silver corner is Kendrick Place. Searching **Kendrick Place** brings you out just past the circle.

The film starts on East Pleasant and continues beyond the roundabout. Use the [overhead view](Amherst-Views.html#triangle-overhead) to see how the five islands fit together. Compare the [southern approach](Amherst-Views.html#triangle-south), the [kiosk](Amherst-Views.html#triangle-kiosk) and the [storefronts](Amherst-Views.html#triangle-roof), or see the same block in [mist](output/rotary-views/mist.png) and [rain](output/rotary-views/rain.png). Building details and lane markings are reconstructions. Yield signs slow guided traffic. Drivers still need to watch for other vehicles.

**Cushman Market on Pine Street**

[Play on Mac](Amherst.app) · [Watch the 1 min 42 s drive](output/entries-film/market.mp4) · [Compare the storefront](Amherst-Views.html#village-store) · [See the aerial](output/entries-study/plan-0.jpg)

From Cherry Lane, press **M**, click the search box, type **Cushman Market** or **491 Pine**, then press Return. Choose **Guided Ride** for the [1.48 mi route from home](output/entries-finder/market-route.png) or **Go There** to start beside the market. Get out with **F** and walk around to the café terrace by the tracks. The shop is an exterior model. Try **T** for sunset or **Y** to cycle between [clear](output/entries-weather/clear.png), [cloud](output/entries-weather/cloud.png), [rain](output/entries-weather/rain.png) and [fog](output/entries-weather/fog.png).

The separate [recorded drive](output/entries-film/market.mp4) starts farther west on Pine Street. Look to the right as you pass the white crossing marks near the end. The [live window test](output/entries-window/timings.txt) on the M1 Pro averaged 71.9 fps at 1920 × 1080 with the HUD on. Five of 7,307 frames exceeded 33.33 ms, including 290 ms on the first measured frame. All [36,535 pavement samples](output/entries-window/corridor.json) along this guided route landed on the road. These results cover one trip in daylight.

[See all 12 rebuilt sites](Amherst-Views.html#village-approach) using the tabs above the image. The old houses extended into access lanes at eleven sites and came within 11 cm at the twelfth. The [installed model test](output/entries-study/player.json) found at least 37 cm between the sampled lower geometry and the modeled lane edges. Some roof details, lane widths and exterior finishes are estimates.

**Around the bend on Henry Street**

[Open the Mac game](Amherst.app) · [Watch the 1080p drive](output/cushman-film/henry.mp4) · [See the rebuilt blocks](output/cushman-study/coverage.html) · [Compare 32 street views](Amherst-Views.html#cushman-henry-roadbend) · [See the aerial](output/cushman-study/roadbend.png)

At about 55 seconds, look left. The earlier house extended into the road. The updated one follows two separate roof ridges, leaving room beside the pavement. The drive continues across Market Hill Road to Bridge Street. It uses a fixed simulation step and has no sound or HUD.

There are 715 more houses on 96 streets, including [Wildwood Lane](Amherst-Views.html#cushman-yards-wildDrive), [Emily Lane](Amherst-Views.html#cushman-lanes-emily) and [Blackberry Lane](Amherst-Views.html#cushman-lanes-berry). The shapes use public footprints and laser measurements. Most outlines date to 2011. The windows, siding, gardens and porch details are estimates. [How the map was built](ARCHITECTURE.md#henry-street-and-the-residential-districts)

With the HUD and display sync on, two 1.11 km guided drives in a 1920 × 1080 game window averaged [68.8 fps](output/cushman-window/timings.txt) and [68.3 fps](output/cushman-repeat/timings.txt) on the M1 Pro. Both totals include the screenshot and route setup at departure. One run had a 126 ms hitch in motion. The other stayed within 33.33 ms after departure. These are clear-day results on this route. The target across the game remains 30 fps at 1920 × 1080.

**What changed on the way to school and the pond**  
I rebuilt 134 houses along ten streets from mapped outlines and roof measurements. On Chestnut, look for the porch tucked beside a garage. At Henry and Pine the roof steps down over a side wing. The railroad now crosses Pine and Strong at street level and passes above State and College. The tracks and signals are scenery. No trains run and the crossing lights stay dark.

[Compare 40 views from the Mac game](Amherst-Views.html#gables-school-98) · [Henry and Pine](Amherst-Views.html#gables-north-130) · [Strong Street markings](Amherst-Views.html#gables-rail-strongA55) · [State Street bridge](Amherst-Views.html#gables-rail-stateB18) · [Map sources and checks](ARCHITECTURE.md#houses-and-rail-crossings)

**Drive from Cherry Lane to South Beach** in [Amherst.app](Amherst.app). On a new trip, press **G** for a guided drive. If you already have a different destination, press **M**, select **Puffer’s Pond** and choose **Guided Ride**. Take over with **WASD**. Press **T** for a different time of day, **Y** for weather and **F** to get out when stopped.

The previous M1 Pro build averaged [61.5 fps to the pond](output/gable-beach/departure-timing.txt) and [66.8 fps west on Pine](output/gable-final/departure-timing.txt) at 1920 × 1080 offscreen with the HUD and display sync disabled.

### Earlier route tours

[Follow the car on a map](Amherst-Pond.html#pond-0) · [Take Pine west](Amherst-Pond.html#west-6) · [Turn onto State](Amherst-Pond.html#state-2) · [Compare 26 street views](Amherst-Views.html#pine-road-hollow) · [Inspect the aerial reference](output/pine-study/aerial-review-1.jpg)

This pass changes 3.61 km of streets. The Pine and Sand Hill comparisons start after the first realignment. They show the later changes to corners, paint, front yards and farmland. The [route viewer](Amherst-Pond.html) uses stills and the recorded path from the Mac player. Choose **Look toward the house** at the start to see the front door and porch. Choose **Walk to the beach** at South Beach to see the water. Road elevations are approximate. The houses, seasonal planting and some traffic controls are interpretations. The current performance target is sustained 1920 × 1080 at 30 fps with the normal game window visible. The older performance results below apply to their individual builds.

**Take the school route** in [Amherst.app](Amherst.app). From Cherry Lane, press **M**, select **Regional Middle School** and choose **Guided Ride**. The approach runs along Chestnut Street past the houses and through the school crossing. Press **Y** for rain or fog, **T** to change the light and **F** to get out once the car stops.

[Follow the 3.68 km route](output/edge2-middle/profile.png) · [Start outside 175](output/edge2-middle/departure.png) · [See the middle school entrance](output/edge2-middle/arrival.png) · [Check the school grounds against the aerial](output/chestnut-study/school-edges.png)

[Compare 20 scenes on Chestnut](Amherst-Views.html#chestnut-yards) · [Replay the drive over the aerial](Amherst-Roads.html#high) · [See the bend](Amherst-Views.html#chestnut-bend) · [View the crossing in rain](output/edge2-yards/rain-crossing.png)

**Walk down Cherry Lane** in [Amherst.app](Amherst.app). Press **F** to get out, **C** for eye level and **WASD** to walk. The sidewalk crosses the drive by the mailbox at 175. Follow it toward Emily Lane or continue toward Weaver Circle. **T** changes the sun and **Y** cycles through the weather.

[See the sidewalk outside the house](Amherst-Valley.html#walk) · [Walk toward Weaver](Amherst-Valley.html#weaver) · [Look at the rails](Amherst-Corners.html#rails) · [Compare 18 camera views](Amherst-Views.html#edges-home) · [Check the road alignment](Amherst-Corners.html#emily)

The town’s historical pavement edges helped position four streets. Across 377 test points the median gap from the mapped center fell from 37 cm to 7 cm. The [2009 records](ARCHITECTURE.md#cherry-lane-sidewalks-and-street-alignment) and 2025 aerial show different years. The Mac game reconstructs the neighborhood, with some driveways, fixtures and building details interpreted.

**Drive through the old neighborhood** in [Amherst.app](Amherst.app). Leave the island on Cherry Lane. Take a left on Emily and a left at Sheerman for the school route, or stay on Cherry to drive past Weaver Circle. Press **T** for a different sun angle and **Y** to change the weather. To let the car do the driving, use **M**, search for **Wildwood**, press **Return** and choose **Guided Ride**.

[Compare 20 street views](Amherst-Views.html#asphalt-home) · [Replay the turn onto Emily](Amherst-Corners.html#emily) · [Follow the turn onto Sheerman](Amherst-Corners.html#sheerman) · [Check Weaver Circle against the state aerial](Amherst-Corners.html#weaver) · [See the changes to the road surface](ARCHITECTURE.md#cherry-lane-pavement-and-corners)

**Walk across East Pleasant** in [Amherst.app](Amherst.app). Press **M**, search for **Eastman crossing**, press **Return** and choose **Go There**. Press **F** and walk around the front of the car to the right sidewalk. Follow it to the yellow button. Press **X** and look across the road for the white walking figure. The countdown tells you how long you have to finish crossing.

[Compare the signal views](Amherst-Views.html#beacon-eastman) · [See the button prompt](output/beacon3-desk/button.png) · [Look at the lit lenses](output/beacon3-tour/diodes.png) · [Watch for WALK](output/beacon3-desk/cross.png)

**Take the long way to Puffer’s Pond** in [Amherst.app](Amherst.app). On Cherry Lane, press **M**, click the search box, type **North Beach** and press **Return**. Choose **Guided Ride** for the full drive or **Go There** for the Mill Street lot. Press **F** to get out and **C** for eye level. Walk through the green gate. At the sand, press **P** to save a postcard. A photo on either beach counts for the first chapter. Turn left at the sand for the path along the north shore. Keep the water on your right and follow the bank toward State Street.

For the view back across the water, search for **fishing deck** and take the path down from State Street. Keep right at the sand. Press **T** to switch the light and **Y** to change the weather. The original Puffer’s Pond stop still takes you to South Beach.

[Look around the pond](Amherst-Valley.html#beach) · [Replay the Cherry Lane turn](Amherst-Roads.html#cherry) · [Compare 22 views](Amherst-Views.html#banks-gate) · [Mill Street approach](Amherst-Roads.html#northbeach) · [Follow the trail](Amherst-Roads.html#jackson) · [Compare the inlet](Amherst-Roads.html#lookout)

**Revisit the school grounds** in [Amherst.app](Amherst.app). Press **M**, click the search box and type **track**. Press **Return** and choose **Guided Ride** to leave from Cherry Lane or **Go There** to start beside the bleachers. Press **F** to step out and **C** for an eye-level view. Walk with **WASD**, turn with **Q** and **E**, and hold **Shift** to run. **T** changes the time of day and **Y** cycles through the weather.

The old red oval follows the school drive as it did before the summer 2025 renovation. Try **tennis** for the path toward Wildwood, **ARMS baseball** for the backstop near the bus yard, **baseball** for Stan Ziomek Field on Triangle Street or **softball** for the shorter diamond on Community Field. The grounds are open for exploration. The buses are parked scenery.

[See the school grounds](Amherst-Valley.html#grounds) · [Compare 22 camera positions](Amherst-Views.html#fields-track) · [Replay the turn past the school crossing](Amherst-Roads.html#eastbend) · [Check the old oval](Amherst-Roads.html#oval) · [Find the courts](Amherst-Roads.html#courts) · [Compare the diamonds](Amherst-Roads.html#diamond) · [See the bus yard](Amherst-Roads.html#transportation)

[The 4.29 km drive to the old track](output/regional-ride/profile.png) averaged **67.8 fps at 1920 × 1080** on the M1 Pro with the HUD on. In the [recorded drive](output/regional-ride/timings.txt), 99.89% of frame intervals met the 33.33 ms budget. All [105,572 car-corner samples](output/regional-ride/corners.json) fell on the game’s asphalt. Results apply to this route and build.

**Start at home** in [Amherst.app](Amherst.app). Press **H** to look back at the house, then **F** to get out. Walk up the drive past the basketball hoop. Turn toward the porch at the bicycle. Press **C** for a first-person view. **T** switches between daylight and sunset. **Y** changes the weather.

[Tour the house](Amherst-Valley.html#home) · [Compare 11 matching game views](Amherst-Views.html#porch-home) · [Check the street against the aerial](Amherst-Roads.html#green) · [Compare the roof with laser measurements](output/porch-study/section.svg)

**Find Amherst Books** in [Amherst.app](Amherst.app). Press **M**, click the search field, type **Amherst Books** and press **Return**. Choose **GUIDED RIDE** for the trip from Cherry Lane or **GO THERE** to start in front of the shops. Press **F** when stopped to step out. The shop windows are displays. The doors do not open.

[Replay the turn onto Main over the aerial](Amherst-Roads.html#market) · [Compare the roofline](Amherst-Views.html#market-skyline) · [Street view from the bookstore](output/market-town/canopy.png)

[See downtown](Amherst-Valley.html#downtown) · [Compare 22 views of downtown](Amherst-Views.html#district-phoenix) · [Check Main Street against the aerial](output/district-study/main.png) · [See the bookshop up close](output/market-town/books.png)

[Follow the 3.96 km route](output/market-ride/profile.png) · [See the arrival with the HUD](output/market-ride/arrival.png) · [View the 1080p timing report](output/market-ride/timings.txt) · [Read the survey and test notes](ARCHITECTURE.md#amity-and-main-at-pleasant)

Other searches include **Cook’s Block**, **Marsh Block**, **Antonio’s Pizza**, **The Works**, **Central Fire Station**, **Unitarian Meetinghouse**, **The Toy Box**, **A. J. Hastings**, **Hunt Block**, **Williams Block** and **Jeffery Amherst Bookshop**. You can leave out apostrophes. This is a mixture of different years in Amherst. Hastings and the old bookshop are included for the memories.

**Visit Town Hall** in [Amherst.app](Amherst.app). Press **M**, click the search field, type **Town Hall** and press **Return**. Choose **GO THERE** for the view of the clock tower. **GUIDED RIDE** takes you from Cherry Lane via East Pleasant and Main Street. Once stopped, press **F** to step out. Walk up the steps between the railings, turn around and look across the Common. **C** switches the walking camera.

[Compare 15 views of the block](Amherst-Views.html#civic-west) · [See the plan over the aerial](output/civic-study/overlay.png) · [Visit at dusk](output/civic-grove/hour.png) · [See the approach in rain](output/civic-grove/storm.png)

[See the 4.01 km drive and its hills](output/civic-drive/profile.png) · [Arrive on Boltwood](output/civic-drive/arrival.png) · [Read the 1080p test](output/civic-drive/timings.txt)

Press **T** to change the light and **Y** to cycle through the weather. This block reflects the redesigned Common shown in the 2025 aerial. The 2015 roof survey and 2019 photographs informed the building. The façades and planting are approximate.

**Take the school drive** in [Amherst.app](Amherst.app). From Cherry Lane, press **M**, select **Wildwood Elementary** and choose **GUIDED RIDE**. Look left for North Fire Station as you approach the Eastman lights. Continue south, turn onto Strong and stop in front of the school. Steer or brake to take over. Press **F** when stopped to walk. **Y** changes the weather and **T** switches between daylight and evening.

[Compare 14 views along the way](Amherst-Views.html#avenue-strong) · [Cross Eastman on foot](output/avenues-fit/crossing.png) · [See the intersection at Strong](Amherst-Roads.html#strong) · [Look back at 175 in the rain](output/avenues-green/green-rain.png)

[Follow the 2.85 km route and its hills](output/avenues-smooth/route.png) · [See how the car turns](output/avenues-smooth/corners.png) · [Arrive at Wildwood](output/avenues-smooth/arrival.png)

In the intersection viewer, select **Show game paint**. Tan marks the walking surfaces and blue marks white road paint. The street plans and building heights draw on public data. Garden details, wall finishes, traffic timing, signs and individual trees remain estimates.

[See the house from the road](Amherst-Views.html#wood-home) · [Look back from the porch](Amherst-Views.html#wood-porch) · [Drive through the woods](Amherst-Views.html#wood-mill-state)

**Visit UMass Amherst** in [Amherst.app](Amherst.app). Press **M**, select **UMass Amherst**, then choose **GO THERE** or **GUIDED RIDE**. When stopped, press **F** to get out. Follow the path east to the library courtyard, turn right toward Old Chapel and follow the fork down to Campus Pond. **C** on foot switches to a first-person view. **T** changes the time of day and **Y** changes the weather.

[See the 4.12 km drive and its hills](output/college-trip/route.png) · [Compare the west lawn](Amherst-Views.html#college-west) · [See the clock tower](output/college-release/college-chimes.png) · [Cross the library plaza](Amherst-Views.html#college-court) · [See the pond at sunset](Amherst-Views.html#college-evening) · [Check the aerial overlay](output/college-study/overlay.png)

Follow the water south to [walk over the two bridges](Amherst-Views.html#college-bridge) and [look north from the island](output/college-release/college-island.png). The [Bromery Center](output/college-release/college-studio.png) stands beyond the water.

Old Chapel, the library and the Bromery Center have dedicated exterior models. The survey predates the glass pavilion. The ornament, paths, planting and furniture are interpretations, and other campus buildings still use simplified exteriors. There is no indoor access.

**Head north from Cherry Lane** in [Amherst.app](Amherst.app). Press **G** at the start for a guided ride to Puffer’s Pond. Look to the right on East Pleasant for the white picket fence and oak at North Cemetery. The road ends at Pine, where the sidewalk continues along the far side. [Compare the drive](Amherst-Views.html#north-pine), [look inside the grounds](Amherst-Views.html#north-field) or [compare the drives with the 2025 aerial](Amherst-Roads.html#north).

The northern route has 36 more houses fitted to state outlines and historical lidar. The [roof comparison](output/north-study/fit.json) covers geometry. Siding, doors, landscaping, driveway shapes and most of the cemetery rows are interpretations. Some road controls are inferred. This game is for exploring memories and cannot verify current road rules.

**Look inside the car** in the [daylight view](output/cabin-release/glass.png), [parked view](output/cabin-release/empty.png) and [rain view](output/cabin-release/droplets.png). The seated traveler appears behind the wheel while driving. Use **T** for daylight or evening and **Y** for fair weather, overcast skies, rain and valley fog.

**Revisit the Cherry Lane loop** in [Amherst.app](Amherst.app). Press **H** near the starting point to look at 175. Press **F** while stopped to walk up the front steps. Use **T** for daylight or sunset and **Y** for the weather. The [comparison slider](Amherst-Views.html#green-circle) has 20 pairs of views. The [2025 aerial](Amherst-Roads.html#green) lets you check the roof plans, driveway edges and wooded island against the reference.

The nine house plans and roof heights use historical surveys. Paint, window layout, landscaping, porch furniture and parked cars are interpretations. [Fit results](output/loop-study/fit.json) and [limitations](ARCHITECTURE.md#cherry-lane-loop-reconstruction) describe what the data can establish.

**Visit the waterfall** in [Amherst.app](Amherst.app). Press **M**, click the search box, type **Waterfall** and press **Return**. Choose **GO THERE** for the view from Mill Street or **GUIDED RIDE** to take the [2.64 km route from Cherry Lane](output/mill-window/route.png). Press **F** to get out, **C** for eye level and drag to look over the east railing. Press **Y** for weather and **T** for the time of day. See the [bridge before and after](Amherst-Views.html#mill-bridge), [road overlay](Amherst-Roads.html#mill), [evening](output/mill-final/mill-evening.png), [fog](output/mill-final/mill-fog.png) and [rain](output/mill-final/mill-rain.png).

**For the first postcard**, choose the original **Puffer’s Pond** stop on State Street. Go through the [gate to the right of the green sign](output/mill-final/mill-gate.png), follow the [sandy trail](output/mill-final/mill-trail.png) and press **P** at the water’s edge. The waterfall is a separate scenic stop. See [what was measured and what was estimated](ARCHITECTURE.md#mill-street-and-south-beach).

[Compare the streets and cars](Amherst-Views.html#curb-sedan) or open the [school crossing overlay](Amherst-Roads.html#high) and select **Show game paint**. In **Amherst.app**, press **M**, click the search box and type **Chestnut & Regional**. Choose the [intersection](output/curb-search/lookup.png). **GO THERE** puts you [on Chestnut facing the school drive](output/curb-search/arrival.png). **GUIDED RIDE** follows the [route from home](output/curb-search/route.png). Press **F** to get out and **C** to see the ramp from eye level. For downtown, search **North Pleasant & Kellogg**. Press **Y** until it rains.

[Walk up to the four doors at Wildwood](Amherst-Views.html#wild-doors) or [check the crossing against the aerial](Amherst-Roads.html#wild). In **Amherst.app**, press **M** and select **Wildwood Elementary**. Choose **GUIDED RIDE** for the trip from Cherry Lane or **GO THERE** to arrive beside the crosswalk. Walk behind the gym to the [swings](output/wild-final/wild-swings.png) and [timber playground](output/wild-final/wild-play.png). The reconstruction depicts the older school. [See the survey, reference photos and limits](ARCHITECTURE.md#wildwood-elementary-on-strong-street).

[Compare Hampshire Mall before and after](Amherst-Views.html#arrival). Press **M**, select **Hampshire Mall** and choose **GO THERE** to arrive on the access road. Choose **GUIDED RIDE** to take the roads there instead. **T** switches the time of day. **Y** changes the weather. Try the [Route 9 approach](output/hadley-final/approach.png), [west entrance](output/hadley-final/arcade.png) or [rainy parking lot](output/hadley-final/rain.png). These are game captures. The exteriors and parking layout combine measured shapes with interpreted details. The stores have no playable interiors.

[Compare the woodland and pond builds](Amherst-Views.html#water) or [visit South Beach](Amherst-Valley.html#pond) at sunset, midday and in the rain. The water reflects trees and clouds visible in the scene. The Mac game estimates canopy heights from historical USGS laser measurements and NOAA land cover around the pond, Cherry Lane, downtown and the schools. Individual trunks, leaf colors and smaller plants are artistic estimates.

[Compare the neighborhood builds](Amherst-Views.html#bend) or [see the streets from above](output/orchard-study/neighborhood.svg). Leave the starting loop and follow Cherry Lane toward East Pleasant Street. The rebuilt area includes parts of Emily Lane, Weaver Circle and Sheerman Lane. **G** takes you along Cherry Lane on the first guided ride. The houses use historical public records and original exterior details, so some will look different from the ones you remember.

[Open the Amherst gallery](Amherst-Valley.html) for native 1080p screenshots of Cherry Lane, the Eastman Lane landmarks, Town Hall, the schools and Puffer’s Pond. Select East Pleasant to compare four weather settings. North Pleasant shows how the roof and street surveys changed downtown. The gallery reads local files from output.

## Play on Mac

Double-click **Amherst Valley.app** in this folder to play the native version. No Unity account or editor is needed to play a local standalone build. The separate [Amherst.html](Amherst.html) prototype also runs offline in a modern WebGL browser. Double-click it to play. The two editions keep their own progress.

[Explore 28 street views with MassGIS aerials](Amherst-Roads.html) or [see the speed sign on East Pleasant](output/shore-grid/east-pleasant.png). **Show game paint** overlays the game markings. In seven Amherst views, **Compare road width** adds the game pavement in teal and the 2022 town inventory in gold. The town line ends inside the wooded island on Cherry Lane. The game follows the curve around it. The Hadley view has no Amherst width survey.

On the Mac, press **M** and search for **Eastman Lane**. Choose **Guided Ride** from Cherry Lane to approach the lights at East Pleasant. Drive with **WASD**. Hold the opposite direction to brake, then keep holding to reverse. **Space** applies the handbrake. A guided ride follows the mapped speed zones and responds to the signal cycle. In manual driving you control when you stop.

**To revisit the schools**, press **M**, select **Wildwood Elementary**, **Regional Middle School** or **Regional High School**, and choose **GO THERE**. The camera faces the entrance. Press **F** to leave the car, then **C** for eye level. Use **Y** to try rain or fog and **T** for sunset. The buildings are exterior reconstructions. The [elementary](Amherst-Roads.html#wild), [middle](Amherst-Roads.html#arms) and [high school](Amherst-Roads.html#arhs) overlays compare the roofs, paths and markings to 2025 aerial coverage. See the [school model notes](ARCHITECTURE.md#regional-school-reconstruction) for differences and limitations.

**For an easy first trip**, press **H** on Cherry Lane to look toward the house. Press **G** and enjoy the ride to State Street. In the Mac edition, press **F** after the car stops and follow the sandy path north. Press **P** near the water to keep a postcard. The next trip starts automatically. Press **J** to see the school route. To drive anywhere on your own, press **M**, search for a street or right-click to place a pin. You can also choose any of the 16 featured places and jump there.

| Mac controls | Action |
| --- | --- |
| W A S D or arrows | Drive, reverse, steer or walk |
| Space / Shift | Handbrake in the car / run on foot |
| G | Start or stop the guided ride. Steering or braking also takes over |
| F | Leave a stopped car or get back in beside it |
| X | On foot, request a crossing when the prompt appears beside a pedestrian signal |
| Drag / Q and E | Look around / turn on foot |
| H | Look toward the old house while parked near the starting point. Press again to face the road |
| M / J | Map / journal |
| C / T / V | Change driving camera / daylight or sunset / sound |
| Y | Cycle fair skies, overcast, rain and valley fog |
| P | Save a picture in Pictures/Amherst |
| R | Bring the car back to the nearest road |
| Esc / F3 | Pause and controls / frame rate |

Trips include Puffer’s Pond, Wildwood Elementary, Amherst Regional Middle School, Amherst Regional High School, Town Common, Hampshire Mall, Hadley, Atkins Reservoir, Amethyst Brook, Hawley Reservoir, Hill Reservoir, Winsor Dam and a return to Cherry Lane. Also visit Dickinson Homestead, Amherst College and UMass. Save a photo at each of the 16 stops for the journal collection. On Mac, the game saves your car position, visits and mission progress automatically. If you quit while walking, you return to the car.

In the browser prototype, press **Esc** for controls, **G** for a ride, **M** for the map, **F** to walk and **P** for photo mode. The journal and five-trip storyline are specific to the Mac project.

In the [Mac comparison viewer](Amherst-Views.html), drag the divider to compare earlier and updated game builds in 484 comparison views around Hadley, Cherry Lane, East Pleasant, the pond, downtown and the schools.

The Mac game includes mapped crossings, stop bars, yield triangles, one-way signs, signal heads and simulated traffic. Street paint and signs vary by location. The signal cycle is fictional. Neither game should be used for driving directions or to learn current traffic regulations.

The **Town Common** stop in the list is separate from the **Town Hall** search result. Searching for **North Common** or **Clock Tower** also takes you to the Town Hall entrance on Boltwood Avenue. The road layout and horizontal distances come from open map data. Both editions use full-height USGS terrain. The Mac game adds local road grades to take out short bumps and estimate bridge decks. [Explore the Cherry Lane hills](Cherry-Lane.html) to compare the original and revised elevation profiles. The artwork is a stylized reconstruction. Some buildings and roads have changed over time. See [the architecture and limitations](ARCHITECTURE.md) and [map and art credits](CREDITS.md).

## Native map sources

The [town pavement inventory](CREDITS.md) guides 263 street profiles. The [road checks](output/shore-grid/geometry.txt) include pavement widths and grade changes using the terrain under the tires. [Downtown roof measurements](src/downtown-roofs.json) constrain 23 buildings. The [landmark check](output/school-study/landmarks.json) records the remaining differences on seven important sites. Read the [measurement method and limits](ARCHITECTURE.md#downtown-roofs) before interpreting them.

## Mac test results

**Amherst Loop** · [Map and chapter tour](output/loop-tour/run.txt) · [Tire contact and road grades](output/loop-grade/run.txt) · [What changed](ARCHITECTURE.md#returning-to-cherry-lane)

Both routes used a 1920 × 1080 Metal window with the HUD and vertical sync active. The interval includes time waiting to present each frame. The original player was idle in the background. A single run cannot guarantee performance during manual driving, in other weather or in every neighborhood.

| Route | Earlier fps | Loop fps | Frames over 33.33 ms | Slowest frame |
| --- | ---: | ---: | ---: | ---: |
| [Cherry to Sheerman and back](output/return-final/comparison.txt) | 54.7 | 57.5 | 33 → 21 | 50.24 → 41.62 ms |
| [Cherry to Wildwood](output/loop-wildwood/comparison.txt) | 60.4 | 64.3 | 44 → 9 | 115.63 → 42.98 ms |

To run both routes again, use `scripts/verify-loop.sh`. The measurements take about seven minutes. The results go to new directories in `output`.

### Earlier rides

**Hadley and Puffer’s Pond** · [Start on Cherry Lane](output/clock-pond/departure.png) · [Arrive on State Street](output/clock-pond/arrival.png) · [How movement is timed](ARCHITECTURE.md#live-movement-on-the-mac)

Press **G** with Puffer’s Pond selected to take the guided ride. Both tests below used the M1 Pro with a 1920 × 1080 Metal window, HUD and vertical sync. The 30 fps target allows 33.33 ms for each frame.

| Guided ride | Elapsed | Average | Frames within budget | Longest interval |
| --- | ---: | ---: | ---: | ---: |
| [Cherry Lane to Puffer’s Pond, 2.68 km](output/clock-pond/timings.txt) | 244.2 s | 52.7 fps | 96.46% | 1,137 ms |
| [Over North Hadley Road, 321 m](output/clock-hadley/timings.txt) | 22.5 s | 81.6 fps | 99.89% | 61 ms |

Both rides stopped at their destinations. Movement now follows elapsed time with a cap after a stall. The long drive still had visible pauses. Earlier test results below refer to their respective builds.

**Cherry Lane to the middle school** · [1080p timings](output/edge2-middle/timings.txt) · [Route and elevation](output/edge2-middle/profile.png) · [Stops and pavement](output/edge2-middle/street-drive.json) · [Lighting check](output/edge2-light/pulses.txt)

The 3.68 km guided ride ran at **66.6 fps** on the M1 Pro. Of 22,191 updates with the window focused, 27 exceeded 33.33 ms. The slowest took 68.28 ms. The car stopped at the school junction and arrived beside the blue canopy. Map tests and local browser checks also ran during this drive. The [map review](ARCHITECTURE.md#road-margin-and-geometry-review) lists remaining uncertainties.

**Chestnut Street** · [Road measurements](output/edge2-street/street.json) · [East Pleasant to High Street](output/edge2-street/timings.txt) · [Stop and vehicle checks](output/edge2-street/street-drive.json) · [How the road was built](ARCHITECTURE.md#chestnut-street)

A guided 982 m run on the M1 Pro averaged **66.8 fps at 1920 × 1080** in a window with the HUD and vertical sync on. Four of 6,477 update intervals exceeded 33.33 ms. All 21,532 corner samples on and immediately beside Chestnut were over the paved surface. Interpretation of buildings, poles, signs and weather remains approximate.

**Cherry Lane sidewalks and rails** · [At home](output/railbend-ride/departure.png) · [At Wildwood](output/railbend-ride/arrival.png) · [Drive and grades](output/railbend-ride/route.png) · [Walk at sunset](output/railbend-walk/golden.png)

The [signed Mac player](output/railbend-ride/verification.txt) averaged **66.7 fps at 1920 × 1080** on the M1 Pro on the 2.854 km guided drive to Wildwood. The HUD and vertical sync were on. Of 16,932 measured intervals, 46 exceeded 33.33 ms. The [longest](output/railbend-ride/timings.txt) was 41.93 ms. This is one route. The [other checks](output/railbend-regression/run.txt) covered all 16 stops and five chapters.

[How the road positions were checked](ARCHITECTURE.md#cherry-lane-sidewalks-and-street-alignment) · [Compare other streets with the 2025 aerial](output/alignment-study/aerial-review.jpg) · [Remaining map questions](ARCHITECTURE.md#school-and-pond-route-review)

**Earlier Cherry Lane to Wildwood run with estimated corners** · [Departure](output/bitumen-ride/departure.png) · [Map](output/bitumen-ride/route.png) · [Arrival](output/bitumen-ride/arrival.png) · [Turn replay](Amherst-Corners.html#emily)

The [1080p window test](output/bitumen-ride/timings.txt) averaged **66.9 fps** with the HUD and vertical sync on. The 2.854 km drive took 253.9 timed seconds on the M1 Pro. Of 16,984 updates, 28 exceeded 33.33 ms and none were consecutive. The [car clearance test](output/bitumen-ride/branch-clearance.json) sampled the two new turns on the route. The [lighting test](output/bitumen-light/pulses.txt) covered a separate 400 m drive at reduced resolution. These measurements apply to the tested route and conditions.

**Cherry Lane to Wildwood with the new signals** · [At home](output/beacon-ride/departure.png) · [At school](output/beacon-ride/arrival.png) · [Compare the corners](output/beacon-ride/corners.png) · [Check the route profile](output/beacon-ride/route.png)

The [window run](output/beacon-ride/timings.txt) averaged **66.3 fps at 1920 × 1080** on the M1 Pro with the HUD and vertical sync on. The 2.854 km drive took 16,832 timed updates. There were 33 individual misses of the 33.33 ms target, with no consecutive misses. The [Eastman segment](output/beacon-ride/crossings.json) had none. This measures one normal-speed guided drive. The [separate lighting check](output/beacon-light/pulses.txt) sampled 400 m with manual driving controls at reduced resolution.

The [crossing tests](output/beacon3-check/run.txt) cover 108 crossings in 40 intersections across the game map. Distances come from the game’s street geometry. The pole positions and phase durations are estimates. [Read about the town records and remaining gaps](ARCHITECTURE.md#crossing-east-pleasant).

**Cherry Lane to North Beach** · [Search](output/millbank-ride/lookup.png) · [Route preview](output/millbank-ride/route.png) · [Arrival](output/millbank-ride/arrival.png) · [Map and elevation](output/millbank-ride/profile.png)

This [Mac build](output/millbank-ride/build.sha256) averaged **62.6 fps at 1920 × 1080** on the M1 Pro over the 2.785 km guided drive. The final 300 m averaged **56.2 fps**. Of 15,504 frame intervals, 107 exceeded 33.33 ms. The longest took 50 ms. None of the misses ran back to back. See the [frame timing report](output/millbank-ride/timings.txt).

[Compare the two turns onto East Pleasant](Amherst-Roads.html#cherry). The revised car path rounds the corner after a 1.37 second stop. The road locations are unchanged. All [62,012 corner samples](output/millbank-ride/corners.json) fell on the game’s asphalt. The [separate walking test](output/millbank-path/run.txt) covers both beaches, the fishing deck, a North Beach postcard and the return to the car.

**Cherry Lane to Wildwood** · [Drive with the HUD](output/porch-ride/departure.png) · [Arrival](output/porch-ride/arrival.png) · [Route and grades](output/porch-ride/route.png) · [Frame times](output/porch-ride/timings.txt)

The [Cherry Lane build](output/porch-ride/build.sha256) averaged **67.0 fps at 1920 × 1080** on the M1 Pro for 2.85 km with the HUD visible. The first 400 m averaged 57.8 fps. The slowest 30 updates together averaged 41.7 fps. Of 17,023 recorded updates, 35 exceeded 33.33 ms, all isolated. The [offscreen lighting check](output/porch-light/pulses.txt) covers the first 400 m at 960 × 540. The [test run](output/porch-regression/run.txt) visited all 16 destinations.

**Cherry Lane to Amherst Books** · [Arrival](output/market-ride/arrival.png) · [Timing report](output/market-ride/timings.txt) · [Route](output/market-ride/profile.png) · [Replay the last turn](Amherst-Roads.html#market)

The [downtown build](output/market-ride/build.sha256) averaged **69.8 fps at 1920 × 1080** on the M1 Pro, with the HUD on, over 3.96 km. Of 24,146 measured intervals, 26 exceeded 33.33 ms. No two misses were consecutive. The [downtown test](output/market-town/run.txt) checked twelve destinations, and the [gameplay test](output/market-check/run.txt) covered the original sixteen stops. Other routes and weather can perform differently.

**Cherry Lane to Puffer’s Pond** · [Start](output/grove-ride/departure.png) · [Arrival](output/grove-ride/arrival.png) · [Frame times](output/grove-ride/timings.txt)

The [earlier pond build](output/grove-ride/build.sha256) averaged **67.5 fps at 1920 × 1080** over 2.691 km on the M1 Pro with the HUD, Metal and vertical sync enabled. The slowest 30 consecutive updates averaged **38.6 fps**. Of 15,731 updates, 14 exceeded 33.33 ms. None were consecutive. The worst took 34.56 ms. This measures elapsed update intervals on one guided route while plugged in. Other routes, active traffic, weather and system load can change these results. [Compare with the saved build](output/frame-study/final-comparison.txt).

[Compare the shoulders on Sand Hill Road](Amherst-Views.html#wood-north-state) and [the forest along State Street](Amherst-Views.html#wood-mill-state). The [map-pack comparison](output/frame-study/geometry.txt) confirms the prior footprints and signs were retained. The [surface checks](output/frame-study/ground-check.txt) cover the new transitions.

The [native checks](output/grove-check/run.txt) passed all 16 destinations, the pond walk, the postcard, reentry into the car, signal and traffic checks and all existing chapters. The [lighting diagnostic](output/grove-light/pulses.txt) measured the first 400 m at a lower offscreen resolution. No one-frame luminance excursion over 2.5 out of 255 was detected in the car, road, sky or overall average. Local or later flashes remain possible. See the [route views](Amherst-Views.html#north-entry), [map checks](output/frame-study/final-map.txt) and [aerial overlay](Amherst-Roads.html#north).

### Earlier benchmarks

The [earlier North Amherst drive to Puffer’s Pond](output/north-ride/run.txt) covered 2.69 km with the HUD visible in a native 1920 × 1080 Metal window on the M1 Pro. It averaged **38.3 fps**. **72.53%** of frames met the 33.33 ms budget. The slowest sequence of 30 frames averaged 24.8 fps approaching Pine and the longest individual frame took 150 ms. The goal of a steady 30 fps remains open. [Frame times](output/north-ride/timings.txt) · [Measurement notes](output/north-study/measurement.txt).

The previous Cherry Lane build’s [two drives](output/loop-study/trips.txt) from Cherry Lane to State Street at Puffer’s Pond averaged **62.6 and 62.9 fps at 1920 × 1080** on the M1 Pro, with the HUD visible. The slowest frame lasted 228 ms. Both drives had occasional pauses on the pond approach. See the [first run](output/green-window/timings.txt), [repeat](output/green-repeat/timings.txt) and [departure view](output/green-window/departure.png).

The earlier Cherry Lane [player checks](output/green-verified/run.txt) passed for all 16 destinations, the pond walk, a photo, vehicle re-entry, the traffic signal sequence and all chapters. The [lighting check](output/green-light/pulses.txt) found no isolated brightness pulse above its threshold during a separate 400 m test. That diagnostic uses smaller offscreen frames.

The [Cherry Lane to Mill Street drive](output/mill-window/timings.txt) averaged 65.5 fps across 14,391 frames on the M1 Pro, with the HUD visible at 1920 × 1080. Three frames took longer than 33.33 ms. See the [arrival](output/mill-window/arrival.png), [mission checks](output/mill-verified/run.txt) and [street and river checks](output/mill-final/map.txt). The separate [brightness test](output/mill-light/analysis.txt) sampled an ordinary throttle and steering run for 400 m from home. It found no single-frame spikes above 2.5 brightness levels out of 255 in the frame mean, the car sample or the road sample. This test covers one route and does not rule out local flicker elsewhere.

The earlier [Cherry Lane to Wildwood run](output/curb-school-window/timings.txt) averaged 69.2 fps at 1920 × 1080 with the HUD visible. Five of the 14,777 frame intervals exceeded 33.33 ms. The longest took 45.93 ms. The [street search test](output/curb-search/run.txt) selected the local Chestnut Street from home and checked the school and downtown intersection arrivals.

The [street and traffic build](output/curb-release/run.txt) has six new vehicle models across 1,714 parking positions. The [858 m Hadley drive](output/curb-window/timings.txt) averaged 98.2 fps at 1920 × 1080 with the HUD visible. All 9,404 measured frames took less than 33.33 ms. The [16-stop test on the latest build](output/curb-verified/run.txt) passed and the [400 m light check](output/curb-light/results.txt) detected no isolated spikes above its threshold. The [full map checks](output/curb-final/map.txt) and [street notes](ARCHITECTURE.md#street-corners-and-traffic) describe the remaining gaps.

The [earlier Cherry Lane to Wildwood trip](output/wild-window/run.txt) took 213.4 seconds of measured driving on the M1 Pro in a 1920 × 1080 Metal window with the HUD on. It averaged [68.8 fps](output/wild-window/timings.txt). Three of 14,680 frames exceeded 33.33 ms. The slowest 30-frame stretch averaged 42.8 fps. [Departure](output/wild-window/departure.png) and [arrival](output/wild-window/arrival.png) are unedited frames outside the timed section.

The [same build](output/wild-grid/run.txt) passed the 16 destinations, walk, postcard, car return, signal and chapter checks. A separate [lighting test](output/wild-light/report.txt) found no isolated brightness spikes over 2.5 of 255 in the frame, road or car averages on the first 400 m from Cherry Lane. This short test cannot establish lighting stability throughout the map.

On the [858 m Russell Street run](output/hadley-window/run.txt), the Mac player used Metal, a 1920 × 1080 window, the visible HUD and display synchronization. It averaged [78.9 fps over 95.6 seconds](output/hadley-window/timings.txt) on this M1 Pro. The longest of 7,546 recorded intervals was 33.31 ms. These figures describe this one guided ride through Hadley. [The separate stop test](output/hadley-final/run.txt) placed the car centre 3.05 m before the [eastbound stop bar](output/hadley-final/signal.png) on red and checked that it crossed on green. The signal timings are simulated.

The [packed map checks](output/hadley-verification/map.txt) cover destination connections, Cherry Lane widths, grade, roof heights and the Hadley junction. [Architecture and sources](ARCHITECTURE.md#hampshire-mall-and-the-route-9-entrance) explain where estimates remain.

The [same build](output/hadley-grid/run.txt) passed the accelerated offscreen check at all 16 destinations, the school visits, the pond walk, postcard, vehicle re-entry and Eastman signal checks. The [separate steering test](output/hadley-light/run.txt) sampled brightness over the first 400 m from Cherry Lane. It detected [no isolated upward spikes above 2.5 out of 255](output/hadley-light/test.txt) in mean, car or road brightness. This test does not cover every route, weather setting or kind of flicker.

The [earlier windowed ride](output/window-pond/run.txt) ran from [Cherry Lane](output/window-pond/departure.png) to [State Street](output/window-pond/arrival.png) on the M1 Pro at 1920 × 1080 with the HUD visible and vertical sync on. In [228.8 seconds](output/window-pond/timings.txt) the player averaged **65.5 updates per second**. The slowest 30 consecutive updates took 787.72 ms, equivalent to 38.1 per second. Twelve of 14,982 updates exceeded 33.33 ms, with a maximum of 41.81 ms and no consecutive misses. The diagnostic used the guided ride with manual input, sound and saves disabled. Results apply to this route and lighting only.

The [offscreen regression](output/shore-grid/run.txt) also passed all 16 stops, the school visits, red and green signals, the beach walk, postcard and car re-entry. After that run, one estimated tree was removed from the arrival camera’s sightline. See the [shoreline timings](ARCHITECTURE.md#shoreline-and-woodland-measurements) and the [arrival comparison](Amherst-Views.html#state-street).

The [previous neighborhood build](output/lane-stream/run.txt) passed the 16 destinations, the pond visit and the Eastman signal stop and release. The [full ride to Puffer’s Pond](output/lane-stream/timings.txt) averaged 74.0 player updates per second on the M1 Pro. During the 228.8-second drive, 37 of 16,933 updates took longer than 33.33 ms. The [timing comparison](ARCHITECTURE.md#driving-home-to-the-pond) covers the change to background loading. The test rendered offscreen at 1920 × 1080 with the HUD hidden. The later windowed test above measures the ride with the HUD on.

The [previous Mac player check](output/homeward/run.txt) passed all 16 destinations, the pond walk, the postcard, car re-entry and the Eastman signal stop and release. On the M1 Pro, [two school drives](output/homeward-art/rides.json) took 232.2 seconds in total at normal game speed. Of 20,577 player updates at 1920 × 1080, 10 exceeded 33.33 ms. The largest was 128.33 ms immediately after the test saved a screenshot. This test rendered offscreen with the HUD hidden. See [timing details](ARCHITECTURE.md#frame-timing-on-the-m1-pro).

The [first school build](output/schooldays/run.txt) passed the 16 destinations, pond walk, postcard and signal checks. Its [M1 Pro drive](output/schooldays/timings.txt) averaged 75.0 player updates per second at 1920 × 1080 over 228.8 s. Of 17,172 intervals, 31 exceeded 33.33 ms. This offscreen test hid the HUD and preceded the final campus paving adjustments. The [lighting check](output/schooldays-light/test.txt) detected no isolated peaks over 2.5 out of 255 in the sampled 400 m. Neither test proves stable performance across all views. Use **F3** during play for the live rate and resolution.

## Developer notes

Use the editor version in [ProjectVersion.txt](Unity/ProjectSettings/ProjectVersion.txt) with the macOS player. Unity source and ready-to-load data are in [Unity](Unity). Run these commands from the game directory with the project closed in the editor.

```sh
scripts/unity.sh prepare
scripts/unity.sh build
scripts/unity.sh quiet
```

If you installed elsewhere, set UNITY_EDITOR to the executable inside the editor app. The first command initializes the scene, materials, input, icon and HDRP settings. The second builds Amherst.app next to this file. The third tests all destinations offscreen at 1920 × 1080 and writes scenery captures to output/survey. A small blank window may appear. The optional visible command `scripts/unity.sh check` captures the HUD, map and journal in output/unity, with rapid transitions between sites. To run the full Mac verification with a new output folder, use `scripts/verify-native.sh`. It runs map checks, a build and signature check, art views, the real-time trip and a manual-steering lighting sample. The automated test bypasses player saves and accelerates part of the journey after timing ordinary driving. Pass -realtimeRide for the full trip at driving speed. The offscreen log is in .cache/survey-player.log. The visible test writes .cache/player.log.

To edit the browser version or regenerate shared game data, use Node 22 and run `npm ci`. The packed data is already present. Rebuilding the original map from raw Overpass extracts is optional and requires the source files named in scripts/map.py and Python with Shapely. The project includes src/map.json and the processed survey.bin, cover.bin and cover.json files in native/data. To reprocess the Hampshire County source, run `uv run --with rasterio --with numpy scripts/cover.py` before the map bake. This downloads about 103 MiB if uncached. The optional `python3 scripts/usgs.py` refreshes the 6 m terrain from USGS using NumPy and tifffile. Rebuild the native data pack after refreshing it. The earlier src/elevation.json file supplies the comparison curve for `node scripts/profile.mjs`.

| Command | Result |
| --- | --- |
| `node scripts/check-chestnut.mjs` | Check paint, pavement, utility poles, sidewalks, grades and parked cars from the native pack |
| `scripts/verify-window.sh test-street -chestnutDrive` | Run the full street at 1080p, starting just north of the East Pleasant split |
| `scripts/verify-window.sh test-middle -middleDrive` | Measure the ride from Cherry Lane to the regional middle school |
| `node scripts/check-chestnut.mjs test-street --player` | Verify the recorded trace against the installed Mac data. Substitute test-middle for the other trip |
| `scripts/unity.sh quiet -chestnutTour` | Capture the fixed cameras, including rain and fog |
| `npm run build` | Package the browser game, fonts, map and engine in one file |
| `npm run dev` | Serve the prototype on localhost port 5188 |
| `scripts/unity.sh quiet -greenTour` | Capture the starting loop and all nine house exteriors in 28 views, including sunset, rain and fog |
| `node scripts/check-loop.mjs` | Check roof records, collision bounds, car positions and driveway overlap at the road |
| `scripts/unity.sh quiet -curbTour` | Visit North Pleasant, the school crossing and the mall. Check walking height, braking, glass and rain |
| `node scripts/walk-fit.mjs` | Measure where the recorded town plow routes fall on generated street sidewalks |
| `scripts/verify-window.sh town-hall-check -hallDrive` | Measure the native 1080p ride to Boltwood and check the direction of travel |
| `node scripts/check-district.mjs --overlay` | Check the packed storefronts, signs, parking and tree wells and refresh four aerial comparisons |
| `node scripts/check-common.mjs --overlay` | Check both Town Hall meshes and the surrounding block and refresh the aerial comparison |
| `scripts/verify-window.sh college-ride-check -collegeDrive` | Measure the native 1080p guided ride from Cherry Lane to UMass with a new output name |
| `scripts/verify-window.sh wildwood-check -wildwoodDrive` | Measure a continuous native 1080p guided trip from Cherry Lane to the school |
| `scripts/unity.sh quiet -wildwoodTour` | Capture the Strong Street turn, crossing, four doors, gym, grounds, rain and fog |
| `scripts/verify-window.sh route9-check -hadleyDrive` | Test the Route 9 approach in a native 1080p window. Use a fresh output name for each run |
| `scripts/unity.sh quiet -hadleyTour` | Check the mall, entrance and red-light stop in offscreen captures |
| `node scripts/check-road-continuity.mjs Amherst.app/Contents/Resources/Data/StreamingAssets/Amherst` | Probe every drivable centerline and both sides at half-metre intervals. Pass the matching RoadRules.json as the next argument for an older build |
| `npm run check:map` | Check all packed tiles, destination connections, the hiker and the local scenery meshes |
| `npm run bake:unity` | Regenerate the shared map pack, terrain, trees, signs, atlas, houses, school details, beach and hiker before a Unity build |
| `node scripts/road-grades.mjs && node scripts/architecture.mjs && node scripts/skyline.mjs && node scripts/cherry.mjs` | Refresh local grades and street scenes from the unmodified native pack |
| `scripts/verify-fields.sh regional-repeat --drive` | Check the five new school destinations, walk the lap and the court gates, render 42 views, then drive from Cherry Lane in a native 1080p window. Choose an unused prefix for each run |
| `node scripts/fields.mjs` | Regenerate the athletic surfaces, equipment, parked buses and east approach after grading |
| `node scripts/field-reference.mjs` | Compare the school grounds and the drive with the spring 2025 orthophoto |
| `node scripts/school-trace.mjs regional-ride` | Refresh the interactive school replay from the measured native ride. Use a verified ride folder with its corner checks |
| `scripts/verify-schools.sh` | Check the map, build the Mac player, measure the two live school drives and run the accelerated 16-stop test with separate captures |
| `scripts/unity.sh quiet -schoolTour` | Capture just the approaches and signs from car and walking views |
| `scripts/unity.sh quiet -neighborhoodTour` | Check 13 camera positions across the four streets and render an afternoon shower |
| `node scripts/neighborhood-map.mjs` | Draw the house plans, contours and street positions from the installed project data |
| `scripts/verify-window.sh` | Replay the full drive with the HUD visible in a 1080p Mac window |
| `scripts/unity.sh quiet -artTour` | Capture weather, downtown and school views under output/survey |
| `python3 scripts/weather-art.py` | Restore the CC0 weather skies and architectural materials |
| `python3 scripts/art.py` | Re-fetch and verify the three CC0 files if they need replacing |
| `python3 scripts/source-art.py && node scripts/models.mjs && node scripts/detail.mjs` | Restore the optional source art cache, convert the car and plants and repack the pavement detail |

The town record subset is already in src/town-records.json. Use `python3 scripts/town-records.py` to restore it from the local cache or Town of Amherst GIS. To recalculate the road width and curbs, run `node scripts/road-grades.mjs && node scripts/architecture.mjs && node scripts/skyline.mjs && node scripts/cherry.mjs` before regenerating the road artwork. For just the native road artwork run `node --max-old-space-size=3000 scripts/roads.mjs`, then `npm run check:map` and rebuild the Mac app. To update source data, `scripts/road-survey.py` needs the matching raw roads extract. `node scripts/town-speeds.mjs` reads public Amherst GIS. `node scripts/road-reference.mjs` caches the MassGIS aerials and MassDOT signal comparison data and refreshes the gallery references. Run `node scripts/cherry-overlay.mjs` to refresh all seven comparison bands. The neighborhood comparison uses the orchard-before and loaded-homes folders. The road comparison includes townroof and townroof-art captures. Earlier comparisons use valleyroads-art, homecoming-art and stillwater. New verification runs use distinct names so earlier captures stay available.

The last three commands in the table use the network. All converted game assets are included in the project. To change a single model, run its generator alone, then rebuild the app. For instance, `node scripts/cherry.mjs` updates just the Cherry Lane model.
