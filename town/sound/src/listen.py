"""Makes the listening copies: wav/*.wav (48 kHz, 16 bit, stereo, not committed) -> scenes/*.ogg. Needs ffmpeg with libvorbis."""
import glob
import os
import subprocess
from concurrent.futures import ThreadPoolExecutor
from check import HOME, WAV

OUT = os.path.join(HOME, 'scenes')


def one(path):
    out = os.path.join(OUT, os.path.basename(path)[:-4] + '.ogg')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', path, '-map_metadata', '-1', '-fflags', '+bitexact', '-flags:a', '+bitexact',
                    '-c:a', 'libvorbis', '-b:a', '68k', out], check=True)
    return os.path.getsize(out)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    with ThreadPoolExecutor(4) as t:
        sizes = list(t.map(one, sorted(glob.glob(os.path.join(WAV, '[01]*.wav')))))
    print(f'{len(sizes)} scenes, {sum(sizes) / 1e6:.1f} MB')
