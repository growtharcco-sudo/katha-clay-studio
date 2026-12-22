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
cat = at('catch') + .30; SEC = [(0, at('penance'), (-12, 0, 3, 7), .17, 1100), (at('penance'), at('yes'), (-12, 0, 7), .10, 800), (at('yes'), at('fall'), (-12, 0, 4, 7, 12), .13, 1300), (at('fall'), at('pride'), (-12, -5, 0, 3, 7), .20, 1500), (at('pride'), cat - .12, (-11, 1, 4, 8, 13), .22, 1900), (cat + .5, at('lost'), (-12, 0, 4, 7, 12), .17, 1700), (at('lost'), at('release'), (-12, -11, 0, 6), .13, 700), (at('release'), at('earth'), (-8, 0, 4, 7), .13, 1300), (at('earth'), at('end'), (-12, 0, 5, 9, 12), .19, 1900), (at('end'), Du, (-12, 0, 4, 7, 12, 16), .22, 2200)]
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
beat(.0, at('penance'), 100, 'D.t.d.tkD.t.d.tt', .8); ost(at('penance'), at('yes'), 112, (0, 7, 12, 7, 3, 7, 12, 7), .06); beat(at('penance'), at('yes'), 112, 'D...t...d...t.k.', .55)
ost(at('fall'), cat - .12, 138, (0, 0, 12, 0, 1, 0, 13, 0), .16); beat(at('fall'), cat - .12, 138, 'D.tkd.tkDktkdktk', 1.0)
ost(at('earth'), at('end'), 126, (0, 5, 9, 12, 9, 5, 4, 5), .13); beat(at('earth'), at('end'), 126, 'D.tkd.t.D.tkdtkt', .95)
for q in (at('end'), at('end') + 1.15): put(mus, drum(55, 1.4), q, .75); put(mus, bell(sa * 4), q, .10)
put(mus, bell(sa * 4), at('yes', .28), .12); put(mus, bell(sa * 6), at('yes', .33), .06); put(mus, bell(sa * 4), at('release', .5), .10)
put(mus, conch(2.0), .02, .16, .4); put(mus, conch(3.2, 233), at('end') - .15, .24); put(mus, conch(2.4, 233), cat + .75, .13, .6)
# river, wind, impact
def noise_env(pts, lo, hi, g, pan=.5): put(fx, filt(rng.normal(size=N), lo, hi) * np.interp(t, [p[0] for p in pts], [p[1] for p in pts]), 0, g, pan)
F0, F1 = at('fall'), at('pride')
for pan, sd in ((.15, 0), (.85, 1)):
    noise_env([(0, .55), (at('penance') - .2, .8), (at('penance') + .1, 0), (F0, 0), (F0 + .6, .45), (F1, .6), (F1 + 3, .8), (cat, 1.5), (cat + .1, 1.6), (cat + 1.6, .5), (at('lost'), 0.12), (at('lost') + .3, .30), (at('release') - .1, .25), (at('release', .4), 0), (at('release', .6), .16), (at('earth'), .2), (at('earth') + .3, .8), (at('end') - .1, .7), (at('end') + .3, .14), (Du, .1)], 90, 1500, .20, pan)
    noise_env([(0, .3), (at('penance'), 0), (F0, 0), (F1, .6), (cat, 1.), (cat + 1.2, .1), (at('release', .45), 0), (at('release', .65), .35), (at('earth', .1), .5), (at('end'), .3), (Du, .22)], 2500, 9000, .05, pan)
noise_env([(at('penance') - .01, 0), (at('penance') + .4, .5), (at('penance', .5), 1), (at('yes'), 0)], 250, 700, .10)
put(fx, boom(), .0, .55); put(fx, riser(cat - at('pride')), at('pride'), .50); put(fx, boom(4.5), cat, 1.35); put(fx, boom(2.), at('fall', .16), .5); put(fx, riser(.7), at('fall') - .55, .3); put(fx, riser(.6), at('end') - .6, .22)
for k_ in ('penance', 'yes', 'lost', 'release', 'earth'): m = int(.5 * SR); q = np.linspace(0, 1, m); put(fx, filt(rng.normal(size=m), 500, 4000) * np.sin(np.pi * q) ** 2, L[k_]['s0'] - .25, .13)
# hoofs
q = at('earth')
while q < at('end') - .1:
    for o in (0, .11, .20): put(fx, dhol(.07, 210), q + o, .10, .6)
    q += .48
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
