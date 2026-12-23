"""python film/render.py work/<id> --part 3 --parts 20 [--w 1080 --samples 40]  -> work/<id>/frames/%05d.png (3D only, no text)"""
import argparse, os, sys, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
a = argparse.ArgumentParser(); a.add_argument('work'); a.add_argument('--part', type=int, default=0); a.add_argument('--parts', type=int, default=1); a.add_argument('--w', type=int, default=1080); a.add_argument('--samples', type=int, default=40); a.add_argument('--step', type=int, default=1); a.add_argument('--only', default=''); a = a.parse_args()
from ganga import *
import importlib, json as _j
_u = f'{a.work}/ui.json'; _m = _j.load(open(_u)).get('film') if os.path.exists(_u) else None
if _m: Film = getattr(importlib.import_module(_m[0]), _m[1])
F = Film(a.work, a.w, a.w * 16 // 9, a.samples); n = round(F.dur * 30); os.makedirs(f'{a.work}/frames', exist_ok=True); t0 = time.time(); fs = list(range(0, n, a.step))
if a.only: fs = [f for f in fs if [i for i in F.ids if f / 30 >= F.L[i]['s0']][-1] in a.only.split(',')]      # only some shots
fs = fs[a.part::a.parts]   # interleaved: every machine gets an equal mix of shots
for i, f in enumerate(fs):
    o = f'{a.work}/frames/{f:05d}.png'
    if os.path.exists(o): continue
    F.frame(f / 30); F.sc.cycles.seed = f; F.sc.render.filepath = o.replace('.png', '.tmp.png'); bpy.ops.render.render(write_still=True); os.replace(o.replace('.png', '.tmp.png'), o)
    print(f'part {a.part}: {i + 1}/{len(fs)} frame {f}, {(time.time() - t0) / (i + 1):.0f}s each', flush=True)
