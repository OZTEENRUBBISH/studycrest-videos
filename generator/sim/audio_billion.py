"""Narration + soundtrack for "How long would it take to count to a billion?"  Writes work/billion.wav,
and writes the line times, captions and length into billion.html (between /*L*/, /*CAPS*/, /*DUR*/ markers).
The narration is built with ../voice.py (speak_lines): each line is (spoken text, role, caption html, pause before it).
Numbers (checked in ../../queue/sims/sims.json): one number a second; 60 x 60 x 24 = 86,400 seconds in a day;
1,000,000 / 86,400 = 11.57 days ("about eleven and a half days"); a billion is a thousand millions, so 1,000,000,000 / 86,400
= 11,574 days; / 365.25 days in a year = 31.7 years ("nearly thirty-two years"); start at 15, finish at 15 + 31.7 = 46.7 ("forty-six")."""
import os, sys, re, json, wave, numpy as np
from scipy import signal
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(BASE))
DAY_S = 60 * 60 * 24; MIL_D = 1e6 / DAY_S; BIL_D = 1e9 / DAY_S; BIL_Y = BIL_D / 365.25
assert DAY_S == 86400 and round(MIL_D, 2) == 11.57 and 11.4 < MIL_D < 11.6 and round(BIL_D) == 11574 and abs(BIL_D - 1000 * MIL_D) < 1e-6
assert round(BIL_Y, 1) == 31.7 and 31.5 < BIL_Y < 32 and round(BIL_D / 365, 1) == 31.7 and int(15 + BIL_Y) == 46 and 10 ** 9 == 1000 * 10 ** 6
SCRIPT = [
 ("How long would it take to count to a billion?", "hook", "", 0.0),
 ("One number a second. Take a guess!", "hook", "", 0.0),
 ("Start with the seconds in one day.", "explain", "Start with the <em>seconds</em><br>in <em>one day</em>.", 0.5),
 ("Sixty seconds, times sixty minutes, times twenty-four hours.", "explain", "<em>60 seconds</em> × <em>60 minutes</em><br>× <em>24 hours</em>.", 0.0),
 ("That's eighty-six thousand four hundred seconds a day.", "explain", "That's <em>86,400 seconds</em><br>a day.", 0.0),
 ("How long until you reach one million?", "explain", "How long until you reach<br><em>one million</em>?", 0.5),
 ("A million divided by eighty-six thousand four hundred.", "explain", "<em>A million</em> divided by<br><em>86,400</em>.", 0.0),
 ("About eleven and a half days. Not bad!", "explain", "About <em>eleven and a half days</em>.<br>Not bad!", 0.0),
 ("Now a billion. That's a thousand millions.", "explain", "Now <em>a billion</em>. That's<br>a <em>thousand millions</em>.", 0.5),
 ("That takes a thousand times longer.", "explain", "That takes a<br><em>thousand times longer</em>.", 0.0),
 ("Eleven thousand, five hundred and seventy-four days.", "explain", "<em>11,574 days</em>.", 0.0),
 ("Divide by the days in a year.", "explain", "Divide by the<br><em>days in a year</em>.", 0.1),
 ("That's nearly thirty-two years!", "reveal", "That's nearly<br><em>thirty-two years</em>!", 0.45),
 ("Counting day and night, without one break.", "explain", "Counting <em>day and night</em>,<br>without one break.", 0.8),
 ("And big numbers take far longer to say.", "explain", "And big numbers take<br><em>far longer</em> to say.", 0.0),
 ("Start at fifteen, and you finish at forty-six.", "explain", "Start at <em>fifteen</em>, and you<br>finish at <em>forty-six</em>.", 0.5),
 ("A million takes days. A billion takes decades.", "explain", "A million takes <em>days</em>.<br>A billion takes <em>decades</em>.", 0.6),
 ("Follow for more.", "offer", "", 0.6)]
if __name__ == "__main__":
    import voice
    from soundlib import SR, place, N, whoosh, hit, chime, tickfx
    os.makedirs(BASE + "/work", exist_ok=True); lines = [(s[0], s[1]) for s in SCRIPT]
    _, tm = voice.speak_lines(lines, out=BASE + "/work/billion-voice.wav", lead=0.35)            # pass 1: natural layout
    at = []; shift = 0.0
    for (s, e), sc in zip(tm, SCRIPT): shift += sc[3]; at.append(round(s + shift, 3))              # pass 2: extra air at each scene change
    path, tm = voice.speak_lines(lines, out=BASE + "/work/billion-voice.wav", at=at, lead=0.35)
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
    def pop(f=700, lvl=0.035):      # a soft rubbery "boop" as the tiles fill in
        t = np.arange(int(0.09 * SR)) / SR; return np.sin(2 * np.pi * np.cumsum(f * (1 + 0.5 * np.exp(-t * 60))) / SR) * np.exp(-t * 38) * lvl
    def riser(d=1.2, lvl=0.05): m = int(d * SR); t = np.arange(m) / SR; return (bp(noise(d), 1500, 7000) * 0.5 + np.sin(2 * np.pi * np.cumsum(np.linspace(200, 880, m)) / SR) * 0.4) * (t / d) ** 2.2 * lvl
    bed = np.zeros((n, 2)); fx = np.zeros((n, 2))
    # beds: a cosy evening-room pad; a clock ticking once a second all through (one number a second); a pulse while each sum is done; a lift from the reveal on
    def tock(f=1900, lvl=0.02):
        t = np.arange(int(0.05 * SR)) / SR; return (np.sin(2 * np.pi * f * t) * 0.6 + bp(noise(0.05), 2500, 8000) * 0.5) * np.exp(-t * 110) * lvl
    k = 0
    while k < DUR - 2.6: place(bed, tock(1900 if k % 2 else 1500, 0.022 if k < L[2] else 0.012), float(k) + L[0], pan=(-0.25 if k % 2 else 0.25)); k += 1
    place(bed, pad(["C3", "G3", "E4"], L[2] + 0.3, 0.4, 0.6, 0.034), 0.0)
    place(bed, pad(["A2", "E3", "C4", "G4"], L[5] - L[2] + 0.4, 0.4, 0.6, 0.03), L[2] - 0.2)
    place(bed, pad(["F2", "C3", "A3", "E4"], L[8] - L[5] + 0.4, 0.4, 0.5, 0.032), L[5] - 0.2)
    place(bed, pad(["G2", "D3", "B3", "F#4"], L[12] - L[8] + 0.4, 0.4, 0.5, 0.032), L[8] - 0.2)
    for k in range(int((L[12] - L[3]) / 0.5)): place(bed, tickfx(880 if k % 4 else 1320, 0.006), L[3] + k * 0.5, pan=(-0.3 if k % 2 else 0.3))
    place(bed, pad(["C2", "G2", "C3", "E3", "G3", "D4"], DUR - L[12] + 0.2, 0.5, 2.2, 0.036), L[12] - 0.2); place(bed, shimmer(L[16] - L[12], 0.011), L[12] + 0.3); place(bed, shimmer(DUR - L[16] - 0.5, 0.012, ("C5", "E5", "G5")), L[16])
    place(bed, birds(L[5] - L[4] - 0.4, 0.006), L[4] + 0.8)                         # morning comes round at the end of the day that goes by
    # effects: a whoosh on each cut, a tick as each number lands, soft pops as the days and the years fill in, a riser, hit and chime on the answer
    for k in (2, 5, 8, 12, 13, 15, 16): place(fx, whoosh(0.5, 0.075), L[k] - 0.3)
    for k in (3, 4, 6, 7, 9, 10, 11): place(fx, tickfx(1568 if k not in (4, 7, 10) else 2093, 0.05), L[k] + 0.45)
    g0, g1 = L[6] + 0.3, L[7] + 0.9
    for k in range(12): place(fx, pop(520 + 30 * k, 0.03), g0 + (g1 - g0) * k / 12, pan=rng.uniform(-0.5, 0.5))
    b0, b1 = L[9] + 0.3, L[12] + 0.1
    for k in range(32): place(fx, pop(480 + 22 * k, 0.026), b0 + (b1 - b0) * k / 32, pan=rng.uniform(-0.5, 0.5))
    place(fx, riser(1.0, 0.045), L[12] - 0.8); place(fx, hit(0.24), L[12] + 0.25); place(fx, chime(("C5", "G5", "C6"), 0.08), L[12] + 0.3)
    place(fx, chime(("G5", "C6", "E6"), 0.05), L[15] + 1.6); place(fx, riser(1.2, 0.03), L[16] - 0.4)
    place(fx, riser(1.0, 0.03), L[17] - 1.0); place(fx, chime(("C5", "E5", "G5"), 0.05), L[17] + 0.1)
    e = np.sqrt(lp(vo ** 2, 6, 1).clip(0)); duck = 1 - 0.6 * np.clip(e / 0.05, 0, 1)
    fade = np.ones(n); fade[-int(0.7 * SR):] = np.linspace(1, 0, int(0.7 * SR))
    m = np.tanh(((bed + fx * 0.9) * duck[:, None] + vo[:, None] * 0.9) * fade[:, None] * 1.05); m = m / np.max(np.abs(m)) * 0.85
    with wave.open(BASE + "/work/billion.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
    caps = [[round(s - 0.05, 2), round(min(e + 0.25, (tm[k + 1][0] - 0.06) if k + 1 < len(tm) else e + 0.25), 2), SCRIPT[k][2]] for k, (s, e) in enumerate(tm) if SCRIPT[k][2]]
    p = BASE + "/billion.html"
    if os.path.exists(p):
        s = open(p, encoding="utf-8").read()
        for tag, val in (("L", json.dumps(L)), ("CAPS", json.dumps(caps, ensure_ascii=False)), ("DUR", str(DUR))):
            s, k = re.subn(r"/\*%s\*/.*?/\*END\*/" % tag, lambda _: "/*%s*/%s/*END*/" % (tag, val), s, flags=re.S); assert k == 1, tag
        open(p, "w", encoding="utf-8").write(s)
    json.dump(dict(L=L, DUR=DUR, times=tm, caps=caps, engine=voice.engines_used()), open(BASE + "/work/billion-times.json", "w"))
    ok = 45 <= DUR <= 60 and all(e <= tm[k + 1][0] for k, (s, e) in enumerate(tm[:-1]))
    print("all lines fit" if ok else "CHECK LENGTH/OVERLAP", "| DUR", DUR, "| words", words, "| voice", "+".join(voice.engines_used()), "\nL =", L)
