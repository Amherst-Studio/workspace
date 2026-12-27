"""Assemble the 24 fps Unity rehearsal captures. Re-cue the game's own effects for offline playback."""
from pathlib import Path
import argparse
import json
import subprocess


def mix(bank, frames, dest, seconds):
    catalog = json.loads((bank/'bank.json').read_text())['sounds']
    args = ['ffmpeg', '-nostdin', '-loglevel', 'error', '-framerate', '24', '-i', str(frames/'school-%04d.jpg')]
    layers = []

    def cue(key, time, gain, pan=0, variant=0, duration=None, envelope=''):
        rec = catalog[key]
        start, n = rec['at'][variant*2:variant*2+2]
        if duration:
            assert rec['loop']
            args.extend(['-stream_loop', '-1'])
        args.extend(['-i', str(bank/rec['file'])])
        i = len(layers)+1
        trim = f'duration={duration}' if duration else f'start_sample={start}:end_sample={start+n}'
        layers.append(f'[{i}:a]atrim={trim},asetpts=PTS-STARTPTS,volume={gain},'
                      f'pan=stereo|c0={1-max(pan,0)}*c0|c1={1+min(pan,0)}*c0,'
                      f'{envelope}adelay={round(time*1000)}:all=1[a{i}]')

    # A continuous bed across cuts. Frame capture runs much slower than real time,
    # so the audio in this review file is mixed independently of the live player.
    cue('wind/leaves_calm',0,.10,.17,duration=seconds)
    cue('road/far',0,.115,-.15,duration=seconds)
    cue('bird/nuthatch',1.45,.115,.46)
    cue('bird/jay',14.18,.075,-.38)
    cue('engine/diesel/1000_off',0,.42,-.16,duration=6.5,
        envelope='afade=t=in:d=3.5,afade=t=out:st=4.9:d=1.6,')
    cue('engine/diesel/600_off',4.25,.30,-.12,duration=8.0,
        envelope='afade=t=in:d=1.7,afade=t=out:st=6.65:d=1.35,')
    cue('bus/air',6.12,.58)
    cue('bus/door',6.37,.53,.06)
    cue('bus/door',9.83,.35,-.22,1)
    cue('engine/diesel/1000_on',10.92,.39,-.3,duration=6.4,
        envelope='afade=t=in:d=0.65,afade=t=out:st=1.4:d=5,')
    for j,at in enumerate((7.36,8.03,8.68,9.11,9.62,10.12,10.68,11.23,11.81,17.9,18.45)):
        key = 'stairs' if j<2 else 'asphalt' if j==2 else 'concrete'
        cue(f'step/{key}/walk',at,.69 if j==2 else .46,.12*(j%2)-.06,j%7)
        cue('step/cloth',at-.135,.15,0,j%7)
    sources = ''.join(f'[a{i+1}]' for i in range(len(layers)))
    layers.append(f'{sources}amix=inputs={len(layers)}:normalize=0:duration=first,afade=t=in:d=0.22,'
                  f'afade=t=out:st={seconds-.5}:d=0.5,alimiter=limit=0.94:level=false[a]')
    args.extend(['-filter_complex',';'.join(layers),'-map','0:v','-map','[a]',
                 '-c:v','libx264','-crf','16','-preset','fast','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k',
                 '-movflags','+faststart','-t',str(seconds),'-n',str(dest)])
    subprocess.run(args,check=True)


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('bank','frames','dest'):
        p.add_argument(key,type=Path)
    args=p.parse_args()
    expected = [args.frames/f'school-{i:04d}.jpg' for i in range(456)]
    if not all(f.is_file() and f.stat().st_size>1024 for f in expected):
        p.error('Expected the full 456 frames of -schoolFilm')
    mix(args.bank,args.frames,args.dest,len(expected)/24)
