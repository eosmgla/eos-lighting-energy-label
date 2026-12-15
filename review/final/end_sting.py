"""Closing sting for the logo / QR end card: original synthesized music + effects (no library music).

Usage: python3 end_sting.py <out.wav> <duration_s>
t = 0 is the cut to the end card. Layers:
  - soft sub impact + airy whoosh tail as the logos land
  - warm plucked arpeggio (C major add9) rising, then a held Cmaj9 pad
  - glassy chime when the code is settled (0.45 s), gentle shimmer, fade at the end
"""
import sys, wave
import numpy as np

OUT, DUR = sys.argv[1], float(sys.argv[2])
SR = 48000
n = int(DUR * SR); t = np.arange(n) / SR
L = np.zeros(n); R = np.zeros(n)
rng = np.random.default_rng(3)

def hz(m): return 440.0 * 2 ** ((m - 69) / 12)

def add(sig, start, pan=0.0, gain=1.0):
    i = int(start * SR); sig = sig[: max(0, n - i)]
    l = np.cos((pan + 1) * np.pi / 4); r = np.sin((pan + 1) * np.pi / 4)
    L[i:i + len(sig)] += sig * gain * l; R[i:i + len(sig)] += sig * gain * r

def pluck(m, d=2.2):
    tt = np.arange(int(d * SR)) / SR; f = hz(m)
    s = sum(a * np.sin(2 * np.pi * f * k * tt) * np.exp(-tt * (2.2 + 1.6 * k)) for k, a in ((1, 1), (2, .45), (3, .22), (4, .1)))
    return s * (1 - np.exp(-tt * 400))

def pad(ms, d):
    tt = np.arange(int(d * SR)) / SR
    s = sum(np.sin(2 * np.pi * hz(m) * tt + 0.3 * np.sin(2 * np.pi * 0.35 * tt)) + 0.3 * np.sin(2 * np.pi * hz(m) * 2.003 * tt) for m in ms)
    env = np.minimum(1, tt / 0.6) * np.minimum(1, (d - tt) / 0.7)
    return s * env / len(ms)

def chime(m, d=2.6):
    tt = np.arange(int(d * SR)) / SR; f = hz(m)
    s = np.sin(2 * np.pi * f * tt) + .5 * np.sin(2 * np.pi * f * 2.76 * tt) * np.exp(-tt * 3) + .25 * np.sin(2 * np.pi * f * 5.4 * tt) * np.exp(-tt * 6)
    return s * np.exp(-tt * 1.6) * (1 - np.exp(-tt * 900))

# impact: low thump + filtered noise tail
tt = np.arange(int(1.2 * SR)) / SR
add(np.sin(2 * np.pi * (58 - 18 * tt) * tt) * np.exp(-tt * 4.5), 0.0, 0, 0.55)
noise = rng.standard_normal(len(tt)); noise = np.convolve(noise, np.ones(24) / 24, "same")
add(noise * np.exp(-tt * 5) * 0.5, 0.0, 0, 0.25)

# arpeggio C4 E4 G4 D5 C5, alternating sides
for k, (m, p) in enumerate(((60, -.3), (64, .3), (67, -.2), (74, .25), (72, 0))):
    add(pluck(m), 0.05 + 0.16 * k, p, 0.22)
# held Cmaj9 pad under it
add(pad((48, 55, 64, 71, 74), DUR - 0.1), 0.1, 0, 0.16)
# chime when the code has settled + soft high answer
add(chime(84), 0.45, 0.15, 0.20)
add(chime(91), 1.25, -0.2, 0.09)
# shimmer: very quiet high noise swell
sh = rng.standard_normal(n); sh = sh - np.convolve(sh, np.ones(6) / 6, "same")
add(sh * np.minimum(1, t / 1.5) * 0.02, 0.0, 0, 1.0)

# small room: a few decaying taps per side
def room(x, taps):
    y = x.copy()
    for d, g in taps:
        i = int(d * SR); y[i:] += x[:-i] * g
    return y
L = room(L, ((0.031, .35), (0.067, .25), (0.113, .18), (0.171, .12)))
R = room(R, ((0.037, .35), (0.071, .25), (0.127, .18), (0.183, .12)))

fade = np.minimum(1, (DUR - t) / 0.5); L *= fade; R *= fade
peak = max(np.abs(L).max(), np.abs(R).max()); L /= peak / 0.7; R /= peak / 0.7
with wave.open(OUT, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.stack([L, R], 1) * 32767).astype(np.int16).tobytes())
