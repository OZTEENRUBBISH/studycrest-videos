"""Narration + soundtrack for "What if you weighed yourself at the equator, then at the North Pole?"  Writes work/pole.wav,
and writes the line times, captions and length into pole.html (between /*L*/, /*CAPS*/, /*DUR*/ markers).
The narration is built with ../voice.py (speak_lines): each line is (spoken text, role, caption html, pause before it).
Numbers (checked in ../../queue/sims/sims.json): NASA Earth Fact Sheet: surface acceleration 9.780 m/s2 at the equator and 9.832 at the pole
(both include the spin), equatorial radius 6,378.137 km, polar radius 6,356.752 km, sidereal rotation period 23.9345 h. A bathroom scale shows
kilograms for the force on it, so a scale that says 70.0 kg at sea level on the equator says 70 x 9.832 / 9.780 = 70.37 kg at the pole
("seventy point four"), about 370 g more, 0.53% (Wikipedia, Theoretical gravity: "about 0.53% less" at the equator). Spin speed on the
equator: 2 pi x 6,378.137 = 40,075 km in 23.9345 h = 1,674 km/h ("nearly seventeen hundred"). Bulge: 6,378.137 - 6,356.752 = 21.4 km."""
import os, sys, re, json, wave, math, numpy as np
from scipy import signal
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(BASE))
GE = 9.780; GP = 9.832; M = 70; POLE = M * GP / GE; RE = 6378.137; RP = 6356.752; SPIN = 2 * math.pi * RE / 23.9345
assert round(POLE, 2) == 70.37 and round(POLE, 1) == 70.4 and 360 < (POLE - M) * 1000 < 380 and abs((GP / GE - 1) * 100 - 0.53) < 0.01
assert abs(M * 9.8321849378 / 9.7803253359 - POLE) < 0.005                   # the WGS 84 normal-gravity constants give the same reading
assert round(2 * math.pi * RE) == 40075 and 1650 < SPIN < 1700 and round(SPIN) == 1674 and 21 < RE - RP < 21.5
SCRIPT = [
 ("You step on a scale at the equator.", "hook", "", 0.0),
 ("Then you carry it to the North Pole.", "hook", "", 0.0),
 ("Will it show the same number? Take a guess!", "hook", "", 0.0),
 ("On the equator, it says seventy kilograms.", "explain", "On the equator, it says<br><em>70 kilograms</em>.", 0.5),
 ("But the ground here is racing east.", "explain", "But the ground here<br>is <em>racing east</em>.", 0.5),
 ("Nearly one thousand seven hundred kilometres an hour!", "explain", "Nearly <em>1,700 kilometres</em><br>an hour!", 0.0),
 ("That spin tries to fling you off. Just a little.", "explain", "That spin tries to <em>fling you off</em>.<br>Just a little.", 0.2),
 ("It also makes the whole planet bulge.", "explain", "It also makes the whole<br>planet <em>bulge</em>.", 0.5),
 ("The pole sits twenty-one kilometres closer to the centre.", "explain", "The pole sits <em>21 kilometres</em><br>closer to the centre.", 0.0),
 ("No spin, and closer in. Gravity pulls harder.", "explain", "No spin, and closer in.<br><em>Gravity pulls harder.</em>", 0.2),
 ("How much harder? Compare the two.", "explain", "How much harder?<br><em>Compare the two.</em>", 0.6),
 ("Equator, nine point seven eight. North Pole, nine point eight three.", "explain", "Equator, <em>9.78</em>.<br>North Pole, <em>9.83</em>.", 0.0),
 ("Divide them, then multiply by seventy.", "explain", "Divide them, then<br><em>multiply by 70</em>.", 0.1),
 ("The scale says seventy point four kilograms!", "reveal", "The scale says<br><em>70.4 kilograms</em>!", 0.5),
 ("About three hundred and seventy grams heavier.", "explain", "About <em>370 grams</em><br>heavier.", 0.2),
 ("And you didn't eat a thing on the way.", "explain", "And you didn't eat a thing<br><em>on the way</em>.", 0.2),
 ("Your mass never changed. The pull did.", "explain", "Your <em>mass</em> never changed.<br><em>The pull did.</em>", 0.5),
 ("Same person. Same scale. A different spot on Earth.", "explain", "Same person. Same scale.<br><em>A different spot on Earth.</em>", 0.2),
 ("Follow for more.", "offer", "", 0.6)]
if __name__ == "__main__":
    import voice
    from soundlib import SR, place, N, whoosh, hit, chime, tickfx
    os.makedirs(BASE + "/work", exist_ok=True); lines = [(s[0], s[1]) for s in SCRIPT]
    _, tm = voice.speak_lines(lines, out=BASE + "/work/pole-voice.wav", lead=0.35)            # pass 1: natural layout
    at = []; shift = 0.0
    for (s, e), sc in zip(tm, SCRIPT): shift += sc[3]; at.append(round(s + shift, 3))              # pass 2: extra heart at each scene change
    path, tm = voice.speak_lines(lines, out=BASE + "/work/pole-voice.wav", at=at, lead=0.35)
    L = [t[0] for t in tm]; DUR = round(tm[-1][1] + 2.3, 1); n = int(DUR * SR); vo = np.zeros(n); v = voice.load(path)[:n]; vo[:len(v)] = v
    words = sum(len(s[0].split()) for s in SCRIPT)
    rng = np.random.default_rng(70)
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
    # beds: surf on the beach, a low space drone over the globe, polar wind on the ice, a pad under each step
    def surf(d, lvl=0.03): t = np.arange(int(d * SR)) / SR; return bp(noise(d), 300, 3500) * (0.45 + 0.55 * np.sin(2 * np.pi * 0.16 * t) ** 2) * env(d, 0.4, 0.6) * lvl
    def wind(d, lvl=0.035): t = np.arange(int(d * SR)) / SR; return bp(noise(d), 180, 900) * (0.55 + 0.45 * np.sin(2 * np.pi * 0.21 * t + 1) * np.sin(2 * np.pi * 0.07 * t)) * env(d, 0.5, 0.8) * lvl
    place(bed, surf(L[4] + 0.2), 0.0); place(bed, birds(L[4] - 0.2, 0.006), 0.0)
    place(bed, lp(noise(L[10] - L[4] + 0.4), 140) * env(L[10] - L[4] + 0.4, 0.5, 0.6) * 0.05, L[4] - 0.2)
    place(bed, wind(DUR - L[10] + 0.1), L[10] - 0.2)
    place(bed, pad(["C3", "G3", "E4"], L[4] + 0.3, 0.4, 0.6, 0.032), 0.0)
    place(bed, pad(["A2", "E3", "C4", "G4"], L[7] - L[4] + 0.4, 0.4, 0.6, 0.03), L[4] - 0.2)
    place(bed, pad(["F2", "C3", "A3", "E4"], L[10] - L[7] + 0.4, 0.4, 0.5, 0.032), L[7] - 0.2)
    place(bed, pad(["G2", "D3", "B3", "F#4"], L[13] - L[10] + 0.4, 0.4, 0.5, 0.032), L[10] - 0.2)
    for k in range(int((L[13] - L[10]) / 0.5)): place(bed, tickfx(880 if k % 4 else 1320, 0.006), L[10] + k * 0.5, pan=(-0.3 if k % 2 else 0.3))
    place(bed, pad(["D2", "A2", "D3", "F3", "A3", "E4"], L[16] - L[13] + 0.4, 0.5, 1.2, 0.034), L[13] - 0.2)
    place(bed, pad(["C2", "G2", "C3", "E3", "G3", "D4"], DUR - L[16] + 0.2, 0.5, 2.2, 0.034), L[16] - 0.2); place(bed, shimmer(DUR - L[16] - 0.5, 0.012), L[16])
    # effects: a whoosh on each cut, a tick as each number lands, a riser, hit and chime on the answer
    for k in (3, 4, 7, 10, 16, 18): place(fx, whoosh(0.5, 0.075), L[k] - 0.3)
    for k in (3, 5, 8, 11, 12, 14): place(fx, tickfx(1568 if k != 12 else 2093, 0.05), L[k] + 0.6)
    place(fx, tickfx(1568, 0.05), L[11] + 2.2); place(fx, pop(500, 0.05), L[7] + 1.2)
    place(fx, riser(1.0, 0.045), L[13] - 0.8); place(fx, hit(0.24), L[13] + 0.2); place(fx, chime(("C5", "G5", "C6"), 0.08), L[13] + 0.25)
    place(fx, hit(0.1), L[9] + 1.6); place(fx, chime(("D5", "A5", "D6"), 0.06), L[17] + 1.6)
    place(fx, riser(1.0, 0.03), L[18] - 1.0); place(fx, chime(("C5", "E5", "G5"), 0.05), L[18] + 0.1)
    e = np.sqrt(lp(vo ** 2, 6, 1).clip(0)); duck = 1 - 0.6 * np.clip(e / 0.05, 0, 1)
    fade = np.ones(n); fade[-int(0.7 * SR):] = np.linspace(1, 0, int(0.7 * SR))
    m = np.tanh(((bed + fx * 0.9) * duck[:, None] + vo[:, None] * 0.9) * fade[:, None] * 1.05); m = m / np.max(np.abs(m)) * 0.85
    with wave.open(BASE + "/work/pole.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
    caps = [[round(s - 0.05, 2), round(min(e + 0.25, (tm[k + 1][0] - 0.06) if k + 1 < len(tm) else e + 0.25), 2), SCRIPT[k][2]] for k, (s, e) in enumerate(tm) if SCRIPT[k][2]]
    p = BASE + "/pole.html"
    if os.path.exists(p):
        s = open(p, encoding="utf-8").read()
        for tag, val in (("L", json.dumps(L)), ("CAPS", json.dumps(caps, ensure_ascii=False)), ("DUR", str(DUR))):
            s, k = re.subn(r"/\*%s\*/.*?/\*END\*/" % tag, lambda _: "/*%s*/%s/*END*/" % (tag, val), s, flags=re.S); assert k == 1, tag
        open(p, "w", encoding="utf-8").write(s)
    json.dump(dict(L=L, DUR=DUR, times=tm, caps=caps, engine=voice.engines_used()), open(BASE + "/work/pole-times.json", "w"))
    ok = 45 <= DUR <= 60 and all(e <= tm[k + 1][0] for k, (s, e) in enumerate(tm[:-1]))
    print("all lines fit" if ok else "CHECK LENGTH/OVERLAP", "| DUR", DUR, "| words", words, "| voice", "+".join(voice.engines_used()), "\nL =", L)
