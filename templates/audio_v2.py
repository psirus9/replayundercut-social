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
k = 0
t = 0.0
while t < dur:
    bar = int(t / (4 * beat)) % 4
    add(kick, t, .9)
    add(hat, t + beat / 2, .25)
    if k % 4 in (1, 3): add(clap, t, .35)
    for e in (0, .5):  # bass eighths
        f = roots[bar]
        bl = beat / 2 * .9; bt = np.arange(int(bl * SR)) / SR
        saw = 2 * ((bt * f) % 1) - 1
        add(lp(saw, .06) * env(bl, .003, .12), t + e * beat, .55)
    k += 1; t += beat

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
    add(boom * 1.3 + lp(nz, .25) * .8, c)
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
