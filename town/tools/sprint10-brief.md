# Sprint 10 builders: shared rules
W = /Users/adityapatel/Documents/GitHub/gta-amherst/_worktrees. Read W/tools/sprint9-brief.md first: all its rules hold (own lab only, everything through lab.sh, no git, no downloads, off switch per feature, no per-frame allocation, probe with PASS/FAIL numbers, look at your own pictures). Changes for this sprint:
- Base: `lab.sh new <lab>` now copies Sprint 9b (new people, grass, no crash pause). Your lab is a clone; W/detail-pass stays untouched.
- One Unity build and one test game run at a time for the whole machine, shared with the other builders. So think and read first, batch your changes, compile-check often (`lab.sh check`, 25 s), build rarely (aim for at most 8 builds). Memory is tight: never start anything outside lab.sh.
- The game pauses tests only while the owner is really playing.
- File owners. DRIVING (lab s10drive, prefix Drive10): Handling.cs, Drivetrain.cs, new Drive10*.cs. PEOPLE HIT BY CARS (lab s10rag, prefix Rag10): Townsfolk.cs, Folk9.cs, new Rag10*.cs. MOVEMENT (lab s10move, prefix Move10): Homecoming.cs, Folk9Player.cs, new Move10*.cs. Shared files (PlayCheck.cs, Crash8*.cs, SolidWorld.cs): one-line hooks only, listed in your report.
- Feel comes first: the owner plays with keyboard. What they complained about: "canned" walking, no visible run, car collisions, no ragdoll, crash pause that felt like a stutter (never touch timeScale).
- Hand back in stages. After your first working stage, stop building new things until it passes, then go on. Hand back when all stages pass or after about 8 builds, whichever is first, with the honest state.
- Frame budget: GPU about 15 of 16.7 ms, CPU about 9 to 11 ms. Your feature may add at most 0.3 ms average CPU, 2 ms worst.

## Added 17:50: a code change no longer needs a Unity build
- `tools/swap.sh <lab>` compiles your C# and puts it into your finished player in 15 to 40 seconds (checked: same trimmed code size as a real build, crash test passes). Use it for EVERY change that is only .cs files or files under Assets/StreamingAssets. If your lab has no player yet it starts from the Sprint 9b player.
- It refuses, and lists the files, when a shader, texture, Resources file, scene or setting is newer than your last real build. Then run `lab.sh build` once and go back to swapping. So put all non-code changes into as few builds as you can.
- Then `lab.sh run` or `shots` as before. A Unity build and a test game no longer run side by side: together they filled the 16 GB of memory and made everything ten times slower. Keep test runs short: run only the part of your probe you are working on (an -only argument), and the whole probe once at the end.
- Frame times measured while other builders work are worthless (the Mac is swapping). Judge cost by your own stopwatch numbers inside the feature, not by frame time. The lead measures speed on a quiet machine.

## Next jobs once a builder slot is free (lead's list, from the 18:50 pictures)
- Parking lots at Hampshire Mall, Mountain Farms and Route 9: rows of bay stripes, planted islands with kerbs, light poles, cart returns, more parked cars, patched asphalt. They are the emptiest places in the game now.
- Broad campus paths and plazas: kerbs, joints, benches, bollards; soften the lobed path edges.
- Whitmore's grass bank shows a dark stepped patch at the wall foot (um-whitmore view).

## Added 20:40, Sprint 10 is released; next faults from the director (pictures in labs/s10all/out/director10)
- New labs start from the released code. First swap: SWAP_BASE="$W/labs/s10all/Amherst Bridges.app" tools/swap.sh <lab> (older players lack new shaders and clips).
- UMass ground: paving draped over grass banks (um-union-walk, um-library, um-pond), washed-out lawns, repeated tufts. Not started.
- Rear walls (mall-walk). Not started.
- Frozen air pose in jump and vault (labs/s10move/out/strips2). Not started.

## Added 22:00: keep scripts to yourself
Two builders used the same file name in the shared scratchpad and one ran the other's script. Put your scripts in your own lab folder (labs/<lab>/tools/), never in the shared scratchpad.

Added 23:50, owner's order: HAND-MADE BUILDINGS ARE NEVER REPLACED, covered or hidden. Read "Hand-made buildings are never replaced" at the end of geo/GEO.md first. Do not edit fabric.bin or geo/engine/pack.py.
