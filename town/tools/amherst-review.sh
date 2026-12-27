#!/bin/bash
# Build a continuous offline review. The source audio tail plays over the bus.
set -euo pipefail
movie=${1:?edited movie}; bus=${2:?native bus capture}; dest=${3:?output mp4}
ffmpeg -nostdin -v error -n -i "$movie" -i "$bus" -filter_complex "
    [0:v]trim=end_frame=1650,setpts=PTS-STARTPTS,fps=24,setsar=1[cast];
    [1:v]fps=24,setsar=1[school];
    [cast][school]concat=n=2:v=1:a=0[v];
    [0:a]aresample=48000,afade=t=out:st=71.2:d=7.65[music];
    [1:a]aresample=48000,adelay=68833:all=1[bus];
    [music][bus]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.94:level=false:latency=1[a]" \
    -map '[v]' -map '[a]' -c:v libx264 -threads 4 -preset veryfast -crf 16 -pix_fmt yuv420p \
    -c:a aac -b:a 192k -movflags +faststart "$dest"
