"""papr brag soundtrack: music and effects written as one piece.

100 BPM, 4/4, A major, 36 beats (9 bars) = 21.6 s. Everything, drums, bass, keys, bells and
UI effects, is placed on one beat grid counted from sample 0 (beat * 0.6 s).
Run: python score.py out.wav
"""
import sys
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

SR = 48000
BPM = 100
BEAT = 60 / BPM
BEATS = 36
N = int(round(BEATS * BEAT * SR))
rng = np.random.default_rng(7)


def at(beat):
    return int(round(beat * BEAT * SR))


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def bus():
    return np.zeros((N + SR * 4, 2))


def put(b, sig, beat, gain=1.0, pan=0.0):
    """Mix a mono signal into a stereo bus at a beat, equal-power panned."""
    i = at(beat)
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    n = min(len(sig), len(b) - i)
    b[i:i + n, 0] += sig[:n] * gain * l
    b[i:i + n, 1] += sig[:n] * gain * r


def tt(dur):
    return np.arange(int(dur * SR)) / SR


def fade(sig, a=0.003, r=0.01):
    na, nr = max(1, int(a * SR)), max(1, int(r * SR))
    e = np.ones(len(sig))
    e[:na] = np.linspace(0, 1, na)
    e[-nr:] *= np.linspace(1, 0, nr)
    return sig * e


def filt(sig, kind, f, order=2):
    return sosfilt(butter(order, f, kind, fs=SR, output='sos'), sig, axis=0)


# ---------- instruments ----------
def keys(m, dur, vel=1.0):
    """Soft electric piano: two-operator FM, index and level decay, tiny tine on the attack."""
    f, t = hz(m), tt(dur + 0.5)
    idx = 2.4 * vel * np.exp(-t / 0.22) + 0.3
    body = np.sin(2 * np.pi * f * t + idx * np.sin(2 * np.pi * f * t))
    tine = 0.2 * np.sin(2 * np.pi * f * 7.0 * t) * np.exp(-t / 0.045)
    amp = 0.25 * np.exp(-t / 2.0) + 0.75 * np.exp(-t / 0.55)
    rel = np.clip((dur + 0.5 - t) / 0.5, 0, 1) ** 2
    return fade((body + tine) * amp * rel * vel, 0.004, 0.02)


def bass(m, dur, vel=1.0):
    f, t = hz(m), tt(dur + 0.12)
    s = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / 0.25) + 0.12 * np.sin(2 * np.pi * 3 * f * t) * np.exp(-t / 0.12)
    amp = (0.35 + 0.65 * np.exp(-t / 0.45)) * np.clip((dur + 0.12 - t) / 0.12, 0, 1)
    return fade(np.tanh(1.4 * s) * amp * vel, 0.006, 0.02)


def kick(vel=1.0):
    t = tt(0.32)
    f = 46 + 95 * np.exp(-t / 0.028)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.11)
    click = filt(rng.standard_normal(len(t)), 'low', 2500) * np.exp(-t / 0.004) * 0.25
    return fade((s + click) * vel, 0.001, 0.03)


def rim(vel=1.0):
    t = tt(0.12)
    n = filt(rng.standard_normal(len(t)), 'band', [1300, 3800]) * np.exp(-t / 0.022)
    ping = np.sin(2 * np.pi * 880 * t) * np.exp(-t / 0.018) * 0.5      # A5: in key
    return fade((n * 0.9 + ping) * vel, 0.001, 0.02)


def hat(vel=1.0, open_=False):
    t = tt(0.22 if open_ else 0.06)
    n = filt(rng.standard_normal(len(t)), 'high', 7500, 4) * np.exp(-t / (0.07 if open_ else 0.014))
    return fade(n * vel, 0.001, 0.01)


def shaker(vel=1.0):
    t = tt(0.07)
    n = filt(rng.standard_normal(len(t)), 'band', [3200, 9000]) * np.sin(np.pi * np.clip(t / 0.05, 0, 1)) ** 2
    return fade(n * vel, 0.004, 0.02)


def tick(m=88, vel=1.0):
    """Clock tick / key tick: a very short pitched blip with a little wood."""
    t = tt(0.05)
    s = np.sin(2 * np.pi * hz(m) * t) * np.exp(-t / 0.007) + filt(rng.standard_normal(len(t)), 'band', [1800, 5200]) * np.exp(-t / 0.003) * 0.5
    return fade(s * vel, 0.0005, 0.01)


def bell(m, dur=1.6, vel=1.0):
    f, t = hz(m), tt(dur)
    s = (np.sin(2 * np.pi * f * t) * np.exp(-t / 0.55) + 0.32 * np.sin(2 * np.pi * f * 2.0 * t) * np.exp(-t / 0.3)
         + 0.16 * np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-t / 0.14) + 0.07 * np.sin(2 * np.pi * f * 4.2 * t) * np.exp(-t / 0.06))
    return fade(s * vel, 0.002, 0.08)


def wood(m, vel=1.0):
    """Muted mallet for the rejections: round, short, no bite."""
    f, t = hz(m), tt(0.5)
    s = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.11) + 0.3 * np.sin(2 * np.pi * f * 3.9 * t) * np.exp(-t / 0.02)
    return fade(s * vel, 0.002, 0.05)


def swish(dur=0.42, f0=500.0, f1=3800.0, vel=1.0):
    """Paper turning: noise through a band that sweeps upward (state-variable filter)."""
    n = int(dur * SR)
    x = rng.standard_normal(n)
    out = np.zeros(n)
    low = band = 0.0
    fc = f0 * (f1 / f0) ** (np.arange(n) / n)
    g = 2 * np.sin(np.pi * fc / SR)
    q = 0.9
    for i in range(n):
        low += g[i] * band
        high = x[i] - low - q * band
        band += g[i] * high
        out[i] = band
    p = np.arange(n) / n
    env = np.sin(np.pi * p) ** 1.5 * (1 - 0.4 * p)
    return out * env * vel * 0.5


def pop(m=69, vel=1.0):
    t = tt(0.14)
    f = hz(m) * (1 + 0.5 * np.exp(-t / 0.012))
    return fade(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.035) * vel, 0.001, 0.03)


# ---------- the arrangement ----------
music, drums, low, fx, bells = bus(), bus(), bus(), bus(), bus()


def chord(b, notes, beat, dur_beats, vel=0.8, strum=0.012):
    for k, m in enumerate(notes):
        put(b, keys(m, dur_beats * BEAT, vel * (0.92 if k else 1.0)), beat + k * strum / BEAT, 0.26, pan=-0.35 + 0.7 * k / max(1, len(notes) - 1))


# bar 1 (hook): a clock, a low A, and one stab on "Make them prove it."
for i in range(8):
    put(fx, tick(88 if i % 2 == 0 else 83, 1.0 if i % 2 == 0 else 0.6), i * 0.5, 0.2, pan=-0.2 if i % 2 == 0 else 0.2)
put(low, bass(45, 3.6 * BEAT, 0.7), 0, 0.2)
put(drums, kick(0.8), 1.5, 0.55)
chord(music, [57, 59, 64, 69], 1.5, 2.2, 0.85)

# bar 2 (reveal): Dmaj9 and the three-note papr motif
put(fx, swish(0.45, 500, 4200), 4 - 0.05, 0.42, pan=0.2)
put(low, bass(38, 3.7 * BEAT, 0.8), 4, 0.29)
chord(music, [54, 57, 61, 64], 4, 3.8, 0.9, strum=0.03)
for k, (m, b) in enumerate([(76, 4), (81, 4.5), (85, 5)]):
    put(bells, bell(m, 1.8, 0.9), b, 0.216, pan=(-0.3, 0.0, 0.3)[k])
put(drums, hat(0.5, True), 7.5, 0.22, pan=0.3)

# bars 3-7: the groove (drums rest on the stapler, beats 21-24)
prog = {8: (33, [56, 59, 61, 64]), 12: (30, [57, 61, 64, 68]), 16: (38, [57, 61, 64, 66]), 20: (28, [57, 59, 62, 66])}
for bar, (root, notes) in prog.items():
    chord(music, notes, bar, 2.3, 0.8)
    if bar != 20:
        chord(music, notes, bar + 2.5, 1.3, 0.55)
    put(low, bass(root + 12, 1.35 * BEAT), bar, 0.31)
    if bar != 20:
        put(low, bass(root + 12, 0.4 * BEAT, 0.8), bar + 1.5, 0.22)
        put(low, bass(root + 12, 1.2 * BEAT, 0.9), bar + 2.5, 0.29)
    else:
        put(low, bass(root + 12, 2.8 * BEAT, 0.8), bar + 1, 0.22)      # E held under the stapler
# bar 7: F#m7 -> E/G#
chord(music, [57, 61, 64], 24, 1.8, 0.8)
chord(music, [56, 59, 64], 26, 1.8, 0.8)
put(low, bass(42, 1.7 * BEAT), 24, 0.31)
put(low, bass(44, 1.7 * BEAT), 26, 0.31)

for b in np.arange(8, 28, 0.5):
    resting = 21 <= b < 24
    in_bar = b % 4
    if not resting:
        if in_bar in (0, 2.5):
            put(drums, kick(1.0 if in_bar == 0 else 0.85), b, 0.8)
        if in_bar in (1, 3):
            put(drums, rim(0.9), b, 0.34, pan=0.12)
        put(drums, hat(1.0 if in_bar % 1 == 0 else 0.55, open_=(in_bar == 3.5 and b % 8 > 4)), b, 0.24, pan=-0.25)
for b in np.arange(8, 32, 0.25):                                       # soft shaker on sixteenths fills the top of the groove
    if not 21 <= b < 24:
        put(drums, shaker((0.45, 0.8, 0.6, 1.0)[int(round((b % 1) * 4))]), b, 0.11, pan=0.35)
for b in (22, 23):                                                     # the clock comes back while the stapler sinks in
    put(fx, tick(88, 0.8), b, 0.2, pan=-0.2)
    put(fx, tick(83, 0.5), b + 0.5, 0.2, pan=0.2)
put(drums, rim(0.45), 23.5, 0.32, pan=0.12)
put(drums, rim(0.6), 23.75, 0.32, pan=0.12)

# UI effects, all in key and on the grid
put(fx, swish(0.4, 600, 4000), 8 - 0.05, 0.36, pan=0.2)
keymap = [88, 85, 81, 88, 83, 85]
for i in range(27):                                                    # one tick per typed character, 12 per beat
    put(fx, tick(keymap[i % len(keymap)], 0.5 + 0.35 * rng.random()), 8.5 + i / 12, 0.1, pan=-0.3 + 0.6 * rng.random())
put(fx, pop(64, 0.9), 11, 0.17)                                        # click: Send request
put(fx, swish(0.3, 800, 3000, 0.7), 12 - 0.04, 0.2)                    # the verification dialog arrives
put(fx, pop(69, 0.6), 13, 0.12)
put(bells, bell(73, 0.9, 0.7), 13.5, 0.135, pan=-0.2)                    # chip: power >= 65 W
put(bells, bell(76, 0.9, 0.7), 14, 0.135, pan=0.2)                       # chip: connector = USB-C
put(fx, pop(57, 0.6), 15, 0.12)
for b in (16, 18, 20):
    put(fx, swish(0.3, 700, 2600, 0.5), b, 0.16, pan=0.1)
for k, m in enumerate((81, 85, 88)):                                   # proven: A major, rising
    put(bells, bell(m, 1.5, 0.9), 17 + k * 0.125, 0.203, pan=-0.25 + 0.25 * k)
put(fx, wood(66, 0.9), 19, 0.26, pan=-0.1)                             # not met: falling third
put(fx, wood(62, 0.9), 19.25, 0.26, pan=0.1)
put(fx, wood(59, 1.0), 21, 0.3, pan=-0.1)                              # the stapler: lower, and it lands on E
put(fx, wood(52, 1.0), 21.25, 0.32, pan=0.1)
put(fx, swish(0.3, 700, 2600, 0.5), 24, 0.16, pan=0.1)
put(fx, pop(64, 0.9), 25, 0.17)                                        # click: Proof & source record
put(bells, bell(88, 1.4, 0.8), 26, 0.162, pan=0.25)                     # the receipt hash is marked

# bars 8-9 (outro): home to A, one last bar of groove, then let it ring
put(fx, swish(0.45, 500, 4200), 28 - 0.05, 0.42, pan=0.2)
chord(music, [56, 59, 61, 64, 71], 28, 3.8, 0.9, strum=0.03)
put(low, bass(45, 1.35 * BEAT), 28, 0.31)
put(low, bass(45, 1.2 * BEAT, 0.9), 30.5, 0.29)
for b in np.arange(28, 32, 0.5):
    in_bar = b % 4
    if in_bar in (0, 2.5):
        put(drums, kick(0.95), b, 0.78)
    if in_bar in (1, 3):
        put(drums, rim(0.8), b, 0.32, pan=0.12)
    put(drums, hat(1.0 if in_bar % 1 == 0 else 0.55), b, 0.22, pan=-0.25)
for m, b, p in [(85, 28, 0.3), (81, 29.5, 0.0), (83, 31, -0.3)]:
    put(bells, bell(m, 1.8, 0.85), b, 0.189, pan=p)
put(drums, kick(1.0), 32, 0.8)
chord(music, [57, 61, 64, 71, 76], 32, 4.5, 1.0, strum=0.045)
put(low, bass(33, 3.4 * BEAT, 0.9), 32, 0.31)
put(bells, bell(81, 2.6, 0.9), 32, 0.203)
put(bells, bell(88, 2.4, 0.6), 32.5, 0.135, pan=0.3)

# ---------- mix ----------
# keys breathe a little with the kick
duck = np.ones(len(music))
for b in list(np.arange(8, 21, 0.5)) + list(np.arange(24, 32.5, 0.5)):
    if b % 4 in (0, 2.5):
        i = at(b)
        n = int(0.22 * SR)
        duck[i:i + n] = np.minimum(duck[i:i + n], 1 - 0.3 * np.exp(-np.arange(n) / (0.07 * SR)))
music *= duck[:, None]
music = filt(music + 0.7 * filt(music, 'high', 1800), 'low', 7500)        # a little air on the keys
music = filt(music, 'high', 140)
low = filt(low, 'low', 1800)
fx = filt(fx, 'high', 250)

# one room for everything
ir_t = np.arange(int(1.5 * SR)) / SR
ir = np.stack([rng.standard_normal(len(ir_t)), rng.standard_normal(len(ir_t))], 1) * np.exp(-ir_t / 0.38)[:, None]
ir = filt(filt(ir, 'low', 5200), 'high', 350)
ir /= np.sqrt((ir ** 2).sum(0)).mean()
send = music * 0.5 + bells * 0.95 + fx * 0.7 + drums * 0.12
wet = np.stack([fftconvolve(send[:, c], ir[:, c])[:len(send)] for c in (0, 1)], 1)

if '--stems' in sys.argv:
    def lv(x): return f"peak {20*np.log10(np.abs(x[:N]).max()+1e-9):6.1f} dB  rms {20*np.log10(np.sqrt((x[:N]**2).mean())+1e-9):6.1f} dB"
    for name, st in [('music', music), ('drums', drums), ('low', low), ('fx', fx), ('bells', bells), ('wet*0.2', wet * 0.2)]:
        print(f'{name:8s}', lv(st))
mix = music + drums + low + fx * 0.9 + bells + wet * 0.2
mix = mix[:N]
out_fade = np.ones(N)
k = int(0.7 * SR)
out_fade[-k:] = np.cos(np.linspace(0, np.pi / 2, k)) ** 2
mix *= out_fade[:, None]
mix = np.tanh(mix * 1.5) / 1.5                                         # gentle glue, no hard clipping
peak = np.abs(mix).max()
mix *= 10 ** (-2.0 / 20) / peak

import wave
with wave.open(sys.argv[1] if len(sys.argv) > 1 else 'music.wav', 'wb') as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((mix * 32767).astype('<i2').tobytes())
print('samples', N, 'seconds', N / SR, 'peak before norm', round(float(peak), 3))
