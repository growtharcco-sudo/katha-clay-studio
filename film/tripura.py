"""Film 011: Tripurari (Shiva Purana, Rudra Samhita, Yuddha Khanda 1, 8, 10). Three cities, one arrow, and Ganesha first.
Not shown on purpose: no asura, no burning people. Vishnu as the arrow = golden blue light; the voice = light from above."""
from ganga import *
from bpy_extras.object_utils import world_to_camera_view
from cast2 import Ganesha, ganesha_mats


def joined(c, mat, parts, name, parent=None):
    """Many simple shapes in one crisp mesh: ('b', pos, size), ('c', pos, r0, r1, h), ('t', pos, R, r) torus."""
    bm = bmesh.new()
    for p in parts:
        t = bmesh.new()
        if p[0] == 'b': bmesh.ops.create_icosphere(t, subdivisions=2 if max(p[2]) < .2 else 3, radius=1.); Mx = Matrix.Translation(V(*p[1])) @ Matrix.Diagonal((p[2][0], p[2][2], p[2][1], 1))
        else: bmesh.ops.create_cone(t, segments=20 if max(p[2], p[3]) < .6 else 56, radius1=p[2], radius2=p[3], depth=p[4], cap_ends=True); bmesh.ops.bevel(t, geom=[e for e in t.edges if len(e.link_faces) == 2 and e.calc_face_angle() > .9], offset=min(.05, p[4] * .2), segments=2, affect='EDGES'); Mx = Matrix.Translation(V(*p[1]))
        bmesh.ops.transform(t, matrix=Mx, verts=t.verts); me = D.meshes.new('t'); t.to_mesh(me); t.free(); bm.from_mesh(me); D.meshes.remove(me)
    me = D.meshes.new(name); bm.to_mesh(me); bm.free(); smooth(me); o = obj(name, me, c, mat, parent); return o


class City:
    """A round fortress on a floating rock."""
    def __init__(s, c, name, metal, dome, rock, glowm, seed):
        s.root = empty(name, c); R = random.Random(seed); w, d, g = [], [], []
        def tower(x, z, y, r, h, win=True):
            w.append(('c', (x, y + h / 2, z), r, r * .88, h)); w.append(('c', (x, y + h, z), r * 1.22, r * 1.22, r * .28)); d.append(('b', (x, y + h + r * .42, z), (r * 1.02, r * 1.05, r * 1.02))); d.append(('c', (x, y + h + r * 1.75, z), r * .22, .01, r * 1.5)); d.append(('b', (x, y + h + r * 1.35, z), (r * .24,) * 3))
            if win:
                for j in range(3): a = math.atan2(z, x) + (j - 1) * .85 if (x or z) else j * 2.1; g.append(('b', (x + math.cos(a) * r * .93, y + h * .62, z + math.sin(a) * r * .93), (.075, .15, .075)))
        w += [('c', (0, .35, 0), 3.0, 2.92, .8), ('c', (0, 1.05, 0), 2.2, 2.1, 1.0), ('c', (0, 1.9, 0), 1.42, 1.32, 1.0)]
        for n, rr, y, r, h in ((9, 2.78, .5, .34, 1.15), (6, 1.98, 1.4, .28, 1.05), (4, 1.12, 2.3, .22, .8)):
            for i in range(n): a = (i + .5) / n * TAU; tower(math.cos(a) * rr, math.sin(a) * rr, y, r, h * R.uniform(.85, 1.2))
        tower(0, 0, 2.3, .66, 1.9); 
        for n, rr, y in ((54, 2.93, .80), (40, 2.12, 1.60), (26, 1.34, 2.44)):
            for i in range(n): a = i / n * TAU; w.append(('b', (math.cos(a) * rr, y, math.sin(a) * rr), (.09, .12, .09)))
        for n, rr, y in ((22, 2.97, .36), (16, 2.17, 1.12), (10, 1.39, 1.95)):
            for i in range(n): a = i / n * TAU; g.append(('b', (math.cos(a) * rr, y, math.sin(a) * rr), (.10, .17, .10)))
        joined(c, metal, w, name + 'w', s.root); joined(c, dome, d, name + 'd', s.root); joined(c, glowm, g, name + 'g', s.root)
        fuse(c, rock, [('b', (0, -.35, 0), (3.05, .55, 3.05))] + [('b', (math.cos(i * 2.4) * (2.1 - i * .11), -.8 - i * .19, math.sin(i * 2.4) * (2.1 - i * .11)), (1.0 - i * .035, .75, 1.0 - i * .035)) for i in range(17)] + [('b', (0, -1.6, 0), (1.6, 1.2, 1.6)), ('b', (.1, -2.9, 0), (.7, 1.1, .7)), ('b', (.05, -3.9, 0), (.28, .8, .28))], .09, 3, s.root, name + 'r')

    def at(s, x, y, z, sc=1., yaw=0., tilt=0.): s.root.location = V(x, y, z); s.root.scale = (sc,) * 3; s.root.rotation_euler = (tilt, tilt * .6, yaw)


class Tripura(Film):
    def build_maze(s): s.maze = coll('maze', s.root)
    def build_earth(s): s.earth = coll('earth', s.root)

    def __init__(s, *a, **k):
        super().__init__(*a, **k); M = ganesha_mats(s.M); s.G = Ganesha(s.root, M); c = s.cit = coll('cities', s.root); rk = clay('crock', '#5a4a78', .8, .05, .7, .5, prints=False)
        def metal(n, col, r=.34, m=.72): return clay(n, col, r, 0, .22, .8, metal=m, coat=.35, prints=False, sheen=0)
        s.C = [City(c, 'gold', metal('mg', '#f2a413'), metal('mg2', '#ffc93c', .22, .85), rk, glow('gg', '#ff5a08', 3.4), 1), City(c, 'silver', metal('ms', '#c3d0e6', .3), metal('ms2', '#f1f6ff', .18, .9), rk, glow('gs', '#1f8dff', 3.6), 2), City(c, 'iron', metal('mi', '#4a5068', .42), metal('mi2', '#6d7690', .3, .85), rk, glow('gi', '#ff1f14', 3.8), 3)]
        # ---- chariot with the sun and the moon as wheels (his right wheel is the sun)
        ch = s.chc = coll('chariotc', s.root); r = s.ch = empty('car', ch); G = M['gold']; red = clay('car_red', '#b4202c', .42, .1, .2, 1, coat=.35, prints=False); blue = clay('car_blue', '#25408f', .45, .1, .2, 1, coat=.3, prints=False)
        fuse(ch, red, [('c', (0, .30, 0), 1.55, 1.75, .55, .9), ('b', (0, .1, 0), (1.5, .3, 1.3))], .05, 3, r, 'deck'); fuse(ch, blue, [('b', (math.cos(a) * 1.62, .95, math.sin(a) * 1.45), (.36, .62, .30)) for a in np.linspace(.35, math.pi - .35, 7)], .05, 5, r, 'panel')
        for y, rr, th in ((.58, 1.80, .085), (1.52, 1.72, .10), (.06, 1.62, .07)): full = y < 1; tube(ch, G, [V(math.cos(a) * rr, y, math.sin(a) * rr * .9) for a in (np.linspace(0, TAU, 33)[:-1] if full else np.linspace(.18, math.pi - .18, 15))], th, closed=full, parent=r)
        for i in range(9): a = lerp(.35, math.pi - .35, i / 8); ball(ch, G, (math.cos(a) * 1.92, .98, math.sin(a) * 1.74), (.11, .11, .11), parent=r, sub=3)
        for k in (-1, 1): tube(ch, G, [V(k * 1.55, 1.5, -.2), V(k * 1.75, 2.6, -.75), V(k * 1.25, 4.6, -1.2), V(0, 5.7, -1.3)], .075, [1, 1, 1, .8], r)
        tube(ch, G, [V(-2.6, .15, 0), V(0, .15, 0), V(2.6, .15, 0)], .13, parent=r)
        sg = glow('sunw', '#ff9a1c', 2.6); mg = glow('moonw', '#cfe0ff', 2.0); sw = clay('sunclay', '#ffb01f', .4, 0, .15, 1, emit=.9, prints=False); mw = clay('moonclay', '#e4ecff', .45, 0, .3, 1.4, emit=.55, prints=False); s.wsun, s.wmoon = empty('wsun', ch, r), empty('wmoon', ch, r)
        for w, mt, gl, n in ((s.wsun, sw, sg, 12), (s.wmoon, mw, mg, 16)):       # 12 spokes for the sun, 16 for the moon
            tube(ch, mt, [V(0, math.cos(a) * 1.35, math.sin(a) * 1.35) for a in np.linspace(0, TAU, 49)[:-1]], .17, closed=True, parent=w); tube(ch, gl, [V(0, math.cos(a) * 1.10, math.sin(a) * 1.10) for a in np.linspace(0, TAU, 49)[:-1]], .05, closed=True, parent=w); ball(ch, mt, (0, 0, 0), (.26, .36, .36), parent=w); ball(ch, gl, (0, 0, 0), (.30, .18, .18), parent=w)
            for i in range(n):
                a = i / n * TAU; tube(ch, mt, [V(0, math.cos(a) * .3, math.sin(a) * .3), V(0, math.cos(a) * .8, math.sin(a) * .8), V(0, math.cos(a) * 1.3, math.sin(a) * 1.3)], .055, [1.3, .9, 1.2], w)
                if w is s.wsun: tube(ch, sg, [V(0, math.cos(a) * 1.48, math.sin(a) * 1.48), V(0, math.cos(a + .06) * 1.7, math.sin(a + .06) * 1.7), V(0, math.cos(a) * 1.98, math.sin(a) * 1.98)], .13, [1, .75, .05], w)
        # ---- bow (king of mountains), string, arrow of light. They live in Shiva's own space
        b = s.bw = coll('bow', s.root); par = s.S.root; bm_ = clay('bowrock', '#c98b2a', .45, 0, .8, 1.6, metal=.45, prints=False); snow = clay('bowsnow', '#f8f8ff', .6, 0, .5, 2, prints=False, sheen=.6)
        s.limb = [tube(b, bm_, [Vector()] * 6, .105, [1.25, 1.35, 1.1, .85, .55, .25], par, res=10) for _ in (0, 1)]; s.caps = [[ball(b, snow, (0, 0, 0), (.13, .16, .13), parent=par, sub=3) for _ in range(3)] for _ in (0, 1)]; s.grip = tube(b, G, [Vector()] * 3, .13, parent=par); s.str_ = tube(b, glow('string', '#5fe08a', 1.4), [Vector()] * 5, .011, parent=par, kind='POLY')
        s.shaft = tube(b, glow('shaft', '#3fa4ff', 4), [Vector()] * 3, .035, parent=par); s.head = tube(b, glow('ahead', '#ffa414', 5), [Vector()] * 4, .15, [.2, 1, .7, .02], par); s.fl = [tube(b, glow('flame%d' % i, ['#ff4a08', '#ff7a10', '#ffb020'][i % 3], 3.2), [Vector()] * 5, .07, [.3, 1, .8, .5, .05], par) for i in range(5)]
        s.ar = coll('arrow', s.root); s.aroot = empty('aroot', s.ar)       # the flying arrow, points to -z in its own frame
        tube(s.ar, D.materials['shaft'], [V(0, 0, 2.4), V(0, 0, 0), V(0, 0, -1.2)], .07, parent=s.aroot); tube(s.ar, D.materials['ahead'], [V(0, 0, -1.0), V(0, 0, -1.3), V(0, 0, -1.8), V(0, 0, -2.5)], .28, [.2, 1, .7, .02], s.aroot); s.tr = [tube(s.ar, D.materials['flame%d' % (i % 5)], [Vector()] * 7, .13, [.5, 1.1, 1, .8, .55, .3, .02], s.aroot) for i in range(12)]
        pt = s.parts = coll('parts', s.root); lib = s.W.lib; s.emb = points_cloud(pt, obj('embm', ico(2), lib, glow('embg', '#ff8a2a', 11)), 'embers'); s.ash = points_cloud(pt, obj('ashm', lump(2, .3, 5), lib, clay('ashc', '#b9b2c4', .9, 0, 0)), 'ash'); s.gold = points_cloud(pt, obj('goldm', ico(2), lib, glow('goldg', '#ffd675', 7)), 'golds')
        s.N = np.random.default_rng(9).random((1600, 8)); s.extra = [s.G.c, s.cit, s.chc, s.bw, s.ar]

    def frame(s, t):
        for c in s.extra: show(c, False)
        for o in (s.emb, s.ash, s.gold): set_points(o, np.zeros((0, 3)), np.zeros(0))
        s.S.root.rotation_euler = (0, 0, 0); s.cam.data.shift_y = 0; r = super().frame(t); k, p = r; q = [(-1.36, 4.15, s.S.root)]
        # captions never sit on a deity: pull back and lift the picture until the figures end above the caption
        if k == 'chariot': q = [(-2.15, 6.0, s.ch)]
        elif k == 'worship': q.append((-.12, 3.0, s.G.root))
        elif k in ('cities', 'join', 'hook', 'end') or (k == 'shot' and .20 <= p < .50): q = []
        if q:
            bpy.context.view_layer.update(); y = lambda o, h, z: world_to_camera_view(s.sc, s.cam, o.matrix_world @ V(0, h, z)).y - .5
            lo, hi = min(y(o, a, .45) for a, b, o in q), max(y(o, b, 0) for a, b, o in q); s.lens(max(1., (hi - lo) / ((.79 if k in ('bow', 'shot') else .84) - .30)), lo)
        elif k == 'cities': s.lens(lerp(1.45, 1.22, ez(pr(p, .56, .8)))); s.cam.data.shift_y = -.045
        elif k == 'join': s.lens(1.62); s.cam.data.shift_y = -.005
        return r

    def lens(s, z, lo=None):
        s.cam.data.angle = 2 * math.atan(math.tan(s.cam.data.angle / 2) * z)
        if lo is not None: s.cam.data.shift_y = lo / z + .5 - .30

    # ------------------------------------------------ parts
    def bow(s, d=0., arrow=1., t=0., grow=1.):
        """d = how far the string is drawn (0..1); grow = the mountain bending into a bow."""
        show(s.bw, True); g = np.array((1.78, 1.60, .98)); H = 1.52 * grow; tips = []
        for k, (o, cp) in enumerate(zip(s.limb, s.caps)):
            q = 1 if k == 0 else -1; bend = .42 + .34 * d; tip = g + np.array((-bend - .05, q * H * (1 - .10 * d), 0)); tips.append(tip); P = [g + np.array((-.02, q * .10, 0)), g + np.array((.10, q * .38 * grow, 0)), g + np.array((.06, q * .78 * grow, 0)), g + np.array((-bend * .45, q * 1.14 * grow, 0)), tip + np.array((-.04, -q * .12, 0)), tip + np.array((.12, q * .07, 0))]
            retube(o, [V(*p) for p in P]); 
            for j, c in enumerate(cp): c.location = V(*(P[j + 1] + np.array((.05, q * .04, .05)))); c.scale = (.12 - .02 * j, .12 - .02 * j, .16 - .03 * j)
        retube(s.grip, [V(*(g + np.array((0, y, 0)))) for y in (-.14, 0, .14)]); n = np.array((lerp(tips[0][0], -.36, d), 1.60, .98)); retube(s.str_, [V(*tips[0]), V(*((tips[0] + n) / 2)), V(*n), V(*((tips[1] + n) / 2)), V(*tips[1])])
        s.tipx = n[0] + 2.75; on = arrow > .02
        for o in (s.shaft, s.head, *s.fl): o.hide_render = not on
        if on:
            hx = n[0] + 2.75 * arrow; retube(s.shaft, [V(n[0], 1.60, .98), V((n[0] + hx) / 2, 1.60, .98), V(hx, 1.60, .98)]); retube(s.head, [V(hx - .12, 1.6, .98), V(hx, 1.6, .98), V(hx + .22, 1.6, .98), V(hx + .55, 1.6, .98)])
            for i, f in enumerate(s.fl): a = i / 5 * TAU + t * 5; rr = .11 + .05 * math.sin(t * 13 + i * 2); retube(f, [V(hx + .15 - u * .95, 1.6 + math.sin(a + u * 3) * rr * (1 + u) + .10 * u * u, .98 + math.cos(a + u * 3) * rr * (1 + u)) for u in np.linspace(0, 1, 5)])
        return hx if on else n[0]

    def aim(s, d, t): s.S.pose('nockR', 'bowL', 'drawR', d, .015 * math.sin(t * 2))

    def world(s, x, y, z):
        """A point of Shiva's space in the world."""
        bpy.context.view_layer.update(); return s.S.root.matrix_world @ V(x, y, z)

    def motes(s, t, c, on=1., box=(9, 9, 8), n=140, size=1.):
        u = s.N[:n]; P = np.stack([c[0] + (u[:, 0] - .5) * box[0] + .5 * np.sin(t * .7 + u[:, 3] * 20), c[1] + (((u[:, 1] + t * (.02 + .05 * u[:, 2])) % 1) - .5) * box[1], c[2] + (u[:, 4] - .5) * box[2]], 1); P[:, 2] = np.where((np.abs(P[:, 0] - c[0]) < 2.0) & (P[:, 2] > -1.4 + c[2]), -2.4 + c[2], P[:, 2]); set_points(s.gold, P, (.012 + .03 * u[:, 5] ** 2) * on * size)

    def cosmos(s, day=0., sun=(-.5, .25, -.8), key=(-4, 6, 6), keyp=4.0, stars=1.4, warm=0.):
        a, b = ['#3b1458', '#c2407f', '#3a2399', '#06041f'], ['#7a2f6e', '#ff8f4d', '#8a49b8', '#1c1466']; s.sky.set([mixc(x, y, warm) for x, y in zip(a, b)], sun=sun, sunc='#ff8a5a', sunp=.6 + .6 * warm, power=6, stars=stars, key=key, keyc='#ffe6cf', keyp=keyp, rim=(5, 3, -5), rimc='#ff6fa8', rimp=6); s.haze(35, 300)

    def tower_at(s, x, y, z, sc, t, j=1., gap=4.75):
        """The three cities as one: iron below, silver, gold on top (j = 1 fully joined)."""
        for i, (c, h) in enumerate(zip(s.C, (2, 1, 0))): c.at(x, y + h * gap * sc, z, sc, t * .25 * (1 if i != 1 else -1))

    # ================= SHOTS
    def sh_hook(s, t, T, p, d):
        for c in (s.S.c, s.kail, s.sea, s.cit): show(c, True)
        s.cosmos(keyp=4.4, stars=1.6); s.seaclouds(t); e = ez(p); s.shiva_at(yaw=.62); s.S.root.rotation_euler = (0, -.10, .62); s.aim(lerp(.15, 1, ez(pr(p, .1, .7))), t); hx = s.bow(lerp(.15, 1, ez(pr(p, .1, .7))), 1, t); s.S.f.set(1, 'stern'); s.S.set_locks(t, .30, .1, .28); s.S.head.rotation_euler = (-.12, 0, .30)
        s.C[0].at(4.6, 14.6 + .3 * math.sin(t), -20, 1.12, t * .22); s.C[1].at(-6.6, 11.0 + .3 * math.sin(t + 2), -22, 1.02, -t * .2 + 1); s.C[2].at(10.4, 6.2 + .3 * math.sin(t + 4), -25, 1.05, t * .18 + 2)
        an = lerp(-.34, -.05, e); r = lerp(11.6, 9.4, e); look(s.cam, V(math.sin(an) * r + .5, lerp(.9, 1.4, e), math.cos(an) * r), V(.75, lerp(5.0, 4.4, e), 0), 60, fstop=5.6, focus=r); s.sky.light(s.sky.fill, V(-4, 3, 8), V(0, 3, 0), '#cdd8ff', 420); s.sky.light(s.sky.pt[0], s.world(hx, 1.7, 1.2), V(0, 0, 0), '#ffa64a', 160); s.motes(t, (0, 4, 0))

    def sh_cities(s, t, T, p, d):
        """Whip from the gold city to the silver one to the iron one, then all three: heaven, sky, earth."""
        for c in (s.cit, s.sea, s.kail, s.whoosh): show(c, True)
        s.cosmos(keyp=4.6, stars=1.6, warm=.15); s.seaclouds(t); P = [(-2.6, 26, -8), (3.6, 13.5, -10), (-2.8, .8, -12)]; cut = (.185, .365, .56)
        for i, (c, q) in enumerate(zip(s.C, P)): c.at(*q, 1.15, t * .3 + i * 2)
        for o, a, r, u in s.wh: o.location = V(math.cos(a) * (r + 9), u * 40 - 2, math.sin(a) * (r + 9) - 10); o.rotation_euler = (0, 0, a)
        def cam_(i, u): x, y, z = P[i]; an = lerp(-.7, .15, u) * (1 if i != 1 else -1); r = lerp(14.2, 12.0, u); return np.array((x + math.sin(an) * r, y + 1.4 + lerp(-1.2, 2.2, u), z + math.cos(an) * r)), np.array((x, y + 1.7, z))
        if p < cut[2]:
            i = 0 if p < cut[0] else 1 if p < cut[1] else 2; a0 = (0, *cut)[i]; u = pr(p, a0, cut[i]); c, g = cam_(i, u); w = 1 - ez(pr(u, 0, .28))
            if i and w > 0: c0, g0 = cam_(i - 1, 1.); c = lerp(c, c0, w); g = lerp(g, g0, w)
            look(s.cam, V(*c), V(*g), 56, roll=.10 * math.sin(t * 1.5) + .25 * w * (1 if i == 1 else -1))
        else:
            u = ez(pr(p, cut[2], 1)); c0, g0 = cam_(2, 1.); c = lerp(c0, np.array((1.5, 14.5, 36.)), u); g = lerp(g0, np.array((0, 14.6, -10.)), u); look(s.cam, V(*c), V(*g), lerp(56, 54, u))
        s.sky.light(s.sky.fill, s.cam.location + V(-5, 4, 0), V(0, 12, -10), '#e6ddff', 2600); s.sky.fill.data.size = 12

    def sh_join(s, t, T, p, d):
        """A thousand years race past; then, for a moment, the three become one."""
        for c in (s.cit, s.sea, s.kail): show(c, True)
        s.cosmos(keyp=4.6, stars=1.8, sun=(math.sin(p * 9), .3, -.8)); s.seaclouds(t * 4); J = .60; j = back(pr(p, J - .10, J), .9) if p < J else 1 - ez(pr(p, .86, 1)) * .55; w = lerp(5.5, 1, pr(p, 0, J)); ph = p * 17
        for i, c in enumerate(s.C):
            a = ph * (1 - .12 * i) + i * 2.1; r = 7.0 + i * .9; X = np.array((math.cos(a) * r, 6.0 + (1 - i) * 3.4 + 1.6 * math.sin(a * 1.3 + i), -14 + math.sin(a) * r * .75)); Y = np.array((0, 5.4 + (1 - i) * 4.1, -14.)); q = lerp(X, Y, j); c.at(*q, .88, t * 1.2 * (1 - cl(j)) + i, .10 * math.sin(a) * (1 - cl(j)))
        hit = T - J * d; k = math.exp(-max(hit, 0) * 4) if hit > 0 else 0; an = lerp(-.25, .2, p); r = lerp(19, 15.5, ez(p)); look(s.cam, V(math.sin(an) * r + .2 * k * math.sin(t * 60), 4.2 + .2 * k * math.sin(t * 51), -14 + math.cos(an) * r + 2), V(0, 4.9, -14), 56, roll=.04 * math.sin(t))
        s.sky.light(s.sky.fill, V(-8, 9, 6), V(0, 6, -14), '#e6ddff', 2600); s.sky.fill.data.size = 10
        if hit > 0: s.face_cam(s.beam, V(0, 6, -18), 15, '#ffd98a', 3.2, a=.8 * math.exp(-hit * .9)); s.gather(t, hit, (0, 6, -14), 7)

    def gather(s, t, age, c, R):
        u = s.N[:420]; a = u[:, 0] * TAU; b = (u[:, 1] - .5) * 2; r = R * (.4 + 1.5 * u[:, 2]) * eo(age / 1.6); P = np.stack([c[0] + np.cos(a) * r, c[1] + b * r * .9, c[2] + np.sin(a) * r], 1); set_points(s.gold, P, (.04 + .09 * u[:, 3] ** 2) * max(0, 1 - age / 2.2))

    def sh_chariot(s, t, T, p, d):
        """The sun and the moon fly in and lock on as wheels; Shiva stands on the chariot."""
        for c in (s.chc, s.S.c, s.sea, s.kail): show(c, True)
        s.cosmos(keyp=4.4, stars=1.6, warm=.35, sun=(.2, .2, -1)); s.seaclouds(t); s.ch.location = V(0, 1.15 + .06 * math.sin(t * 2), 0); a, b = back(pr(p, .40, .56), .8), back(pr(p, .56, .72), .8)
        s.wsun.location = V(lerp(-11, -2.55, a), lerp(7, .15, a), lerp(-9, 0, a)); s.wmoon.location = V(lerp(11, 2.55, b), lerp(8, .15, b), lerp(-9, 0, b)); s.wsun.rotation_euler = (-t * (2 + 7 * (1 - a)), 0, -.62); s.wmoon.rotation_euler = (-t * (2 + 7 * (1 - b)), 0, .62); k = max((math.exp(-(T - q * d) * 6) if T > q * d else 0) for q in (.54, .70)); s.ch.location.z += -.18 * k
        s.shiva_at(0, 1.75 + .06 * math.sin(t * 2) - .18 * k, .0); s.S.pose('open' if p < .72 else 'rest', 'hold', 'bless', ez(pr(p, .74, .9)) if p >= .72 else 0.); s.S.tri.location = V(1.24, 0, .68); s.S.f.set(blink(T), 'calm', smile=1.2); s.S.set_locks(t, 0, 0, .22)
        an = lerp(.75, -.32, ez(p)); r = lerp(9.6, 13.2, ez(pr(p, 0, .75))); look(s.cam, V(math.sin(an) * r + .1 * k * math.sin(t * 60), lerp(1.7, 2.7, p), math.cos(an) * r), V(0, 3.0, 0), 54, fstop=5.6, focus=r, roll=.03 * k); s.sky.light(s.sky.fill, V(-5, 5, 9), V(0, 3, 0), '#e0dcff', 650)
        bpy.context.view_layer.update(); s.sky.light(s.sky.pt[0], s.wsun.matrix_world.translation + V(-.9, .5, 1.2), V(0, 0, 0), '#ff9a3a', 260); s.sky.light(s.sky.pt[1], s.wmoon.matrix_world.translation + V(.9, .5, 1.2), V(0, 0, 0), '#9fc0ff', 220); s.motes(t, (0, 4, 0), 1, (13, 10, 9), 200); s.face_cam(s.halo, V(0, 5.8, -1.9), 3.4, '#ffc36a', 2.2, a=ez(pr(p, .6, .8)))

    def sh_bow(s, t, T, p, d):
        """A mountain rises and bends into a bow; light gathers into the arrow."""
        for c in (s.S.c, s.sea, s.kail): show(c, True)
        s.cosmos(keyp=4.4, stars=1.6, warm=.2); s.seaclouds(t); yaw = .30; s.shiva_at(yaw=yaw); g = back(pr(p, .06, .32), 1.0); ar = ez(pr(p, .52, .80)); s.S.pose('rest', 'bowL', 'nockR', ez(pr(p, .40, .56)), .015 * math.sin(t * 2)); s.S.f.set(blink(T), 'calm' if p < .8 else 'stern', smile=1.1); s.S.set_locks(t, .12, 0, .2); s.S.head.rotation_euler = (0, 0, lerp(.1, -.12, ez(pr(p, .5, .7))))
        hx = s.bow(0, ar, t, max(.05, g)); an = lerp(-.30, .38, ez(p)); r = lerp(7.4, 8.8, ez(p)); look(s.cam, V(math.sin(an) * r + .6, lerp(2.3, 3.0, p), math.cos(an) * r), V(.62, 2.62, .3), 50, fstop=3.2, focus=r - .8); s.sky.light(s.sky.fill, V(-4, 4, 8), V(0, 3, 0), '#dcd9ff', 420); c = s.world(1.7, 1.6, 1.); c = np.array((c.x, c.z, -c.y))
        s.sky.light(s.sky.pt[0], V(c[0], c[1] + .2, c[2] + .6), V(0, 0, 0), '#8fd0ff' if p > .5 else '#ffc070', 60 + 160 * ar); u = s.N[:360]; q = 1 - ((u[:, 0] + t * .55) % 1); a = u[:, 1] * TAU + q * 5; on = 1 if p > .45 else ez(pr(p, .0, .1)) * .8
        P = np.stack([c[0] + np.cos(a) * q * 4.2, c[1] + (u[:, 2] - .5) * 5 * q, c[2] + np.sin(a) * q * 2.2 + .2], 1); set_points(s.gold, P, (.012 + .035 * u[:, 3] ** 2) * np.clip(q * 5, 0, 1) * on)

    def sh_wait(s, t, T, p, d):
        """He holds his aim, patient; the cities keep slipping past each other."""
        for c in (s.S.c, s.kail, s.sea, s.cit): show(c, True)
        a = p * TAU * 1.25; day = .5 + .5 * math.sin(a); s.cosmos(keyp=lerp(2.6, 4.6, day), stars=1.8 * (1 - day), warm=day * .8, sun=(math.cos(a), .15 + .35 * abs(math.sin(a)), -.8)); s.seaclouds(t * 4); yaw = .55; s.shiva_at(yaw=yaw); s.S.root.rotation_euler = (0, -.08, yaw); dr = ez(pr(p, .03, .25)); s.aim(dr, t); hx = s.bow(dr, 1, t); s.S.f.set(blink(T, 1.9), 'stern', smile=.5); s.S.set_locks(t, .18, 0, .3); s.S.head.rotation_euler = (-.08, 0, .28)
        for i, c in enumerate(s.C): b = p * 7.5 * (1, 1.06, .92)[i] + i * 2.1 + .5; c.at(3.4 + math.cos(b) * (8.5 + i), (14.6, 10.4, 7.2)[i] + 1.2  * math.sin(b * 1.4 + i), -19 + math.sin(b) * 5, .86, t * .5 + i, .08 * math.sin(b))
        an = lerp(.22, -.30, ez(p)); r = lerp(8.6, 9.6, p); look(s.cam, V(math.sin(an) * r + .5, lerp(1.5, 1.9, p), math.cos(an) * r), V(.8, 4.0, 0), 56, fstop=4.5, focus=r); s.sky.light(s.sky.fill, V(-4, 3, 8), V(0, 3, 0), '#cdd8ff', 420); s.sky.light(s.sky.pt[0], s.world(hx, 1.7, 1.2), V(0, 0, 0), '#ffa64a', 150)

    def sh_voice(s, t, T, p, d):
        """A voice from the sky: golden light pours down, he lowers the bow and looks up."""
        for c in (s.S.c, s.kail, s.sea, s.hole): show(c, True)
        g = ez(pr(p, .06, .3)); s.cosmos(keyp=lerp(2.6, 5.2, g), warm=g, stars=1.2, key=(.5, 9, 3), sun=(0, .95, -.3)); s.seaclouds(t); s.shiva_at(yaw=.18); d_ = 1 - ez(pr(p, .12, .34)); s.S.pose('nockR', 'bowL', 'drawR', d_, .015 * math.sin(t * 2)); s.bow(d_, 1 - ez(pr(p, .3, .5)), t); s.S.f.set(blink(T, 1.5), 'worried' if .15 < p < .5 else 'calm', smile=1); s.S.set_locks(t, .1, 0, .15); s.S.head.rotation_euler = (-.50 * ez(pr(p, .1, .32)) + .28 * ez(pr(p, .62, .9)), 0, .05)
        s.ringclouds(t * 1.2, 21, .8 + .35 * g, 0, -9); an = lerp(-.36, .14, ez(p)); r = lerp(9.6, 8.2, ez(p)); look(s.cam, V(math.sin(an) * r + .3, lerp(1.0, 1.9, p), math.cos(an) * r), V(.25, lerp(4.4, 3.1, ez(p)), 0), 56, fstop=4, focus=r)
        s.face_cam(s.beam, V(0, 19, -14), 17, '#ffd27a', 5, a=g); s.sky.light(s.sky.fill, V(0, 10, 4), V(0, 3, 0), '#ffd999', 300 + 1500 * g); u = s.N[:500]; y = 11 - ((u[:, 0] * 11 + t * (1.2 + u[:, 1])) % 11); a = u[:, 2] * TAU; rr = 1.7 + 2.6 * u[:, 3]; P = np.stack([np.cos(a) * rr, y, np.sin(a) * rr - .6], 1); set_points(s.gold, P, (.012 + .04 * u[:, 4] ** 2) * g)

    def sh_worship(s, t, T, p, d):
        """Shiva folds his hands to Ganesha; far behind them the three cities glide into one."""
        for c in (s.S.c, s.G.c, s.kail, s.sea, s.cit): show(c, True)
        s.cosmos(keyp=4.4, warm=.75, stars=.8, sun=(.1, .3, -1), key=(-3, 6, 7)); s.seaclouds(t); ap = back(pr(p, .02, .20), .8); s.G.root.location = V(1.62, .55 + .06 * math.sin(t * 1.6), .7); s.G.root.scale = (1.18 * max(ap, .02),) * 3; s.G.root.rotation_euler = (0, 0, -.26); s.G.pose(t, blink(T, 2.0))
        s.shiva_at(-1.75, 0, -.3, .94, yaw=.52); s.S.pose('nam', 'namL', breath=.01 * math.sin(t * 2)); bow_ = .16 * ez(pr(p, .22, .36)) * (1 - ez(pr(p, .5, .64))); s.S.head.rotation_euler = (bow_ * 1.6, 0, 0); s.S.f.set(0 if .24 < p < .56 else 1, 'joy', smile=1.3); s.S.set_locks(t, 0, 0, .12)
        j = back(pr(p, .56, .80), .7); 
        for i, c in enumerate(s.C): b = t * .8 + i * 2.1; X = np.array((math.cos(b) * 9, 16 + (1 - i) * 3.5, -30 + math.sin(b) * 5)); Y = np.array((.2, 19.6 + (1 - i) * 4.1, -30.)); c.at(*lerp(X, Y, j), .85, t * .4 + i)
        an = lerp(-.16, .10, ez(p)); u = ez(pr(p, .50, .78)); r = lerp(12.8, 13.2, u); look(s.cam, V(.2 + math.sin(an) * r, lerp(2.3, 1.7, u), math.cos(an) * r), V(.2, lerp(2.9, 4.6, u), 0), lerp(50, 58, u), fstop=6.3, focus=r); s.sky.light(s.sky.fill, V(-3, 4, 9), V(0, 2, 0), '#e6ddff', 520); s.sky.light(s.sky.pt[0], V(1.4, 3.2, 3), V(0, 0, 0), '#ffd08a', 90)
        s.face_cam(s.halo, V(1.62, 3.0, -1.3), 2.5 * max(ap, .02), '#ffc36a', 2.0, a=cl(ap)); hit = T - .78 * d; s.petals(t, (0, 3, .5), 1, (9, 9, 6))
        if hit > 0: s.face_cam(s.beam, V(0, 21, -38), 22, '#ffe2a0', 4, a=.9 * math.exp(-hit * .8)); s.gather(t, hit, (.2, 20, -30), 10)

    def sh_shot(s, t, T, p, d):
        """Release, the chase after the arrow, white light, and ash drifting where the cities stood."""
        A, B = .20, .50; C = (0, 13., -120.)
        if p < A:
            for c in (s.S.c, s.kail, s.sea): show(c, True)
            q = p / A; s.cosmos(keyp=4.4, stars=1.6); s.shiva_at(yaw=.10); rel = q > .62; s.aim(1 if not rel else .9, t); s.S.f.set(1, 'stern'); s.S.set_locks(t, .20 + .10 * ez(pr(q, .62, 1)), .1, .3); s.S.head.rotation_euler = (0, 0, .22); hx = s.bow(1 if not rel else 0, 0 if rel else 1, t); s.seaclouds(t)
            look(s.cam, V(lerp(2.9, 3.5, q), 3.0, lerp(5.2, 4.4, q)), V(.55, 3.15, .5), 50, roll=.05 * math.sin(t * 50) * (1 if rel else .2), fstop=2.2, focus=5); s.sky.light(s.sky.fill, V(-2, 4, 7), V(0, 3, 0), '#cdd8ff', 320); s.sky.light(s.sky.pt[0], s.world(hx, 1.7, 1.3), V(0, 0, 0), '#ffa64a', 200 + 120 * rel)
        elif p < B:
            for c in (s.ar, s.cit, s.sea, s.whoosh): show(c, True)
            q = pr(p, A, B); s.cosmos(keyp=4.2, stars=2.0); z = lerp(26, C[2] + 9, q ** 1.7); y = lerp(9, 12.5, q); s.aroot.location = V(0, y, z); s.aroot.rotation_euler = (0, t * 9, 0); s.aroot.scale = (1.35,) * 3; s.tower_at(0, C[1] - 7, C[2], 1.5, t); s.seaclouds(t)
            for i, f in enumerate(s.tr): a = i / 12 * TAU; retube(f, [V(math.cos(a + u * 4) * (.10 + .34 * u) * (1 + .3 * math.sin(t * 20 + i)), math.sin(a + u * 4) * (.10 + .34 * u), -1.7 + u * (3.0 + .8 * math.sin(i * 5 + t * 9))) for u in np.linspace(0, 1, 7)])
            for o, a, r, u in s.wh: o.location = V(math.cos(a) * r * .8, y + math.sin(a) * r * .8, z + 12 - (u * 90 + 0) % 90 - 0); o.rotation_euler = (0, 0, a)
            sh = .12 * (1 - q); look(s.cam, V(3.4 * math.cos(q * 2.2), y + lerp(3.4, 2.2, q), z + lerp(8.5, 10.5, q)), V(0, y + .6 + sh * math.sin(t * 47), z - 14), lerp(60, 72, q), roll=lerp(-.35, .25, q)); s.cam.data.shift_y = lerp(-.21, -.10, ez(q)); s.sky.light(s.sky.pt[0], V(0, y + .7, z - 1.2), V(0, 0, 0), '#ff9a3a', 500); s.sky.light(s.sky.fill, V(-8, 24, C[2] + 26), V(*C), '#e6ddff', 9000); s.sky.fill.data.size = 16
        else:
            for c in (s.cit, s.sea, s.kail, s.S.c): show(c, True)
            q = pr(p, B, 1); age = q * d * (1 - B); s.cosmos(keyp=4.2, warm=ez(q), stars=1.2, sun=(0, .3, -1)); s.seaclouds(t, push=.5 * ez(q)); c = (7.5, 13.5, -34.); k = 1 - ez(age / .55)
            if k > .02: s.tower_at(c[0], c[1] - 6, c[2], 1.12 * k, t)
            else: show(s.cit, False)
            u = s.N[:1500]; a = u[:, 0] * TAU; b = np.arccos(1 - 2 * u[:, 1]); v = (3 + 15 * u[:, 2] ** 1.5); r = v * (1 - np.exp(-age * 1.7)); P = np.stack([c[0] + np.sin(b) * np.cos(a) * r, c[1] + np.cos(b) * r * 1.15 - .55 * age ** 2 * (.4 + u[:, 3]), c[2] + np.sin(b) * np.sin(a) * r * .7], 1); P[:, 0] += .5 * np.sin(t * 1.5 + u[:, 4] * 20) * min(1, age)
            m = 800; set_points(s.ash, P[:m], (.09 + .34 * u[:m, 5] ** 2) * min(1, age * 6)); set_points(s.emb, P[m:], (.05 + .15 * u[m:, 5] ** 2) * np.clip(1.25 - age / (1.4 + 3.6 * u[m:, 6]), 0, 1)); s.face_cam(s.beam, V(c[0], c[1], c[2] - 4), 34 * eo(age / .5) + 1, '#ffcf8a', lerp(16, 3, ez(age)), a=math.exp(-age * .75)); s.face_cam(s.sun, V(*c), 12 * eo(age / .3) + .5, '#fff3d6', 16, a=math.exp(-age * 2.4))
            s.shiva_at(-.9, 0, 0, yaw=1.12); s.S.root.rotation_euler = (0, 0, 1.12); s.S.pose('rest', 'hold'); s.S.head.rotation_euler = (-.16, 0, .22); s.S.set_locks(t, .5 * math.exp(-age), 0, .35); s.S.f.set(1, 'calm'); an = lerp(.12, -.08, ez(q)); sk = .25 * math.exp(-age * 3); look(s.cam, V(1.2 + math.sin(an) * 11 + sk * math.sin(t * 61), 1.9 + sk * math.sin(t * 53), 11), V(.3, 5.2, 0), 58, fstop=8, focus=11)
            s.sky.light(s.sky.pt[0], V(3, 9, -9), V(0, 0, 0), '#ffb45a', 5200 * math.exp(-age * .9) + 500); s.sky.light(s.sky.fill, V(5, 4, 8), V(0, 3, 0), '#cdd8ff', 380)

    def sh_end(s, t, T, p, d):
        """Ganesha first."""
        for c in (s.S.c, s.G.c, s.sea, s.kail): show(c, True)
        s.cosmos(keyp=4.4, warm=1, stars=.8, sun=(0, .3, -1), key=(-4, 6, 7)); s.seaclouds(t); s.G.root.location = V(0, .02 + .04 * math.sin(t * 1.6), 2.3); s.G.root.scale = (1.12,) * 3; s.G.root.rotation_euler = (0, 0, .05 * math.sin(t)); s.G.pose(t, blink(T))
        s.shiva_at(0, .75, -.9, 1.12); s.S.pose('bless', 'hold', breath=.02 * math.sin(t * 2)); s.S.f.set(blink(T, 2.2), 'joy', smile=1.4); s.S.set_locks(t, 0, 0, .16)
        an = lerp(.24, -.14, ez(p * .95)); r = lerp(11.6, 13.0, ez(p)); look(s.cam, V(math.sin(an) * r, lerp(1.6, 1.9, p), math.cos(an) * r + .5), V(0, lerp(1.75, 1.6, p), 0), 52, fstop=6.3, focus=r - 1); s.sky.light(s.sky.fill, V(-4, 4, 9), V(0, 2.6, 1), '#e6ddff', 560); s.face_cam(s.halo, V(0, 5.3, -3.0), 4.4 + .08 * math.sin(t * 2.5), '#ffc864', 2.4, a=1); s.petals(t, (0, 4, 1), 1, (10, 10, 7)); s.motes(t, (0, 4, 0))
