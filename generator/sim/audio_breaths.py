"""Narration + soundtrack for "How many breaths will you take in your life?"  Writes work/breaths.wav,
and writes the line times, captions and length into breaths.html (between /*L*/, /*CAPS*/, /*DUR*/ markers).
The narration is built with ../voice.py (speak_lines): each line is (spoken text, role, caption html, pause before it).
Numbers (checked in ../../queue/sims/sims.json): normal adult resting rate 12 to 20 breaths a minute, the film takes 15;
60 x 24 = 1,440 minutes in a day; 15 x 1,440 = 21,600 breaths a day; x 365 = 7,884,000 a year; x 80 years = 630,720,000;
about 0.5 L of air a breath at rest: 315,360,000 L = 315,360 cubic metres = a cube 68.07 m on a side;
air in 21% oxygen, air out about 16%: 16 / 21 = 76% of the oxygen is breathed straight back out."""
import os, sys, re, json, wave, numpy as np
from scipy import signal
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(BASE))
RATE = 15
assert 12 <= RATE <= 20 and 60 * 24 == 1440 and RATE * 1440 == 21600 and 21600 * 365 == 7884000 and 7884000 * 80 == 630720000
LITRES = 630720000 * 0.5; M3 = LITRES / 1000; SIDE = M3 ** (1 / 3)
assert LITRES == 315360000 and M3 == 315360 and 68.0 < SIDE < 68.1 and 0.75 < 16 / 21 < 0.77 and 0.75 < 17 / 21 < 0.82
SCRIPT = [
 ("How many breaths will you take in your life?", "hook", "", 0.0),
 ("Thousands? Millions? Go on, take a guess!", "hook", "", 0.0),
 ("Start with one minute, at rest.", "explain", "Start with <em>one minute</em>,<br>at rest.", 0.5),
 ("An adult takes twelve to twenty breaths.", "explain", "An adult takes<br><em>12 to 20</em> breaths.", 0.0),
 ("Let's use fifteen breaths a minute.", "explain", "Let's use <em>15 breaths</em><br>a minute.", 0.0),
 ("A day has one thousand four hundred and forty minutes.", "explain", "A day has<br><em>1,440 minutes</em>.", 0.5),
 ("Fifteen times that? Over twenty-one thousand breaths a day!", "explain", "15 times that? Over<br><em>21,000 breaths a day</em>!", 0.0),
 ("Now multiply by three hundred and sixty-five days.", "explain", "Now multiply by<br><em>365 days</em>.", 0.5),
 ("That's nearly eight million breaths a year.", "explain", "That's nearly<br><em>8 million</em> breaths a year.", 0.0),
 ("Now imagine you live to eighty.", "explain", "Now imagine you live<br>to <em>eighty</em>.", 0.5),
 ("That's six hundred and thirty million breaths!", "reveal", "That's <em>630 million</em><br>breaths!", 0.45),
 ("Each one moves about half a litre of air.", "explain", "Each one moves about<br><em>half a litre</em> of air.", 0.9),
 ("Add it up: over three hundred million litres.", "explain", "Add it up: over<br><em>300 million litres</em>.", 0.0),
 ("That's a cube of air sixty-eight metres tall!", "explain", "That's a cube of air<br><em>68 metres</em> tall!", 0.5),
 ("And here's the twist.", "explain", "And here's <em>the twist</em>.", 0.6),
 ("Air goes in at twenty-one percent oxygen.", "explain", "Air goes in at<br><em>21% oxygen</em>.", 0.0),
 ("It comes out at about sixteen.", "explain", "It comes out at<br>about <em>16%</em>.", 0.0),
 ("You breathe most of the oxygen straight back out!", "explain", "You breathe <em>most of the oxygen</em><br>straight back out!", 0.0),
 ("Follow for more.", "offer", "", 0.6)]
if __name__ == "__main__":
    import voice
    from soundlib import SR, place, N, whoosh, hit, chime, tickfx
    os.makedirs(BASE + "/work", exist_ok=True); lines = [(s[0], s[1]) for s in SCRIPT]
    _, tm = voice.speak_lines(lines, out=BASE + "/work/breaths-voice.wav", lead=0.35)            # pass 1: natural layout
    at = []; shift = 0.0
    for (s, e), sc in zip(tm, SCRIPT): shift += sc[3]; at.append(round(s + shift, 3))              # pass 2: extra heart at each scene change
    path, tm = voice.speak_lines(lines, out=BASE + "/work/breaths-voice.wav", at=at, lead=0.35)
    L = [t[0] for t in tm]; DUR = round(tm[-1][1] + 2.3, 1); n = int(DUR * SR); vo = np.zeros(n); v = voice.load(path)[:n]; vo[:len(v)] = v
    words = sum(len(s[0].split()) for s in SCRIPT)
    rng = np.random.default_rng(67)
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
    # beds: a dawn-in-the-park pad with birds; a pulse while the sum is worked out; a lift from the reveal on; a soft breath in and out every 4 seconds (15 a minute)
    def breath(lvl=0.05):
        d = 3.2; t = np.arange(int(d * SR)) / SR; e = np.sin(np.pi * np.clip(t / 1.3, 0, 1)) * 0.8 + np.sin(np.pi * np.clip((t - 1.5) / 1.7, 0, 1))
        return bp(noise(d), 350, 1800) * e * lvl * 0.25
    k = 0
    while k * 60 / RATE < DUR - 3.4: place(bed, breath(), k * 60 / RATE + 0.2); k += 1
    place(bed, pad(["C3", "G3", "E4"], L[2] + 0.3, 0.4, 0.6, 0.034), 0.0); place(bed, birds(L[5], 0.006), 0.0); place(bed, birds(L[13] - L[7], 0.005), L[7])
    place(bed, pad(["A2", "E3", "C4", "G4"], L[5] - L[2] + 0.4, 0.4, 0.6, 0.03), L[2] - 0.2)
    place(bed, pad(["F2", "C3", "A3", "E4"], L[7] - L[5] + 0.4, 0.4, 0.5, 0.032), L[5] - 0.2)
    place(bed, pad(["G2", "D3", "B3", "F#4"], L[10] - L[7] + 0.4, 0.4, 0.5, 0.032), L[7] - 0.2)
    for k in range(int((L[10] - L[3]) / 0.5)): place(bed, tickfx(880 if k % 4 else 1320, 0.007), L[3] + k * 0.5, pan=(-0.3 if k % 2 else 0.3))
    place(bed, pad(["C2", "G2", "C3", "E3", "G3", "D4"], L[14] - L[10] + 0.4, 0.5, 1.2, 0.036), L[10] - 0.2); place(bed, shimmer(L[14] - L[10], 0.011), L[10] + 0.3)
    place(bed, pad(["D2", "A2", "D3", "F3", "A3", "E4"], DUR - L[14] + 0.2, 0.5, 2.2, 0.034), L[14] - 0.2); place(bed, shimmer(DUR - L[17] - 0.5, 0.012, ("D5", "F5", "A5")), L[17])
    # effects: a whoosh on each cut, a tick as each number lands, soft pops as the eighty years are counted, a riser, hit and chime on the answer
    for k in (2, 5, 7, 9, 10, 11, 13, 14, 18): place(fx, whoosh(0.5, 0.075), L[k] - 0.3)
    for k in (3, 4, 5, 6, 8, 12, 15, 16): place(fx, tickfx(1568 if k not in (6, 8, 12) else 2093, 0.05), L[k] + 0.45)
    b0, b1 = L[9] + 0.2, L[10] - 0.1
    for k in range(20): place(fx, pop(700 + 30 * k, 0.026), b0 + (b1 - b0) * k / 20, pan=rng.uniform(-0.5, 0.5))
    place(fx, riser(1.0, 0.045), L[10] - 0.8); place(fx, hit(0.24), L[10] + 0.25); place(fx, chime(("C5", "G5", "C6"), 0.08), L[10] + 0.3)
    place(fx, riser(1.2, 0.035), L[13] - 0.9); place(fx, hit(0.16), L[13] + 0.2); place(fx, chime(("G5", "C6", "E6"), 0.05), L[13] + 1.4)
    place(fx, hit(0.14), L[17] + 0.3); place(fx, chime(("D5", "A5", "D6"), 0.06), L[17] + 0.4)
    place(fx, riser(1.0, 0.03), L[18] - 1.0); place(fx, chime(("C5", "E5", "G5"), 0.05), L[18] + 0.1)
    e = np.sqrt(lp(vo ** 2, 6, 1).clip(0)); duck = 1 - 0.6 * np.clip(e / 0.05, 0, 1)
    fade = np.ones(n); fade[-int(0.7 * SR):] = np.linspace(1, 0, int(0.7 * SR))
    m = np.tanh(((bed + fx * 0.9) * duck[:, None] + vo[:, None] * 0.9) * fade[:, None] * 1.05); m = m / np.max(np.abs(m)) * 0.85
    with wave.open(BASE + "/work/breaths.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
    caps = [[round(s - 0.05, 2), round(min(e + 0.25, (tm[k + 1][0] - 0.06) if k + 1 < len(tm) else e + 0.25), 2), SCRIPT[k][2]] for k, (s, e) in enumerate(tm) if SCRIPT[k][2]]
    p = BASE + "/breaths.html"
    if os.path.exists(p):
        s = open(p, encoding="utf-8").read()
        for tag, val in (("L", json.dumps(L)), ("CAPS", json.dumps(caps, ensure_ascii=False)), ("DUR", str(DUR))):
            s, k = re.subn(r"/\*%s\*/.*?/\*END\*/" % tag, lambda _: "/*%s*/%s/*END*/" % (tag, val), s, flags=re.S); assert k == 1, tag
        open(p, "w", encoding="utf-8").write(s)
    json.dump(dict(L=L, DUR=DUR, times=tm, caps=caps, engine=voice.engines_used()), open(BASE + "/work/breaths-times.json", "w"))
    ok = 45 <= DUR <= 60 and all(e <= tm[k + 1][0] for k, (s, e) in enumerate(tm[:-1]))
    print("all lines fit" if ok else "CHECK LENGTH/OVERLAP", "| DUR", DUR, "| words", words, "| voice", "+".join(voice.engines_used()), "\nL =", L)
