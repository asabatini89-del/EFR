"""Turn the PNG frames of sequenza.py into the web sequence.
  python impacchetta.py framesdir assets/auto-seq --n 16 --turn 36 --arrive 20"""
import sys, os, json, glob, argparse
from multiprocessing import Pool
import numpy as np
from PIL import Image
A = argparse.ArgumentParser(); A.add_argument('src'); A.add_argument('out')
for k, v in dict(n=16, turn=36, arrive=20, q=80).items(): A.add_argument('--' + k, type=int, default=v)
A.add_argument('--sizes', default='1600,1100'); A = A.parse_args(); SZ = [int(x) for x in A.sizes.split(',')]
XRAY = [0, 1, 1, 1, 0, 0]
NIGHT = np.array([11, 11, 13.])   # page colour once the car opens up: see mix() in src/index.html
def one(f):
    n = os.path.basename(f)[:-4]; im = np.asarray(Image.open(f).convert('RGBA')).astype(float); h, w = im.shape[:2]
    # soft edges, so a close-up never shows the border of its picture
    ramp = lambda k, e: np.clip(np.minimum(np.arange(k), np.arange(k)[::-1]) / (k * e), 0, 1) ** 1.5
    im[..., 3] *= np.minimum(1, ramp(w, .09)[None, :] * ramp(h, .07)[:, None]); x = 0
    if n[0] == 'f': p = int(n[1:]) / A.n; i = min(len(XRAY) - 2, int(p)); k = p - i; k = k * k * (3 - 2 * k); x = XRAY[i] + (XRAY[i + 1] - XRAY[i]) * k
    if n == 'u' or n[0] == 'f' and int(n[1:]) / A.n >= .68:   # the page is fully dark here: no transparency needed, files are much smaller
        a = im[..., 3:] / 255; im = im[..., :3] * a + NIGHT * (1 - a)
    im = Image.fromarray(im.round().astype('uint8')); tot = 0
    m = np.asarray(Image.open(f'{A.src}/m_{n}.png').convert('L')).astype(float) * (1 - x); has = m.max() > 12
    for s in SZ:
        d = f'{A.out}/{s}'; im.resize((s, s * 5 // 8), Image.LANCZOS).save(f'{d}/{n}.webp', quality=A.q, method=6, alpha_quality=80); tot += os.path.getsize(f'{d}/{n}.webp')
    if has:
        m = Image.fromarray(m.round().astype('uint8')).resize((SZ[0] // 2, SZ[0] * 5 // 16), Image.LANCZOS); r = Image.new('RGBA', m.size, (255, 255, 255, 0)); r.putalpha(m)
        r.save(f'{A.out}/m/{n}.webp', quality=40, method=6, alpha_quality=60, exact=True)
    return n, has
if __name__ == '__main__':
    for s in [*SZ, 'm']: os.makedirs(f'{A.out}/{s}', exist_ok=True)
    with Pool() as P: R = P.map(one, sorted(f for f in glob.glob(A.src + '/*.png') if not os.path.basename(f).startswith('m_')))
    json.dump({'n': A.n, 'turn': A.turn, 'arrive': A.arrive, 'sizes': SZ, 'masks': [n for n, h in R if h]}, open(A.out + '/seq.json', 'w'))
    for s in [*SZ, 'm']: print(s, sum(os.path.getsize(f) for f in glob.glob(f'{A.out}/{s}/*')) // 1024, 'KB')
