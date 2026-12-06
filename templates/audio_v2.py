"""Synthesize an original beat + SFX from cues.json. Usage: audio.py cues.json out.wav"""
import sys, json, wave
import numpy as np

SR = 44100
cues = json.load(open(sys.argv[1]))
dur = cues["dur"]
n = int(dur * SR)
mix = np.zeros(n)
rng = np.random.default_rng(7)


def add(sig, t, gain=1.0):
    i = int(t * SR)
    if i >= n: return
    j = min(n, i + len(sig))
    mix[i:j] += sig[: j - i] * gain


def env(length, attack=0.002, decay=0.1):
    tt = np.arange(int(length * SR)) / SR
    a = np.clip(tt / attack, 0, 1)
    return a * np.exp(-tt / decay)


def lp(x, a):  # one-pole lowpass, a in (0,1); a may be array
    y = np.zeros_like(x); s = 0.0
    a = np.broadcast_to(a, x.shape)
    for i in range(len(x)):
        s += a[i] * (x[i] - s); y[i] = s
    return y


# --- beat ---
bpm = cues.get("bpm", 124); beat = 60 / bpm
L = 0.35; tt = np.arange(int(L * SR)) / SR
kick = np.sin(2 * np.pi * np.cumsum(45 + 110 * np.exp(-tt / 0.04)) / SR) * env(L, .001, .12)
hat = lp(rng.standard_normal(int(.05 * SR)), 0.9) - lp(rng.standard_normal(int(.05 * SR)), 0.05)
hat = (rng.standard_normal(int(.05 * SR)) - lp(rng.standard_normal(int(.05 * SR)), .3)) * env(.05, .001, .012)
clap = (rng.standard_normal(int(.2 * SR))) * env(.2, .001, .05)
clap = clap - lp(clap, .08)
roots = [55.0, 55.0, 43.65, 49.0]  # A1 A1 F1 G1
loud = cues.get('loud', []); quiet = cues.get('quiet', 1.0)
g = lambda x: 1.0 if any(lo <= x < hi for lo, hi in loud) else quiet
k = 0
t = 0.0
while t < dur:
    bar = int(t / (4 * beat)) % 4
    G = g(t)
    add(kick, t, .9 * G)
    add(hat, t + beat / 2, .25 * G)
    if k % 4 in (1, 3): add(clap, t, .35 * G)
    for e in (0, .5):  # bass eighths
        f = roots[bar]
        bl = beat / 2 * .9; bt = np.arange(int(bl * SR)) / SR
        saw = 2 * ((bt * f) % 1) - 1
        add(lp(saw, .06) * env(bl, .003, .12), t + e * beat, .55 * G)
    k += 1; t += beat

# --- music layer: chords + arpeggio (original, Am F G progression) ---
if cues.get("music"):
    CH = [[220.0, 261.63, 329.63], [220.0, 261.63, 329.63], [174.61, 220.0, 261.63], [196.0, 246.94, 293.66]]  # Am Am F G
    bar_len = 4 * beat
    t = 0.0; b = 0
    while t < dur:
        chord = CH[b % 4]; G = g(t)
        # pad: detuned saws, lowpassed, opens up in loud sections
        m = int(bar_len * SR); pt = np.arange(m) / SR
        pad = sum(2 * ((pt * f * d) % 1) - 1 for f in chord for d in (0.997, 1.003)) / 6
        pad = lp(pad, 0.05 + 0.10 * G) * np.clip(pt / 0.08, 0, 1) * np.clip((bar_len - pt) / 0.1, 0, 1)
        add(pad, t, 0.32 * (0.6 + 0.4 * G))
        # arpeggio: 16th notes, chord tones up an octave
        step = beat / 4
        for i in range(16):
            f = chord[[0, 1, 2, 1][i % 4]] * (2 if i % 8 < 4 else 4)
            al = step * 0.9; at = np.arange(int(al * SR)) / SR
            sq = np.sign(np.sin(2 * np.pi * f * at)) * 0.5 + np.sin(2 * np.pi * f * at) * 0.5
            add(lp(sq, 0.25) * env(al, 0.002, 0.06), t + i * step, 0.13 * G)
        t += bar_len; b += 1

# --- sfx ---
for c in cues["whoosh"]:
    Lw = .5; m = int(Lw * SR); x = rng.standard_normal(m)
    prog = np.linspace(0, 1, m); cut = 0.02 + 0.35 * np.sin(np.pi * prog) ** 2
    w = lp(x, cut) * np.sin(np.pi * prog) ** 1.5
    add(w, c - .28, .9)
for c in cues["hit"]:
    Lh = .9; ht = np.arange(int(Lh * SR)) / SR
    boom = np.sin(2 * np.pi * np.cumsum(38 + 80 * np.exp(-ht / .05)) / SR) * env(Lh, .001, .35)
    nz = rng.standard_normal(len(ht)) * env(Lh, .001, .06)
    add(boom * 1.3 + lp(nz, .25) * .8, c, cues.get('hit_gain', 1.0))
for c in cues.get('crash', []):
    Lc = 1.6; m = int(Lc * SR); x = rng.standard_normal(m)
    add((x - lp(x, .15)) * env(Lc, .001, .45), c, .55)
for c in cues["ticks"]:
    Lt = .035; tt2 = np.arange(int(Lt * SR)) / SR
    add(np.sin(2 * np.pi * 2600 * tt2) * env(Lt, .0005, .008), c, .35)
for c in cues["ding"]:
    Ld = .8; dt = np.arange(int(Ld * SR)) / SR
    add((np.sin(2 * np.pi * 1318.5 * dt) + .6 * np.sin(2 * np.pi * 1975.5 * dt)) * env(Ld, .002, .22), c, .3)

# master: fade out, soft clip, normalise to -1 dBFS
fo = int(.45 * SR); mix[-fo:] *= np.linspace(1, 0, fo)
mix = np.tanh(mix * 1.2)
mix = mix / np.max(np.abs(mix)) * 10 ** (-1 / 20)
st = np.stack([mix, mix], 1)
with wave.open(sys.argv[2], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype(np.int16).tobytes())
print("ok", dur)
