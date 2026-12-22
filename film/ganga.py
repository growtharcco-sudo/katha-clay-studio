"""Film 010: the descent of Ganga (Valmiki Ramayana, Bala Kanda 42 and 43). Ganga is shown only as water.
frame(t) sets the whole scene for time t (seconds). Shot times come from work/<id>/timeline.json."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cast import *
R2 = np.random.default_rng(5)


def grid_land(c, mat, name, size, n, f, x0=0, z0=0, cut=None):
    xs = np.linspace(-size, size, n); X, Z = np.meshgrid(xs + x0, xs + z0); Y = f(X, Z); me = D.meshes.new(name)
    v = np.stack([X, -Z, Y], -1).reshape(-1, 3); i = np.arange(n * n).reshape(n, n); q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    if cut is not None: q = q[(v[q][:, :, 2] > cut).any(1)]
    me.from_pydata(v.tolist(), [], q.tolist()); smooth(me); return obj(name, me, c, mat)


def ridged(X, Z, seed, fr=1., oct=5):
    out = np.zeros_like(X); a = 1.; rs = np.random.default_rng(seed)
    for k in range(oct):
        th = rs.uniform(0, TAU); ph = rs.uniform(0, TAU, 2); f = fr * 1.9 ** k; u, w = X * math.cos(th) + Z * math.sin(th), -X * math.sin(th) + Z * math.cos(th)
        out += a * (1 - np.abs(np.sin(u * f + ph[0] + 1.3 * np.sin(w * f * .6 + ph[1])))); a *= .5
    return out


class Water:
    """Sculpted water: glossy clay strands in three blues + drops + foam."""
    def __init__(s, c, m=46):
        s.c = coll('water', c); s.m = m
        s.M = [clay('w0', '#0650b8', .12, .15, .12, .8, emit=.10, coat=1, prints=False, sheen=0), clay('w1', '#1597e0', .12, .2, .12, .8, emit=.22, coat=1, prints=False, sheen=0), clay('w2', '#a9e2fb', .25, .3, .15, 1, emit=.40, coat=.6, prints=False, sheen=0)]
        s.n = [16, 16, 12]; s.o = [multitube(s.c, s.M[k], s.n[k], m, .1, f'water{k}', res=3, bres=3) for k in range(3)]
        lib = coll('lib', c); show(lib, False); s.lib = lib
        d1 = obj('dropm', ico(3), lib, s.M[1]); f1 = obj('foamm', ico(3), lib, s.M[2]); s.drop = points_cloud(s.c, d1, 'drops'); s.foam = points_cloud(s.c, f1, 'foam')
        N = 1400; s.N = N; s.u = R2.random((N, 6))

    def strands(s, fn, rad):
        """fn(phase array (n,1), q (1,m), k) -> (n,m,3); rad -> (n,m)"""
        q = np.linspace(0, 1, s.m)[None]
        for k in range(3):
            i = np.arange(s.n[k])[:, None]; ph = (i + .33 * k) / s.n[k]
            set_strands(s.o[k], fn(ph, q, k), rad(ph, q, k))

    def hide(s, st=True, dr=True, fo=True):
        for o in s.o: o.hide_render = st
        s.drop.hide_render = dr; s.foam.hide_render = fo

    def column(s, t, top, bot, r=1., spin=1.1, speed=9., flare_top=2.5, wrap=None, x=0, z=0, taper=0., thick=1., rag=0.):
        """A twisting river from height top down to bot. wrap = (turns, r0, r1, dy): the last part spirals round the hair."""
        s.hide(False, False, False)
        def fn(ph, q, k):
            qc = np.clip(q / (.62 if wrap else 1.), 0, 1); y = top + rag * ((ph * 9.7 + k * .37) % 1) + (bot - top - rag * ((ph * 9.7 + k * .37) % 1)) * qc; a = ph * TAU + y * .16 + t * spin + k * .7
            rr = r * (.55 + .22 * k + .22 * np.sin(y * .45 + t * speed * .45 + ph * 19) + .12 * np.sin(y * 1.1 + t * speed * 1.1 + ph * 41)); rr = rr * (1 + flare_top * np.clip((y - (top - 14)) / 14, 0, 1) ** 2) * (1 - taper * qc)
            X, Y, Z = np.cos(a) * rr + x, y + 0 * a, np.sin(a) * rr + z
            if wrap:
                tn, r0, r1, dy = wrap; w = np.clip((q - .62) / .38, 0, 1); a2 = a + w * tn * TAU; r_ = (r0 * np.sin(np.clip(w * 1.35, 0, 1) * np.pi / 2) * (1 - w) + r1 * w) * (.45 + .85 * ((ph * 7.3 + k * .29) % 1))
                w_ = np.clip(w * 5, 0, 1); X = X * (1 - w_) + (np.cos(a2) * r_ + x) * w_; Z = Z * (1 - w_) + (np.sin(a2) * r_ + z) * w_; Y = Y * (1 - w_) + (bot + .10 + r_ * (.10 + .55 * ((ph * 5.1 + k * .37) % 1)) + r_ * dy * .42 * np.sin(a2 * 1.0 + ph * 37 + k) + .07 * np.sin(w * 20 + t * 6 + ph * 9)) * w_
            return np.stack([X, Y, Z], -1)
        def rad(ph, q, k):
            y = top + (bot - top) * q; b = 1.7 + .9 * np.sin(y * .8 + t * speed * .8 + ph * 31) + .5 * np.sin(y * 2.1 + t * speed * 2 + ph * 12); return np.clip(b * (1.25 - .22 * k), .3, 9) * r * .95 * thick * np.minimum(1, (1 - q) * 14 + .15) * np.minimum(1, q * 9 + .12)
        s.strands(fn, rad); u = s.u; L = max(top - bot, .1); y = bot + ((u[:, 0] * L - t * speed * (1 + u[:, 1])) % L); a = u[:, 2] * TAU + t * spin + y * .16; rr = r * (1.0 + 1.5 * u[:, 3] ** 2)
        P = np.stack([np.cos(a) * rr + x, y, np.sin(a) * rr + z], 1); sz = (.03 + .10 * u[:, 4] ** 3) * r; S = np.stack([sz, sz, sz * 2.4], 1); n = int(min(s.N, 40 * L)); set_points(s.drop, P[:n], S[:n], np.tile([0, 1., 0], (n, 1)))

    def burst(s, t, at, power=1., n=900, size=1., age=None, up=1.):
        """Foam thrown out of the impact point again and again (or once, when age is given)."""
        u = s.u[:n]; T = 1.1; a = ((t + u[:, 0] * T) % T) if age is None else np.full(n, age) * (0.7 + .6 * u[:, 0]); th = u[:, 1] * TAU; v = (2.2 + 5 * u[:, 2]) * power; vy = (1.2 + 5.2 * u[:, 3]) * power * up
        P = np.stack([at[0] + np.cos(th) * v * a, at[1] + vy * a - 5.5 * a * a, at[2] + np.sin(th) * v * a], 1); sz = (.05 + .17 * u[:, 4] ** 2) * size * np.clip(1.15 - a / T, .0, 1) * np.clip(a * 12, 0, 1); set_points(s.foam, P, sz)

    def path(s, t, pts, w=.5, r=.16, speed=5., spread=None, flat=1.):
        """A stream along a polyline (our axes): strands braid around it."""
        s.hide(False, True, True); pts = np.array(pts, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]; L = d[-1]; q0 = np.linspace(0, 1, s.m) * L
        C = np.stack([np.interp(q0, d, pts[:, i]) for i in range(3)], 1); 
        for _ in range(2): C[1:-1] = (C[:-2] + 2 * C[1:-1] + C[2:]) / 4
        T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; U = np.cross(T, [0, 1., .001]); U /= np.linalg.norm(U, axis=1)[:, None] + 1e-9; W = np.cross(U, T); sp = np.ones(s.m) if spread is None else np.interp(np.linspace(0, 1, s.m), np.linspace(0, 1, len(spread)), spread)
        def fn(ph, q, k):
            a = ph * TAU * 2 + k * 1.9 + .9 * np.sin(q * L * .55 - t * speed * .22 + ph * 17) + .5 * np.sin(q * L * 1.3 - t * speed * .5 + ph * 41 + k); o = w * sp[None] * (.30 + .75 * ((ph * 7.3 + k * .31) % 1)) * (1 + .28 * np.sin(q * L * 1.1 - t * speed * .45 + ph * 29)); return C[None] + (np.cos(a) * o)[..., None] * U[None] + (np.sin(a) * o * flat)[..., None] * W[None]
        def rad(ph, q, k): return (1 + .30 * np.sin(q * L * 1.9 - t * speed * .8 + ph * 23) + .22 * np.sin(q * L * 4.3 - t * speed * 1.6 + ph * 51)) * r * 10 * (.75 + .4 * sp[None]) * (1.30, 1.0, .50)[k] * (.7 + .6 * ((ph * 11.3) % 1)) * np.minimum(1, (1 - q) * 9 + .1)
        s.strands(fn, rad); return C


class Film:
    def __init__(s, work, w=1080, h=1920, samples=40):
        s.TL = json.load(open(f'{work}/timeline.json')); s.L = s.TL['lines']; s.ids = list(s.L); s.dur = s.TL['dur']
        s.sc, s.cam = new_scene(w, h, samples); root = s.sc.collection; s.root = root; M = s.M = base_mats(); s.S = Shiva(root, M); s.K = King(root, M); s.W = Water(root); s.sky = Sky(root)
        # ---- Kailash above a sea of clouds
        k = s.kail = coll('kailash', root)
        rock = clay('rock', '#7d6f9c', .7, .06, .6, .5, pattern='rock', col2='#f4f3fb', prints=False); far = clay('far', '#7a6aa8', .8, .03, .5, .06, pattern='rock', col2='#f2eefc', prints=False)
        def peak(X, Z): r = np.sqrt(X ** 2 + Z ** 2); e = np.clip((r - 2.6) / 9, 0, 1); return -9.5 * e ** 1.15 + (ridged(X, Z, 3, .5) - 1.25) * (.10 * np.clip((r - 1.2) / 1.5, 0, 1) + 2.2 * np.clip((r - 2.4) / 5, 0, 1)) * 1.0 - .02
        s.peakf = peak; grid_land(k, rock, 'peak', 14, 170, peak); s.peaks = []
        for i, (x, z, hh, w_) in enumerate([(-30, -46, 25, 17), (27, -56, 31, 19), (2, -92, 40, 28), (-62, -80, 34, 24), (66, -92, 38, 26), (-18, -30, 9, 9), (22, -30, 8, 9), (-44, 30, 22, 16), (46, 26, 24, 17), (0, 70, 30, 24)]):
            def f(X, Z, x=x, z=z, hh=hh, w_=w_, i=i): r = np.sqrt((X - x) ** 2 + (Z - z) ** 2) / w_; return -13 + hh * np.clip(1 - r, 0, 1) ** 1.25 * (.62 + .30 * ridged(X, Z, i + 20, 3.2 / w_)) * 1.15 - .4 * (r > 1)
            grid_land(k, far, f'far{i}', w_ * 1.05, 90, f, x, z, cut=-13.2)
        cm = s.cloudm = clay('cloud', '#ffffff', .85, .45, .25, .5, prints=False, sheen=.6, emit=.03); s.cmesh = [cloud_mesh(i) for i in range(6)]
        for m in s.cmesh: m.materials.append(cm)
        s.sea = coll('sea', root); R = random.Random(2)
        for i in range(210):
            a = R.uniform(0, TAU); r = 8.5 + 120 * R.random() ** 1.7; sc = R.uniform(1.6, 3.0) * (1 + r / 34); o = obj(f'sea{i}', s.cmesh[i % 6], s.sea); o.location = V(math.cos(a) * r, -7.0 - sc * .18 + R.uniform(-.5, .5) - r * .02, math.sin(a) * r); o.scale = (sc, sc * .9, sc * .62); o.rotation_euler = (0, 0, R.uniform(0, 6.3)); o['x'] = o.location.x
        fl = obj('floor', D.meshes.new('floor'), s.sea, cm); bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=64, radius=400); bm.to_mesh(fl.data); bm.free(); fl.location = V(0, -9.6, 0); s.floor = fl
        s.hole = coll('hole', root); s.ring = []       # the opening in the sky
        for i in range(46): a = i / 46 * TAU * 2 + R.uniform(-.2, .2); r = (8 if i < 23 else 13.5) + R.uniform(-1, 1); o = obj(f'ring{i}', s.cmesh[i % 6], s.hole); sc = R.uniform(2.3, 3.8) * (1 if i < 23 else 1.35); o.scale = (sc, sc, sc * .7); s.ring.append((o, a, r, R.uniform(-1.5, 1.5) + (0 if i < 23 else 1.6)))
        s.whoosh = coll('whoosh', root); s.wh = []
        for i in range(34): o = obj(f'wh{i}', s.cmesh[i % 6], s.whoosh); sc = R.uniform(.8, 2.2); o.scale = (sc, sc, sc * .8); s.wh.append((o, R.uniform(0, TAU), R.uniform(5.5, 15), R.uniform(0, 1)))
        # glow discs that always face the camera
        s.disc = coll('disc', root); s.halo = obj('halo', D.meshes.new('q'), s.disc, halo_mat('halo', '#ffd58a', 2.4, disc=True)); s.sun = obj('sund', D.meshes.new('q2'), s.disc, halo_mat('sund', '#ffe9bd', 9)); s.shock = obj('shock', D.meshes.new('q3'), s.disc, halo_mat('shock', '#dff4ff', 5, ring=True)); s.beam = obj('beam', D.meshes.new('q4'), s.disc, halo_mat('beam', '#cfeeff', 3))
        for o in (s.halo, s.sun, s.shock, s.beam): bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=1); bm.to_mesh(o.data); bm.free(); o.visible_shadow = False; o.visible_diffuse = False
        # petals + snow
        pm = lump(2, .1, 3); [setattr(v, 'co', Vector((v.co.x, v.co.y * .62, v.co.z * .16 + .12 * v.co.x ** 2))) for v in pm.vertices]; pc = coll('fall', root); lib = s.W.lib
        s.petA = points_cloud(pc, obj('petA', pm, lib, clay('pet', '#f2643d', .5, .4, .1, prints=False)), 'petalsA'); s.petB = points_cloud(pc, obj('petB', pm.copy(), lib), 'petalsB'); D.objects['petB'].data.materials.clear(); D.objects['petB'].data.materials.append(clay('pet2', '#ffc23c', .5, .4, .1, prints=False)); s.snow = points_cloud(pc, obj('snowm', ico(2), lib, clay('snowm', '#ffffff', .8, .3, 0, emit=.2)), 'snow')
        s.pu = R2.random((420, 8)); s.build_maze(); s.build_earth()

    # ------------------------------------------------ inside the matted hair
    def build_maze(s):
        c = s.maze = coll('maze', s.root); M = s.M; R = random.Random(8); s.ctr = lambda z: (2.2 * math.sin(z * .13), 1.8 * math.sin(z * .10 + 1))
        big = clay('hairbig', '#4a2c20', .5, .03, .7, .35, pattern='hair', prints=False, sheen=.6, coat=.2)
        s.mz = multitube(c, big, 44, 40, .62, 'maze', res=4, bres=6); q = np.linspace(0, 1, 40); P = np.zeros((44, 40, 3)); Rr = np.ones((44, 40))
        for i in range(44):
            a0 = i / 44 * TAU * 3; layer = i % 3; z = 14 - q * 74; tw = (-1) ** i * (.055 + .03 * rnd(i)); rr = 3.5 + layer * .95 + .55 * np.sin(q * 26 + i); a = a0 + z * tw
            cx = 2.2 * np.sin(z * .13); cy = 1.8 * np.sin(z * .10 + 1); P[i] = np.stack([cx + np.cos(a) * rr, cy + np.sin(a) * rr, z], 1); Rr[i] = 1 + .35 * rnd(i, 2) + .1 * np.sin(q * 30 + i)
        set_strands(s.mz, P, Rr)
        for j in range(9):      # loops that cross the way
            z = -4 - j * 6.2; cx, cy = s.ctr(z); a = R.uniform(0, TAU); pts = []
            for u in np.linspace(-1, 1, 7): off = 1.75 + .9 * u * u; pts.append(V(cx + math.cos(a) * u * 5.4 - math.sin(a) * off, cy + math.sin(a) * u * 5.4 + math.cos(a) * off, z + 1.2 * math.sin(u * 3 + j)))
            tube(c, big, pts, .5, [1, 1.05, 1.1, 1, 1.1, 1.05, 1], res=8)

    # ------------------------------------------------ the earth: valley, chariot, horses
    def build_earth(s):
        c = s.earth = coll('earth', s.root); M = s.M; s.px = lambda z: 4.2 * math.sin(z * .055) + 1.6 * math.sin(z * .12 + 1); pxn = lambda z: 4.2 * np.sin(z * .055) + 1.6 * np.sin(z * .12 + 1)
        grass = clay('grass', '#4c9a22', .75, .12, .5, .35, prints=False, sheen=.7); hill = clay('hill', '#4f9450', .8, .08, .5, .1, prints=False, sheen=.7)
        def f(X, Z): d = np.abs(X - pxn(Z)); b = np.clip((d - 2.6) / 6, 0, 1); return -.62 + .62 * np.clip((d - 1.7) / 1.1, 0, 1) ** 1.5 + b ** 1.4 * (2.2 + 3.2 * (ridged(X, Z, 9, .07, 3) - .7)) + np.clip((d - 22) / 30, 0, 1) * 13
        s.ef = f; grid_land(c, grass, 'valley', 62, 260, f, 0, -30)
        far = clay('far2', '#7f78b8', .8, .03, .5, .06, pattern='rock', col2='#f6f3ff', prints=False)
        for i, (x, z, hh, w_) in enumerate([(-34, -100, 40, 30), (12, -118, 54, 38), (56, -100, 42, 32), (-78, -92, 38, 34)]):
            def g(X, Z, x=x, z=z, hh=hh, w_=w_, i=i): r = np.sqrt((X - x) ** 2 + (Z - z) ** 2) / w_; return -2 + hh * np.clip(1 - r, 0, 1) ** 1.2 * (.62 + .3 * ridged(X, Z, i + 40, 3.2 / w_))
            grid_land(c, far, f'ef{i}', w_ * 1.05, 90, g, x, z)
        tr = [clay('leaf0', '#3f8a3a', .7, .15, .5, 1.2, sheen=.7), clay('leaf1', '#8bbf3f', .7, .15, .5, 1.2, sheen=.7), clay('leaf2', '#ee9ab2', .7, .3, .5, 1.2, sheen=.7)]; tk = clay('trunk', '#7a4a2e', .7, .05, .6, 2); meshes = []
        tmp = coll('tmp', s.root)
        for i in range(3): meshes.append(fuse(tmp, tr[i], [('b', (0, 1.55, 0), (.75, .68, .75)), ('b', (.45, 1.25, .2), (.5, .45, .5)), ('b', (-.45, 1.3, .1), (.52, .47, .52)), ('b', (.1, 1.35, -.45), (.5, .45, .5)), ('b', (-.05, 2.0, .05), (.48, .42, .48))], .06, 3).data)
        show(tmp, False); tkm = fuse(tmp, tk, [('c', (0, .55, 0), .20, .11, 1.3, 1)], .04, 2).data; R = random.Random(12)
        for i in range(260):
            z = R.uniform(-88, 26); sd = R.choice((-1, 1)); x = s.px(z) + sd * (3.9 + 26 * R.random() ** 1.6); y = float(f(np.array([x]), np.array([z]))[0]); sc = R.uniform(.7, 1.5); k = R.choices((0, 1, 2), (5, 3, 2))[0]
            for m in (meshes[k], tkm): o = obj(f'tr{i}', m, c); s.__dict__.setdefault('trees', []).append((o, np.array((x, z)), sc)); o.location = V(x, y - .05, z); o.scale = (sc,) * 3; o.rotation_euler = (0, 0, i)
        # chariot (origin on the ground between the wheels, facing +z)
        ch = s.char = empty('chariot', c); G = M['gold']; red = clay('chred', '#b3262a', .45, .1, .25, 1.2, coat=.3); wood = clay('wood', '#8a5230', .6, .05, .4, 1.5)
        fuse(c, red, [('b', (0, .72, 0), (.72, .12, .66)), ('b', (0, 1.0, .56), (.68, .36, .10)), ('b', (-.66, .92, .05), (.09, .28, .5)), ('b', (.66, .92, .05), (.09, .28, .5))], .035, 3, ch)
        tube(c, G, [V(-.68, 1.12, -.42), V(-.7, 1.2, .1), V(-.66, 1.32, .55), V(0, 1.44, .68), V(.66, 1.32, .55), V(.7, 1.2, .1), V(.68, 1.12, -.42)], .055, parent=ch); ball(c, G, (0, 1.05, .68), (.17, .17, .05), parent=ch)
        tube(c, wood, [V(0, .68, .3), V(0, .66, 1.2), V(0, .86, 2.5)], .06, parent=ch); s.wh_ = []
        for k in (-1, 1):
            w = empty('wheel', c, ch); w.location = V(k * .9, .62, -.05); s.wh_.append(w); tube(c, G, [V(0, math.cos(a) * .56, math.sin(a) * .56) for a in np.linspace(0, TAU, 25)[:-1]], .07, closed=True, parent=w); ball(c, G, (0, 0, 0), (.12, .14, .14), parent=w)
            for j in range(8): a = j / 8 * TAU; tube(c, wood, [V(0, 0, 0), V(0, math.cos(a) * .3, math.sin(a) * .3), V(0, math.cos(a) * .54, math.sin(a) * .54)], .04, parent=w)
        tube(c, G, [V(-.55, 1.0, -.5), V(-.55, 2.2, -.52), V(-.55, 3.3, -.55)], .035, parent=ch); s.flag = tube(c, M['saffron'], [V(-.55, 3.1, -.6)] * 6, .2, [1, 1, .9, .7, .45, .1], ch); s.flag.scale = (1, 1, 1)
        hs = clay('horse', '#f7efe4', .55, .25, .3, 1.2, sheen=.5); mane = clay('mane', '#e4b04a', .5, .1, .6, 1.5, pattern='hair', prints=False); s.horses = []
        for k in (-1, 1):
            h = empty('horse', c, ch); h.location = V(k * .56, 0, 2.35); fuse(c, hs, [('b', (0, .92, -.05), (.30, .32, .55)), ('b', (0, 1.22, .42), (.19, .36, .22), (.45, 0, 0)), ('b', (0, 1.58, .62), (.23, .24, .28)), ('b', (0, 1.44, .86), (.16, .15, .19)), ('b', (-.12, 1.84, .54), (.05, .12, .05)), ('b', (.12, 1.84, .54), (.05, .12, .05))], .03, 5, h)
            for e in (-1, 1): ball(c, M['eye'], (e * .195, 1.62, .76), (.045, .065, .05), parent=h, sub=3); ball(c, M['blush'], (e * .15, 1.46, .97), (.045, .03, .03), parent=h, sub=2)
            tube(c, mane, [V(0, 1.84, .62), V(0, 1.86, .42), V(0, 1.6, .22), V(0, 1.28, .08)], .10, [.7, 1.1, 1.1, .6], h); tube(c, mane, [V(0, 1.05, -.55), V(0, 1.1, -.78), V(0, .8, -.92), V(0, .5, -.9)], .11, [.7, 1.1, 1.1, .3], h); tube(c, M['red'], [V(math.cos(a) * .23, 1.12 + .10 * math.sin(a), .40 + math.sin(a) * .22) for a in np.linspace(0, TAU, 17)[:-1]], .04, closed=True, parent=h)
            lg = [tube(c, hs, [Vector()] * 3, .085, [1.15, 1, .9], h) for _ in range(4)]; hf = [ball(c, wood, (0, 0, 0), (.095, .06, .105), parent=h, sub=3) for _ in range(4)]; s.horses.append((h, lg, hf, k))
        s.reins = [tube(c, wood, [Vector()] * 4, .016, parent=ch) for _ in (0, 1)]

    def drive(s, t, z, bump=1.):
        x, x2 = s.px(z), s.px(z + .6); yaw = math.atan2(x2 - x, .6); s.char.location = V(x, -.60 + .035 * abs(math.sin(t * 9)) * bump, z); s.char.rotation_euler = (0, 0, yaw)
        for w in s.wh_: w.rotation_euler = (-t * 9 % TAU, 0, 0)
        for (h, lg, hf, k) in s.horses:
            ph = t * 13 + k * .9; h.location.z = .09 + .11 * math.sin(ph); h.rotation_euler = (.06 * math.cos(ph), 0, 0)
            for i in range(4):
                fr = i < 2; sx = (-1, 1)[i % 2] * .15; a = math.sin(ph + (0 if fr else 2.2) + (i % 2) * .7) * .75; hx, hz = sx, (.30 if fr else -.36); L = .42; kn = (hx, .74 - L * math.cos(a), hz + L * math.sin(a)); b = a - .5 - .4 * math.cos(ph + i); ft = (hx, kn[1] - .36 * math.cos(b), kn[2] + .36 * math.sin(b)); retube(lg[i], [V(hx, .82, hz), V(*kn), V(*ft)]); hf[i].location = V(*ft)
        retube(s.flag, [V(-.55 - .02 * i, 3.1 + .10 * math.sin(t * 8 - i * 1.1) * i / 5, -.6 - i * .22) for i in range(6)])
        for i, r in enumerate(s.reins): k = (-1, 1)[i]; retube(r, [V(k * .16, 1.72, .42), V(k * .3, 1.5, 1.1), V(k * .45, 1.45, 2.0), V(k * .56, 1.42, 3.05)])
        return x, yaw

    # ------------------------------------------------ helpers
    def petals(s, t, c, on=1., box=(9, 9, 7), v=.9):
        u = s.pu; y = c[1] + box[1] * (((u[:, 1] - t * v * (.08 + .05 * u[:, 2])) % 1) - .4); P = np.stack([c[0] + (u[:, 0] - .5) * box[0] + .4 * np.sin(t * 1.4 + u[:, 3] * 9), y, c[2] + (u[:, 4] - .5) * box[2]], 1); P[:, 2] = np.where((np.abs(P[:, 0] - c[0]) < 1.9) & (P[:, 2] > -1.4), -2.2 - 1.5 * u[:, 3], P[:, 2]); a = t * (1 + 2 * u[:, 5]) + u[:, 6] * 9; Dn = np.stack([np.sin(a), np.cos(a * .8), np.cos(a)], 1); S = (.055 + .05 * u[:, 7]) * on
        set_points(s.petA, P[:60], S[:60], Dn[:60]); set_points(s.petB, P[60:120], S[60:120], Dn[60:120])

    def snowfall(s, t, c, on=1.):
        u = s.pu; P = np.stack([c[0] + (((u[:, 0] + t * .35) % 1) - .5) * 9, c[1] + 8 * (((u[:, 1] - t * .55 * (.6 + u[:, 2])) % 1) - .35), c[2] + (u[:, 4] - .5) * 8], 1); set_points(s.snow, P, (.018 + .035 * u[:, 7]) * on)

    def face_cam(s, o, p, size, col=None, power=None, a=1., tilt=None):
        o.hide_render = a <= .003; o.location = p; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (s.cam.location - p).to_track_quat('Z', 'Y') if tilt is None else tilt; o.scale = (size,) * 3; n = o.data.materials[0].node_tree.nodes; n['a'].inputs[1].default_value = a
        if col: n['e'].inputs[0].default_value = hexc(col)
        if power: n['e'].inputs[1].default_value = power

    def ringclouds(s, t, y, k=1., x=0, z=0):
        for o, a, r, dy in s.ring: a2 = a + t * .22 * (9 / r); o.location = V(x + math.cos(a2) * r * k, y + dy, z + math.sin(a2) * r * k); o.rotation_euler = (0, 0, -a2)

    def seaclouds(s, t, push=0., hole=0.):
        for i, o in enumerate(s.sea.objects):
            if 'x' not in o: continue
            if 'y0' not in o: o['y0'] = o.location.y; o['z0'] = o.location.z
            x, y = o['x'], o['y0']; r = math.hypot(x, y); f = 1 + push * 9 / max(r, 4) * math.exp(-((r - 14) / 26) ** 2); o.location.x = x * f + .5 * math.sin(t * .2 + i); o.location.y = y * f; o.location.z = o['z0'] + .15 * math.sin(t * .5 + i) + push * 1.2 * math.exp(-((r - 15) / 10) ** 2)

    def haze(s, near, far): set_fog(tuple(x * .72 for x in s.sky.el[1].color[:3]) + (1,), near, far, .985)

    def shiva_at(s, x=0, y=0, z=0, sc=1., yaw=0., tilt=0., roll=0.):
        r = s.S.root; r.location = V(x, y + 1.32 * sc, z); r.scale = (sc,) * 3; r.rotation_euler = (0, 0, yaw); s.S.head.rotation_euler = (tilt, roll, 0)

    def king_at(s, x, y, z, sc=1.1, yaw=0., parent=None):
        r = s.K.root; r.parent = parent; r.location = V(x, y, z); r.scale = (sc,) * 3; r.rotation_euler = (0, 0, yaw)

    def crown(s, sc=1.): return (0, (1.32 + 4.1) * sc, -.1)

    def frame(s, t):
        k = s.ids[0]
        for i in s.ids:
            if t >= s.L[i]['s0']: k = i
        x = s.L[k]; s0, s1 = x['s0'], min(x['s1'], s.dur); p = pr(t, s0, s1); T = t - s0
        for c in (s.S.c, s.K.c, s.W.c, s.kail, s.sea, s.hole, s.whoosh, s.maze, s.earth): show(c, False)
        for o in (s.petA, s.petB, s.snow): set_points(o, np.zeros((0, 3)), np.zeros(0))
        for o in (s.halo, s.sun, s.shock, s.beam): o.hide_render = True
        s.S.head.rotation_euler = (0, 0, 0); s.K.lean.rotation_euler = (0, 0, 0); s.sky.fill.data.size = 6
        getattr(s, 'sh_' + k)(t, T, p, s1 - s0)
        for o in (s.sky.fill, s.sky.kick, *s.sky.pt, s.sky.key, s.sky.rim): o.hide_render = o.data.energy <= 0
        return k, p

    GOLD = ['#4a2a66', '#ff8a3c', '#5a55b8', '#141c66']; NIGHT = ['#241a4d', '#7b3fa0', '#232a7e', '#060824']; DAWN = ['#a5587e', '#ffac5e', '#5f86e6', '#1c3fae']; STORM = ['#16306e', '#2f6cc0', '#173a8c', '#050d33']

    # ================= SHOTS
    def sh_hook(s, t, T, p, d):
        """Low angle: a river as big as the sky falls towards tiny Shiva on the mountain top."""
        for c in (s.S.c, s.W.c, s.kail, s.sea, s.hole): show(c, True)
        s.sky.set(s.STORM, sun=(0, .75, -.7), sunc='#8fd0ff', sunp=1.1, power=7, stars=.5, key=(1.5, 9, 3), keyc='#bfe2ff', keyp=3.4, rim=(-4, 3, -6), rimc='#ff9a5a', rimp=5.5); s.haze(40, 260)
        s.shiva_at(tilt=-.30); s.S.pose('open', 'openL', breath=.03 * math.sin(t * 2)); s.S.set_locks(t, .75, .25, .22); s.S.f.set(1, 'calm'); s.seaclouds(t)
        head = lerp(13.2, 6.5, p ** 1.8); s.W.column(t, 56, head, r=2.6, spin=.9, speed=16, flare_top=2.2); s.W.burst(t, (0, head + .3, 0), 1.1, 700, 1.9, up=.55); s.ringclouds(t * 2.5, 47, 1.25)
        e = ez(p); pos = V(lerp(2.6, -1.2, e), lerp(1.0, .7, e), lerp(12.6, 9.6, e)); look(s.cam, pos, V(0, lerp(6.6, 5.2, e), 0), 64, roll=lerp(.05, -.03, e))
        s.sky.light(s.sky.fill, V(-3, 1, 9), V(0, 3, 0), '#ffb98a', 800); s.sky.light(s.sky.pt[0], V(0, head - 1.5, 1.2), V(0, 0, 0), '#6fd0ff', 900); s.face_cam(s.beam, V(0, 47, -3), 34, a=.65)

    def sh_penance(s, t, T, p, d):
        """One toe, one year: suns and moons race past while the king never moves."""
        for c in (s.K.c, s.kail, s.sea): show(c, True)
        a = .5 + p * (6.5 * math.pi - .5); day = .5 + .5 * math.sin(a); el = math.sin(a); az = math.cos(a); cs = [mixc(n, g, ez(day)) for n, g in zip(s.NIGHT, s.DAWN)]
        s.sky.set(cs, sun=(az, .15 + .5 * abs(el), -.75), sunc='#ffb35e', sunp=day, power=14, stars=1.2 * (1 - day), key=(az * 6, 2 + 5 * abs(el), 4), keyc='#ffd9a6' if el > 0 else '#8fb0ff', keyp=lerp(1.3, 4.2, day), rim=(-az * 5, 3, -5), rimc='#ff9b66', rimp=3); s.haze(30, 260)
        s.king_at(0, .02, 0, 1.35, 0); s.K.pose('up', leg=1, wind=.45 + .3 * math.sin(t * 3), t=t); s.K.f.set(0, 'calm'); s.K.lean.rotation_euler = (0, .012 * math.sin(t * 2.2), 0); s.seaclouds(t * 5)
        snow = max(0, math.sin((p - .30) * TAU * 1.1)) if .28 < p < .75 else 0; s.snowfall(t, (0, 2, 0), snow)
        if p > .72: s.petals(t, (0, 2.5, 0), ez((p - .72) * 6), (8, 8, 6), 2)
        an = lerp(-.95, .55, ez(p)); r = lerp(11.2, 9.6, p); look(s.cam, V(math.sin(an) * r, lerp(.9, 1.7, p), math.cos(an) * r), V(0, 1.75, 0), 45, fstop=2.2, focus=r); s.sky.light(s.sky.fill, s.cam.location + V(-2, 2, 0), V(0, 2, 0), '#cfdcff', 170)
        ma = p * TAU * 1.5; mp = V(math.cos(a) * 26, 6 + 15 * el, -48); s.face_cam(s.sun, mp, 9 if el > 0 else 5, '#ffdf9e' if el > 0 else '#dfe9ff', 7 if el > 0 else 3, a=cl(abs(el) * 2))

    def sh_yes(s, t, T, p, d):
        """Close up: Shiva opens his eyes and blesses."""
        for c in (s.S.c, s.kail, s.sea): show(c, True)
        s.sky.set(s.GOLD, sun=(.0, .28, -1), sunc='#ffb14d', sunp=1.4, power=6, stars=.25, key=(-5, 5, 6), keyc='#ffe3c0', keyp=3.6, rim=(4, 3, -5), rimc='#ffa04a', rimp=7); s.haze(30, 260)
        op = ez(pr(p, .10, .24)); s.shiva_at(tilt=.05 * (1 - op)); s.S.pose('rest', 'hold', 'bless', back(pr(p, .22, .48), 1.1), .02 * math.sin(t * 2)); s.S.f.set(op if op > .02 else 0, 'calm', smile=1 + .4 * op); s.S.set_locks(t, 0, 0, .16); s.seaclouds(t)
        an = lerp(.42, -.16, ez(p)); r = lerp(8.6, 7.4, ez(p)); look(s.cam, V(math.sin(an) * r + .2, 2.9, math.cos(an) * r), V(.2, 2.55, 0), 44, fstop=2., focus=r - .6); s.sky.light(s.sky.fill, V(-4, 4, 7), V(0, 3.5, 0), '#d6e2ff', 300)
        s.face_cam(s.halo, V(0, 4.0, -1.5), 3.2 + .06 * math.sin(t * 3), '#ffce73', 2.6, a=.25 + .75 * op); s.petals(t, (0, 4, 0), op, (8, 8, 7))

    def sh_fall(s, t, T, p, d):
        """We fall together with the river out of the opening in the sky."""
        for c in (s.W.c, s.hole, s.whoosh, s.sea, s.kail): show(c, True)
        s.sky.set(s.STORM, sun=(.3, .9, -.5), sunc='#a7dcff', sunp=1.6, power=5, stars=.8, key=(3, 8, 5), keyc='#d8efff', keyp=4.4, rim=(-5, 2, -5), rimc='#ff8a4a', rimp=6); s.haze(50, 260)
        top = 150; open_ = ez(pr(p, 0, .16)); head = top - 4 - 122 * ei(pr(p, .06, 1.12)) ** .72; s.ringclouds(t * 3, top - 2, .55 + .7 * open_)
        s.W.column(t, top + 14, head, r=2.5, spin=1.6, speed=20, flare_top=1.2); s.W.burst(t * 1.4, (0, head + .8, 0), 1.35, 900, 2.6, up=1.6)
        for o, a, r, u in s.wh: y = head - 16 + ((u * 60 + T * 26) % 60); o.location = V(math.cos(a) * r, y, math.sin(a) * r); o.rotation_euler = (0, 0, a * 3)
        an = lerp(-.5, .9, p); e = ez(pr(p, .12, .55)); r = 15.5; cy = lerp(top - 17, head + 11, e); sh = .10 * math.sin(t * 47) * p; look(s.cam, V(math.sin(an) * r, cy + sh, math.cos(an) * r), V(0, lerp(top - 6, head - 1.0, e) + sh, 0), 60, roll=lerp(.12, -.16, p)); s.face_cam(s.beam, V(0, top + 12, -4), 26, a=.8 * open_)
        s.sky.light(s.sky.pt[0], V(0, head - 2, 3), V(0, 0, 0), '#7fd6ff', 1500); s.seaclouds(t)

    def sh_pride(s, t, T, p, d):
        """Ganga's own eyes: diving at the tiny figure on the peak."""
        for c in (s.S.c, s.kail, s.sea, s.whoosh, s.W.c): show(c, True)
        s.sky.set(s.STORM, sun=(.2, .9, -.4), sunc='#a7dcff', sunp=1.2, power=5, key=(3, 9, 4), keyc='#e6f1ff', keyp=4.2, rim=(-5, 3, -4), rimc='#ff9250', rimp=5); s.haze(45, 260)
        e = pr(p, 0, 1) ** 1.35; h = 56 * (8.9 / 56) ** (p ** 1.15); s.shiva_at(tilt=-.95); s.S.pose('open', 'openL'); s.S.set_locks(t, .55 + .2 * p, -.4, .35); s.S.f.set(1, 'calm'); s.seaclouds(t * 2)
        for o, a, r, u in s.wh: y = h + 4 - ((u * 60 - T * 34) % 60); o.location = V(math.cos(a) * (r + 3.5), y, math.sin(a) * (r + 3.5))
        sp = lerp(.7, -.25, ez(p)); look(s.cam, V(.6 * math.sin(t * 3) * (1 - e), h, lerp(6.5, 5.2, e)), V(0, lerp(0, 4.2, e), lerp(0, .2, e)), lerp(66, 58, e), roll=sp)
        # streaks of water racing down at the edge of the view
        def fn(ph, q, k): a = ph * TAU + .8 * sp + .25 * np.sin(q * 4 + t * 5 + ph * 9) + k * .3; rr = 2.9 + .35 * k + 1.1 * ((ph * 7.7) % 1) + .25 * np.sin(q * 11 - t * 14 + ph * 17); return np.stack([np.cos(a) * rr, h + 2.0 - q * lerp(20, 3.2, e) * (.6 + .5 * ((ph * 5.3) % 1)) + 0 * a, lerp(6.5, 5.2, e) * (1 - q * .35) + np.sin(a) * rr], -1)
        s.W.hide(False, False, True); s.W.strands(fn, lambda ph, q, k: (.8 + .45 * np.sin(q * 22 - t * 26 + ph * 40)) * .85 * np.minimum(1, (1 - q) * 3))
        u = s.W.u[:500]; a = u[:, 0] * TAU; rr = lerp(1.6, 2.6, e) + 3.4 * u[:, 1]; y = h + 2 - ((u[:, 2] * 24 - T * 9) % 24) * lerp(1, .24, e); zc = lerp(6.5, 5.2, e); sz = .03 + .07 * u[:, 3] ** 3; set_points(s.W.drop, np.stack([np.cos(a) * rr, y, zc * .8 + np.sin(a) * rr], 1), np.stack([sz, sz, sz * 4], 1), np.tile([0, 1., 0], (500, 1))); s.sky.light(s.sky.fill, V(0, h + 2, 6), V(0, 3, 0), '#cfe6ff', lerp(200, 700, e))

    def sh_catch(s, t, T, p, d):
        """Impact, the whole river winds into his hair, and he only smiles."""
        for c in (s.S.c, s.kail, s.sea, s.W.c): show(c, True)
        hit = .30; q = T - hit; cs = [mixc(a, b, ez(pr(p, .35, .95))) for a, b in zip(s.STORM, s.GOLD)]
        s.sky.set(cs, sun=(0, .45, -1), sunc='#ffc07a', sunp=.4 + ez(p), power=6, stars=.4, key=(-4, 7, 6), keyc='#fff0dc', keyp=4.0, rim=(4, 4, -5), rimc='#ffa35c', rimp=7); s.haze(35, 260)
        c = s.crown(); end = d * .66; tail = ez(pr(T, end * .45, end)); top = lerp(46, c[1] + .5, tail); bot = c[1] - .25 if q > 0 else lerp(14, c[1], pr(T, 0, hit)); kick = math.exp(-max(q, 0) * 3) if q > 0 else 0
        s.shiva_at(0, -.10 * kick, 0, tilt=-.10 * kick); s.S.pose('open', 'hold', 'rest', ez(pr(p, .7, .95)), .02 * math.sin(t * 2)); sp = lerp(.75, 1., ez(q * 3)) * (1 - ez(pr(T, end * .8, d * .95))); s.S.set_locks(t * (1 + 2 * kick), sp, -.15 - .4 * kick, .2 + .3 * kick); s.S.f.set(1 if q < 0 or q > .5 else .1, 'calm', smile=1 + .3 * p)
        rr = lerp(1.75, .28, tail ** 1.5)
        if tail < .995:
            s.W.column(t, top, bot, r=max(rr * .62, .26) if q > 0 else 1.5, spin=2.4, speed=15, flare_top=1.4 * (1 - tail), wrap=(1.9, lerp(3.0, .55, tail), .12, 1.25) if q > 0 else None, z=c[2], thick=lerp(.46, .42, tail) if q > 0 else 1, rag=4.5 * (1 - tail) * (tail > 0)); s.W.burst(t, c, lerp(1.0, .25, ez(q * .5)), int(900 * (1 - tail) + 40) if q > 0 else 1, lerp(1.6, .6, ez(q)), up=.8)
        s.seaclouds(t, push=ez(q * 1.2) * math.exp(-max(q, 0) * .35) if q > 0 else 0)
        an = lerp(-.55, .38, ez(p)); r = lerp(10.4, 8.6, ez(pr(p, .15, 1))); sh = .16 * kick; look(s.cam, V(math.sin(an) * r + sh * math.sin(t * 61), lerp(1.6, 3.4, ez(p)) + sh * math.sin(t * 53), math.cos(an) * r), V(.15, lerp(4.5, 2.6, ez(pr(p, .2, 1))), 0), lerp(60, 47, ez(p)), roll=.05 * math.sin(t * 40) * kick, fstop=3.2, focus=r)
        s.sky.light(s.sky.pt[0], V(0, c[1] + .9, 1.9), V(0, 0, 0), '#7fd6ff', 700 * (1 - tail)); s.sky.light(s.sky.fill, V(-4, 3, 7), V(0, 3.4, 0), '#ffe2c4', 360)
        if tail >= .995: s.W.hide()
        if q > 0: s.face_cam(s.halo, V(0, 4.0, -1.6), 3.2, '#ffce73', 2.6, a=ez(pr(p, .6, .95)))
        else: s.face_cam(s.beam, V(0, 40, -3), 20, a=.7)

    def sh_lost(s, t, T, p, d):
        """Inside the matted hair: a glowing river, lost in a dark endless maze."""
        for c in (s.maze, s.W.c): show(c, True)
        s.sky.set(['#050308'] * 4, sunp=0, strength=.3, key=(0, 1, 1), keyp=0, rimp=0); set_fog(hexc('#0b0610'), 10, 44, .97)
        zc = 6 - p * 34; hz = zc - 9.5 - 5 * ez(p); pts = []
        for i in range(30): z = zc + 5 - i / 29 * (zc + 5 - hz); cx, cy = s.ctr(z); a = z * .42 + .4 * math.sin(t); rr = 1.55 + .3 * math.sin(z * .5 + t); pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr, z))
        s.W.path(t, pts, w=.42, r=.085, speed=9, spread=[1, 1, 1, 1.1, 1.5, .5]); s.W.foam.hide_render = False; hx = pts[-1]; s.W.burst(t * 1.3, hx, .42, 420, .62, up=1.)
        cx, cy = s.ctr(zc); tx, ty = s.ctr(zc - 9); look(s.cam, V(cx + .35 * math.sin(t * 1.3), cy + .3 * math.cos(t * 1.1), zc), V(tx, ty, zc - 9), 74, roll=lerp(-.5, .75, p))
        s.sky.light(s.sky.pt[0], V(hx[0], hx[1], hx[2] + .8), V(0, 0, 0), '#4fc4ff', 1700); m = pts[14]; s.sky.light(s.sky.pt[1], V(*m), V(0, 0, 0), '#3aa0ff', 700); s.sky.light(s.sky.fill, V(cx, cy + 1, zc + 2), V(tx, ty, zc - 9), '#ff9a52', 260); s.sky.fill.data.size = 2

    def stream(s, t, g=1.):
        """The slender Ganga of every temple picture: an arc from the topknot."""
        c = (-.10, 1.32 + 4.18, .02); pts = [c]
        for i in range(1, 34): u = i / 33 * 1.62 * g; pts.append((c[0] - 1.55 * u, c[1] + 1.75 * u - 3.05 * u * u, c[2] + .75 * u))
        return pts

    def sh_release(s, t, T, p, d):
        """The king folds his hands, Shiva lets one gentle stream go."""
        for c in (s.S.c, s.K.c, s.kail, s.sea, s.W.c): show(c, True)
        s.sky.set(s.DAWN, sun=(.55, .25, -1), sunc='#ffc26e', sunp=1.2, power=7, key=(-5, 6, 6), keyc='#ffeccf', keyp=4.2, rim=(5, 3, -5), rimc='#ffb067', rimp=6); s.haze(30, 260)
        s.shiva_at(yaw=-.12, roll=.03 * math.sin(t)); s.S.pose('rest', 'hold', 'bless', back(pr(p, .35, .55), 1.1), .02 * math.sin(t * 2)); s.S.set_locks(t, 0, 0, .16); s.S.f.set(.1 if 2.0 < T < 2.12 else 1, 'joy', smile=1.35); s.seaclouds(t)
        s.king_at(-1.85, .0, 2.7, 1.05, 1.9); s.K.pose('namaste', wind=.5, t=t); s.K.lean.rotation_euler = (.12 + .08 * math.sin(t * 2), 0, 0); s.K.f.set(1, 'joy')
        g = ez(pr(p, .42, .80))
        if g > .01: pts = s.stream(t, g); s.W.path(t, pts, w=.15, r=.042, speed=7, spread=[.7, .9, 1.1, 1.5]); s.W.foam.hide_render = False; s.W.burst(t, pts[-1], .32, 260, .5)
        else: s.W.hide()
        an = lerp(.30, -.12, ez(p)); r = lerp(10.6, 9.6, ez(p)); look(s.cam, V(math.sin(an) * r - .55, lerp(2.4, 3.1, ez(p)), math.cos(an) * r), V(-.55, 2.0, .4), 50, fstop=4, focus=r - .5); s.sky.light(s.sky.fill, V(-5, 4, 8), V(-.5, 3, 0), '#dbe6ff', 420); s.petals(t, (-.5, 4, 1), g, (9, 9, 7)); s.face_cam(s.halo, V(0, 4.0, -1.6), 3.2, '#ffdc92', 2.2, a=.8)

    def sh_earth(s, t, T, p, d):
        """The chariot races ahead, the river thunders behind it through the green valley."""
        for c in (s.K.c, s.earth, s.W.c): show(c, True)
        s.sky.set(s.DAWN, sun=(-.3, .22, -1), sunc='#ffcf86', sunp=1.0, power=8, key=(5, 6, 5), keyc='#fff0d2', keyp=5.0, rim=(-5, 4, -6), rimc='#ffbe78', rimp=5); s.haze(28, 260)
        z = -34 + T * 9.5; x, yaw = s.drive(t, z); s.king_at(0, .80, .02, 1.0, 0, parent=s.char); s.K.pose('reins', wind=1, t=t); s.K.f.set(1, 'joy', smile=1.5); s.K.lean.rotation_euler = (.10 + .03 * math.sin(t * 9), 0, 0)
        front = z - 3.6; pts = []
        for i in range(40): zz = front - i * 1.25; crest = 2.3 * math.exp(-((i - 1.4) / 2.0) ** 2); pts.append((s.px(zz), -.10 + crest + .12 * math.sin(zz * .8 - t * 5), zz))
        s.W.path(t, pts[::-1], w=1.9, r=.27, speed=11, spread=[1.1] * 8 + [1.15, .9], flat=.30); s.W.foam.hide_render = False; f = pts[0]; s.W.burst(t * 1.2, (f[0], 1.5, f[2] - .4), .55, 520, 1.25, up=.9)
        r = lerp(8.0, 10.5, ez(p)); an = lerp(.26, -.42, ez(p)); fx, fz = s.px(z + 1), z + 1; look(s.cam, V(fx + math.sin(an) * r, lerp(.9, 4.2, ez(p)), fz + math.cos(an) * r), V(fx, lerp(.9, .2, p), fz - 1.0), 52, fstop=5.6, focus=r - 1, roll=.03 * math.sin(t * 2)); s.sky.light(s.sky.fill, s.cam.location + V(-3, 3, 0), V(fx, 1.5, fz), '#dfeaff', 380)
        ca = np.array((s.cam.location.x, -s.cam.location.y)); ve = np.array((x, z - 2)) - ca
        for o, xz, sc in s.trees: h = cl(float((xz - ca) @ ve / (ve @ ve))); o.hide_render = bool(np.linalg.norm(ca + ve * h - xz) < 1.4 + 1.3 * sc or np.linalg.norm(ca - xz) < 5.0)
        s.petals(t, (fx, 3, fz), 1, (10, 8, 9), 2)

    def sh_end(s, t, T, p, d):
        """Gangadhara: the picture to remember."""
        for c in (s.S.c, s.kail, s.sea, s.W.c): show(c, True)
        s.sky.set(s.GOLD, sun=(0, .30, -1), sunc='#ffb95c', sunp=1.7, power=5, stars=.5, key=(-5, 6, 6), keyc='#ffe9cc', keyp=4.0, rim=(4, 4, -5), rimc='#ffab55', rimp=8); s.haze(30, 260)
        s.shiva_at(); s.S.pose('bless', 'hold', breath=.025 * math.sin(t * 2)); s.S.set_locks(t, 0, 0, .18); s.S.f.set(blink(T), 'joy', smile=1.4); s.seaclouds(t); pts = s.stream(t); s.W.path(t, pts, w=.17, r=.046, speed=7, spread=[.7, .9, 1.1, 1.6]); s.W.foam.hide_render = False; s.W.burst(t, pts[-1], .35, 300, .55)
        an = lerp(-.42, .16, ez(p * .9)); r = lerp(7.4, 10.8, ez(p)); look(s.cam, V(math.sin(an) * r, lerp(2.6, 1.1, ez(p)), math.cos(an) * r), V(0, lerp(3.0, 2.45, ez(p)), 0), 48, fstop=2.8, focus=r - .3); s.sky.light(s.sky.fill, V(-4, 4, 8), V(0, 3.2, 0), '#d6e2ff', 400); s.face_cam(s.halo, V(0, 4.0, -1.8), 3.7 + .08 * math.sin(t * 2.5), '#ffcf78', 3.0, a=1); s.petals(t, (0, 4, 0), 1, (9, 10, 8))


def blink(T, a=1.4): return .1 if a < T % 3.1 < a + .11 else 1.
