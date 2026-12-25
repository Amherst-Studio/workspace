#!/bin/bash
# The Linux version of run.sh, for cloud sessions. run.sh calls it by itself. Same use: py <script> | blender <script>
set -u; G=$(cd "$(dirname "$0")/.." && pwd); kind=$1; script=$2; shift 2; export PYTHONPATH=$G/lib PYTHONDONTWRITEBYTECODE=1
case $kind in
  py) exec uv run -q --no-project --python '>=3.11' --with numpy --with scipy --with shapely --with pyproj --with pillow --with "laspy[lazrs]" python "$script" "$@";;
  blender) export PREVIEW_CPU=1; "${BLENDER:-blender}" -b --factory-startup --python-use-system-env -noaudio --python-exit-code 1 -P "$script" -- "$@" 2>&1 | grep -E '^saved|Error|error|Traceback|^  File'; exit ${PIPESTATUS[0]};;
  *) echo "blender or py" >&2; exit 2;;
esac
