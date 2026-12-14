"""Narration + soundtrack for "Could you drink a whole swimming pool in a lifetime?"  Writes work/pool.wav,
and writes the line times, captions and length into pool.html (between /*L*/, /*CAPS*/, /*DUR*/ markers).
The narration is built with ../voice.py (speak_lines): each line is (spoken text, role, caption html, pause before it).
Numbers (checked in ../../queue/sims/sims.json): adults need about 2 litres of drinks a day (Australian Nutrient Reference Values, via
healthdirect: about 8 cups / 2.1 L for women, 10 cups / 2.6 L for men, a cup being 250 mL; NHS: 6 to 8 glasses), taken as 2 L = 8 glasses.
2 L x 365 = 730 L a year; x 80 years = 58,400 L = 58.4 m3 = 58.4 tonnes (a litre of water weighs a kilogram): a cube 3.88 m on a side.
An Olympic-size pool is 50 m x 25 m; at the nominal 2 m depth it holds 2,500 m3 = 2,500,000 L (pools for the Games themselves must
now be at least 2.5 m deep: World Aquatics event certification, 2024). 58.4 m3 / 1,250 m2 = 0.0467 m = 4.7 cm deep; 2,500,000 / 58,400 = 42.8 lifetimes."""
import os, sys, re, json, wave, numpy as np
from scipy import signal
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(BASE))
DAY_L = 2; YEAR_L = DAY_L * 365; LIFE_L = YEAR_L * 80; POOL_L = 50 * 25 * 2 * 1000; DEPTH_CM = LIFE_L / 1000 / (50 * 25) * 100; LIVES = POOL_L / LIFE_L; SIDE = (LIFE_L / 1000) ** (1 / 3)
assert YEAR_L == 730 and LIFE_L == 58400 and POOL_L == 2500000 and 4.6 < DEPTH_CM < 4.7 and 42.5 < LIVES < 43 and 3.87 < SIDE < 3.89 and 8 * 0.25 == DAY_L
SCRIPT = [
 ("A whole swimming pool. Could you drink it?", "hook", "", 0.0),
 ("You've got a lifetime. Take a guess!", "hook", "", 0.0),
 ("Start with just one day.", "explain", "Start with just<br><em>one day</em>.", 0.7),
 ("You drink about two litres of water.", "explain", "You drink about<br><em>two litres</em> of water.", 0.3),
 ("That's about eight glasses a day.", "explain", "That's about<br><em>eight glasses</em> a day.", 0.3),
 ("Now count a whole year.", "explain", "Now count<br>a <em>whole year</em>.", 0.7),
 ("Two litres, times three hundred and sixty-five days.", "explain", "<em>Two litres</em>, times three<br>hundred and sixty-five days.", 0.3),
 ("That's seven hundred and thirty litres.", "explain", "That's <em>seven hundred<br>and thirty</em> litres.", 0.3),
 ("Now keep drinking for eighty years.", "explain", "Now keep drinking<br>for <em>eighty years</em>.", 0.7),
 ("Seven hundred and thirty, times eighty.", "explain", "Seven hundred and thirty,<br>times <em>eighty</em>.", 0.3),
 ("Fifty-eight thousand four hundred litres.", "explain", "<em>Fifty-eight thousand<br>four hundred</em> litres.", 0.3),
 ("That's fifty-eight tonnes of water, through you.", "explain", "That's <em>fifty-eight tonnes</em><br>of water, through you.", 0.3),
 ("Now pour it into an Olympic-size pool.", "explain", "Now pour it into an<br><em>Olympic-size pool</em>.", 0.8),
 ("It holds two point five million litres.", "explain", "It holds <em>two point five<br>million</em> litres.", 0.3),
 ("Your whole life barely covers the floor!", "reveal", "Your whole life<br><em>barely covers the floor</em>!", 0.6),
 ("It's under five centimetres deep.", "explain", "It's under<br><em>five centimetres</em> deep.", 0.7),
 ("That won't even reach your ankles.", "explain", "That won't even<br>reach your <em>ankles</em>.", 0.3),
 ("To fill it, you'd need about forty-three lifetimes.", "explain", "To fill it, you'd need about<br><em>forty-three lifetimes</em>.", 0.8),
 ("A lifetime of water. Barely a puddle.", "explain", "A lifetime of water.<br><em>Barely a puddle</em>.", 0.8),
 ("Follow for more.", "offer", "", 0.6)]
if __name__ == "__main__":
    import voice
    from soundlib import SR, place, N, whoosh, hit, chime, tickfx
    os.makedirs(BASE + "/work", exist_ok=True); lines = [(s[0], s[1]) for s in SCRIPT]
    _, tm = voice.speak_lines(lines, out=BASE + "/work/pool-voice.wav", lead=0.35)            # pass 1: natural layout
    at = []; shift = 0.0
    for (s, e), sc in zip(tm, SCRIPT): shift += sc[3]; at.append(round(s + shift, 3))              # pass 2: extra air at each scene change
    path, tm = voice.speak_lines(lines, out=BASE + "/work/pool-voice.wav", at=at, lead=0.35)
    L = [t[0] for t in tm]; DUR = round(tm[-1][1] + 2.3, 1); n = int(DUR * SR); vo = np.zeros(n); v = voice.load(path)[:n]; vo[:len(v)] = v
    words = sum(len(s[0].split()) for s in SCRIPT)
    rng = np.random.default_rng(58400)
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
    def pour(d, lvl=0.06): m = int(d * SR); t = np.arange(m) / SR; return (bp(noise(d), 500, 3500) * (0.7 + 0.3 * np.sin(2 * np.pi * 9 * t)) + lp(noise(d), 300) * 0.8)[:m] * env(d, 0.15, d * 0.6)[:m] * lvl      # water rushing in
    bed = np.zeros((n, 2)); fx = np.zeros((n, 2))
    def snip(lvl=0.05):             # scissors: two quick metallic clicks
        m = int(0.05 * SR); t = np.arange(m) / SR; c = bp(rng.normal(0, 1, m), 2500, 9000) * np.exp(-t * 90); out = np.zeros(int(0.2 * SR)); out[:m] += c; out[int(0.09 * SR):int(0.09 * SR) + m] += c * 0.8; return out * lvl
    # beds: the pool (warm pad), one day at the table, a year of bottles, the lifetime cube (a pulse that builds), the pour and the answer, the close-up, filling the pool
    CUT = [0.0, L[2], L[5], L[8], L[12], L[15], L[17], DUR]
    CH = [["C3", "G3", "E4"], ["A2", "E3", "C4", "G4"], ["F2", "C3", "A3", "E4"], ["G2", "D3", "B3", "F#4"], ["D2", "A2", "F3", "C4"], ["A2", "E3", "B3", "D4"], ["C2", "G2", "C3", "E3", "G3", "D4"]]
    for k in range(7): place(bed, pad(CH[k], CUT[k + 1] - CUT[k] + 0.4, 0.4, 2.2 if k == 6 else 0.6, 0.033), max(0, CUT[k] - 0.2))
    place(bed, shimmer(L[15] - L[14], 0.011), L[14] + 0.3); place(bed, shimmer(DUR - L[18] - 0.5, 0.010, ("C5", "E5", "G5")), L[18])
    for k in range(int((L[8] - L[5] - 0.6) / 0.12)): place(bed, pop(520 + 4 * k, 0.010), L[5] + 0.4 + k * 0.12, pan=rng.uniform(-0.5, 0.5))        # bottles popping up
    for k in range(int((L[12] - L[8]) / 0.5)): place(bed, tickfx(880 if k % 2 else 1320, 0.009), L[8] + k * 0.5, pan=(-0.3 if k % 2 else 0.3))    # the distance counter
    # effects: scissors in the shop, a whoosh on each cut, a tick as each number lands, a riser, hit and chime on the answer
    for k in range(8): place(fx, pop(900 + 60 * k, 0.045), L[3] + 0.5 + k * (L[5] - L[3] - 1.0) / 8)      # eight glasses filling
    place(fx, pour(2.4, 0.07), L[12] + 0.9); place(fx, pour(L[18] - L[17] - 0.6, 0.05), L[17] + 0.5)      # the cube goes in; the pool fills
    for k in (2, 5, 8, 12, 15, 17, 18): place(fx, whoosh(0.5, 0.075), L[k] - 0.3)
    for k in (3, 4, 7, 10, 11, 13, 16): place(fx, tickfx(1568 if k not in (10, 16) else 2093, 0.05), L[k] + 0.45)
    place(fx, riser(1.0, 0.045), L[14] - 0.8); place(fx, hit(0.24), L[14] + 0.25); place(fx, chime(("C5", "G5", "C6"), 0.08), L[14] + 0.3)
    place(fx, chime(("G5", "C6", "E6"), 0.05), L[10] + 1.2); place(fx, chime(("E5", "B5", "E6"), 0.06), L[17] + 1.8)
    place(fx, riser(1.0, 0.03), L[19] - 1.0); place(fx, chime(("C5", "E5", "G5"), 0.05), L[19] + 0.1)
    e = np.sqrt(lp(vo ** 2, 6, 1).clip(0)); duck = 1 - 0.6 * np.clip(e / 0.05, 0, 1)
    fade = np.ones(n); fade[-int(0.7 * SR):] = np.linspace(1, 0, int(0.7 * SR))
    m = np.tanh(((bed + fx * 0.9) * duck[:, None] + vo[:, None] * 0.9) * fade[:, None] * 1.05); m = m / np.max(np.abs(m)) * 0.85
    with wave.open(BASE + "/work/pool.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
    caps = [[round(s - 0.05, 2), round(min(e + 0.25, (tm[k + 1][0] - 0.06) if k + 1 < len(tm) else e + 0.25), 2), SCRIPT[k][2]] for k, (s, e) in enumerate(tm) if SCRIPT[k][2]]
    p = BASE + "/pool.html"
    if os.path.exists(p):
        s = open(p, encoding="utf-8").read()
        for tag, val in (("L", json.dumps(L)), ("CAPS", json.dumps(caps, ensure_ascii=False)), ("DUR", str(DUR))):
            s, k = re.subn(r"/\*%s\*/.*?/\*END\*/" % tag, lambda _: "/*%s*/%s/*END*/" % (tag, val), s, flags=re.S); assert k == 1, tag
        open(p, "w", encoding="utf-8").write(s)
    json.dump(dict(L=L, DUR=DUR, times=tm, caps=caps, engine=voice.engines_used()), open(BASE + "/work/pool-times.json", "w"))
    ok = 45 <= DUR <= 60 and all(e <= tm[k + 1][0] for k, (s, e) in enumerate(tm[:-1]))
    print("all lines fit" if ok else "CHECK LENGTH/OVERLAP", "| DUR", DUR, "| words", words, "| voice", "+".join(voice.engines_used()), "\nL =", L)

