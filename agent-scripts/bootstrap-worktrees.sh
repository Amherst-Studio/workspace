#!/usr/bin/env bash
# Create one sibling worktree per agent, each on its own agent/<name> branch.
# Safe to re-run: anything that already exists is left alone.
#
#   bootstrap-worktrees.sh                 start new branches from the default branch
#   bootstrap-worktrees.sh --base <ref>    start new branches from another ref
set -euo pipefail

agents=(claude codex grok antigravity)
base=""
while [ $# -gt 0 ]; do
  case $1 in
    --base) base=${2:?--base needs a ref}; shift 2 ;;
    *) sed -n '2,6s/^# \{0,1\}//p' "$0"; exit 2 ;;
  esac
done

cd "$(dirname "$0")"
if [ -n "$(git rev-parse --show-superproject-working-tree)" ]; then
  echo "This checkout is a submodule. Run this from a standalone clone of the repository." >&2
  exit 1
fi

# Always name siblings after the main checkout, even when run from an agent worktree.
main=$(git worktree list --porcelain | sed -n '1s/^worktree //p')
cd "$main"

git config core.hooksPath .githooks
echo "Commit hook enabled for every worktree of $(basename "$main")."

git fetch --quiet --prune origin || echo "warning: could not reach origin, using what is already here" >&2
if [ -z "$base" ]; then
  base=$(git symbolic-ref --quiet --short refs/remotes/origin/HEAD || echo origin/main)
fi
# (Not "$base:.githooks/...": Git Bash mistakes that for a list of paths and rewrites it.)
[ -n "$(git ls-tree --name-only "$base" .githooks/commit-msg)" ] ||
  echo "warning: $base has no .githooks/commit-msg, so commits on new branches will not be checked" >&2

for agent in "${agents[@]}"; do
  branch=agent/$agent
  path=$(dirname "$main")/$(basename "$main")-$agent
  if [ -e "$path" ]; then
    echo "exists   $path"
    continue
  fi
  if git show-ref --verify --quiet "refs/heads/$branch"; then
    git worktree add --quiet "$path" "$branch"
  elif git show-ref --verify --quiet "refs/remotes/origin/$branch"; then
    git worktree add --quiet --track -b "$branch" "$path" "origin/$branch"
  else
    git worktree add --quiet --no-track -b "$branch" "$path" "$base"
  fi
  echo "created  $path  ($branch)"
  if [ -f "$path/.gitmodules" ]; then
    git -C "$path" submodule --quiet update --init ||
      echo "warning: submodules in $path are not filled in; run 'git submodule update --init' there" >&2
  fi
done
