"""Narration + soundtrack for "How many times will your heart beat in your life?"  Writes work/heart.wav,
and writes the line times, captions and length into heart.html (between /*L*/, /*CAPS*/, /*DUR*/ markers).
The narration is built with ../voice.py (speak_lines): each line is (spoken text, role, caption html, pause before it).
Numbers (checked in ../../queue/sims/sims.json): normal adult resting heart rate 60 to 100 beats a minute, the film takes 70;
60 x 24 = 1,440 minutes in a day; 70 x 1,440 = 100,800 beats a day; x 365 = 36,792,000 a year; x 80 years = 2,943,360,000;
counting one a second: 2,943,360,000 s / (365.25 x 86,400 s) = 93.3 years."""
import os, sys, re, json, wave, numpy as np
from scipy import signal
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(BASE))
BPM = 70
assert 60 * 24 == 1440 and BPM * 1440 == 100800 and 100800 * 365 == 36792000 and 36792000 * 80 == 2943360000 and 93 < 2943360000 / (365.25 * 86400) < 94
SCRIPT = [
 ("How many times will your heart beat in your life?", "hook", "", 0.0),
 ("A million? A billion? Take a guess!", "hook", "", 0.0),
 ("Start with one minute, at rest.", "explain", "Start with <em>one minute</em>,<br>at rest.", 0.5),
 ("A normal heart beats sixty to a hundred times.", "explain", "A normal heart beats<br><em>60 to 100</em> times.", 0.0),
 ("Let's use seventy beats a minute.", "explain", "Let's use <em>70 beats</em><br>a minute.", 0.0),
 ("Now, how many minutes are in a day?", "explain", "Now, how many <em>minutes</em><br>are in a day?", 0.5),
 ("Sixty minutes an hour, twenty-four hours a day.", "explain", "<em>60 minutes</em> an hour,<br><em>24 hours</em> a day.", 0.0),
 ("Sixty times twenty-four is one thousand four hundred and forty.", "explain", "<em>60 × 24</em> is<br><em>1,440</em>.", 0.0),
 ("Seventy times that? About a hundred thousand beats a day!", "explain", "70 times that? About<br><em>100,000 beats a day</em>!", 0.0),
 ("Now multiply by three hundred and sixty-five days.", "explain", "Now multiply by<br><em>365 days</em>.", 0.5),
 ("That's nearly thirty-seven million beats a year.", "explain", "That's nearly<br><em>37 million</em> beats a year.", 0.0),
 ("Now imagine you live to eighty.", "explain", "Now imagine you live<br>to <em>eighty</em>.", 0.5),
 ("That's almost three billion heartbeats!", "reveal", "That's almost<br><em>three billion</em> heartbeats!", 0.45),
 ("Try counting that high, one number a second.", "explain", "Try counting that high,<br><em>one number a second</em>.", 0.9),
 ("You'd be counting for over ninety years!", "explain", "You'd be counting for<br>over <em>ninety years</em>!", 0.0),
 ("With no sleep and no breaks.", "explain", "With <em>no sleep</em><br>and no breaks.", 0.0),
 ("And your heart never takes a day off.", "explain", "And your heart never<br>takes <em>a day off</em>.", 0.6),
 ("One muscle. Three billion beats. One lifetime.", "explain", "One muscle. <em>Three billion</em><br>beats. One lifetime.", 0.0),
 ("Follow for more.", "offer", "", 0.6)]
if __name__ == "__main__":
    import voice
    from soundlib import SR, place, N, whoosh, hit, chime, tickfx
    os.makedirs(BASE + "/work", exist_ok=True); lines = [(s[0], s[1]) for s in SCRIPT]
    _, tm = voice.speak_lines(lines, out=BASE + "/work/heart-voice.wav", lead=0.35)            # pass 1: natural layout
    at = []; shift = 0.0
    for (s, e), sc in zip(tm, SCRIPT): shift += sc[3]; at.append(round(s + shift, 3))              # pass 2: extra heart at each scene change
    path, tm = voice.speak_lines(lines, out=BASE + "/work/heart-voice.wav", at=at, lead=0.35)
    L = [t[0] for t in tm]; DUR = round(tm[-1][1] + 2.3, 1); n = int(DUR * SR); vo = np.zeros(n); v = voice.load(path)[:n]; vo[:len(v)] = v
    words = sum(len(s[0].split()) for s in SCRIPT)
    rng = np.random.default_rng(36)
    def sos(kind, f, order=2): return signal.butter(order, f, kind, fs=SR, output="sos")
    def noise(d): return rng.normal(0, 1, int(d * SR))
    def lp(x, f, o=2): return signal.sosfilt(sos("lowpass", f, o), x)
    def bp(x, a, b): return signal.sosfilt(sos("bandpass", [a, b]), x)
    def env(d, a, r): t = np.arange(int(d * SR)) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.minimum(1, (d - t) / max(r, 1e-4)).clip(0)
    def pad(notes, d, a=1.0, r=1.4, lvl=0.03):
        t = np.arange(int(d * SR)) / SR; x = sum(np.sin(2 * np.pi * N(nm) * t + k * 1.3) + 0.3 * np.sin(2 * np.pi * N(nm) * 2.003 * t + k) + 0.1 * np.sin(2 * np.pi * N(nm) * 3.01 * t) for k, nm in enumerate(notes))
        return x * env(d, a, r) * lvl * (1 + 0.1 * np.sin(2 * np.pi * 0.23 * t))
    def shimmer(d, lvl=0.012, notes=("C5", "G5", "E6")):
        t = np.arange(int(d * SR)) / SR; return sum(np.sin(2 * np.pi * N(nm) * t * (1 + 0.002 * np.sin(2 * np.pi * (0.3 + k * 0.11) * t))) for k, nm in enumerate(notes)) * env(d, 0.8, 1.0) * lvl
    def birds(d, lvl=0.010):
        out = np.zeros(int(d * SR)); t0 = 0.2
        while t0 < d - 0.4:
            m = int(0.12 * SR); t = np.arange(m) / SR; f = rng.uniform(2600, 3900); c = np.sin(2 * np.pi * (f + 900 * np.sin(2 * np.pi * 14 * t)) * t) * np.sin(np.pi * t / 0.12) ** 2
            i = int(t0 * SR); out[i:i + m] += c[: len(out) - i]; t0 += rng.uniform(0.18, 0.7)
        return out * lvl
    def pop(f=700, lvl=0.035):      # a soft rubbery "boop" as heart join the bunch
        t = np.arange(int(0.09 * SR)) / SR; return np.sin(2 * np.pi * np.cumsum(f * (1 + 0.5 * np.exp(-t * 60))) / SR) * np.exp(-t * 38) * lvl
    def riser(d=1.2, lvl=0.05): m = int(d * SR); t = np.arange(m) / SR; return (bp(noise(d), 1500, 7000) * 0.5 + np.sin(2 * np.pi * np.cumsum(np.linspace(200, 880, m)) / SR) * 0.4) * (t / d) ** 2.2 * lvl
    bed = np.zeros((n, 2)); fx = np.zeros((n, 2))
    # beds: a sunny sports-field pad with birds; a pulse while the sum is worked out; a lift from the reveal on; a soft heartbeat at 70 a minute all through
    def thump(f=58, lvl=0.11):
        t = np.arange(int(0.16 * SR)) / SR; return np.sin(2 * np.pi * np.cumsum(f * (1 + 0.8 * np.exp(-t * 40))) / SR) * np.exp(-t * 26) * lvl
    k = 0
    while k * 60 / BPM < DUR - 2.6:
        tb = k * 60 / BPM; place(bed, thump(58, 0.10), tb); place(bed, thump(72, 0.06), tb + 0.26); k += 1
    place(bed, pad(["C3", "G3", "E4"], L[2] + 0.3, 0.4, 0.6, 0.034), 0.0); place(bed, birds(L[5], 0.006), 0.0); place(bed, birds(DUR - L[9] - 1.0, 0.005), L[9])
    place(bed, pad(["A2", "E3", "C4", "G4"], L[5] - L[2] + 0.4, 0.4, 0.6, 0.03), L[2] - 0.2)
    place(bed, pad(["F2", "C3", "A3", "E4"], L[9] - L[5] + 0.4, 0.4, 0.5, 0.032), L[5] - 0.2)
    place(bed, pad(["G2", "D3", "B3", "F#4"], L[12] - L[9] + 0.4, 0.4, 0.5, 0.032), L[9] - 0.2)
    for k in range(int((L[12] - L[3]) / 0.5)): place(bed, tickfx(880 if k % 4 else 1320, 0.007), L[3] + k * 0.5, pan=(-0.3 if k % 2 else 0.3))
    place(bed, pad(["C2", "G2", "C3", "E3", "G3", "D4"], DUR - L[12] + 0.2, 0.5, 2.2, 0.036), L[12] - 0.2); place(bed, shimmer(L[16] - L[12], 0.011), L[12] + 0.3); place(bed, shimmer(DUR - L[16] - 0.5, 0.012, ("C5", "E5", "G5")), L[16])
    # effects: a whoosh on each cut, a tick as each number lands, soft pops as the days and years are counted, a riser, hit and chime on the answer
    for k in (2, 5, 9, 11, 12, 13, 16): place(fx, whoosh(0.5, 0.075), L[k] - 0.3)
    for k in (3, 4, 6, 7, 8, 10): place(fx, tickfx(1568 if k not in (8, 10) else 2093, 0.05), L[k] + 0.45)
    g0, g1 = L[9] + 0.2, L[10] + 0.6
    for k in range(40): place(fx, pop(480 + 12 * k, 0.022), g0 + (g1 - g0) * k / 40, pan=rng.uniform(-0.6, 0.6))
    b0, b1 = L[11] + 0.2, L[12] - 0.1
    for k in range(20): place(fx, pop(700 + 30 * k, 0.026), b0 + (b1 - b0) * k / 20, pan=rng.uniform(-0.5, 0.5))
    place(fx, riser(1.0, 0.045), L[12] - 0.8); place(fx, hit(0.24), L[12] + 0.25); place(fx, chime(("C5", "G5", "C6"), 0.08), L[12] + 0.3)
    place(fx, chime(("G5", "C6", "E6"), 0.05), L[14] + 1.2); place(fx, riser(1.2, 0.03), L[17] - 0.4)
    place(fx, riser(1.0, 0.03), L[18] - 1.0); place(fx, chime(("C5", "E5", "G5"), 0.05), L[18] + 0.1)
    e = np.sqrt(lp(vo ** 2, 6, 1).clip(0)); duck = 1 - 0.6 * np.clip(e / 0.05, 0, 1)
    fade = np.ones(n); fade[-int(0.7 * SR):] = np.linspace(1, 0, int(0.7 * SR))
    m = np.tanh(((bed + fx * 0.9) * duck[:, None] + vo[:, None] * 0.9) * fade[:, None] * 1.05); m = m / np.max(np.abs(m)) * 0.85
    with wave.open(BASE + "/work/heart.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
    caps = [[round(s - 0.05, 2), round(min(e + 0.25, (tm[k + 1][0] - 0.06) if k + 1 < len(tm) else e + 0.25), 2), SCRIPT[k][2]] for k, (s, e) in enumerate(tm) if SCRIPT[k][2]]
    p = BASE + "/heart.html"
    if os.path.exists(p):
        s = open(p, encoding="utf-8").read()
        for tag, val in (("L", json.dumps(L)), ("CAPS", json.dumps(caps, ensure_ascii=False)), ("DUR", str(DUR))):
            s, k = re.subn(r"/\*%s\*/.*?/\*END\*/" % tag, lambda _: "/*%s*/%s/*END*/" % (tag, val), s, flags=re.S); assert k == 1, tag
        open(p, "w", encoding="utf-8").write(s)
    json.dump(dict(L=L, DUR=DUR, times=tm, caps=caps, engine=voice.engines_used()), open(BASE + "/work/heart-times.json", "w"))
    ok = 45 <= DUR <= 60 and all(e <= tm[k + 1][0] for k, (s, e) in enumerate(tm[:-1]))
    print("all lines fit" if ok else "CHECK LENGTH/OVERLAP", "| DUR", DUR, "| words", words, "| voice", "+".join(voice.engines_used()), "\nL =", L)
