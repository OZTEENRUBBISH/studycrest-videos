"""Narration + soundtrack for "How far can one ballpoint pen write before it runs out?"  Writes work/pen.wav,
and writes the line times, captions and length into pen.html (between /*L*/, /*CAPS*/, /*DUR*/ markers).
The narration is built with ../voice.py (speak_lines): each line is (spoken text, role, caption html, pause before it).
Numbers (checked in ../../queue/sims/sims.json), all the pen maker's own published figures for the world's best-selling ballpoint:
a tube with 0.4 grams of ink, a tungsten carbide ball 1 mm in diameter, a writing length of "at least 2 km" (2010 fact sheet),
"up to 3 km" (2025 press kit). 0.4 g = 400 mg; 400 mg / 2,000 m = 0.2 mg of ink for each metre of line.
Walking pace taken as 5 km/h (an assumption, said in the film): 2 km / 5 km/h = 0.4 h = 24 minutes; 3 km = 36 minutes."""
import os, sys, re, json, wave, math, numpy as np
from scipy import signal
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(BASE))
INK_MG = 400; LEN_M = 2000; PER_M = INK_MG / LEN_M; WALK = 5; MIN2 = 2 / WALK * 60; MIN3 = 3 / WALK * 60
assert PER_M == 0.2 and MIN2 == 24 and MIN3 == 36 and 0.4 * 1000 == INK_MG and 0.4 < 0.5
SCRIPT = [
 ("One ordinary pen. One single line.", "hook", "", 0.0),
 ("How far does it go before the ink runs out?", "hook", "", 0.0),
 ("Take a guess. Then work it out!", "hook", "", 0.0),
 ("Inside is a thin tube of ink.", "explain", "Inside is a thin<br><em>tube of ink</em>.", 0.5),
 ("It holds zero point four grams.", "explain", "It holds<br><em>0.4 grams</em>.", 0.0),
 ("That's less than half a gram!", "explain", "That's less than<br><em>half a gram</em>!", 0.2),
 ("Barely anything, right?", "explain", "Barely anything,<br><em>right?</em>", 0.2),
 ("The tip holds a tiny ball.", "explain", "The tip holds<br>a <em>tiny ball</em>.", 0.6),
 ("It's just a millimetre wide.", "explain", "It's just <em>a millimetre</em> wide.", 0.1),
 ("It rolls, and leaves a very thin line.", "explain", "It rolls, and leaves<br>a <em>very thin line</em>.", 0.1),
 ("So how far? The maker tested it.", "explain", "So how far?<br><em>The maker tested it.</em>", 0.8),
 ("At least two kilometres!", "reveal", "At least<br><em>two kilometres</em>!", 0.9),
 ("Two thousand metres, from zero point four grams.", "explain", "<em>2,000 metres</em>,<br>from 0.4 grams.", 0.4),
 ("That's zero point two milligrams a metre.", "explain", "That's <em>0.2 milligrams</em><br>a metre.", 0.2),
 ("Now walk it, at five kilometres an hour.", "explain", "Now walk it, at<br><em>five kilometres an hour</em>.", 0.6),
 ("You'd follow that line for twenty-four minutes.", "explain", "You'd follow that line for<br><em>twenty-four minutes</em>.", 0.1),
 ("And the maker says some reach three kilometres.", "explain", "And the maker says some<br>reach <em>three kilometres</em>.", 0.4),
 ("That's a thirty-six minute walk.", "explain", "That's a<br><em>thirty-six minute walk</em>.", 0.1),
 ("All from less than half a gram of ink.", "explain", "All from less than<br><em>half a gram of ink</em>.", 0.8),
 ("A little ink goes a very long way.", "explain", "A little ink goes<br>a <em>very long way</em>.", 0.2),
 ("Follow for more.", "offer", "", 0.6)]
if __name__ == "__main__":
    import voice
    from soundlib import SR, place, N, whoosh, hit, chime, tickfx
    os.makedirs(BASE + "/work", exist_ok=True); lines = [(s[0], s[1]) for s in SCRIPT]
    _, tm = voice.speak_lines(lines, out=BASE + "/work/pen-voice.wav", lead=0.35)            # pass 1: natural layout
    at = []; shift = 0.0
    for (s, e), sc in zip(tm, SCRIPT): shift += sc[3]; at.append(round(s + shift, 3))              # pass 2: extra heart at each scene change
    path, tm = voice.speak_lines(lines, out=BASE + "/work/pen-voice.wav", at=at, lead=0.35)
    L = [t[0] for t in tm]; DUR = round(tm[-1][1] + 2.3, 1); n = int(DUR * SR); vo = np.zeros(n); v = voice.load(path)[:n]; vo[:len(v)] = v
    words = sum(len(s[0].split()) for s in SCRIPT)
    rng = np.random.default_rng(74)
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
    def scratch(d, lvl=0.02):      # a ballpoint running over paper
        t = np.arange(int(d * SR)) / SR; return bp(noise(d), 2200, 6500) * env(d, 0.08, 0.15) * lvl * (0.7 + 0.3 * np.sin(2 * np.pi * 7 * t))
    # beds: the pen on paper at the desk, birds in the street, a pad under each step, soft ticks while the sums are done
    place(bed, scratch(L[3] - 0.5, 0.022), 0.3); place(bed, scratch(L[10] - L[9] - 0.3, 0.016), L[9] + 0.2)
    place(bed, birds(L[18] - L[10], 0.006), L[10]); place(bed, birds(DUR - L[18] - 0.3, 0.006), L[18])
    place(bed, pad(["C3", "G3", "E4"], L[3] + 0.3, 0.4, 0.6, 0.032), 0.0)
    place(bed, pad(["A2", "E3", "C4", "G4"], L[7] - L[3] + 0.4, 0.4, 0.6, 0.03), L[3] - 0.2)
    place(bed, pad(["F2", "C3", "A3", "E4"], L[10] - L[7] + 0.4, 0.4, 0.5, 0.032), L[7] - 0.2)
    place(bed, pad(["G2", "D3", "B3", "F#4"], L[14] - L[10] + 0.4, 0.4, 0.5, 0.032), L[10] - 0.2)
    for k in range(int((L[14] - L[12]) / 0.5)): place(bed, tickfx(880 if k % 4 else 1320, 0.006), L[12] + k * 0.5, pan=(-0.3 if k % 2 else 0.3))
    place(bed, pad(["D2", "A2", "D3", "F3", "A3", "E4"], L[18] - L[14] + 0.4, 0.5, 1.2, 0.034), L[14] - 0.2)
    place(bed, pad(["C2", "G2", "C3", "E3", "G3", "D4"], DUR - L[18] + 0.2, 0.5, 2.2, 0.034), L[18] - 0.2); place(bed, shimmer(DUR - L[18] - 0.5, 0.012), L[18])
    # effects: a whoosh on each cut, a tick as each number lands, a riser, hit and chime on the answer
    for k in (3, 7, 10, 14, 18, 20): place(fx, whoosh(0.5, 0.075), L[k] - 0.3)
    for k in (4, 5, 8, 12, 13, 15, 16, 17): place(fx, tickfx(1568 if k != 13 else 2093, 0.05), L[k] + 0.6)
    place(fx, riser(1.0, 0.045), L[11] - 0.8); place(fx, hit(0.24), L[11] + 0.2); place(fx, chime(("C5", "G5", "C6"), 0.08), L[11] + 0.25)
    place(fx, hit(0.12), L[15] + 0.9); place(fx, chime(("D5", "A5", "D6"), 0.06), L[17] + 0.8)
    place(fx, riser(1.0, 0.03), L[20] - 1.0); place(fx, chime(("C5", "E5", "G5"), 0.05), L[20] + 0.1)
    e = np.sqrt(lp(vo ** 2, 6, 1).clip(0)); duck = 1 - 0.6 * np.clip(e / 0.05, 0, 1)
    fade = np.ones(n); fade[-int(0.7 * SR):] = np.linspace(1, 0, int(0.7 * SR))
    m = np.tanh(((bed + fx * 0.9) * duck[:, None] + vo[:, None] * 0.9) * fade[:, None] * 1.05); m = m / np.max(np.abs(m)) * 0.85
    with wave.open(BASE + "/work/pen.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
    caps = [[round(s - 0.05, 2), round(min(e + 0.25, (tm[k + 1][0] - 0.06) if k + 1 < len(tm) else e + 0.25), 2), SCRIPT[k][2]] for k, (s, e) in enumerate(tm) if SCRIPT[k][2]]
    p = BASE + "/pen.html"
    if os.path.exists(p):
        s = open(p, encoding="utf-8").read()
        for tag, val in (("L", json.dumps(L)), ("CAPS", json.dumps(caps, ensure_ascii=False)), ("DUR", str(DUR))):
            s, k = re.subn(r"/\*%s\*/.*?/\*END\*/" % tag, lambda _: "/*%s*/%s/*END*/" % (tag, val), s, flags=re.S); assert k == 1, tag
        open(p, "w", encoding="utf-8").write(s)
    json.dump(dict(L=L, DUR=DUR, times=tm, caps=caps, engine=voice.engines_used()), open(BASE + "/work/pen-times.json", "w"))
    ok = 45 <= DUR <= 60 and all(e <= tm[k + 1][0] for k, (s, e) in enumerate(tm[:-1]))
    print("all lines fit" if ok else "CHECK LENGTH/OVERLAP", "| DUR", DUR, "| words", words, "| voice", "+".join(voice.engines_used()), "\nL =", L)
