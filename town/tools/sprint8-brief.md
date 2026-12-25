# Sprint 8 builders: shared rules

W = /Users/adityapatel/Documents/GitHub/gta-amherst/_worktrees. Read W/tools/CONTRACT.md first (hooks, helpers, pitfalls), then the header of W/tools/lab.sh.
- Work ONLY in your own lab: `W/tools/lab.sh new <lab>`; edit `W/labs/<lab>/proj/Assets`. Never edit W/detail-pass, another lab, /Applications or anything else. No git commands. No downloads. Do not delete anything outside your lab.
- Never start Unity or the game except through lab.sh (one build and one game run at a time across everybody; it queues, and it pauses while the owner is playing). Exit "busy"/"still running" means use `lab.sh wait <lab>`.
- Disk is tight (about 11 GB free). Rebuild in place; keep one player and only the pictures you need. If `df -h /System/Volumes/Data` shows under 5 GB free, stop and report.
- New behaviour goes in NEW files with your own prefix on every member. Edits to existing files stay small. Every feature has an off switch `-no<name>` so before/after can be compared from one build.
- No allocation, LINQ or string building per frame. The game already uses about 15 ms GPU of a 16.7 ms frame and about 11 ms CPU: measure what you add (Stopwatch average and worst, and lab.sh shots timing lines) and report it.
- Prove it with a scripted probe that prints numbers with PASS or FAIL lines, plus pictures you open and look at yourself. The five walk checks and the existing drives must still pass for anything they touch.
- Real shop names stay. The hand-built home on Cherry Lane stays as it is.
- Final report, short: what works (with numbers), what fails or was not tested, files added and changed, flags, best 4 picture paths. Say plainly what is not good yet.
