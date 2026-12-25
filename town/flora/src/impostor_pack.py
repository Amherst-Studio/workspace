"""Join the 8 baked views into one 2048x1024 colour+alpha and one normal sheet per tree.
usage: geo/run.sh py flora/src/impostor_pack.py OUTDIR PICDIR"""
import sys, glob, os
import numpy as np
from PIL import Image
from scipy import ndimage

OUT, PIC = sys.argv[1], sys.argv[2]
for d in sorted(glob.glob(f'{OUT}/*/impostor.json')):
    d = os.path.dirname(d); tree = os.path.basename(d)
    if not os.path.exists(f'{PIC}/imp_tmp/{tree}_nrm_7.png'):
        continue
    alb = np.zeros((1024, 2048, 4), np.uint8); nrm = np.zeros((1024, 2048, 3), np.uint8)
    for k in range(8):
        x, y = (k % 4) * 512, (k // 4) * 512
        a = np.array(Image.open(f'{PIC}/imp_tmp/{tree}_alb_{k}.png').convert('RGBA'))
        n = np.array(Image.open(f'{PIC}/imp_tmp/{tree}_nrm_{k}.png').convert('RGBA'))
        solid = a[..., 3] > 127
        _, (iy, ix) = ndimage.distance_transform_edt(~solid, return_indices=True)
        # a flat card gets no self-shadow, so it is baked a little darker to match the mesh levels
        alb[y:y + 512, x:x + 512, :3] = (a[..., :3][iy, ix] * .9).astype(np.uint8)
        alb[y:y + 512, x:x + 512, 3] = a[..., 3]
        nrm[y:y + 512, x:x + 512] = n[..., :3][iy, ix]
    Image.fromarray(alb, 'RGBA').save(f'{d}/impostor_albedo.png', optimize=True)
    Image.fromarray(nrm, 'RGB').save(f'{d}/impostor_normal.png', optimize=True)
    print('packed', tree)
