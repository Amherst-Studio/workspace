# Working together on Amherst

Start with the [workspace](https://github.com/Amherst-Studio/workspace) repo. Every release of the workspace pairs a specific game commit and tools commit with checksummed binary inputs.

| Repository | Local path | What belongs here |
| --- | --- | --- |
| workspace | project root | World sources, browser companion, Godot prototype, credits, asset versions and integration |
| game | Unity/ | Unity scenes, C# gameplay, rendering, metadata and project settings |
| tools | scripts/ | Map and asset generation, build scripts and QA |

## First checkout

Install Git, GitHub CLI, Python 3.11 or newer and Node.js 22. Sign in to GitHub CLI with an account that has access to all three repos. For HTTPS, make sure Git can use your GitHub credentials.

```sh
git clone --recurse-submodules https://github.com/Amherst-Studio/workspace.git amherst
cd amherst
python3 assets.py
npm ci
npm run build
```

For only the browser companion, use `python3 assets.py --web` instead of the full download. Run `npm run dev` and open http://127.0.0.1:5188. For Unity, restore the full set **before** opening the project in Unity 6000.7.0f1. Open `Unity/Assets/Amherst.unity` and press Play.

The workspace release [assets-brookside-1](https://github.com/Amherst-Studio/workspace/releases/tag/assets-brookside-1) holds three ZIPs. To use copies you already downloaded, run `python3 assets.py --from-dir /path/to/zips`. Run `python3 assets.py --verify` to check local inputs without writing. A local mismatch stops restoration. Preserve edits before switching versions. Historical app links, raw source caches, screenshots and the external drive archive stay on their original machines. Always build into a new local path.

## Change a component

1. Make a branch inside the component before editing, for example `git -C Unity switch -c feature/steering`. A recursive clone starts submodules at pinned commits.
2. Commit in that repo, push the branch and open a pull request there. Describe how you tested it. Keep Unity metadata with its asset.
3. After review and merge, fetch the component and check out the merged commit in the submodule. On a workspace branch, stage the updated reference with `git add Unity` or `git add scripts`. Open a workspace pull request with the component link and any matching data changes.
4. To update a clean checkout, run `git pull --ff-only`, `git submodule update --init --recursive` and `python3 assets.py` at the root. Check for local edits in all three repos first.

## Change a binary input

Check `asset-lock.json` before editing. Files listed there are intentionally ignored by Git. For a new set, create a new workspace release tag, package each group with workspace-relative paths, and update the tag in `assets.py` and the file and archive SHA-256 values in the lock. Keep the prior release intact. Test restoration in a clean checkout before sharing. Record the source and permission for new assets in the credits.
