"""python film/preview.py work/<id> out.png [w] [samples] [t or line:frac ...]: stills on one sheet."""
import sys, time, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
a = sys.argv; from ganga import *
import importlib, json as _j
_u = f'{a[1]}/ui.json'; _m = _j.load(open(_u)).get('film') if os.path.exists(_u) else None
if _m: Film = getattr(importlib.import_module(_m[0]), _m[1])
W = int(a[3]) if len(a) > 3 else 270; F = Film(a[1], W, W * 16 // 9, int(a[4]) if len(a) > 4 else 12); ims = []
for q in (a[5:] or [f'{i}:{f}' for i in F.ids for f in (.25, .8)]):
    if ':' in q: i, f = q.split(':'); x = F.L[i]; t = x['s0'] + (min(x['s1'], F.dur) - x['s0']) * float(f)
    else: t = float(q)
    t0 = time.time(); k, p = F.frame(t); t1 = time.time(); F.sc.render.filepath = '/tmp/pv.png'; bpy.ops.render.render(write_still=True); print('FRAME', q, f'{t:.2f}s setup {t1 - t0:.1f} render {time.time() - t1:.1f}', flush=True)
    im = Image.open('/tmp/pv.png').convert('RGB'); ImageDraw.Draw(im).text((5, 5), q, fill='yellow'); ims.append(im)
n = min(5, len(ims)); s = Image.new('RGB', (n * W, -(-len(ims) // n) * (W * 16 // 9)))
for i, im in enumerate(ims): s.paste(im, (i % n * W, i // n * (W * 16 // 9)))
s.save(a[2])
