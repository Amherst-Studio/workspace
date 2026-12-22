# Amherst game storage

[Browse the December 14 archive](.asset-storage/INDEX.md) · 17 releases · 43 cached previews · 207 capture folders

[Open Amherst-Assets](Amherst-Assets/) in this project to reach the game archive on the SanDisk. The folder links to `/Volumes/2TB_SFP/Amherst-Studio`. No second Unity project is needed to use the archive.

## Playing and building

The live Unity project, source, tools, current game, active local assets and user saves stay on the Mac. Keep new build output in a fresh local app path. Avoid using an archived app link as a build destination. A write through a link will change the archive.

Older releases and preview builds can appear at their original paths as links. They need `2TB_SFP` connected to open. If those links are unavailable, check the drive name and mount before accessing the archived build. The separate `MB_Backup` volume is outside this project.

## What goes where

| Location | Contents |
|---|---|
| [Build-Archive](Amherst-Assets/Build-Archive/) | Older packaged Mac applications. Releases and cached previews are separate. |
| [Historical-Captures](Amherst-Assets/Historical-Captures/) | Archive space for inactive render and test sessions. |
| [Model-Sources](Amherst-Assets/Model-Sources/) | Storage for original high-resolution source models and their licenses. |
| [Texture-Library](Amherst-Assets/Texture-Library/) | Storage for texture masters and licenses. |
| [Geographic-Data](Amherst-Assets/Geographic-Data/) | Storage for raw source data and provenance. |
| [Manifests](Amherst-Assets/Manifests/) | Per-item SHA-256 checksums and original paths. [Local copies](.asset-storage/) are kept alongside this file. |

Use the external folders for storage and keep actively imported assets and runtime data local. The December 14 test measured 34 MB/s sequential reads and 37 MB/s writes over the current 480 Mb/s connection. This is a measurement of the connected setup.

## Inspecting past work

Run `python3 -IB .asset-storage/status.py` from this folder to list archived paths and see which ones are connected. It makes no changes. Use `--verify` to read all archived files and compare SHA-256 hashes. This takes time over USB.

To use an archived build without the drive, copy its actual application bundle from Build-Archive to a fresh local folder and verify the local copy with `codesign --verify --deep --strict`. Avoid copying the project link itself. An archived item has one stored copy on the external drive. Links and checksum manifests are not additional copies.

## December 15 Wildwood

Another 21 historical capture folders (manifests captures-207 through captures-227, 4.19 GiB) and the five inactive signed trials WildwoodStudy, WildwoodLoop, WildwoodStep, WildwoodRim and WildwoodWest (builds-060 through builds-064, 3.98 GiB) were copied to the same drive. SHA-256 comparison of every file and signature verification of the trial apps preceded the local link swaps. These are logical sizes. The original project paths now require the connected drive for these items. The December 14 index remains historical.

Amherst Wildwood.app, Amherst Grove.app, the current project, release source snapshots and new native evidence remain on the Mac. The latest link check counted 293 connected items. Use the local status tool above for current connectivity.

## December 15 Strong Street

The [Strong Street raw-frame archive](Amherst-Assets/Historical-Captures/Strong-20261215/) contains 6,282 old JPEG frames (3.85 GiB) from 11 earlier tests. These are the frame directories within wildwood-final-film, field-final-route, cast-film, homeward-final-film, park-final-film, grove-final-film, pavement-film, drive-final-east, east-final-east, afterhours-film and daybreak-film. The original frame paths are symbolic links. The videos, logs, screenshots, current captures, active game data and playable builds stayed in place.

The per-frame SHA-256 manifests are stored beside the archived directories and separately in `.asset-storage/strong-frames-*.json`. Each lists original and external paths. The older numbered-item status script does not cover this set. To restore a set, copy the manifest's external directory into a fresh local directory, verify every file against its recorded hash, then use that local directory for re-encoding. Retain the verified external copy.

## December 15 · Whitney intermediate captures and builds

The signed release `Amherst Whitney.app`, the older Strong release, the two source snapshots, all `whitney-before` controls, all `whitney-verified` recordings and the comparison panels remain local. The superseded trial, pre-rail build and ground-only probe are archived under [Whitney previews](Amherst-Assets/Build-Archive/Previews/Whitney-20261215/). Fifteen intermediate capture directories under [Whitney diagnostic captures](Amherst-Assets/Historical-Captures/Whitney-20261215/) include the first trial and the superseded output named `whitney-final-*`. Each original path is now a link to the external drive. Use `whitney-verified-*` for the actual release.

Each item has a local manifest under `.asset-storage/whitney-preview-00.json` through `whitney-preview-17.json` and another beside its external copy. The manifests include original path, external path, byte count, SHA-256 and file mode. The archive check compared every file with the original and rechecked each app signature before replacing the local intermediate copy with a link.

## Junction storage pass on December 15

The [Junction test frame archive](Amherst-Assets/Historical-Captures/Junction-20261215/) holds six inactive JPEG sequences from Court, Grove, Ramp and Strong. The videos stay local. Each original frame directory links to its verified copy, with a local manifest under `.asset-storage/junction-frames-*.json`.

The [Junction preview](Amherst-Assets/Build-Archive/Previews/Junction-20261215/) and [four superseded intermediate packs](Amherst-Assets/Build-Archive/Previews/Junction-Intermediates-20261215/) have matching manifests numbered `junction-preview-00` to `04`. The [three Ramp previews](Amherst-Assets/Build-Archive/Previews/Ramp-20261215/) and [two intermediate packs](Amherst-Assets/Build-Archive/Previews/Ramp-Intermediates-20261215/) use `ramp-preview-00` to `04`. Those ten transfers compared sizes, modes and SHA-256 hashes. Each app signature was also verified at both paths. Keep the external drive attached when inspecting any of these older copies. Amherst Junction and the signed Whitney release remain local.

## Hearth storage pass on December 15

The external archive holds [five Cedar and Main previews](Amherst-Assets/Build-Archive/Previews/Hearth-20261215/), [six early Maple previews](Amherst-Assets/Build-Archive/Previews/Hearth-Maple-20261215/) and [two superseded Hearth test builds](Amherst-Assets/Build-Archive/Previews/Hearth-Tests-20261215/). Both Hearth test builds contain known traversal issues. Use the current local release for play.

Each original path links to its archived copy. The thirteen matching manifests under `.asset-storage/hearth-*.json` and beside the external copies record each original path, destination, file hash, length and mode. File comparisons and signature verification preceded local replacement. Source files alongside old preview apps, releases, active game data and saves stayed in place.

## Ridgewalk storage pass on December 15

Local build space fell below 1 GiB. The [six historical Maple previews](Amherst-Assets/Build-Archive/Previews/Ridgeline-20261215/) were passes 12, 13, 15, 18, 19 and 21. [RidgeTrial and RidgeStair](Amherst-Assets/Build-Archive/Previews/Ridge-Trials-20261215/) were superseded tests with stair defects. These eight preview apps now live on the external drive. The signed Ridgewalk release, historical Hearth control and active Unity inputs remain local.

The [capture archive](Amherst-Assets/Historical-Captures/Ridgeline-20261215/) holds the first two trial packs and six earlier raw JPEG sequences for the Whitney and Junction drives and the Whitney, Junction, Hearth and Westgate walks. The playable MP4s remain local. All sixteen original paths are links. Keep the drive mounted to access these specific historical inputs.

Local and external copies of the manifests match. See `.asset-storage/ridgeline-preview-*.json`, `.asset-storage/ridgeline-history-*.json` and `.asset-storage/ridge-trial-*.json`. Each records the original, external target, SHA-256, size and mode for every file. The move verified 3,473 files and all application signatures before releasing local space. Physical space recovered differs from the logical size because some APFS blocks were shared.

## Eastbank and Porchlight · 2026-12-15

The [Eastbank preview archive](Amherst-Assets/Build-Archive/Previews/Eastbank-20261215/) holds five replaced Maple previews, passes 11, 23, 24, 25 and 26. The [Porchlight preview archive](Amherst-Assets/Build-Archive/Previews/Porchlight-20261215/) holds passes 30 and 32. The [Eastbank capture archive](Amherst-Assets/Historical-Captures/Eastbank-20261215/) contains three earlier Ridgewalk map packs, the isolated replay image and the intermediate 511-frame walk sequence. The signed releases and final walks remain local.

All twelve original paths are links to verified copies on 2TB_SFP. Local manifests are in `.asset-storage/eastbank-history-*.json` and `.asset-storage/porchlight-history-*.json` with matching copies on the external drive. The archive check compared SHA-256, size and permissions on 1,488 files and verified all seven app signatures. The links require the drive to be mounted to open these archived items. The archives exclude active source inputs and saves.

## Streetside storage on December 15

The [first group](Amherst-Assets/Build-Archive/Previews/Stroll-20261215/) contains the inactive SchoolyardTrial and EastbankTrial app bundles. The [second group](Amherst-Assets/Build-Archive/Previews/Stroll-B-20261215/) contains SchoolyardEdge and SchoolyardLawn. The four trial builds total 3.19 GiB of logical file data. The active app, full releases, source, imported data and saves stayed local.

The original trial paths now link to the external copies and need 2TB_SFP mounted. Each of 540 files passed SHA-256, length and permission comparisons. All four signatures passed before and after the move. The manifests run from `.asset-storage/stroll-history-00.json` to `.asset-storage/stroll-history-03.json`, with matching copies beside the archived apps.

## Bend storage on December 15

Two superseded test players, Amherst Stroll and arcade/prior2, now live in the [Bend preview archive](Amherst-Assets/Build-Archive/Previews/Bend-20261215/). Four early character test folders, cast-first, cast-window, cast-verified and grove-final-cast, moved to the [Bend capture archive](Amherst-Assets/Historical-Captures/Bend-Cast-20261215/). The six original paths link to the external copies and need 2TB_SFP mounted. Bend, Streetside, the active game assets and saves stayed local.

The transfers cover 532 files and 2.20 GiB of logical data. SHA-256, size and permissions matched, and both app signatures passed before and after the move. See the local manifests from [.asset-storage/bend-history-00.json](.asset-storage/bend-history-00.json) through [.asset-storage/bend-history-05.json](.asset-storage/bend-history-05.json) and the copies beside the archives. Shared APFS blocks mean the amount of space recovered can differ from the total file size.

## Gables storage on December 15

Two old candidate.app bundles from Maple passes 27 and 28 now have distinct names in the [preview archive](Amherst-Assets/Build-Archive/Previews/Gables-20261215/). Their original paths are links that require 2TB_SFP. All 270 files passed length, mode and SHA-256 checks and both app signatures passed. The logical total was 1.59 GiB. The transfer records are [pass 27](.asset-storage/gables-history-00.json) and [pass 28](.asset-storage/gables-history-01.json). The local Gables game, saved progress and project inputs are independent of these previews.

## Hawthorn and Linden on December 15

Two superseded Orchard previews and the earlier Cedar and Afterhours frontage trials are in the [Hawthorn preview archive](Amherst-Assets/Build-Archive/Previews/Hawthorn-20261215/). The 498 files total 2.14 GiB before APFS sharing. Original paths link to the verified copies. All four bundles passed strict code signature verification. Compare the transfer manifests from [00](.asset-storage/hawthorn-history-00.json) through [03](.asset-storage/hawthorn-history-03.json).

Fifteen older groups of game screenshots and logs are in the [historical capture archive](Amherst-Assets/Historical-Captures/Hawthorn-Views-20261215/). These include the original singular `gable-` camera studies. They are separate from the new `gables-`, `hawthorn-` and `linden-` evidence. The 513 files total 1.58 GiB. Size, permissions and SHA-256 were checked before switching to links and again through each new link. Manifests from [00](.asset-storage/hawthorn-shots-00.json) through [14](.asset-storage/hawthorn-shots-14.json) map each original path to its copy.

The earlier previews and captures now require 2TB_SFP. Gables, Hawthorn, Linden and LindenPond remain on the internal disk with their source versions. None of these transfers changes the shared save.

## Brookside on December 15

The [Brook capture archive](Amherst-Assets/Historical-Captures/Brook-Views-20261215/) on 2TB_SFP holds 28 earlier game-only output folders, 756 files and 2,188,124,608 logical bytes. The original paths are links and now need that drive. The 28 local manifests in `.asset-storage/brook-shots-00.json` through `brook-shots-27.json` preserve the destinations, size, SHA-256 digest and mode for each file. The move excluded active data, projects, playable apps, user saves and personal backups.

LindenBrook and LindenBrookside are internal. Each new signed bundle has 10 independent APFS copies of identical LindenPond data files, 794,783,458 logical bytes per bundle. These are copy-on-write files. Neither game depends on a link to the earlier app. The releases and their source snapshots remain separate.

## Release builds on December 16

Thirty-three older signed releases, from the first `Amherst.app` through `Amherst Linden.app`, are now in [Build-Archive/Releases](Amherst-Assets/Build-Archive/Releases/). Each original path at the project root links to its archived copy and needs 2TB_SFP mounted. LindenPond, LindenBrook and LindenBrookside, the three newest releases, remain local.

Every file's SHA-256, size and permissions matched between the local and archived copies, and every app signature passed at both paths before the local copy was replaced. Each copy was forced to the drive's media before verification. The manifests are `.asset-storage/builds-065.json` through `builds-097.json`, with matching copies in Amherst-Assets/Manifests, so `status.py` lists them with the earlier numbered items. The logical total was about 26 GiB. The Mac recovered about 7 GiB because the releases shared APFS blocks.

## Render and cache folders on December 16

1,226 inactive folders from `output/` and `.cache/` (about 53 GiB of logical data) are in [Historical-Captures/Bulk-20261216](Amherst-Assets/Historical-Captures/Bulk-20261216/), under `output/` and `cache/`. Each original path is a relative link to its copy and needs 2TB_SFP mounted. Folders referenced by the Linden, Brook, Gables and Hawthorn field scripts, folders named for that work, folders changed after 10:00 on December 15 and folders that contain links remain local.

Every file's size, permissions and SHA-256 matched before each local folder was replaced. Each copy was forced to the drive's media first. The manifests are `.asset-storage/bulk-20261216-0001.json` through `bulk-20261216-1226.json`, with matching copies in Amherst-Assets/Manifests. Each records the original path, the external path and every file's size, SHA-256 and mode. To restore a folder, copy its external directory to a fresh local path and check it against its manifest. The Mac recovered about 35 GiB.

## Source snapshots on December 16

Four older source snapshots are archived with the render and cache folders under `Historical-Captures/Bulk-20261216/source-versions/`: `bend-release-01`, `court-drive-candidate-01`, `court-drive-release-01` and `courtyard-candidate-01`. Their manifests are `bulk-20261216-1227.json` through `1230.json`. Each path in `.source-versions` is a link that needs 2TB_SFP mounted. `scripts/source-snapshot.py verify` and `compare` refuse linked paths, so check these four against their bulk manifests instead. The remaining snapshots are local. The drive disconnected during the next copy, and that local snapshot passed `source-snapshot.py verify` afterwards.
