"""Narration + soundtrack for "How many atoms are in a glass of water?"  Writes work/glass.wav,
and writes the line times, captions and length into glass.html (between /*L*/, /*CAPS*/, /*DUR*/ markers).
The narration is built with ../voice.py (speak_lines): each line is (spoken text, role, caption html, pause before it).
Numbers (checked in ../../queue/sims/sims.json): a 250 mL glass of water is about 250 g (1 g per mL); one mole of water is
1 + 1 + 16 = 18 g (18.015 g exactly), so 250 / 18 = 13.9 moles, said as "about fourteen"; one mole is 6.02214076 x 10^23 molecules
(exact, SI 2019), a six with twenty-three zeros when rounded; 13.9 x 6.022 x 10^23 = 8.4 x 10^24 molecules, about eight million
billion billion (10^6 x 10^9 x 10^9 = 10^24); three atoms in each (H, H, O) gives 2.5 x 10^25 atoms = twenty-five million billion
billion; ESA estimates 10^22 to 10^24 stars in the Universe, so even the top estimate (a million billion billion) is 25 times fewer."""
import os, sys, re, json, wave, numpy as np
from scipy import signal
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(BASE))
NA = 6.02214076e23; MOL = 250 / 18; MOLX = 250 / 18.015; MOLEC = MOL * NA; ATOMS = MOLEC * 3; STARS = 1e24
assert 1 + 1 + 16 == 18 and 13.8 < MOLX < MOL < 13.95 and round(MOL) == 14 and 8.3e24 < MOLX * NA < MOLEC < 8.45e24
assert 2.49e25 < MOLX * NA * 3 < ATOMS < 2.52e25 and 1e6 * 1e9 * 1e9 == 1e24 and 24.9 < ATOMS / STARS < 25.2 and 6e23 < NA < 6.1e23
SCRIPT = [
 ("How many atoms are in one glass of water?", "hook", "", 0.0),
 ("A million? A billion? Take a guess!", "hook", "", 0.0),
 ("First, weigh the water in your glass.", "explain", "First, <em>weigh</em> the water<br>in your glass.", 0.7),
 ("It's two hundred and fifty grams.", "explain", "It's <em>two hundred and fifty</em><br>grams.", 0.3),
 ("But how do you count something that small?", "explain", "But how do you count<br>something <em>that small</em>?", 0.7),
 ("Chemists count molecules in batches called moles.", "explain", "Chemists count molecules<br>in batches called <em>moles</em>.", 0.2),
 ("One mole of water weighs just eighteen grams.", "explain", "One mole of water weighs<br>just <em>eighteen grams</em>.", 0.3),
 ("So your glass holds about fourteen moles.", "explain", "So your glass holds<br>about <em>fourteen moles</em>.", 0.4),
 ("One mole is a six with twenty-three zeros.", "explain", "One mole is a <em>six</em><br>with <em>twenty-three zeros</em>.", 0.7),
 ("That's about eight million billion billion molecules.", "explain", "That's about <em>eight million<br>billion billion</em> molecules.", 0.4),
 ("Each molecule has three atoms. So times three.", "explain", "Each molecule has <em>three atoms</em>.<br>So times three.", 0.7),
 ("Twenty-five million billion billion atoms, in one glass!", "reveal", "<em>Twenty-five million billion billion</em><br>atoms, in one glass!", 0.6),
 ("Now count every star in the universe.", "explain", "Now count <em>every star</em><br>in the universe.", 0.9),
 ("Astronomers estimate up to a million billion billion.", "explain", "Astronomers estimate up to<br><em>a million billion billion</em>.", 0.3),
 ("Your glass still wins, twenty-five times over!", "explain", "Your glass still wins,<br><em>twenty-five times over</em>!", 0.7),
 ("That's how unbelievably small an atom is.", "explain", "That's how <em>unbelievably small</em><br>an atom is.", 0.8),
 ("Follow for more.", "offer", "", 0.6)]
if __name__ == "__main__":
    import voice
    from soundlib import SR, place, N, whoosh, hit, chime, tickfx
    os.makedirs(BASE + "/work", exist_ok=True); lines = [(s[0], s[1]) for s in SCRIPT]
    _, tm = voice.speak_lines(lines, out=BASE + "/work/glass-voice.wav", lead=0.35)            # pass 1: natural layout
    at = []; shift = 0.0
    for (s, e), sc in zip(tm, SCRIPT): shift += sc[3]; at.append(round(s + shift, 3))              # pass 2: extra air at each scene change
    path, tm = voice.speak_lines(lines, out=BASE + "/work/glass-voice.wav", at=at, lead=0.35)
    L = [t[0] for t in tm]; DUR = round(tm[-1][1] + 2.3, 1); n = int(DUR * SR); vo = np.zeros(n); v = voice.load(path)[:n]; vo[:len(v)] = v
    words = sum(len(s[0].split()) for s in SCRIPT)
    rng = np.random.default_rng(54)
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
    def bubbles(d, lvl=0.012):      # soft water blips for the scenes inside the glass
        out = np.zeros(int(d * SR)); t0 = 0.1
        while t0 < d - 0.3:
            m = int(0.07 * SR); t = np.arange(m) / SR; f = rng.uniform(500, 1400); c = np.sin(2 * np.pi * np.cumsum(f * (1 + 6 * t)) / SR) * np.sin(np.pi * t / 0.07) ** 2
            i = int(t0 * SR); out[i:i + m] += c[: len(out) - i]; t0 += rng.uniform(0.12, 0.5)
        return out * lvl
    # beds: a warm kitchen pad; a watery pad inside the glass; a pulse while the sum is done; a lift on the answer; deep space; home again
    CUT = [0.0, L[2], L[4], L[8], L[10], L[11], L[12], L[14], L[15], DUR]
    CH = [["C3", "G3", "E4"], ["A2", "E3", "C4", "G4"], ["F2", "C3", "A3", "E4"], ["G2", "D3", "B3", "F#4"], ["A2", "E3", "B3", "D4"], ["C2", "G2", "C3", "E3", "G3", "D4"], ["D2", "A2", "F3", "C4", "E4"], ["F2", "C3", "A3", "E4"], ["C2", "G2", "C3", "E3", "G3", "D4"]]
    for k in range(9): place(bed, pad(CH[k], CUT[k + 1] - CUT[k] + 0.4, 0.4, 2.2 if k == 8 else 0.6, 0.033), max(0, CUT[k] - 0.2))
    place(bed, bubbles(L[10] - L[4], 0.010), L[4]); place(bed, shimmer(L[12] - L[11], 0.011), L[11] + 0.3); place(bed, shimmer(L[15] - L[12], 0.009, ("D5", "A5", "F6")), L[12]); place(bed, shimmer(DUR - L[15] - 0.5, 0.012, ("C5", "E5", "G5")), L[15])
    for k in range(int((L[11] - L[5]) / 0.5)): place(bed, tickfx(880 if k % 4 else 1320, 0.006), L[5] + k * 0.5, pan=(-0.3 if k % 2 else 0.3))
    # effects: a whoosh on each cut, a tick as each number lands, pops as the zeros are counted, a riser, hit and chime on the answer
    for k in (2, 4, 8, 10, 11, 12, 14, 15): place(fx, whoosh(0.5, 0.075), L[k] - 0.3)
    for k in (3, 6, 7, 9, 10, 13): place(fx, tickfx(1568 if k not in (7, 9) else 2093, 0.05), L[k] + 0.45)
    g0, g1 = L[8] + 0.5, L[9] - 0.1
    for k in range(23): place(fx, pop(420 + 22 * k, 0.03), g0 + (g1 - g0) * k / 23, pan=rng.uniform(-0.5, 0.5))
    place(fx, riser(1.0, 0.045), L[11] - 0.8); place(fx, hit(0.24), L[11] + 0.25); place(fx, chime(("C5", "G5", "C6"), 0.08), L[11] + 0.3)
    place(fx, chime(("G5", "C6", "E6"), 0.05), L[14] + 1.2); place(fx, riser(1.2, 0.03), L[15] - 0.4)
    place(fx, riser(1.0, 0.03), L[16] - 1.0); place(fx, chime(("C5", "E5", "G5"), 0.05), L[16] + 0.1)
    e = np.sqrt(lp(vo ** 2, 6, 1).clip(0)); duck = 1 - 0.6 * np.clip(e / 0.05, 0, 1)
    fade = np.ones(n); fade[-int(0.7 * SR):] = np.linspace(1, 0, int(0.7 * SR))
    m = np.tanh(((bed + fx * 0.9) * duck[:, None] + vo[:, None] * 0.9) * fade[:, None] * 1.05); m = m / np.max(np.abs(m)) * 0.85
    with wave.open(BASE + "/work/glass.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
    caps = [[round(s - 0.05, 2), round(min(e + 0.25, (tm[k + 1][0] - 0.06) if k + 1 < len(tm) else e + 0.25), 2), SCRIPT[k][2]] for k, (s, e) in enumerate(tm) if SCRIPT[k][2]]
    p = BASE + "/glass.html"
    if os.path.exists(p):
        s = open(p, encoding="utf-8").read()
        for tag, val in (("L", json.dumps(L)), ("CAPS", json.dumps(caps, ensure_ascii=False)), ("DUR", str(DUR))):
            s, k = re.subn(r"/\*%s\*/.*?/\*END\*/" % tag, lambda _: "/*%s*/%s/*END*/" % (tag, val), s, flags=re.S); assert k == 1, tag
        open(p, "w", encoding="utf-8").write(s)
    json.dump(dict(L=L, DUR=DUR, times=tm, caps=caps, engine=voice.engines_used()), open(BASE + "/work/glass-times.json", "w"))
    ok = 45 <= DUR <= 60 and all(e <= tm[k + 1][0] for k, (s, e) in enumerate(tm[:-1]))
    print("all lines fit" if ok else "CHECK LENGTH/OVERLAP", "| DUR", DUR, "| words", words, "| voice", "+".join(voice.engines_used()), "\nL =", L)
