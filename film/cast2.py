"""Ganesha for the film engine: same approved iconography as engine/src/chars.js. Red complexion, trunk curls to HIS LEFT
(viewer's right), left tusk whole, right tusk broken, right hand abhaya, modak in the left hand, gold crown."""
from cast import *


def ganesha_mats(M):
    M['gskin'] = clay('gskin', '#e2694f', .5, .25, .14, 1.2, prints=False); M['gear'] = clay('gear', '#f3a08c', .55, .2, .12, 1.4, prints=False); M['tusk'] = clay('tusk', '#fff6e2', .35, .2, .05, 2, coat=.4, prints=False)
    M['modak'] = clay('modak', '#fff0d2', .6, .2, .15, 3, prints=False); M['gdhoti'] = clay('gdhoti', '#f4b21c', .65, .1, .15, 1.6, sheen=.6, prints=False); M['sash'] = clay('sash', '#c9282d', .6, .1, .2, 1.6, sheen=.5, prints=False)
    M['lotus'] = clay('lotus', '#f58fb4', .5, .2, .1, 1.5, prints=False, sheen=.6); M['lotus2'] = clay('lotus2', '#ffc7da', .5, .2, .1, 1.5, prints=False, sheen=.6); M['blushG'] = clay('blushG', '#f7a3a3', .6, .2, .1); return M


class Ganesha:
    """Seated on a lotus; origin = middle of the seat's bottom."""
    def __init__(s, c, M):
        s.c = coll('ganesha', c); c = s.c; s.root = empty('ganesha', c); S = M['gskin']; G = M['gold']; r = s.root; B = s.body = empty('gbody', c, r); B.location = V(0, .42, 0)
        # lotus seat
        for k, (n, rad, y, ln, mt) in enumerate(((14, 1.02, .16, .50, 'lotus'), (12, .86, .27, .44, 'lotus2'))):
            for i in range(n):
                a = (i + .5 * k) / n * TAU; o = ball(c, M[mt], (math.cos(a) * rad, y, math.sin(a) * rad), (.20, ln * .62, .07), parent=r, sub=3, name='petal'); d = Vector((math.cos(a), -math.sin(a), .75)).normalized(); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y') @ Quaternion((0, 0, 1), 0); 
        fuse(c, M['lotus2'], [('c', (0, .24, 0), .92, .98, .34, 1)], .05, 4, r, 'seat')
        # crossed legs under a yellow dhoti
        fuse(c, M['gdhoti'], [('b', (0, .20, .02), (.62, .27, .50)), ('b', (-.48, .14, .30), (.36, .19, .26), (0, .5, 0)), ('b', (.48, .14, .30), (.36, .19, .26), (0, -.5, 0)), ('b', (0, .12, .50), (.34, .14, .20))], .03, 7, B, 'legs')
        for k in (-1, 1): fuse(c, S, [('b', (k * .20, .10, .68), (.17, .09, .11), (0, k * .5, 0))] + [('b', (k * .05 + (j - 1.5) * .05, .10, .74 - abs(j - 1.5) * .012), (.032, .05, .05)) for j in range(4)], .018, 3, B, 'gfoot'); tube(c, G, [V(k * .36 + math.cos(a) * .02, .13 + math.cos(a) * .12, .60 + math.sin(a) * .13) for a in np.linspace(0, TAU, 13)[:-1]], .025, closed=True, parent=B)
        fuse(c, S, [('b', (0, .78, .05), (.54, .52, .50)), ('b', (0, 1.16, .0), (.42, .28, .32)), ('b', (-.40, 1.22, 0), (.19, .17, .18)), ('b', (.40, 1.22, 0), (.19, .17, .18))], .032, 7, B, 'gtorso')
        tube(c, M['sash'], [V(math.cos(a) * .53, .47 + .02 * math.sin(a), .05 + math.sin(a) * .49) for a in np.linspace(0, TAU, 25)[:-1]], .07, closed=True, parent=B)
        tube(c, M['white'], [V(-.34, 1.32, .16), V(-.10, 1.12, .44), V(.20, .85, .55), V(.42, .62, .42)], .022, parent=B)          # sacred thread
        for i in range(13): a = -1.25 + i * .208; ball(c, G, (math.sin(a) * .40, 1.30 - math.cos(a) * .20, .10 + math.cos(a) * .34), (.05,) * 3, parent=B, sub=2)
        ball(c, M['red'], (0, 1.06, .47), (.07, .08, .04), parent=B, sub=3)
        # head
        H = s.head = empty('ghead', c, B); H.location = V(0, 1.78, .04)
        tr = [V(0, -.10, .46), V(0, -.34, .62), V(.01, -.62, .64), V(.12, -.90, .58), V(.34, -1.00, .60), V(.46, -.86, .66), V(.36, -.76, .70)]; s.tr0 = tr
        fuse(c, S, [('b', (0, 0, 0), (.62, .57, .54)), ('b', (0, -.14, .34), (.30, .30, .26)), ('b', (-.24, -.18, .28), (.22, .20, .2)), ('b', (.24, -.18, .28), (.22, .20, .2)), ('b', (-.22, .30, .10), (.28, .24, .3)), ('b', (.22, .30, .10), (.28, .24, .3))], .028, 7, H, 'ghead')
        s.trunk = tube(c, S, tr, .165, [1.18, 1.10, .98, .84, .70, .58, .46], H, res=10)
        s.ears = []
        for k in (-1, 1):
            e = empty('ear', c, H); e.location = V(k * .52, .0, -.06); s.ears.append((k, e)); fuse(c, S, [('b', (k * .28, .06, 0), (.36, .42, .07)), ('b', (k * .20, -.22, 0), (.25, .28, .06))], .022, 5, e, 'ear'); fuse(c, M['gear'], [('b', (k * .28, .05, .045), (.26, .31, .05)), ('b', (k * .20, -.19, .04), (.17, .19, .045))], .022, 4, e, 'earin'); ball(c, G, (k * .20, -.47, .04), (.06, .08, .05), parent=e, sub=3)
        s.tL = tube(c, M['tusk'], [V(.20, -.22, .46), V(.28, -.32, .66), V(.35, -.31, .84), V(.40, -.24, .96)], .062, [1.15, 1, .75, .12], H); s.tR = tube(c, M['tusk'], [V(-.20, -.22, .46), V(-.25, -.29, .58), V(-.27, -.31, .65)], .062, [1.15, 1.05, .98], H)
        s.f = Face(c, H, .06, (.62, .57, .54), dict(M, skin=S, blush=M['blushG']), .37, .0, .92, hair=M['hairK']); s.f.nose.hide_render = True; s.f.smile.scale = (0, 0, 0); s.f.open.scale = (0, 0, 0)
        for i in range(3): tube(c, M['ashline'], [s.f.at(q, .42 + i * .07, 1.0)[0] for q in np.linspace(-.20, .20, 6)], .016, [.5, 1, 1, 1, 1, .5], H)
        q, n = s.f.at(0, .49, 1.01); t = ball(c, M['red'], (0, 0, 0), (.035, .11, .025), parent=H, sub=3); t.location = q; t.rotation_euler = (-.5, 0, 0)
        # crown
        fuse(c, G, [('c', (0, .56, -.05), .46, .40, .20, .95), ('c', (0, .74, -.07), .37, .27, .24, .95), ('c', (0, .94, -.09), .24, .13, .24, .95), ('b', (0, 1.10, -.10), (.10, .11, .10))], .02, 3, H, 'crown')
        for i in range(24): a = i / 24 * TAU; ball(c, G, (math.cos(a) * .47, .49, -.05 + math.sin(a) * .45), (.038,) * 3, parent=H, sub=2)
        for i in range(5): a = math.pi / 2 + (i - 2) * .55; ball(c, M['red'], (math.cos(a) * .425, .60, -.05 + math.sin(a) * .405), (.055, .07, .035), parent=H, sub=3)
        # arms: right hand blesses, left hand holds the modak
        s.arms = []
        for k, e, w in ((-1, (-.74, .92, .26), (-.72, 1.34, .52)), (1, (.72, .84, .30), (.62, .92, .70))):
            tube(c, S, [V(k * .42, 1.22, 0), V(k * .62, 1.08, .10), V(*e), V((e[0] + w[0]) / 2, (e[1] + w[1]) / 2 + .02, (e[2] + w[2]) / 2 + .02), V(*w)], .135, [1.1, 1, .95, .9, .85], B, res=8)
            tube(c, G, [V(k * .62 + math.cos(a) * .14, 1.08 + math.sin(a) * .06, .10 + math.sin(a) * .13) for a in np.linspace(0, TAU, 13)[:-1]], .028, closed=True, parent=B)
            h = empty('ghand', c, B); h.location = V(*w); s.arms.append(h)
            if k < 0: fuse(c, S, [('b', (0, .06, 0), (.13, .15, .08))] + [('b', ((j - 1.5) * .066, .22 - abs(j - 1.4) * .02, 0), (.038, .10, .04)) for j in range(4)] + [('b', (.14, .06, .02), (.045, .09, .045), (0, 0, -.6))], .016, 4, h, 'gpalm'); ball(c, M['red'], (0, .07, .075), (.045, .045, .012), parent=h, sub=3)
            else: fuse(c, S, [('b', (0, .02, .02), (.15, .075, .14)), ('b', (-.10, .07, .08), (.045, .07, .04)), ('b', (0, .07, .13), (.045, .07, .04)), ('b', (.10, .07, .08), (.045, .07, .04))], .016, 4, h, 'gpalm')
        h = s.arms[1]; fuse(c, M['modak'], [('b', (0, .17, .02), (.14, .115, .14)), ('c', (0, .31, .02), .10, .012, .17, 1)], .014, 3, h, 'modak')
        for i in range(9): a = i / 9 * TAU; tube(c, M['modak'], [V(math.cos(a) * .135, .15, .02 + math.sin(a) * .135), V(math.cos(a) * .105, .25, .02 + math.sin(a) * .105), V(math.cos(a) * .02, .38, .02 + math.sin(a) * .02)], .014, parent=h)

    def pose(s, t, open=1., mood='joy'):
        s.f.set(open, mood); s.f.smile.hide_render = s.f.open.hide_render = True
        for k, e in s.ears: e.rotation_euler = (0, 0, -k * (.42 + .16 * math.sin(t * 2.2)))
        w = .05 * math.sin(t * 1.7); p = [q.copy() for q in s.tr0]
        for i, q in enumerate(p): q.x += w * (i / 6) ** 2; q.z += .04 * math.sin(t * 1.7 + 1) * (i / 6) ** 2
        retube(s.trunk, p); s.head.rotation_euler = (.03 * math.sin(t * 1.3), .035 * math.sin(t * 1.1), .04 * math.sin(t * .9)); s.body.scale = (1, 1, 1 + .008 * math.sin(t * 2.3)); s.arms[0].rotation_euler = (-.1, .05 * math.sin(t * 2), 0)
