#!/bin/zsh
# dn.sh <folder with a test .csproj> [args]: runs a C# console test with Unity's own .NET 10, on a scratch copy, offline
. "$(dirname "$0")/places.sh"; SC=$SCRATCH; mkdir -p "$SC"; S=/Applications/Unity/Hub/Editor/6000.7.0f1/Unity.app/Contents/Resources/Scripting/DotNetSdk
export DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1 DOTNET_SKIP_FIRST_TIME_EXPERIENCE=1 DOTNET_CLI_HOME=$SC/dnhome NUGET_PACKAGES=$SC/nuget
cd "$1" && shift && sed -i '' 's/net8\.0/net10.0/' *.csproj
nice -n 10 $S/dotnet run -c Release -p:RestoreConfigFile=$SC/nuget-off.config -p:UseAppHost=false "$@"
