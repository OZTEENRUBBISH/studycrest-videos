import numpy as np
SR = 48000
N = lambda name: 440.0 * 2 ** (({"C": -9, "D": -7, "E": -5, "F": -4, "G": -2, "A": 0, "B": 2}[name[0]] + (12 * (int(name[-1]) - 4))) / 12.0)
def place(buf, x, t, gain=1.0, pan=0.0):
    i = int(t * SR)
    if i >= len(buf) or i < 0: return
    x = x[: len(buf) - i]; l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    buf[i:i + len(x), 0] += x * gain * l * 1.414; buf[i:i + len(x), 1] += x * gain * r * 1.414

# ---- original sound effects and a quiet music bed (all synthesised here: nothing sampled, nothing copyrighted) ----
from scipy import signal as _sg
_rng = np.random.default_rng(7)
def _bp(x, lo, hi): return _sg.sosfilt(_sg.butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), x)
def _lp(x, f): return _sg.sosfilt(_sg.butter(2, f, "lowpass", fs=SR, output="sos"), x)
def whoosh(d=0.42, lvl=0.085):
    """Air sweep for a cut: filtered noise that swells and falls while the filter opens."""
    n = int(d * SR); t = np.arange(n) / SR; x = _rng.normal(0, 1, n)
    return (0.6 * _bp(x, 500, 2400) * (1 - t / d) + 0.8 * _bp(x, 1800, 7000) * (t / d)) * np.sin(np.pi * t / d) ** 2 * lvl
def hit(lvl=0.34):
    """Soft low hit for the moment the mistake is flagged."""
    t = np.arange(int(0.5 * SR)) / SR
    return (np.sin(2 * np.pi * np.cumsum(54 + 70 * np.exp(-t * 28)) / SR) * np.exp(-t * 8) + _bp(_rng.normal(0, 1, len(t)), 250, 900) * np.exp(-t * 38) * 0.18) * lvl
def chime(notes=("E5", "A5", "C#6"), lvl=0.075, step=0.07):
    """Bright rising chime for the fix."""
    d = 1.3 + step * len(notes); out = np.zeros(int(d * SR))
    for k, nm in enumerate(notes):
        t = np.arange(int(1.3 * SR)) / SR; f = N(nm[0] + nm[-1]) * (2 ** (1 / 12) if "#" in nm else 1)
        x = (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 2.0 * t) * np.exp(-t * 5) + 0.15 * np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-t * 9)) * np.exp(-t * 4.2) * np.minimum(1, t / 0.004)
        i = int(k * step * SR); out[i:i + len(x)] += x
    return out * lvl
def tickfx(f=1568, lvl=0.06):
    t = np.arange(int(0.12 * SR)) / SR; return np.sin(2 * np.pi * f * t) * np.exp(-t * 45) * lvl
def pencil(d=0.9, lvl=0.045):
    """Pencil strokes on paper."""
    n = int(d * SR); x = _bp(_rng.normal(0, 1, n), 2200, 7000); st = np.zeros(n); pos = 0.0
    while pos < d:
        L = _rng.uniform(0.05, 0.16); i, j = int(pos * SR), int(min(d, pos + L) * SR)
        st[i:j] = np.sin(np.linspace(0, np.pi, j - i)) ** 0.6 * _rng.uniform(0.5, 1.0); pos += L + _rng.uniform(0.02, 0.07)
    return x * st * lvl
def music_bed(d, bpm=104, lvl=0.05, lift_at=None):
    """Quiet original bed, stereo (n, 2): a warm pad under soft plucked eighth notes, A minor to F to C to G, two beats a chord.
    lift_at: time where the pattern rises an octave and brightens (the fix)."""
    n = int(d * SR); out = np.zeros((n, 2)); beat = 60.0 / bpm
    prog = [("A2", ("A3", "C4", "E4")), ("F2", ("A3", "C4", "F4")), ("C3", ("G3", "C4", "E4")), ("G2", ("G3", "B3", "D4"))]
    def pluck(f, dur=0.5, bright=0.25):
        t = np.arange(int(dur * SR)) / SR; return (np.sin(2 * np.pi * f * t) + bright * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 9)) * np.exp(-t * 7) * np.minimum(1, t / 0.006)
    k = 0; t0 = 0.0
    while t0 < d:
        root, tri = prog[(k // 4) % 4]; up = 2.0 if (lift_at is not None and t0 >= lift_at) else 1.0
        if k % 4 == 0:      # pad + bass once per chord (two beats)
            L = min(2 * beat + 0.4, d - t0); t = np.arange(int(L * SR)) / SR; env = np.minimum(1, t / 0.25) * np.minimum(1, (L - t) / 0.4).clip(0)
            pad = sum(np.sin(2 * np.pi * N(nm) * t + j) for j, nm in enumerate(tri)) * 0.33 + np.sin(2 * np.pi * N(root) * t) * 0.8
            place(out, pad * env * 0.42, t0)
        nm = tri[(0, 2, 1, 2)[k % 4]]; place(out, pluck(N(nm) * up, bright=0.25 if up == 1 else 0.4) * 0.55, t0, pan=(-0.35, 0.3, -0.1, 0.35)[k % 4])
        k += 1; t0 += beat / 2
    t = np.arange(n) / SR; fade = np.minimum(1, t / 0.4) * np.minimum(1, (d - t) / 0.9).clip(0)
    return _lp(out.T, 5200).T * fade[:, None] * lvl
