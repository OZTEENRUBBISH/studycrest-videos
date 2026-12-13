"""Narration + soundtrack for "What if you folded a sheet of paper 42 times?"  Writes work/paper.wav,
and writes the line times, captions and length into paper.html (between /*L*/, /*CAPS*/, /*DUR*/ markers).
The narration is built with ../voice.py (speak_lines): each line is (spoken text, role, caption html, pause before it).
Numbers (checked in ../../queue/sims/sims.json): a sheet of copy paper is about 0.1 mm thick (hypertextbook.com: 0.004 inches; 500 sheets
measured at 51.5 mm). Every fold doubles the thickness: 0.1 mm x 2^10 = 102.4 mm (about 10 cm); x 2^20 = 104.9 m; x 2^30 = 107.4 km
(space begins at about 100 km); x 2^40 = 109,951 km; x 2^42 = 439,805 km. The Moon is 384,400 km away on average (Royal Museums
Greenwich; Caltech Cool Cosmos). The record for folding paper in half is 12 times (Britney Gallivan, 27 Jan 2002, 1,219 m of tissue
paper; Guinness World Records)."""
import os, sys, re, json, wave, numpy as np
from scipy import signal
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(BASE))
MM = 0.1; TH = lambda n: MM * 2 ** n; MOON = 384400
assert abs(TH(10) - 102.4) < 1e-9 and 95 < TH(10) < 105 and 104.8 < TH(20) / 1000 < 104.9 and 107.3 < TH(30) / 1e6 < 107.4 and TH(30) / 1e6 > 100
assert 109900 < TH(40) / 1e6 < 110000 and 439800 < TH(42) / 1e6 < 439810 and TH(42) / 1e6 > MOON > TH(41) / 1e6 and 1219 > 1000
SCRIPT = [
 ("You fold one sheet of paper forty-two times.", "hook", "", 0.0),
 ("How thick is the stack? Take a guess!", "hook", "", 0.0),
 ("One sheet is a tenth of a millimetre.", "explain", "One sheet is a <em>tenth<br>of a millimetre</em>.", 0.7),
 ("Every fold doubles the thickness.", "explain", "Every fold <em>doubles</em><br>the thickness.", 0.3),
 ("Ten folds, and it's ten centimetres thick.", "explain", "<em>Ten folds</em>, and it's<br><em>ten centimetres</em> thick.", 0.3),
 ("Still nothing special. Keep going.", "explain", "Still nothing special.<br><em>Keep going.</em>", 0.3),
 ("Twenty folds: over one hundred metres.", "explain", "<em>Twenty folds</em>: over<br><em>one hundred metres</em>.", 0.7),
 ("Now it's taller than the buildings around you.", "explain", "Now it's <em>taller</em> than the<br>buildings around you.", 0.3),
 ("Thirty folds: one hundred and seven kilometres.", "explain", "<em>Thirty folds</em>: one hundred<br>and <em>seven kilometres</em>.", 0.7),
 ("Your paper is now in space.", "explain", "Your paper is<br>now <em>in space</em>.", 0.3),
 ("And every fold keeps doubling it.", "explain", "And every fold<br>keeps <em>doubling</em> it.", 0.7),
 ("Forty folds: over one hundred thousand kilometres.", "explain", "<em>Forty folds</em>: over one hundred<br><em>thousand kilometres</em>.", 0.3),
 ("Two more folds. Double it, and double again.", "explain", "Two more folds. <em>Double</em> it,<br>and <em>double</em> again.", 0.3),
 ("About four hundred and forty thousand kilometres!", "reveal", "About <em>four hundred and forty<br>thousand kilometres</em>!", 0.5),
 ("That's further than the Moon!", "explain", "That's further<br>than <em>the Moon</em>!", 0.4),
 ("So why can't you do it?", "explain", "So why <em>can't</em><br>you do it?", 0.8),
 ("The stack gets too thick to bend.", "explain", "The stack gets<br><em>too thick to bend</em>.", 0.3),
 ("The record is just twelve folds.", "explain", "The record is just<br><em>twelve folds</em>.", 0.3),
 ("It took over a kilometre of paper.", "explain", "It took over a<br><em>kilometre</em> of paper.", 0.3),
 ("Doubling starts slow. Then it runs away.", "explain", "Doubling starts slow.<br>Then it <em>runs away</em>.", 0.8),
 ("Follow for more.", "offer", "", 0.6)]
if __name__ == "__main__":
    import voice
    from soundlib import SR, place, N, whoosh, hit, chime, tickfx
    os.makedirs(BASE + "/work", exist_ok=True); lines = [(s[0], s[1]) for s in SCRIPT]
    _, tm = voice.speak_lines(lines, out=BASE + "/work/paper-voice.wav", lead=0.35)            # pass 1: natural layout
    at = []; shift = 0.0
    for (s, e), sc in zip(tm, SCRIPT): shift += sc[3]; at.append(round(s + shift, 3))              # pass 2: extra air at each scene change
    path, tm = voice.speak_lines(lines, out=BASE + "/work/paper-voice.wav", at=at, lead=0.35)
    L = [t[0] for t in tm]; DUR = round(tm[-1][1] + 2.3, 1); n = int(DUR * SR); vo = np.zeros(n); v = voice.load(path)[:n]; vo[:len(v)] = v
    words = sum(len(s[0].split()) for s in SCRIPT)
    rng = np.random.default_rng(42)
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
    def fold(lvl=0.045):            # a sheet being creased: a short papery swish
        m = int(0.13 * SR); t = np.arange(m) / SR; return bp(rng.normal(0, 1, m), 900, 6000) * np.exp(-t * 34) * np.minimum(1, t / 0.008) * lvl
    # beds: the desk (warm pad), the close-up, the city, the edge of space, out to the Moon (builds), the desk again, the last line
    CUT = [0.0, L[2], L[6], L[8], L[10], L[15], L[19], DUR]
    CH = [["C3", "G3", "E4"], ["A2", "E3", "C4", "G4"], ["F2", "C3", "A3", "E4"], ["D2", "A2", "F3", "C4"], ["G2", "D3", "B3", "F#4"], ["A2", "E3", "B3", "D4"], ["C2", "G2", "C3", "E3", "G3", "D4"]]
    for k in range(7): place(bed, pad(CH[k], CUT[k + 1] - CUT[k] + 0.4, 0.4, 2.2 if k == 6 else 0.6, 0.033), max(0, CUT[k] - 0.2))
    place(bed, shimmer(L[10] - L[8], 0.010), L[8] + 0.2); place(bed, shimmer(L[15] - L[13] - 0.3, 0.012, ("C5", "E5", "G5")), L[13] + 0.2)
    # the folds: a crease and a rising pop for every doubling (the same windows as FOLDS in paper.html)
    WIN = [(L[3] + 0.3, L[4] + 1.6, 10, 0), (L[6] + 0.2, L[6] + 2.6, 10, 10), (L[8] + 0.2, L[8] + 2.8, 10, 20), (L[10], L[11] + 1.8, 10, 30), (L[12] + 0.3, L[13] + 0.6, 2, 40)]
    for a, b, nn, n0 in WIN:
        for k in range(nn): tt = a + (k + 0.5) * (b - a) / nn; place(bed, fold(0.03), tt, pan=(-0.3 if k % 2 else 0.3)); place(bed, pop(420 + 22 * (n0 + k), 0.016), tt + 0.03)
    for tb in (0.8, 1.5, L[1] + 0.9): place(fx, fold(0.06), tb)
    # effects: a whoosh on each cut, a tick as each number lands, a riser, hit and chime on the answer
    for k in (2, 6, 8, 10, 15, 19): place(fx, whoosh(0.5, 0.075), L[k] - 0.3)
    for k in (2, 4, 6, 8, 11, 17, 18): place(fx, tickfx(1568 if k < 11 else 2093, 0.05), L[k] + 0.45)
    place(fx, riser(1.0, 0.045), L[13] - 0.8); place(fx, hit(0.24), L[13] + 0.25); place(fx, chime(("C5", "G5", "C6"), 0.08), L[13] + 0.3)
    place(fx, chime(("G5", "C6", "E6"), 0.05), L[14] + 0.6); place(fx, hit(0.16), L[16] + 0.5)
    place(fx, riser(1.0, 0.03), L[20] - 1.0); place(fx, chime(("C5", "E5", "G5"), 0.05), L[20] + 0.1)
    e = np.sqrt(lp(vo ** 2, 6, 1).clip(0)); duck = 1 - 0.6 * np.clip(e / 0.05, 0, 1)
    fade = np.ones(n); fade[-int(0.7 * SR):] = np.linspace(1, 0, int(0.7 * SR))
    m = np.tanh(((bed + fx * 0.9) * duck[:, None] + vo[:, None] * 0.9) * fade[:, None] * 1.05); m = m / np.max(np.abs(m)) * 0.85
    with wave.open(BASE + "/work/paper.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
    caps = [[round(s - 0.05, 2), round(min(e + 0.25, (tm[k + 1][0] - 0.06) if k + 1 < len(tm) else e + 0.25), 2), SCRIPT[k][2]] for k, (s, e) in enumerate(tm) if SCRIPT[k][2]]
    p = BASE + "/paper.html"
    if os.path.exists(p):
        s = open(p, encoding="utf-8").read()
        for tag, val in (("L", json.dumps(L)), ("CAPS", json.dumps(caps, ensure_ascii=False)), ("DUR", str(DUR))):
            s, k = re.subn(r"/\*%s\*/.*?/\*END\*/" % tag, lambda _: "/*%s*/%s/*END*/" % (tag, val), s, flags=re.S); assert k == 1, tag
        open(p, "w", encoding="utf-8").write(s)
    json.dump(dict(L=L, DUR=DUR, times=tm, caps=caps, engine=voice.engines_used()), open(BASE + "/work/paper-times.json", "w"))
    ok = 45 <= DUR <= 60 and all(e <= tm[k + 1][0] for k, (s, e) in enumerate(tm[:-1]))
    print("all lines fit" if ok else "CHECK LENGTH/OVERLAP", "| DUR", DUR, "| words", words, "| voice", "+".join(voice.engines_used()), "\nL =", L)

