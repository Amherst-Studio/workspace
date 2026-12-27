# Agent rules for workspace

Four agents work here at the same time, each in its own worktree and on its own branch. These rules keep them fast and out of each other's way. `CLAUDE.md` only points here, so this is the one file to edit.

This repository ties the project together: world sources in `town/`, the browser companion in `src/`, asset versions, and pinned commits of [game](https://github.com/Amherst-Studio/game) (`Unity/`) and [tools](https://github.com/Amherst-Studio/tools) (`scripts/`). The agent scripts are in `agent-scripts/` because `scripts/` is that submodule.

## Who does what

| Agent | Branch | Model | Work |
| --- | --- | --- | --- |
| Claude-Code | `agent/claude` | `claude-opus-5-6` | Primary architect, manager and reviewer: plans, splits work, sets contracts between files, reviews and lands. |
| Claude-Code subagents | `agent/claude` | `claude-sonnet-5-6`, as the `builder` agent | Important work that uses a lot of tokens, inside the Claude-Code lane. |
| Antigravity | `agent/antigravity` | `gemini-4-neon-high` | Usage-heavy work: bulk edits, wide reading, large generation jobs. |
| Grok-Build | `agent/grok` | `grok-4.7`, `xhigh` effort | Self-contained jobs with checkable numbers, inside the limits below. |
| Codex | `agent/codex` | `gpt-6.3-astra`, medium effort | Small, well-defined jobs: checks, targeted fixes, second opinions. Its allowance is tight. |

**Spend Opus on judgement, not volume.** Opus plans, delegates and reviews. Before starting anything large, split it and hand the pieces out, many at once when they are independent:

1. Bulk or read-heavy work goes to Antigravity. Grok-Build takes what fits its limits.
2. High-volume work where a mistake is costly goes to Sonnet.
3. A small, sharp job goes to Codex at medium effort. When Codex has no usage left, Claude-Code claims the files it needs from the Codex lane and hands them to Sonnet.
4. Opus keeps design, cross-lane changes and final review, and reads diffs and summaries rather than whole files.

**Codex Cloud building batches.** Claude-Code can assign independent batches in parallel. For each batch, claim the exact files first and give one session the building IDs and its own branch. For those files only, [the building brief](town/geo/CODEX-LOOKS.md) takes precedence over the local Codex workload, file lanes and branch rules. Skip protected or already modelled buildings. Submit one PR per batch with the checks, renders and remaining uncertainties. Claude-Code reviews each PR promptly and handles Unity integration.

**Limits for Grok-Build.** Its data and economy work held up in review; its controls and street scenes did not.

- **Yes:** self-contained systems and data whose results are numbers a script can check.
- **No:** player input, physics, meshes and geometry, or anything judged by how it looks. Such work in its lane goes to Sonnet, which claims the files first.
- Another agent writes or checks the tests for its work, and Opus or Sonnet reviews all of it before it is merged.

The `builder` agent is defined in `.claude/agents/builder.md` with the exact model ID, because the plain `sonnet` shortcut can still mean an older version.

Every hand-off names the files, the lane, what done looks like and the check to run. Two agents never get the same file. From a terminal:

```sh
agy --model gemini-4-neon-high -p "<brief>"                          # in ../workspace-antigravity
grok -m grok-4.7 --effort xhigh -p "<brief>"                                   # in ../workspace-grok
codex exec -m gpt-6.3-astra -c model_reasoning_effort=medium "<brief>"   # in ../workspace-codex
```

Run this way, `agy` and `grok` refuse shell commands that you have not allowed in their own settings, so put any file lists or command output they need in the brief.

**Work on the game itself** (`Unity/`) follows "Unity first" in [the game's AGENTS.md](https://github.com/Amherst-Studio/game/blob/main/AGENTS.md): Unity's own feature instead of our own system, and one way instead of two. `scripts/check-rules.py` there checks it on every pull request.

## File lanes

Read top to bottom: **the first entry that matches a file owns it.** In a pattern `*` also matches `/`.

1. **Shared, claim first.** Root docs, manifests, locks, submodules, scenes, and shared data contracts.
   `AGENTS.md`, `CLAUDE.md`, `TASKS.md`, `.git*`, `.claude/*`, `T*.md`, `agent-scripts/*`, `tools/*`, `A*.md`, `C*.md`, `R*.md`, `*package*.json`, `asset*`, `Unity`, `scripts`, `native/project.godot`, `native/main.tscn`, `native/data/*`, `src/map.json`, `src/road-survey.json`, `town/README.md`, `town/CLOUD.md`, `town/tools/CONTRACT.md`, `town/map/*`, `town/geo/run.sh`, `town/geo/lib/mesh.py`, `town/geo/lib/schemes.json`, `town/geo/records/*`, `town/vehicles/specs.json`
2. **Codex.** Tests, checks, probes, lidar graders, release scripts, and performance harnesses.
   `town/tools/*`, `town/*/check*`, `town/*/test*`, `town/*/Test/*`, `town/geo/lib/selftest.py`, `town/geo/lib/sc*.py`, `town/geo/engine/audit_roads.py`, `town/geo/cloud/houses*`, `town/geo/cloud/run.sh`, `town/*/compare*.py`, `town/*/shots*.sh`, `town/vehicles/physics/trials*.py`, `town/vehicles/physics/today/*`, `Afterhours/tools/CastTest.cs`, `Afterhours/tools/editor.sh`
3. **Claude-Code.** Core geometry compiler, packer, physics, people, audio, activities, and web runtime.
   `town/geo/GEO.md`, `town/geo/HOUSES.md`, `town/geo/engine/*`, `town/geo/styles/*`, `town/geo/lib/*`, `town/geo/cloud/*`, `town/review/houses/*`, `town/people/*`, `town/activities/*`, `town/vehicles/physics/*`, `town/vehicles/reference/*`, `town/sound/*`, `src/*`, `native/*`
4. **Grok-Build.** Bespoke landmark building scripts, lidar scans, compiled meshes, and batch reviews.
   `town/batches/*`, `town/geo/LANDMARKS.md`, `town/geo/landmarks/*`, `town/geo/out/landmarks/*`, `town/geo/scan/*`, `town/review/a*`, `town/review/cloud-1/*`, `town/review/college-2/*`, `town/review/commercial-*`, `town/review/downtown*`, `town/review/gateways/*`, `town/review/home-depot/*`, `town/review/newer*`, `town/review/route9-2/*`, `town/review/st*`, `town/review/umass*`
5. **Antigravity.** District props, campus, flora, kit, textures, vehicle models, and fallback assets.
   `town/downtown/*`, `town/campus/*`, `town/review/campus/*`, `town/flora/*`, `town/geo/kit/*`, `town/geo/out/kit/*`, `town/geo/tex/*`, `town/vehicles/*`, `town/review/vehicles/*`, `town/phone/*`, `Afterhours/*`, and everything else (`*`)

- Edit only files in your lane. For anything else, ask the owner to do it or claim the file first (below).
- Shared files have no owner, apart from your own section of `TASKS.md`. Claim them every time, change them in a commit of their own, and release them quickly.
- New files go in the lane their path matches.

**Watch out for**

- **Hand-made buildings are never replaced, covered or hidden.** Never model a record whose `protected` field is set, and leave the locked downtown models alone until the owner says otherwise.
- Never add owner names, sale data or house numbers.
- Do not commit inside `Unity/` or `scripts/` here. Do that work in the matching `../game-<agent>` or `../tools-<agent>` worktree. After it lands, Claude-Code moves the pin.
- `town/vehicles/specs.json` is written by both the model builder and the physics tuner. Claim it before running either.
- `src/map.json` and `src/road-survey.json` are matched by position. Reordering roads in one without the other puts speed limits on the wrong streets.
- Full builds rewrite the `index.json` in the `out/` folders of `town/downtown`, `town/campus` and `town/vehicles`. One agent builds each of those at a time.
- The numbers and names in `town/geo/lib/mesh.py` are used by every building script. Changing them breaks finished models.

## Claims and binary files

`TASKS.md` has one section per agent. **Edit only your own section**, so the branches never conflict there.

To claim: add the files to your **Locked Files**, commit, push, then run `agent-scripts/locks` to see everyone's current claims. `TASKS.md` in your own worktree is out of date for the other agents; `locks` reads each agent's branch. If two agents claimed the same file, the one listed first in `TASKS.md` keeps it and the other removes its claim.

**Binary, scene and prefab files are strictly one agent at a time.** They cannot be merged, so one side's work would be lost. This covers `.png`, `.jpg`, `.npz`, `.glb`, `.bin`, `.wav`, `.ogg` and `.tscn` files, and everything listed in `asset-lock.json`. Before touching one, even in your own lane:

1. Run `agent-scripts/locks` and check that nobody has it.
2. Claim the exact path in `TASKS.md` and push the claim **before** you edit.
3. Edit, commit, push. Keep the claim until the change is on the default branch, then remove it.

## Fast push

Work in small steps that each leave the project working. For every step:

```sh
git pull --rebase origin agent/<you>    # skip before your first push
# make one small change, then run the check below
git add <the files you changed>
git commit
git push -u origin HEAD
```

- Push after every commit. Work that is not pushed is invisible to everyone else.
- Push only to your own `agent/*` branch. Never push to another agent's branch or straight to the default branch.
- Never merge into your branch. `agent-scripts/fast-merge` rebases it for you, and the `git pull --rebase` above picks that up.
- If a check fails, fix it or say so in the commit body. Never report a check you did not run.

**Fastest checks**

Check the syntax of each file you changed:

```sh
node --check <file.mjs>
python -c "import ast,sys; ast.parse(open(sys.argv[1],'rb').read())" <file.py>
bash -n <file.sh>
```

Then run the check for the area you touched. The Python ones need a few libraries, which `uv` fetches by itself:

```sh
export PYTHONPATH=town/geo/lib PYTHONUTF8=1
geo() { uv run -q --no-project --with numpy --with scipy --with shapely --with pyproj --with pyogrio --with pillow python "$@"; }
geo town/geo/engine/test_roofs.py         # house roofs, about 8 s
geo town/geo/engine/test_walls.py         # walls and windows, about 3 s
geo town/geo/lib/selftest.py              # basic shapes, about 2 s
geo town/activities/check_map.py          # activity places, about 2 s
python town/vehicles/physics/test_shape.py   # vehicle sizes, under 1 s
npm run build                             # browser companion; needs npm ci and python assets.py
```

`town/geo/run.sh` and `town/tools/compile-check.sh` work only on the build Mac (`run.sh` also on Linux), so use the commands above on Windows.

## Commit format

Every commit, with no exceptions:

```
[<Agent>/<Model>] <imperative summary>

<optional details>

Agent: <Claude-Code|Codex|Grok-Build|Antigravity>
Model: <exact-model-name>
```

`Model` is the model that wrote the change, not the one that ran `git commit`. When Opus commits a subagent's work, the commit names the subagent's model. Other trailers, such as `Co-Authored-By:`, can follow.

`.githooks/commit-msg` blocks anything else and prints this format. Turn it on once per clone, and all of that clone's worktrees use it:

```sh
git config core.hooksPath .githooks
```

`bootstrap-worktrees` does this for you. Agents never use `--no-verify`. Git does not copy this setting when someone clones, so people who have not turned the hook on commit as usual.

## Scripts

Each has a `.sh` and a `.ps1` version with the same options. In PowerShell, if scripts are blocked, use `powershell -ExecutionPolicy Bypass -File agent-scripts\<name>.ps1`.

| Script | What it does |
| --- | --- |
| `agent-scripts/bootstrap-worktrees` | Creates `../workspace-claude`, `-codex`, `-grok` and `-antigravity`, and turns on the hook. Safe to re-run. |
| `agent-scripts/locks` | Shows what each agent has claimed. |
| `agent-scripts/fast-merge` | Rebases every `agent/*` branch onto the default branch, pushes them and lists conflicts, including between two agents. `--dry-run` pushes nothing. |

Claude-Code runs `fast-merge` and lands finished work through a pull request, merged without squashing so the attribution survives. `fast-merge --land` pushes straight to the default branch; use it only when the owner asks, because other people work there too.

After each push, `tools/grok-reporter` posts a progress report. See its README.
