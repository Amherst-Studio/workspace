#!/usr/bin/env bash
# Rebase every agent/* branch on origin onto the default branch, push the
# result, and report conflicts straight away.
#
#   fast-merge.sh                    rebase and push all agent branches
#   fast-merge.sh claude codex       only these agents
#   fast-merge.sh --land [agents]    also fast-forward the default branch to each clean result
#   fast-merge.sh --dry-run          report what would happen and push nothing
#
# Work happens in a temporary worktree, so no agent's files are touched.
# Exit code: 0 all clean, 1 something needs attention.
set -euo pipefail

land=0 dry=0 only=()
for arg in "$@"; do
  case $arg in
    --land) land=1 ;;
    --dry-run) dry=1 ;;
    -*) sed -n '2,11s/^# \{0,1\}//p' "$0"; exit 2 ;;
    *) only+=("agent/${arg#agent/}") ;;
  esac
done

cd "$(dirname "$0")"
cd "$(git rev-parse --show-toplevel)"
git fetch --quiet --prune origin
default=$(git symbolic-ref --quiet --short refs/remotes/origin/HEAD || echo origin/main)
default=${default#origin/}
base=$(git rev-parse "refs/remotes/origin/$default")

if [ ${#only[@]} -gt 0 ]; then
  branches=("${only[@]}")
else
  mapfile -t branches < <(git for-each-ref --format='%(refname:lstrip=3)' 'refs/remotes/origin/agent/*')
fi
[ ${#branches[@]} -gt 0 ] || { echo "No agent/* branches on origin yet."; exit 0; }

indent() { sed 's/^/            /'; }

scratch="" failed=0
close_tree() { [ -z "$scratch" ] || git worktree remove --force "$scratch" || true; }
trap close_tree EXIT

# The temporary worktree checks out almost nothing, which keeps this quick in large repositories.
tree() {
  git -C "$scratch" -c core.sparseCheckout=true -c core.sparseCheckoutCone=false \
    -c advice.updateSparsePath=false "$@"
}
open_tree() {
  if [ -n "$scratch" ]; then
    tree checkout --quiet --force --detach "$1"
    return
  fi
  scratch=$(mktemp -d)
  git worktree add --quiet --no-checkout --detach "$scratch" "$1"
  local sparse
  sparse=$(git -C "$scratch" rev-parse --path-format=absolute --git-path info/sparse-checkout)
  mkdir -p "$(dirname "$sparse")"
  echo '/AGENTS.md' > "$sparse"
  tree read-tree -mu HEAD
}

ready=() tips=()
for branch in "${branches[@]}"; do
  if ! old=$(git rev-parse --verify --quiet "refs/remotes/origin/$branch"); then
    echo "MISSING   $branch is not on origin"
    failed=1
    continue
  fi
  new=$old
  if ! git merge-base --is-ancestor "$base" "$old"; then
    # A rebase drops merge commits, and with them any conflict fixes they hold.
    if [ -n "$(git rev-list --merges --max-count=1 "$base..$old")" ]; then
      echo "SKIPPED   $branch contains a merge commit; rebase it by hand: git fetch origin && git rebase origin/$default"
      failed=1
      continue
    fi
    open_tree "$old"
    if ! output=$(tree rebase --no-update-refs "$base" 2>&1); then
      files=$(tree diff --name-only --diff-filter=U)
      if [ -n "$files" ]; then
        echo "CONFLICT  $branch does not rebase onto $default:"
        printf '%s\n' "$files" | indent
        echo "          Fix it in that agent's worktree: git fetch origin && git rebase origin/$default"
      else
        echo "FAILED    $branch could not be rebased:"
        printf '%s\n' "$output" | indent
      fi
      tree rebase --abort 2>/dev/null || true
      tree reset --quiet --hard
      failed=1
      continue
    fi
    new=$(tree rev-parse HEAD)
  fi

  count=$(git rev-list --count "$base..$new")
  if [ "$new" = "$old" ]; then
    echo "CURRENT   $branch ($count ahead)"
  elif [ $dry -eq 1 ]; then
    echo "WOULD REBASE  $branch ($count ahead)"
  elif git push --quiet --force-with-lease="refs/heads/$branch:$old" origin "$new:refs/heads/$branch"; then
    echo "REBASED   $branch ($count ahead)"
  else
    echo "MOVED     $branch was pushed to while this ran, or origin refused it; run fast-merge again"
    failed=1
    continue
  fi

  if [ $land -eq 1 ] && [ "$count" -gt 0 ]; then
    if [ $dry -eq 1 ]; then
      echo "WOULD LAND    $branch on $default"
      base=$new
    elif git push --quiet origin "$new:refs/heads/$default"; then
      echo "LANDED    $branch on $default"
      base=$new
    else
      echo "REFUSED   $default did not accept $branch; open a pull request instead"
      failed=1
    fi
  fi
  ready+=("$branch")
  tips+=("$new")
done

# Branches that are clean against the default branch can still clash with each other.
for ((i = 0; i < ${#ready[@]}; i++)); do
  for ((j = i + 1; j < ${#ready[@]}; j++)); do
    if ! output=$(git merge-tree --write-tree --name-only --no-messages "${tips[i]}" "${tips[j]}"); then
      echo "CONFLICT  ${ready[i]} and ${ready[j]} change the same lines:"
      printf '%s\n' "$output" | sed -e 1d -e '/^$/d' | indent
      failed=1
    fi
  done
done
exit $failed
