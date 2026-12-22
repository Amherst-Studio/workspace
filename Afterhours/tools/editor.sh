#!/bin/zsh
set -eu
cd "$(dirname "$0")"/..
test -d Unity/Assets/Afterhours && test -f tools/editor.sh
method="$1"
exec nice -n 12 /Applications/Unity/Hub/Editor/6000.7.0f1/Unity.app/Contents/MacOS/Unity -batchmode -job-worker-count 3 -quit -projectPath "$PWD/Unity" -buildTarget OSXUniversal -executeMethod "$method" -logFile "$PWD/work/$2.log"
