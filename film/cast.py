"""Characters. Shiva keeps the approved iconography (engine/approved.json): blue ash skin, matted hair with crescent moon,
Vasuki, trident with damaru, tiger skin, rudraksha, tripundra, third eye; he blesses with his RIGHT hand (viewer's left)."""
from clay import *


class Face:
    """Big glossy eyes that blink and look around, brows, small mouth, blush. hr = head radii (x, y, z)."""
    def __init__(s, c, parent, hy, hr, mats, eyex=.36, eyey=-.06, es=1., hair=None, mustache=False):
        s.hy, s.hr, s.mats, s.ex, s.ey = hy, hr, mats, eyex, eyey; s.p = parent
        s.eyes, s.shut, s.brow, s.hl = [], [], [], []
        for k in (-1, 1):
            p, n = s.at(k * eyex, eyey); yaw = math.atan2(n.x, -n.y)
            e = ball(c, mats['eye'], (0, 0, 0), (.125 * hr[0] * es, .165 * hr[0] * es, .06 * hr[0]), parent=parent); e.location = p; e.rotation_euler = (0, 0, yaw); s.eyes.append(e)
            for (dx, dy, r) in ((.32, .42, .27), (-.28, -.4, .14)):
                h = ball(c, mats['spark'], (dx, dy, .86), (r, r * .8, .3), parent=e, sub=3); s.hl.append(h)
            a = [s.at(k * eyex + math.cos(q) * .15 * es, eyey - .02 - math.sin(q) * .09 * es, 1.015)[0] for q in np.linspace(.0, math.pi, 7)]
            s.shut.append(tube(c, mats['eye'], a, .024 * hr[0], [.4, .9, 1.1, 1.2, 1.1, .9, .4], parent))
            b = tube(c, hair or mats['hair'], [s.at(k * (eyex - .13), eyey + .29, 1.02)[0]] * 4, .034 * hr[0], [.5, 1.1, 1.1, .4], parent); b['k'] = k; s.brow.append(b)
            q, n = s.at(k * .60, eyey - .23, .985); bl = ball(c, mats['blush'], (0, 0, 0), (.15 * hr[0], .085 * hr[0], .035 * hr[0]), parent=parent, sub=3); bl.location = q; bl.rotation_euler = (0, 0, math.atan2(n.x, -n.y))
        s.smile = tube(c, mats['mouth'], [Vector()] * 6, .023 * hr[0], [.4, .9, 1.1, 1.1, .9, .4], parent)
        s.open = ball(c, mats['mouth'], (0, 0, 0), (.075 * hr[0], .06 * hr[0], .04 * hr[0]), parent=parent)
        q, n = s.at(0, eyey - .16, 1.0); s.nose = ball(c, mats['skin'], (0, 0, 0), (.075 * hr[0], .06 * hr[0], .06 * hr[0]), parent=parent, sub=3); s.nose.location = q
        s.set()

    def at(s, ax, ay, k=1.):
        """Point on the head surface: ax, ay in units of head radius."""
        x, y = ax, ay; z = math.sqrt(max(.02, 1 - x * x - y * y)); n = Vector((x, -z, y))
        return Vector((x * s.hr[0] * k, -z * s.hr[2] * k, s.hy + y * s.hr[1] * k)), n

    def set(s, open=1., mood='calm', talk=0., smile=1.):
        for e in s.eyes: e.hide_render = open < .18; e.scale.z = .165 * s.hr[0] * max(open, .1) * (e.scale.x / (.125 * s.hr[0]))
        for h in s.hl: h.hide_render = open < .35
        for e in s.shut: e.hide_render = open >= .18
        i, o, l = {'calm': (.30, .30, .05), 'angry': (.19, .36, .02), 'worried': (.40, .26, .03), 'joy': (.35, .33, .07), 'stern': (.23, .32, .03)}[mood]
        for b in s.brow:
            k = b['k']; e = s.ex
            retube(b, [s.at(k * (e - .15), s.ey + i, 1.02)[0], s.at(k * (e - .05), s.ey + (i + o) / 2 + l, 1.02)[0], s.at(k * (e + .07), s.ey + (i + o) / 2 + l, 1.02)[0], s.at(k * (e + .17), s.ey + o - .04, 1.02)[0]])
        w = .13; y = s.ey - .36
        retube(s.smile, [s.at(q * w, y + (q * q - .5) * .085 * smile, 1.012)[0] for q in np.linspace(-1, 1, 6)])
        s.smile.hide_render = talk > .15; s.open.hide_render = talk <= .15
        s.open.location = s.at(0, y - .01, .99)[0]; s.open.scale.z = .02 * s.hr[0] + .075 * s.hr[0] * talk


def base_mats():
    M = {}
    M['ash'] = clay('ash', '#86b2ea', .5, .22, .22, 1.1); M['throat'] = clay('throat', '#2a68d8', .45, .2, .2)
    M['hair'] = clay('hair', '#2b1d1a', .5, .03, .75, 1.2, pattern='hair', prints=False, sheen=.5, coat=.12)
    M['haircap'] = clay('haircap', '#2b1d1a', .55, .03, .6, 2.2, sheen=.4)
    M['tiger'] = clay('tiger', '#ee8c2b', .65, .1, .3, 1.2, pattern='tiger', sheen=.6)
    M['bead'] = clay('bead', '#6d2f1c', .6, .05, .5, 6); M['gold'] = clay('gold', '#e9a92c', .32, 0, .16, 1.4, metal=.75, coat=.3, prints=False)
    M['snake'] = clay('snake', '#2f9d63', .38, .1, .5, 1.0, pattern='scales', prints=False, coat=.35); M['belly'] = clay('belly', '#c9e8a4', .45, .15, .3)
    M['eye'] = clay('eye', '#120d14', .08, 0, 0, coat=1.); M['spark'] = glow('spark', '#ffffff', 1.6); M['mouth'] = clay('mouth', '#6b2030', .4, .1, 0)
    M['blush'] = clay('blush', '#d98aa6', .6, .3, .15); M['ashline'] = clay('ashline', '#f4f1ea', .7, .2, .3, 3); M['red'] = clay('red', '#c9271f', .4, .15, .2, 2)
    M['moon'] = clay('moon', '#fff3c4', .4, .3, .15, 2, emit=2.2); M['white'] = clay('white', '#f5efe2', .6, .25, .3)
    M['skinK'] = clay('skinK', '#c98455', .5, .25, .12, 1.2, prints=False); M['saffron'] = clay('saffron', '#ef7f1a', .6, .15, .35, 1.2, sheen=.6); M['dhoti'] = clay('dhoti', '#fbf1dc', .7, .2, .16, 1.6, sheen=.5, prints=False)
    M['blushK'] = clay('blushK', '#e0785f', .6, .3, .15); M['hairK'] = clay('hairK', '#1f1512', .5, .03, .6, 2, sheen=.4)
    return M


def crescent():
    """Crescent moon as a tapered thick arc."""
    return [(math.cos(a) * .30, math.sin(a) * .30) for a in np.linspace(math.pi * 1.02, math.pi * 2.18, 9)], [.08, .55, .95, 1.2, 1.3, 1.2, .95, .55, .08]


class Shiva:
    H = 2.62; R = (.84, .82, .79)

    def __init__(s, c, M):
        s.c = coll('shiva', c); c = s.c; s.root = empty('shiva', c); r = s.root; s.M = M; A = M['ash']
        s.body = empty('sbody', c, r); s.head = empty('shead', c, s.body); s.head.location = V(0, 1.95, 0); hp = s.head
        B = s.body
        # body: one pressed piece of clay
        fuse(c, A, [('b', (0, 1.36, 0), (.62, .44, .46)), ('b', (0, 1.02, .02), (.52, .5, .44)), ('b', (-.42, 1.52, 0), (.26, .22, .25)), ('b', (.42, 1.52, 0), (.26, .22, .25)), ('b', (0, .7, 0), (.5, .3, .42))], .035, 8, B, 'torso')
        ball(c, M['throat'], (0, 1.86, .03), (.33, .3, .31), parent=B)
        # tiger skin: skirt with an uneven hem and a hanging fold
        fuse(c, M['tiger'], [('c', (0, .33, 0), .80, .56, 1.05, .82), ('b', (-.35, -.13, .12), (.40, .22, .42)), ('b', (.38, -.08, .1), (.38, .2, .42)), ('b', (0, -.1, -.2), (.5, .2, .4)), ('b', (.0, -.2, .35), (.26, .2, .26))], .04, 7, B, 'skirt')
        tube(c, M['tiger'], [V(math.cos(a) * .575, .87 + .03 * math.sin(a * 3), math.sin(a) * .49) for a in np.linspace(0, TAU, 25)[:-1]], .085, closed=True, parent=B)
        tube(c, M['tiger'], [V(.4, .85, .42), V(.5, .6, .62), V(.47, .25, .74), V(.52, -.05, .70)], .13, [1, 1.1, .9, .35], B)
        for k in (-1, 1):
            tube(c, A, [V(k * .3, .1, 0), V(k * .3, -.45, .03), V(k * .31, -.95, .0), V(k * .31, -1.2, .02)], .2, [1.05, 1.05, .85, .8], B)
            fuse(c, A, [('b', (k * .33, -1.2, .1), (.2, .12, .28)), ('b', (k * .32, -1.1, -.02), (.17, .16, .18))] + [('b', (k * .33 + (j - 2) * .075, -1.22, .35 - abs(j - (1 if k > 0 else 3)) * .02), (.05, .05, .07)) for j in range(5)], .025, 4, B, 'foot')
            tube(c, M['bead'], [V(k * .31 + math.cos(a) * .19, -.98, math.sin(a) * .19) for a in np.linspace(0, TAU, 13)[:-1]], .045, closed=True, parent=B)
        # head
        o = V(0, 1.95, 0)
        s.hg = empty('hg', c, hp); s.hg.location = -o; h = s.hg; hy, hr = s.H, s.R
        fuse(c, A, [('b', (0, hy, 0), hr), ('b', (0, hy - .28, .06), (.66, .5, .64)), ('b', (-.80, hy - .06, .0), (.13, .2, .1)), ('b', (.80, hy - .06, .0), (.13, .2, .1))], .035, 6, h, 'head')
        for k in (-1, 1): tube(c, M['gold'], [V(k * .87, hy - .33 + math.sin(a) * .11, .03 + math.cos(a) * .11) for a in np.linspace(0, TAU, 13)[:-1]], .03, closed=True, parent=h)
        s.f = Face(c, h, hy, hr, dict(M, skin=A), .35, -.08, 1.05)
        for i in range(3): tube(c, M['ashline'], [s.f.at(q, .33 + i * .078 + .03 * (1 - q * q * 8), 1.008)[0] for q in np.linspace(-.27 + i * .02, .27 - i * .02, 7)], .021, [.5, 1, 1, 1, 1, 1, .5], h)
        q, n = s.f.at(0, .43, 1.0); s.eye3 = ball(c, M['red'], (0, 0, 0), (.048, .11, .035), parent=h); s.eye3.location = q; s.eye3.rotation_euler = (-.42, 0, 0)
        # hair: cap of thick locks combed up into the topknot
        fuse(c, M['haircap'], [('b', (0, hy + .16, -.16), (.88, .84, .80))], .05, 3, h, 'cap')
        R = random.Random(4)
        for i in range(30):
            a = lerp(-2.75, 2.75, i / 29); dx, dz = math.sin(a), math.cos(a)     # hairline, front to back
            y0 = hy + lerp(.50, -.35, (abs(a) / 2.75) ** 1.3); k = math.sqrt(max(.05, 1 - ((y0 - hy) / .84) ** 2))
            p0 = V(dx * .86 * k, y0, dz * .80 * k - .02); p1 = V(dx * .84, hy + .60 + R.uniform(-.05, .05), dz * .72 - .08); p2 = V(dx * .42, hy + .93, dz * .36 - .1); p3 = V(dx * .16, hy + 1.03, dz * .14 - .1)
            p01 = p0.lerp(p1, .5) + V(dx * .05, .06, dz * .05); tube(c, M['hair'], [p0, p01, p1, p2, p3], .098, [.75, 1.05, 1.1, 1, .8], h)
        # topknot: a coiled rope of hair
        n = 74; pts = []; rad = []
        for i in range(n):
            u = i / (n - 1); a = u * TAU * 4.1; r0 = lerp(.36, .08, u ** 1.25); pts.append(V(math.cos(a) * r0, hy + .92 + u * .62, math.sin(a) * r0 - .1)); rad.append(lerp(1.15, .55, u))
        s.knot = tube(c, M['hair'], pts, .135, rad, h, res=4)
        tube(c, M['bead'], [V(math.cos(a) * .47, hy + .9, math.sin(a) * .45 - .1) for a in np.linspace(0, TAU, 25)[:-1]], .055, closed=True, parent=h)
        cp, cr = crescent(); s.moon = tube(c, M['moon'], [V(.44 + x * .95, hy + 1.03 + y, .30) for x, y in [(p[0] * math.cos(.45) - p[1] * math.sin(.45), p[0] * math.sin(.45) + p[1] * math.cos(.45)) for p in cp]], .072, cr, h)
        # long loose locks: animated (n strands, m points)
        s.nl, s.ml = 22, 9; s.locks = multitube(c, M['hair'], s.nl, s.ml, .1, 'locks', res=5, bres=4, parent=None)
        # rudraksha
        for rr, yy, n in ((.60, 1.52, 24), (.42, 1.68, 18)):
            for i in range(n):
                a = i / n * TAU; fr = math.sin(a) * .5 + .5; ball(c, M['bead'], (math.cos(a) * rr * .93, yy - fr * (.36 if rr > .5 else .16) + .12, math.sin(a) * rr * .72 + fr * .10), (.062,) * 3, parent=B, sub=2)
        # Vasuki round the neck
        pts = []
        for i in range(44): u = i / 43; a = math.pi * .55 + u * TAU * 1.5; pts.append(V(math.cos(a) * .47, 1.70 + u * .22, math.sin(a) * -.43 + .02))
        pts += [V(.60, 1.98, .28), V(.86, 2.10, .42), V(.98, 2.32, .50), V(.97, 2.52, .54)]
        tube(c, M['snake'], pts, .105, [lerp(.35, 1.05, cl(i / 10)) for i in range(len(pts))], B, res=5)
        s.hood = empty('hood', c, B); s.hood.location = V(.97, 2.62, .55); s.hood.rotation_euler = (0, 0, -.25)
        fuse(c, M['snake'], [('b', (0, 0, 0), (.24, .27, .08)), ('b', (0, -.18, 0), (.13, .16, .09)), ('b', (0, .25, .05), (.12, .1, .15)), ('b', (0, .24, .16), (.09, .06, .09))], .02, 5, s.hood, 'hood')
        for i in range(5): y = .13 - i * .075; ball(c, M['belly'], (0, y, .065), (.14 * math.sqrt(max(.15, 1 - (y / .24) ** 2)), .032, .03), parent=s.hood, sub=3)
        for k in (-1, 1): ball(c, M['eye'], (k * .085, .29, .13), (.028, .032, .025), parent=s.hood, sub=3)
        # arms
        s.arms = []
        for k in (-1, 1):
            t = tube(c, A, [Vector()] * 5, .165, [1.12, 1.0, .92, .86, .80], B, res=8); hd = empty('hand', c, B)
            fuse(c, A, [('b', (0, .02, 0), (.15, .16, .09))] + [('b', ((j - 1.5) * .075, .19 - abs(j - 1.4) * .022, .0), (.043, .11, .045)) for j in range(4)] + [('b', (-k * .15, .03, .03), (.05, .1, .05), (0, 0, k * .6))], .018, 4, hd, 'palm')
            w = [tube(c, M['bead'], [V(math.cos(a) * .165, yy, math.sin(a) * .15) for a in np.linspace(0, TAU, 13)[:-1]], .042, closed=True, parent=hd) for yy in (-.13,)]
            s.arms.append((k, t, hd))
        # trident (stands in his left hand)
        s.tri = empty('tri', c, r); T = s.tri; G = M['gold']
        tube(c, G, [V(0, -1.3, 0), V(0, 0, 0), V(0, 2, 0), V(0, 3.55, 0)], .05, parent=T)
        for k in (-1, 1): tube(c, G, [V(0, 3.2, 0), V(k * .30, 3.22, 0), V(k * .40, 3.5, 0), V(k * .30, 3.8, 0), V(k * .33, 4.08, 0)], .055, [1.2, 1.2, 1.1, 1., .08], T)
        tube(c, G, [V(0, 3.4, 0), V(0, 3.8, 0), V(0, 4.05, 0), V(0, 4.4, 0)], .06, [1, 1.1, 1.2, .06], T)
        fuse(c, M['red'], [('c', (0, 2.92, 0), .17, .05, .2, 1), ('c', (0, 2.73, 0), .05, .17, .2, 1)], .018, 2, T, 'damaru')
        for y in (2.63, 3.02): tube(c, G, [V(math.cos(a) * .17, y, math.sin(a) * .17) for a in np.linspace(0, TAU, 13)[:-1]], .025, closed=True, parent=T)
        s.pose()

    POSES = {   # (elbow, wrist, hand rotation (pitch x, yaw y, roll z)) for right hand (viewer's left) and left hand
        'rest': ((-.92, 1.02, .12), (-.86, .52, .34), (3.0, 0, .1)), 'bless': ((-1.02, 1.0, .38), (-1.02, 1.58, .66), (0, 0, .08)),
        'open': ((-1.12, 1.18, .1), (-1.55, 1.52, .38), (-.6, 0, .75)), 'up': ((-1.05, 1.75, .1), (-1.12, 2.55, .22), (0, 0, .2)),
        'hold': ((.98, 1.08, .28), (1.24, 1.42, .52), (.2, 0, -.1)), 'restL': ((.92, 1.02, .12), (.86, .52, .34), (3.0, 0, -.1)), 'openL': ((1.12, 1.18, .1), (1.55, 1.52, .38), (-.6, 0, -.75)),
        'nockR': ((-.62, 1.22, .66), (.62, 1.62, .98), (.3, 0, -1.3)), 'drawR': ((-1.12, 1.62, .42), (-.36, 1.64, .98), (.3, 0, -1.4)), 'bowL': ((1.10, 1.46, .62), (1.72, 1.60, .96), (.2, 0, -.3)),
        'nam': ((-.74, 1.02, .46), (-.085, 1.34, .84), (-.25, 0, -.12)), 'namL': ((.74, 1.02, .46), (.085, 1.34, .84), (-.25, 0, .12))}

    def pose(s, right='rest', left='hold', r2=None, p=0., breath=0.):
        for (k, t, hd), nm, n2 in zip(s.arms, (right, left), (r2, None)):
            e, w, rot = [np.array(x, float) for x in s.POSES[nm]]
            if n2: e2, w2, ro2 = [np.array(x, float) for x in s.POSES[n2]]; e, w, rot = lerp(e, e2, p), lerp(w, w2, p), lerp(rot, ro2, p)
            sh = np.array((k * .50, 1.50, .0)); w = w + np.array((0, breath, 0))
            retube(t, [V(*sh), V(*(sh * .45 + e * .55 + np.array((k * .06, .03, 0)))), V(*e), V(*(e * .45 + w * .55)), V(*w)])
            hd.location = V(*w); d = V(*(w - e)); up = Vector((0, 0, 1)); hd.rotation_euler = (rot[0], -rot[2], rot[1])
            br = hd.children[-1]; br.rotation_mode = 'QUATERNION'; br.rotation_quaternion = hd.rotation_euler.to_quaternion().inverted() @ d.to_track_quat('Z', 'Y') if nm in ('nam', 'namL') else (1, 0, 0, 0)      # folded hands: the bracelet follows the forearm
        s.tri.location = V(1.24, 0, .68) if left == 'hold' else V(1.75, 0, -.55)
        for o in s.tri.children: o.hide_render = left in ('bowL', 'namL')

    def set_locks(s, t, spread=0., lift=0., wind=.12, seed=0, tip=None):
        """Loose locks: hang on the shoulders; `spread` 0..1 fans them out like a crown, `lift` raises them, wind moves them."""
        n, m = s.nl, s.ml; P = np.zeros((n, m, 3)); R = np.zeros((n, m)); q = np.linspace(0, 1, m)
        Mx = s.root.matrix_world
        rt = np.array((s.root.location.x, s.root.location.z, -s.root.location.y)); sc = s.root.scale.x
        for i in range(n):
            a = lerp(-2.6, 2.6, (i + .5) / n); side = math.sin(a); f = math.cos(a); rs = rnd(i, 3)
            a2 = math.copysign(.75 + abs(a) * .72, a); side, f = math.sin(a2), math.cos(a2)
            L = 1.75 + .5 * rs
            hang = np.stack([side * (.80 + .28 * np.sin(q * 2.2) + .10 * rs), s.H + .10 - q * L, f * .66 - .16 - .16 * np.sin(q * 3)], 1)
            ang = math.pi / 2 - a * .62; ln = 2.7 + 1.0 * rs
            fan = np.stack([side * .5 * (1 - q) + np.cos(ang) * ln * q + .22 * np.sin(q * 7 + i) * q, s.H + .45 + (np.sin(ang) * ln * .85 + .25) * q ** .85, -.35 - .25 * q + .3 * np.cos(q * 5 + i * 2) * q], 1)
            w = np.stack([np.sin(t * 2.1 + i * .9 + q * 4), .4 * np.sin(t * 1.7 + i + q * 3), np.cos(t * 1.9 + i * 1.3 + q * 4)], 1) * (q ** 1.4)[:, None] * wind
            e = cl(spread * 1.35 - .35 * rs); e = ez(e); p = hang * (1 - e) + fan * e + w; p[:, 1] += lift * q
            P[i] = p * sc + rt; R[i] = np.interp(q, [0, .15, .7, 1], [.75, 1.05, .85, .12]) * (1 + .15 * rs) * sc
        s.locks_P = P; set_strands(s.locks, P, R)


def rnd(i, k=0): x = math.sin(i * 127.1 + k * 311.7 + 13.7) * 43758.5453; return x - math.floor(x)


class King:
    """King Bhagiratha (NEW, waits for the owner's approval): brown skin, white dhoti, saffron cloth, small gold crown."""
    H = 1.86; R = (.50, .50, .48)

    def __init__(s, c, M):
        s.c = coll('king', c); c = s.c; s.root = empty('king', c); r = s.root; S = M['skinK']; s.lean = empty('klean', c, r); B = s.lean
        fuse(c, S, [('b', (0, 1.13, 0), (.30, .27, .22)), ('b', (0, .92, 0), (.26, .26, .21)), ('b', (-.21, 1.25, 0), (.13, .11, .12)), ('b', (.21, 1.25, 0), (.13, .11, .12)), ('b', (0, 1.36, 0), (.13, .16, .13))], .022, 7, B)
        s.dh = obj('dhotimesh', D.meshes.new('dhoti'), c, M['dhoti'], B); s.hem = tube(c, M['gold'], [Vector()] * 72, .019, closed=True, parent=B, name='hem', res=2)
        tube(c, M['gold'], [V(math.cos(a) * .270, .915, math.sin(a) * .222) for a in np.linspace(0, TAU, 25)[:-1]], .036, closed=True, parent=B); ball(c, M['gold'], (0, .915, .240), (.055, .055, .03), parent=B, sub=3)
        tube(c, M['saffron'], [V(-.24, 1.34, -.12), V(-.27, 1.36, .08), V(-.1, 1.16, .24), V(.12, .98, .25), V(.29, .86, .1), V(.27, .84, -.1)], .075, [1, 1.15, 1.1, 1.1, 1.1, .9], B)
        s.tail = tube(c, M['saffron'], [V(-.24, 1.36, -.1), V(-.3, 1.2, -.24), V(-.32, .95, -.3), V(-.36, .7, -.34)], .075, [1, 1.1, .9, .12], B)
        s.legs = [tube(c, S, [Vector()] * 4, .10, [1.1, 1.05, .9, .8], B) for _ in (0, 1)]; s.shin = [tube(c, S, [Vector()] * 3, .07, [1, 1, .9], B) for _ in (0, 1)]
        s.feet = [fuse(c, S, [('b', (0, 0, .06), (.075, .05, .13)), ('b', (0, .03, -.02), (.065, .07, .07))], .016, 3, B, 'foot') for _ in (0, 1)]
        h = s.hg = empty('khead', c, B); hy, hr = s.H, s.R
        fuse(c, S, [('b', (0, hy, 0), hr), ('b', (0, hy - .16, .04), (.41, .32, .39)), ('b', (-.49, hy - .05, 0), (.07, .11, .06)), ('b', (.49, hy - .05, 0), (.07, .11, .06))], .024, 6, h)
        fuse(c, M['hairK'], [('b', (0, hy + .10, -.12), (.525, .50, .47)), ('b', (0, hy - .22, -.26), (.40, .36, .26))], .03, 4, h)
        s.f = Face(c, h, hy, hr, dict(M, skin=S, blush=M['blushK']), .35, -.08, 1.08, hair=M['hairK'])
        q, n = s.f.at(0, .30, 1.); t = ball(c, M['red'], (0, 0, 0), (.022, .06, .016), parent=h, sub=3); t.location = q; t.rotation_euler = (-.3, 0, 0)
        cr = [V(math.cos(a) * .45, hy + .36, math.sin(a) * .43 - .04) for a in np.linspace(0, TAU, 25)[:-1]]; tube(c, M['gold'], cr, .052, closed=True, parent=h)
        for i in range(9): a = math.pi / 2 + (i - 4) * .42; hh = .30 - abs(i - 4) * .035; tube(c, M['gold'], [V(math.cos(a) * .45, hy + .38, math.sin(a) * .43 - .04), V(math.cos(a) * .44, hy + .38 + hh * .55, math.sin(a) * .42 - .04), V(math.cos(a) * .40, hy + .38 + hh, math.sin(a) * .38 - .04)], .062, [1.2, 1, .1], h)
        ball(c, M['red'], (0, hy + .47, .41), (.05, .065, .03), parent=h, sub=3)
        for k in (-1, 1): ball(c, M['gold'], (k * .5, hy - .17, .02), (.04, .05, .04), parent=h, sub=3)
        s.arms = [tube(c, S, [Vector()] * 5, .078, [1.1, 1, .95, .9, .85], B) for _ in (0, 1)]; s.hands = [ball(c, S, (0, 0, 0), (.07, .115, .05), parent=B) for _ in (0, 1)]
        for t in s.arms: pass
        s.pose()

    ARMS = {'rest': ((.42, .98, .03), (.38, .70, .14)), 'namaste': ((.34, .98, .16), (.045, 1.20, .40)), 'up': ((.60, 1.86, .06), (.055, 2.98, .06)), 'reins': ((.36, 1.0, .1), (.16, 1.02, .42)), 'joy': ((.48, 1.45, .02), (.60, 1.92, .1))}

    def drape(s, leg, wind, t):
        """A real dhoti: one cloth wrapped round the waist, falling in soft pleats to the shins; leg = 1 drapes it over the raised knee."""
        n, m = 216, 34; th = np.linspace(0, TAU, n, endpoint=False); v = np.linspace(0, 1, m); C, Sn = np.cos(th), np.sin(th); rows = []
        kn = np.clip(C, 0, 1) ** 1.6 * leg                                          # how much of the cloth lies on the raised knee (his left, +x)
        hem = .235 + .012 * np.sin(th * 3 + 1) + leg * (.045 + .10 * kn) - .035 * np.exp(-((th - TAU / 4) / .30) ** 2) * (1 - leg)
        front = np.exp(-((th - TAU / 4) / .42) ** 2)                                  # the fan of pleats in the middle
        for q in v:
            e = q ** .8; ax = lerp(.262, .325, e) + .03 * math.sin(q * math.pi); az = lerp(.214, .285, e) + .03 * math.sin(q * math.pi)
            bulge = kn * .235 * math.sin(min(1, q / .62) * math.pi / 2) * (1 - .30 * max(0, (q - .62) / .38)); inn = np.clip(-C, 0, 1) * leg * .085 * e
            pl = (.020 * np.cos(th * 34) * front * 1.25 + .011 * np.cos(th * 19 + .7 * np.sin(th * 2)) * (1 - front)) * min(1, q * 2.2) * (.55 + .65 * q)
            sw = .035 * wind * q ** 2 * np.sin(th * 2 + t * 3.2 - q * 2)
            R = 1 + pl / .3 + sw; X = C * (ax * R + bulge - inn) - .035 * leg * e; Z = Sn * az * R + .10 * kn * math.sin(min(1, q / .6) * math.pi / 2) + front * .022 * q; Y = .925 + (hem - .925) * q; rows.append(np.stack([X, -Z, Y], 1))
        last = rows[-1]; cen = last.mean(0)
        for f, dy in ((.965, .012), (.90, .06), (.70, .16)): x = cen + (last - cen) * f; x[:, 2] += dy; rows.append(x)      # turned-in edge, so the cloth has thickness
        P = np.concatenate(rows); me = s.dh.data
        if len(me.vertices) != len(P):
            k = len(rows); i = np.arange(n); f = [(int(a * n + j), int(a * n + (j + 1) % n), int((a + 1) * n + (j + 1) % n), int((a + 1) * n + j)) for a in range(k - 1) for j in i]
            me.clear_geometry(); me.from_pydata(P.tolist(), [], [x[::-1] for x in f])
            smooth(me)
        else: me.vertices.foreach_set('co', P.astype(np.float32).ravel()); me.update()
        h = last[::3] * 1.0; h = cen + (h - cen) * 1.012; h[:, 2] += .012; retube(s.hem, [Vector(x) for x in h])

    def pose(s, a='rest', b=None, p=0., leg=0., wind=0., t=0.):
        """leg = 1: standing on one toe, the other foot folded against the knee."""
        for i, k in enumerate((-1, 1)):
            e, w = [np.array(x, float) for x in s.ARMS[a]]
            if b: e2, w2 = [np.array(x, float) for x in s.ARMS[b]]; e, w = lerp(e, e2, p), lerp(w, w2, p)
            sg = np.array((k, 1, 1)); e, w = e * sg, w * sg; sh = np.array((k * .25, 1.25, 0))
            retube(s.arms[i], [V(*sh), V(*(sh * .5 + e * .5 + np.array((k * .03, 0, 0)))), V(*e), V(*((e + w) / 2)), V(*w)]); s.hands[i].location = V(*w); d = V(*(w - e)); s.hands[i].rotation_mode = 'QUATERNION'; s.hands[i].rotation_quaternion = d.to_track_quat('Z', 'Y')
        hip, kn, an = np.array((.13, .62, 0)), np.array((.15, .36, .05)), np.array((.15, .09, 0))
        for i, k in enumerate((-1, 1)):
            sg = np.array((k, 1, 1)); h_, k_, a_ = hip * sg, kn * sg, an * sg; fr = (0, 0, 0)
            if leg and k == 1: k_ = lerp(k_, np.array((.33, .52, .09)), leg); a_ = lerp(a_, np.array((.07, .285, .13)), leg); fr = (1.0 * leg, 0, 1.1 * leg)
            if leg and k == -1: h_, k_, a_ = [x + np.array((.10 * leg, .06 * leg, 0)) for x in (h_, k_, a_)]; fr = (1.05 * leg, 0, 0)
            retube(s.legs[i], [V(*h_), V(*(h_ + (k_ - h_) * .5)), V(*k_), V(*(k_ + (a_ - k_) * .35))]); retube(s.shin[i], [V(*(k_ + (a_ - k_) * .2)), V(*((k_ + a_) / 2)), V(*a_)])
            s.feet[i].location = V(a_[0], a_[1] - .04 - (.03 * leg if k < 0 else 0), a_[2] + (.02 * leg if k < 0 else 0)); s.feet[i].rotation_euler = (fr[0], fr[2], 0)
        s.drape(leg, wind, t)
        w = wind; retube(s.tail, [V(-.24, 1.36, -.1), V(-.3, 1.22 + .05 * w, -.24 - .1 * w), V(-.33 - .1 * w, 1.0 + .16 * w + .05 * math.sin(t * 5), -.32 - .3 * w), V(-.38 - .2 * w, .75 + .35 * w + .1 * math.sin(t * 5 - 1), -.36 - .55 * w)])
