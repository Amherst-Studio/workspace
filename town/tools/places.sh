# Where everything is, on any computer: source this at the top of a script, before any cd. See geo/lib/places.py.
#   W the folder that holds tools/ and geo/    R the repository    GAME the Unity project    SCRATCH temporary files
_here=${BASH_SOURCE[0]:-$0}; W=$(cd "$(dirname "$_here")/.." && pwd); R=$(dirname "$W")
if [ -n "${AMHERST_GAME:-}" ]; then GAME=$AMHERST_GAME; elif [ -d "$W/detail-pass" ]; then GAME=$W/detail-pass; else GAME=$R/Unity; fi
SCRATCH=${AMHERST_SCRATCH:-$W/geo/out/tmp/scratch}
