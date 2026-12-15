"""Narration + soundtrack for "How many times does your bike wheel turn on the way to school?"  Writes work/bike.wav,
and writes the line times, captions and length into bike.html (between /*L*/, /*CAPS*/, /*DUR*/ markers).
The narration is built with ../voice.py (speak_lines): each line is (spoken text, role, caption html, pause before it).
Numbers (checked in ../../queue/sims/sims.json): the film's wheel is 66 cm across with its tyre (a "26 inch" wheel: 26 x 2.54 = 66.04 cm).
One turn carries the bike one circumference: pi x 0.66 = 2.073 m ("just over two metres", shown 2.07 m). 5,000 m / 2.073 m = 2,411 turns
("about two thousand four hundred"). At 15 km/h (4.17 m/s; 5 km takes 20 minutes) that is 2.01 turns a second. A spot on the tyre of a wheel
rolling without slipping traces a cycloid: at rest for an instant where it touches the road, moving at twice the bike's speed at the top
(UNSW Physclips), and one arch is 8r = 4 x 0.66 = 2.64 m long (MathWorld), 4/pi = 1.273 times the 2.073 m the bike moves: 5 km x 1.273 = 6.37 km."""
import os, sys, re, json, wave, math, numpy as np
from scipy import signal
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(BASE))
D = 0.66; CIRC = math.pi * D; TRIP = 5000; TURNS = TRIP / CIRC; V = 15 / 3.6; RATE = V / CIRC; ARCH = 4 * D; RATIO = ARCH / CIRC; SPOT_KM = TRIP * RATIO / 1000
assert abs(26 * 2.54 - 66.04) < 1e-9 and 2.07 < CIRC < 2.08 and 2411 < TURNS < 2412 and 2.0 < RATE < 2.02 and abs(TRIP / V - 1200) < 1e-6
assert abs(ARCH - 2.64) < 1e-9 and abs(RATIO - 4 / math.pi) < 1e-12 and 6.36 < SPOT_KM < 6.37
# the arch really is 8r long: add up the cycloid numerically
_th = np.linspace(0, 2 * math.pi, 200001); _x = D / 2 * (_th - np.sin(_th)); _y = D / 2 * (1 - np.cos(_th)); assert abs(np.sum(np.hypot(np.diff(_x), np.diff(_y))) - ARCH) < 1e-6
SCRIPT = [
 ("You ride five kilometres to school.", "hook", "", 0.0),
 ("How many times does your wheel turn?", "hook", "", 0.2),
 ("Start with just one turn.", "explain", "Start with just<br><em>one turn</em>.", 0.9),
 ("Your wheel is sixty-six centimetres across.", "explain", "Your wheel is <em>sixty-six<br>centimetres</em> across.", 0.3),
 ("Multiply that by pi, three point one four.", "explain", "Multiply that by <em>pi</em>,<br>three point one four.", 0.3),
 ("One turn rolls you just over two metres.", "explain", "One turn rolls you<br><em>just over two metres</em>.", 0.3),
 ("Now ride all five kilometres.", "explain", "Now ride all<br><em>five kilometres</em>.", 0.9),
 ("Divide five thousand metres by one turn.", "explain", "Divide <em>five thousand metres</em><br>by one turn.", 0.3),
 ("About two thousand four hundred turns!", "reveal", "About <em>two thousand<br>four hundred</em> turns!", 0.7),
 ("That's two turns every single second.", "explain", "That's <em>two turns</em><br>every single second.", 0.7),
 ("Now watch the painted spot on your wheel.", "explain", "Now watch the <em>painted spot</em><br>on your wheel.", 1.0),
 ("It doesn't go straight. It loops in arches.", "explain", "It doesn't go straight.<br>It loops in <em>arches</em>.", 0.3),
 ("For an instant, at the bottom, it stops.", "explain", "For an instant, at the<br>bottom, <em>it stops</em>.", 0.4),
 ("At the very top, it moves twice as fast.", "explain", "At the very top, it moves<br><em>twice as fast</em> as you.", 0.4),
 ("So the spot travels further than you do.", "explain", "So the spot travels<br><em>further than you do</em>.", 0.9),
 ("You ride five kilometres. It travels over six.", "explain", "You ride five kilometres.<br>It travels <em>over six</em>.", 0.3),
 ("Same wheel. Same trip. A longer journey.", "explain", "Same wheel. Same trip.<br><em>A longer journey</em>.", 1.0),
 ("Follow for more.", "offer", "", 0.6)]
if __name__ == "__main__":
    import voice
    from soundlib import SR, place, N, whoosh, hit, chime, tickfx
    os.makedirs(BASE + "/work", exist_ok=True); lines = [(s[0], s[1]) for s in SCRIPT]
    _, tm = voice.speak_lines(lines, out=BASE + "/work/bike-voice.wav", lead=0.35)            # pass 1: natural layout
    at = []; shift = 0.0
    for (s, e), sc in zip(tm, SCRIPT): shift += sc[3]; at.append(round(s + shift, 3))              # pass 2: extra air at each scene change
    path, tm = voice.speak_lines(lines, out=BASE + "/work/bike-voice.wav", at=at, lead=0.35)
    L = [t[0] for t in tm]; DUR = round(tm[-1][1] + 2.3, 1); n = int(DUR * SR); vo = np.zeros(n); v = voice.load(path)[:n]; vo[:len(v)] = v
    words = sum(len(s[0].split()) for s in SCRIPT)
    rng = np.random.default_rng(2411)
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
    def click(lvl=0.016):           # one click of a freewheel
        m = int(0.012 * SR); t = np.arange(m) / SR; return bp(noise(0.012), 2500, 7000) * np.exp(-t * 500) * lvl
    def roll(d, lvl=0.012): return lp(noise(d), 420) * env(d, 0.3, 0.4) * lvl      # tyres on the road
    def riser(d=1.2, lvl=0.05): m = int(d * SR); t = np.arange(m) / SR; return (bp(noise(d), 1500, 7000) * 0.5 + np.sin(2 * np.pi * np.cumsum(np.linspace(200, 880, m)) / SR) * 0.4) * (t / d) ** 2.2 * lvl
    bed = np.zeros((n, 2)); fx = np.zeros((n, 2))
    # beds: a bright morning pad for the ride; the one turn; the whole trip with a pulse; the answer; the spot in slow motion; the longer journey; arriving
    CUT = [0.0, L[2], L[6], L[8], L[10], L[14], L[16], DUR]
    CH = [["C3", "G3", "E4", "B4"], ["F2", "C3", "A3", "E4"], ["G2", "D3", "B3", "F#4"], ["C2", "G2", "C3", "E3", "G3", "D4"], ["A2", "E3", "C4", "B4"], ["D2", "A2", "F3", "C4"], ["C2", "G2", "C3", "E3", "G3", "D4"]]
    for k in range(7): place(bed, pad(CH[k], CUT[k + 1] - CUT[k] + 0.4, 0.4, 2.2 if k == 6 else 0.6, 0.033), max(0, CUT[k] - 0.2))
    place(bed, birds(L[2] - 0.6, 0.008), 0.2); place(bed, birds(DUR - L[16] - 1.2, 0.008), L[16] + 0.4)
    place(bed, roll(L[2], 0.012), 0.0); place(bed, roll(L[10] - L[6], 0.012), L[6]); place(bed, roll(DUR - L[16] - 1.0, 0.010), L[16])
    for a, b, step in ((0.3, L[2] - 0.4, 0.062), (L[6], L[10] - 0.5, 0.062), (L[10] + 0.5, L[14], 0.33), (L[16], DUR - 2.4, 0.09)):                  # the freewheel ticking
        for tb in np.arange(a, b, step): place(bed, click(0.012), tb, pan=0.2)
    place(bed, shimmer(L[14] - L[10], 0.010, ("E5", "B5", "E6")), L[10] + 0.3); place(bed, shimmer(L[16] - L[14], 0.011), L[14] + 0.2)
    for k in range(24): place(bed, tickfx(1175 + 20 * k, 0.012), L[7] + 0.3 + k * (L[8] - L[7] - 0.3) / 24, pan=rng.uniform(-0.4, 0.4))            # the counter racing up
    # effects: a whoosh on each cut, a tick as each number lands, a riser, hit and chime on the answer
    for k in (2, 6, 10, 14, 16): place(fx, whoosh(0.5, 0.075), L[k] - 0.3)
    for k in (3, 4, 5, 9, 12, 13): place(fx, tickfx(1568 if k != 5 else 2093, 0.05), L[k] + 0.45)
    place(fx, riser(1.0, 0.045), L[8] - 0.8); place(fx, hit(0.24), L[8] + 0.25); place(fx, chime(("C5", "G5", "C6"), 0.08), L[8] + 0.3)
    place(fx, chime(("G5", "C6", "E6"), 0.06), L[15] + 1.9)
    place(fx, riser(1.0, 0.03), L[17] - 1.0); place(fx, chime(("C5", "E5", "G5"), 0.05), L[17] + 0.1)
    e = np.sqrt(lp(vo ** 2, 6, 1).clip(0)); duck = 1 - 0.6 * np.clip(e / 0.05, 0, 1)
    fade = np.ones(n); fade[-int(0.7 * SR):] = np.linspace(1, 0, int(0.7 * SR))
    m = np.tanh(((bed + fx * 0.9) * duck[:, None] + vo[:, None] * 0.9) * fade[:, None] * 1.05); m = m / np.max(np.abs(m)) * 0.85
    with wave.open(BASE + "/work/bike.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
    caps = [[round(s - 0.05, 2), round(min(e + 0.25, (tm[k + 1][0] - 0.06) if k + 1 < len(tm) else e + 0.25), 2), SCRIPT[k][2]] for k, (s, e) in enumerate(tm) if SCRIPT[k][2]]
    p = BASE + "/bike.html"
    if os.path.exists(p):
        s = open(p, encoding="utf-8").read()
        for tag, val in (("L", json.dumps(L)), ("CAPS", json.dumps(caps, ensure_ascii=False)), ("DUR", str(DUR))):
            s, k = re.subn(r"/\*%s\*/.*?/\*END\*/" % tag, lambda _: "/*%s*/%s/*END*/" % (tag, val), s, flags=re.S); assert k == 1, tag
        open(p, "w", encoding="utf-8").write(s)
    json.dump(dict(L=L, DUR=DUR, times=tm, caps=caps, engine=voice.engines_used()), open(BASE + "/work/bike-times.json", "w"))
    ok = 45 <= DUR <= 60 and all(e <= tm[k + 1][0] for k, (s, e) in enumerate(tm[:-1]))
    print("all lines fit" if ok else "CHECK LENGTH/OVERLAP", "| DUR", DUR, "| words", words, "| voice", "+".join(voice.engines_used()), "\nL =", L)
