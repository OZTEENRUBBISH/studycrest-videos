"""Narration + soundtrack for "How far will you walk in your lifetime?"  Writes work/steps.wav,
and writes the line times, captions and length into steps.html (between /*L*/, /*CAPS*/, /*DUR*/ markers).
Numbers (sources in ../../queue/sims/sims.json): about 5,000 steps a day is the worldwide average in a phone study of more than 717,000 people in 111
countries (Althoff et al., Nature 2017; NIH: "the average user recorded about 5,000 steps per day"). One walking step taken as 75 cm (the usual
figure is 2.5 feet = 76 cm). 5,000 x 0.75 m = 3.75 km a day; x 365 = 1,368.75 km a year ("about 1,370"); x 80 years (the lifetime this series uses)
= 109,500 km ("about 110,000"). Earth is about 40,075 km around at the equator (2 pi x 6,378 km): 109,500 / 40,075 = 2.73 laps ("more than two and
a half"). The Moon is on average 384,400 km away: 109,500 / 384,400 = 28.5% ("over a quarter")."""
import os, sys, re, json, wave, math, numpy as np
from scipy import signal
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(BASE))
STEPS = 5000; STEP = 0.75; DAY = STEPS * STEP / 1000; YEAR = DAY * 365; LIFE = YEAR * 80; EARTH = 2 * math.pi * 6378.137; LAPS = LIFE / EARTH; MOON = LIFE / 384400
assert DAY == 3.75 and YEAR == 1368.75 and round(YEAR, -1) == 1370 and LIFE == 109500 and 40070 < EARTH < 40080 and 2.7 < LAPS < 2.75 and LAPS > 2.5 and 0.28 < MOON < 0.29 and 0.74 < 2.5 * 0.3048 < 0.77
SCRIPT = [
 ("How far will you walk in your whole life?", "hook", "", 0.0),
 ("Every single step adds up.", "hook", "", 0.0),
 ("Let's work it out, step by step.", "explain", "Let's <em>work it out</em>,<br>step by step.", 0.45),
 ("One study used phones to count steps.", "explain", "One study used <em>phones</em><br>to count steps.", 0.3),
 ("Over seven hundred thousand people took part.", "explain", "Over <em>700,000 people</em><br>took part.", 0.0),
 ("The average was about five thousand a day.", "explain", "The average was about<br><em>5,000 a day</em>.", 0.0),
 ("One step is about seventy-five centimetres.", "explain", "One step is about<br><em>75 centimetres</em>.", 0.35),
 ("Multiply the steps by the step length.", "explain", "Multiply the steps<br>by the <em>step length</em>.", 0.0),
 ("That's three point seven five kilometres a day.", "explain", "That's<br><em>3.75 kilometres a day</em>.", 0.1),
 ("Now multiply by three hundred and sixty-five days.", "explain", "Now multiply by<br><em>365 days</em>.", 0.45),
 ("About one thousand three hundred and seventy kilometres a year.", "explain", "About<br><em>1,370 kilometres a year</em>.", 0.0),
 ("Keep walking for eighty years.", "explain", "Keep walking for<br><em>80 years</em>.", 0.45),
 ("That's about one hundred and ten thousand kilometres!", "reveal", "That's about<br><em>110,000 kilometres</em>!", 0.4),
 ("The Earth is forty thousand kilometres around.", "explain", "The Earth is<br><em>40,000 kilometres</em> around.", 0.6),
 ("So that's more than two and a half laps of the planet.", "explain", "More than <em>two and a half laps</em><br>of the planet.", 0.1),
 ("And over a quarter of the way to the Moon.", "explain", "And over <em>a quarter</em> of<br>the way to the <em>Moon</em>.", 0.3),
 ("Your own number depends on your steps.", "explain", "Your own number depends<br>on <em>your steps</em>.", 0.55),
 ("But small steps go a very long way.", "explain", "But small steps go<br>a <em>very long way</em>.", 0.1),
 ("Follow for more.", "offer", "", 0.6)]
if __name__ == "__main__":
    import voice
    from soundlib import SR, place, N, whoosh, hit, chime, tickfx
    os.makedirs(BASE + "/work", exist_ok=True); lines = [(s[0], s[1]) for s in SCRIPT]
    _, tm = voice.speak_lines(lines, out=BASE + "/work/steps-voice.wav", lead=0.35)            # pass 1: natural layout
    at = []; shift = 0.0
    for (s, e), sc in zip(tm, SCRIPT): shift += sc[3]; at.append(round(s + shift, 3))              # pass 2: extra speed at each scene change
    path, tm = voice.speak_lines(lines, out=BASE + "/work/steps-voice.wav", at=at, lead=0.35)
    L = [t[0] for t in tm]; DUR = round(tm[-1][1] + 2.3, 1); n = int(DUR * SR); vo = np.zeros(n); v = voice.load(path)[:n]; vo[:len(v)] = v
    words = sum(len(s[0].split()) for s in SCRIPT)
    rng = np.random.default_rng(5000)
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
    def pop(f=700, lvl=0.035):      # a soft rubbery "boop" as speed join the bunch
        t = np.arange(int(0.09 * SR)) / SR; return np.sin(2 * np.pi * np.cumsum(f * (1 + 0.5 * np.exp(-t * 60))) / SR) * np.exp(-t * 38) * lvl
    def riser(d=1.2, lvl=0.05): m = int(d * SR); t = np.arange(m) / SR; return (bp(noise(d), 1500, 7000) * 0.5 + np.sin(2 * np.pi * np.cumsum(np.linspace(200, 880, m)) / SR) * 0.4) * (t / d) ** 2.2 * lvl
    bed = np.zeros((n, 2)); fx = np.zeros((n, 2))
    def wind(d, lvl=0.02, f=500): return lp(noise(d), f) * env(d, 0.4, 0.6) * lvl * (0.7 + 0.3 * np.sin(2 * np.pi * np.arange(int(d * SR)) / SR / 3.1))
    def thump(lvl=0.2): t = np.arange(int(0.5 * SR)) / SR; return np.sin(2 * np.pi * np.cumsum(90 * np.exp(-t * 9) + 38) / SR) * np.exp(-t * 9) * lvl
    # beds: night beach (surf and a warm pad), the map (thin high pad), the long steps (a steady pulse that builds), the answer, home again
    def surf(d, lvl=0.03): t = np.arange(int(d * SR)) / SR; return lp(noise(d), 900) * (0.45 + 0.55 * np.sin(2 * np.pi * t / 5.2) ** 2) * env(d, 0.3, 0.6) * lvl
    def steps(d, lvl=0.035):
        out = np.zeros(int(d * SR)); t0 = 0.1
        while t0 < d - 0.3:
            m = int(0.07 * SR); tt = np.arange(m) / SR; c = lp(rng.normal(0, 1, m), 1400) * np.exp(-tt * 60); i = int(t0 * SR); out[i:i + m] += c[: len(out) - i]; t0 += 0.52
        return out * lvl
    def chirp(d): return birds(d, 0.008)
    place(bed, pad(["C3", "G3", "E4"], L[2] + 0.3, 0.4, 0.6, 0.03), 0.0); place(bed, chirp(L[2] + 0.2), 0.0)
    place(bed, pad(["F2", "C3", "A3", "E4"], L[9] - L[2] + 0.4, 0.4, 0.6, 0.032), L[2] - 0.2); place(bed, steps(L[9] - L[2], 0.03), L[2])
    place(bed, pad(["D2", "A2", "F3", "C4"], L[13] - L[9] + 0.4, 0.4, 0.6, 0.034), L[9] - 0.2); place(bed, steps(L[13] - L[9], 0.03), L[9]); place(bed, shimmer(L[13] - L[9], 0.01, ("D5", "A5", "F6")), L[9])
    place(bed, pad(["A2", "E3", "C4", "G4"], L[16] - L[13] + 0.4, 0.4, 0.6, 0.036), L[13] - 0.2); place(bed, shimmer(L[16] - L[13], 0.012, ("A5", "E6", "C6")), L[13])
    place(bed, pad(["C2", "G2", "C3", "E3", "G3", "D4"], DUR - L[16] + 0.2, 0.5, 2.2, 0.036), L[16] - 0.2); place(bed, chirp(DUR - L[16] - 0.5), L[16]); place(bed, shimmer(DUR - L[16] - 0.5, 0.012, ("C5", "E5", "G5")), L[16])
    for k in (2, 9, 13, 16): place(fx, whoosh(0.5, 0.075), L[k] - 0.3)
    for k in (5, 6, 9, 11, 13): place(fx, tickfx(1568, 0.05), L[k] + 0.5)
    place(fx, pop(900), L[8] + 0.2); place(fx, chime(("D5", "A5", "D6"), 0.06), L[8] + 1.2)
    place(fx, pop(700), L[10] + 0.2); place(fx, chime(("E5", "B5", "E6"), 0.06), L[10] + 1.6)
    place(fx, riser(1.5, 0.045), L[12] - 1.3); place(fx, thump(0.2), L[12] + 0.9); place(fx, hit(0.24), L[12] + 1.0); place(fx, chime(("C5", "G5", "C6"), 0.08), L[12] + 1.05)
    for j in range(3): place(fx, pop(800 + 150 * j, 0.03), L[14] + 0.3 + j * 0.8)
    place(fx, chime(("F5", "C6", "F6"), 0.05), L[15] + 1.0)
    place(fx, chime(("G5", "C6", "E6"), 0.06), L[17] + 0.8)
    place(fx, riser(1.0, 0.03), L[18] - 1.0); place(fx, chime(("C5", "E5", "G5"), 0.05), L[18] + 0.1)
    e = np.sqrt(lp(vo ** 2, 6, 1).clip(0)); duck = 1 - 0.6 * np.clip(e / 0.05, 0, 1)
    fade = np.ones(n); fade[-int(0.7 * SR):] = np.linspace(1, 0, int(0.7 * SR))
    m = np.tanh(((bed + fx * 0.9) * duck[:, None] + vo[:, None] * 0.9) * fade[:, None] * 1.05); m = m / np.max(np.abs(m)) * 0.85
    with wave.open(BASE + "/work/steps.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
    caps = [[round(s - 0.05, 2), round(min(e + 0.25, (tm[k + 1][0] - 0.06) if k + 1 < len(tm) else e + 0.25), 2), SCRIPT[k][2]] for k, (s, e) in enumerate(tm) if SCRIPT[k][2]]
    p = BASE + "/steps.html"
    if os.path.exists(p):
        s = open(p, encoding="utf-8").read()
        for tag, val in (("L", json.dumps(L)), ("CAPS", json.dumps(caps, ensure_ascii=False)), ("DUR", str(DUR))):
            s, k = re.subn(r"/\*%s\*/.*?/\*END\*/" % tag, lambda _: "/*%s*/%s/*END*/" % (tag, val), s, flags=re.S); assert k == 1, tag
        open(p, "w", encoding="utf-8").write(s)
    json.dump(dict(L=L, DUR=DUR, times=tm, caps=caps, engine=voice.engines_used()), open(BASE + "/work/steps-times.json", "w"))
    ok = 45 <= DUR <= 60 and all(e <= tm[k + 1][0] for k, (s, e) in enumerate(tm[:-1]))
    print("all lines fit" if ok else "CHECK LENGTH/OVERLAP", "| DUR", DUR, "| words", words, "| voice", "+".join(voice.engines_used()), "\nL =", L)
