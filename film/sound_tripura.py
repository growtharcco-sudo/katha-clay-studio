"""Cinematic sound made in code (no samples, no licences): drums, drone, strings, conch, river, impact. python film/sound.py work/<id>"""
import json, subprocess, sys
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
W = sys.argv[1].rstrip('/'); TL = json.load(open(f'{W}/timeline.json')); L = TL['lines']; Du = TL['dur']; SR = 48000; N = int(Du * SR); t = np.arange(N) / SR; rng = np.random.default_rng(3)
mus = np.zeros((N, 2)); fx = np.zeros((N, 2)); at = lambda k, f=0.: L[k]['s0'] + (min(L[k]['s1'], Du) - L[k]['s0']) * f
def put(b, y, t0, g=1., pan=.5):
    i = int(t0 * SR); j = max(0, -i); i = max(i, 0); e = min(N, i + len(y) - j)
    if e > i: b[i:e, 0] += y[j:j + e - i] * g * np.sqrt(1 - pan); b[i:e, 1] += y[j:j + e - i] * g * np.sqrt(pan)
def filt(y, lo=None, hi=None, o=2): 
    if lo: y = sosfilt(butter(o, lo, 'high', fs=SR, output='sos'), y)
    if hi: y = sosfilt(butter(o, hi, 'low', fs=SR, output='sos'), y)
    return y
def drum(f=62, d=.9, snap=.35): m = int(d * SR); q = np.arange(m) / SR; ph = 2 * np.pi * np.cumsum(f * (1 + 1.6 * np.exp(-q * 32))) / SR; return np.sin(ph) * np.exp(-q * 5.2) + snap * filt(rng.normal(size=m), 300, 2600) * np.exp(-q * 45)
def dhol(d=.22, f=330): m = int(d * SR); q = np.arange(m) / SR; return (np.sin(2 * np.pi * f * q * (1 + .25 * np.exp(-q * 50))) * .6 + .5 * filt(rng.normal(size=m), 900, 5200)) * np.exp(-q * 26)
def boom(d=4.): m = int(d * SR); q = np.arange(m) / SR; return np.sin(2 * np.pi * np.cumsum(34 + 70 * np.exp(-q * 7)) / SR) * np.exp(-q * 1.5) * 1.3 + filt(rng.normal(size=m), 40, 900) * np.exp(-q * 3.2) * 1.2 + filt(rng.normal(size=m), 1500, 9000) * np.exp(-q * 5) * .28
def riser(d): m = int(d * SR); q = np.linspace(0, 1, m); n = rng.normal(size=m); a = filt(n, 300, 1400); b = filt(n, 2500, 9000); return (a * (1 - q) + b * q) * q ** 2.2 * .6 + .22 * np.sin(2 * np.pi * np.cumsum(90 + 420 * q ** 2) / SR) * q ** 2
def string(f, d, att=.6, rel=.8, br=1500):
    m = int(d * SR); q = np.arange(m) / SR; y = 0
    for dt in (-.0035, 0, .004): ph = f * (1 + dt) * q + .0035 * np.sin(2 * np.pi * 5.1 * q + dt * 900); y = y + 2 * (ph % 1) - 1
    return filt(y, 60, br) * np.minimum(1, q / att) * np.clip((d - q) / rel, 0, 1) / 3
def conch(d=2.6, f=233): m = int(d * SR); q = np.arange(m) / SR; g = f * (1 - .10 * np.exp(-q * 6)) * (1 + .004 * np.sin(2 * np.pi * 5 * q)); ph = 2 * np.pi * np.cumsum(g) / SR; return sum(np.sin(ph * h) * a for h, a in ((1, 1), (2, .55), (3, .30), (4, .12), (5, .06))) * np.minimum(1, q / .16) * np.clip((d - q) / .7, 0, 1) * .5 + .04 * filt(rng.normal(size=m), 500, 2500) * np.clip((d - q) / .7, 0, 1)
def bell(f, d=5): m = int(d * SR); q = np.arange(m) / SR; return sum(a * np.sin(2 * np.pi * f * r * q) * np.exp(-q * k) for r, a, k in ((1, 1, .8), (2.01, .6, 1.1), (2.76, .4, 1.6), (5.4, .2, 2.6), (8.9, .1, 4)))
sa = 138.59; semi = lambda n: sa * 2 ** (n / 12)
# drone under everything (tanpura)
def pluck(f, d=5.): m = int(d * SR); q = np.arange(m) / SR; return sum((1 / h ** .9) * (1 + .9 * np.exp(-((h - 7) / 3.) ** 2)) * np.sin(2 * np.pi * f * h * q * (1 + .0004 * h) + h) * np.exp(-q * (.4 + .1 * h)) for h in range(1, 15)) * np.minimum(1, q / .01)
P = [pluck(f) for f in (sa * 1.5, sa * 2, sa * 2, sa)]; k = 0; q0 = 0.
while q0 < Du - .8: put(mus, P[k % 4], q0, .055, .35 + .1 * (k % 4)); q0 += .9; k += 1
# chords per section: (start, end, notes, level, brightness)
hit, jn, w1, w2, rel, one = at('shot', .50), at('join', .60), at('chariot', .54), at('chariot', .70), at('shot', .125), at('worship', .78)
SEC = [(0, at('cities'), (-12, 0, 3, 7), .18, 1200), (at('cities'), at('join'), (-12, 0, 5, 8), .15, 1300), (at('join'), jn, (-12, 0, 3, 7), .16, 1200), (jn, at('chariot'), (-12, 0, 4, 7, 12), .19, 2000), (at('chariot'), at('bow'), (-12, -5, 0, 3, 7), .18, 1600), (at('bow'), at('wait'), (-8, 0, 4, 7), .15, 1500), (at('wait'), at('voice'), (-12, -11, 0, 6), .14, 800), (at('voice'), at('worship'), (-12, 0, 4, 11), .17, 2100), (at('worship'), one, (-12, 0, 5, 9), .16, 1500), (one, at('shot'), (-12, 0, 4, 7, 12), .20, 2200), (at('shot'), hit - .12, (-11, 1, 4, 8, 13), .20, 1900), (hit + .4, at('end'), (-12, 0, 7, 12), .16, 1300), (at('end'), Du, (-12, 0, 4, 7, 12, 16), .22, 2200)]
for a, b, ns, g, br in SEC:
    for j, n in enumerate(ns): put(mus, string(semi(n), b - a + .6, br=br), a - .1, g * .8, .25 + .5 * j / max(1, len(ns) - 1))
# pulse: low string ostinato + drums, builds with the story
def beat(a, b, bpm, pat, g, low=62):
    s = 60 / bpm / 2; i = 0; q = a
    while q < b - .05:
        c = pat[i % len(pat)]
        if c == 'D': put(mus, drum(low), q, .50 * g)
        if c in 'Dd': put(mus, drum(low * 1.5, .5), q, .22 * g, .4)
        if c == 't': put(mus, dhol(), q, .13 * g, .65)
        if c == 'k': put(mus, dhol(.14, 520), q, .09 * g, .3)
        q += s; i += 1
def ost(a, b, bpm, seq, g):
    s = 60 / bpm / 2; i = 0; q = a
    while q < b - .05: put(mus, string(semi(seq[i % len(seq)]), s * .95, .012, .06, 1800), q, g, .3 + .4 * (i % 2)); q += s; i += 1
beat(.0, at('cities'), 104, 'D.t.d.tkD.t.d.tt', .8); ost(at('cities'), at('join'), 116, (0, 7, 12, 7, 5, 8, 12, 8), .07); beat(at('cities'), at('join'), 116, 'D..td.t.D..td.tk', .6)
ost(at('join'), jn - .1, 140, (0, 0, 12, 0, 3, 0, 12, 0), .10); beat(at('join'), jn - .1, 140, 'D.tkd.tk', .7); ost(at('chariot'), at('bow'), 124, (0, 3, 7, 12, 7, 3, 0, 7), .10); beat(at('chariot'), at('bow'), 124, 'D.tkd.t.D.tkdtkt', .85)
beat(at('bow'), at('wait'), 100, 'D...d.t.D...d.tk', .6)
q = at('wait')
while q < at('voice') - .2: put(mus, drum(48, .6, .1), q, .42); put(mus, drum(44, .5, .05), q + .24, .30); q += .92          # a heartbeat while he waits
ost(at('shot', .2), hit - .1, 150, (0, 0, 12, 0, 1, 0, 13, 0), .16); beat(at('shot', .2), hit - .1, 150, 'DtkdDtkd', .95)
for q in (at('end'), at('end') + 1.15): put(mus, drum(55, 1.4), q, .75)
for x, n, g in ((at('voice', .10), 4, .16), (at('voice', .16), 6, .09), (at('worship', .06), 4, .12), (at('worship', .3), 6, .06), (at('end'), 4, .12), (jn, 4, .12), (one, 4, .14), (one + .08, 6, .07), (at('bow', .6), 6, .07)): put(mus, bell(sa * n), x, g)
put(mus, conch(2.0), .02, .15, .4); put(mus, conch(2.6, 233), at('voice') - .1, .13, .5); put(mus, conch(3.2, 233), at('end') - .15, .24)
# river, wind, impact
def noise_env(pts, lo, hi, g, pan=.5): put(fx, filt(rng.normal(size=N), lo, hi) * np.interp(t, [p[0] for p in pts], [p[1] for p in pts]), 0, g, pan)
F0 = at('cities')
for k_, f in (('cities', .0), ('cities', .185), ('cities', .365), ('cities', .56)): m = int(.6 * SR); q = np.linspace(0, 1, m); put(fx, filt(rng.normal(size=m), 400, 5200) * np.sin(np.pi * q) ** 2, at(k_, f) - .25, .22)
noise_env([(0, .6), (at('cities'), .3), (at('join'), .5), (jn, 1.), (jn + 1, .2), (at('voice'), .2), (at('voice') + .5, .7), (at('worship'), .2), (at('shot', .13), .2), (at('shot', .22), 1.6), (hit, 2.2), (hit + .1, 1.4), (at('end'), .3), (Du, .1)], 120, 1300, .13)
put(fx, boom(), .0, .5); put(fx, riser(jn - at('join', .1)), at('join', .1), .32); put(fx, boom(3.), jn, .75); put(fx, riser(.6), w1 - .6, .22); put(fx, boom(2.), w1, .6); put(fx, riser(.5), w2 - .5, .2); put(fx, boom(2.), w2, .6)
m = int(1.1 * SR); q = np.arange(m) / SR; tw = sum(np.sin(2 * np.pi * f * q * (1 + .02 * np.exp(-q * 9))) * a for f, a in ((98, 1), (196, .6), (294, .35), (491, .2))) * np.exp(-q * 4.5) + filt(rng.normal(size=m), 1200, 7000) * np.exp(-q * 22) * .5; put(fx, tw, rel, .75)      # the string of the bow
for x in (at('wait', .10), at('hook', .3)): m = int(.9 * SR); q = np.linspace(0, 1, m); put(fx, filt(rng.normal(size=m), 180, 700) * np.sin(np.pi * q) * (.5 + .5 * np.sin(2 * np.pi * (18 + 14 * q) * q)), x, .16)
put(fx, riser(hit - at('shot', .2)), at('shot', .2), .5); put(fx, boom(4.5), hit, 1.35); put(fx, riser(.7), one - .7, .22); put(fx, boom(2.5), one, .55); put(fx, riser(.6), at('end') - .6, .2)
for k_ in ('join', 'chariot', 'bow', 'wait', 'worship'): m = int(.5 * SR); q = np.linspace(0, 1, m); put(fx, filt(rng.normal(size=m), 500, 4000) * np.sin(np.pi * q) ** 2, L[k_]['s0'] - .25, .13)
cat = hit
# hall
m = int(1.9 * SR); q = np.arange(m) / SR; ir = np.stack([filt(np.random.default_rng(i).normal(size=m), 200, 5200) * np.exp(-q * 3.4) for i in (1, 2)], 1); ir /= np.sqrt((ir ** 2).sum(0))
wet = np.stack([fftconvolve(mus[:, i] + .4 * fx[:, i], ir[:, i])[:N] for i in (0, 1)], 1); out = mus + .30 * wet + fx
duck = 1 - .985 * (np.clip((t - (cat - .16)) / .04, 0, 1) * (t < cat))          # a held breath just before the impact
out *= duck[:, None]; out *= (np.clip(t / .02, 0, 1) * np.clip((Du - t) / 1.2, 0, 1))[:, None]; out = np.tanh(out / np.percentile(np.abs(out), 99.7) * .9) * .8
sf.write(f'{W}/music.wav', out, SR)
for l in ('en', 'hi'):
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{W}/voice_{l}.wav', '-i', f'{W}/music.wav', '-filter_complex', "[0:a]aresample=48000,pan=stereo|c0=c0|c1=c0,highpass=f=75,equalizer=f=3000:t=q:w=1.2:g=2.5,acompressor=threshold=0.08:ratio=3.5:attack=5:release=120:makeup=1.6,volume=1.9[v];[v]asplit=2[v1][v2];[1:a]volume=0.50[m];[m][v1]sidechaincompress=threshold=0.035:ratio=5:attack=20:release=320[md];[md][v2]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000", '-c:a', 'pcm_s16le', f'{W}/mix_{l}.wav'], check=True)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{W}/mix_{l}.wav', '-c:a', 'flac', f'{W}/mix_{l}.flac'], check=True)
print('sound ok', Du)
