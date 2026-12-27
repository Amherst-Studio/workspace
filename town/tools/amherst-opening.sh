#!/bin/bash
# Supply the original movie, the title directory, then an unused MP4 path.
set -euo pipefail
movie=${1:?source movie}; art=${2:?title folder}; dest=${3:?output mp4}
# The blue studio plate ends on 170. The first portrait fades up after 360.
# Composite both lockups onto solid black, then reveal the script at the accent.
ffmpeg -nostdin -v error -n -i "$movie" -i "$art/GTA.png" -i "$art/GTA-Amherst.png" \
  -filter_complex "
    color=c=black:s=1920x1080:r=24000/1001:d=8,split=2[b1][b2];
    [1:v]scale=1140:-2:flags=lanczos[cap];[2:v]scale=1140:-2:flags=lanczos[mark];
    [b1][cap]overlay=(W-w)/2:(H-h)/2[base];[b2][mark]overlay=(W-w)/2:(H-h)/2[full];
    [base][full]blend=all_expr='if(lt(T,1.1),A,if(gt(T,2.15),B,A+(B-A)*clip((T*1.32-1.63-X/W+0.18*Y/H)*18,0,1)))',
        fade=t=in:st=0.07:d=0.45,fade=t=out:st=6.2:d=1.05,setpts=PTS+172*1001/24000/TB[title];
    [0:v][title]overlay=eof_action=pass:enable='between(n,173,361)',format=yuv420p[video]" \
  -map '[video]' -map 0:a:0 -c:a copy -c:v libx264 -preset veryfast -crf 15 -threads 4 \
  -movflags +faststart -map_metadata -1 "$dest"
