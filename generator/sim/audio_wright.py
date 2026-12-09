"""Narration + soundtrack for "The Wright brothers' first flight, second by second".  Writes work/wright.wav,
and writes the line times, captions, take-off time and length into wright.html (between /*L*/, /*CAPS*/, /*TO*/, /*DUR*/ markers).
The narration is built with ../voice.py (speak_lines): each line is (spoken text, role, caption html, pause before it).
The flight itself is filmed in real time: the line "Twelve seconds, and it's down." is pinned so the landing falls 12 s after lift-off.
Numbers (sources in ../../queue/sims/sims.json; U.S. National Park Service, Wright Brothers National Memorial): 17 Dec 1903, 10:35 am, Orville
flying, Wilbur running beside the wing; 12 seconds, 120 feet. 120 ft x 0.3048 = 36.576 m ("about thirty-seven metres"). Speed over the ground =
distance / time = 36.576 / 12 = 3.05 m/s (37 / 12 = 3.08: "about three metres a second") = 10.97 km/h ("eleven kilometres an hour"; NPS: 6.8 mph).
Headwind 27 mph x 1.609344 = 43.45 km/h ("about forty-three"). Airspeed = ground speed + headwind = 11 + 43 = 54 km/h (NPS gives 34 mph =
54.7 km/h on one page and 31 mph on another, so it is said as "about"). Engine 12 hp, two propellers. Fourth flight: Wilbur, 59 seconds,
852 feet x 0.3048 = 259.7 m ("two hundred and sixty metres")."""
import os, sys, re, json, wave, math, numpy as np
from scipy import signal
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(BASE))
FT = 0.3048; MPH = 1.609344; D1 = 120 * FT; V = D1 / 12; KMH = V * 3.6; WIND = 27 * MPH; D4 = 852 * FT
assert round(D1, 3) == 36.576 and round(D1) == 37 and 3.0 < V < 3.1 and 3.0 < 37 / 12 < 3.1 and round(KMH) == 11 and round(37 / 12 * 3.6) == 11 and abs(KMH / MPH - 6.8) < 0.05
assert round(WIND) == 43 and 11 + 43 == 54 and round(34 * MPH) == 55 and round(31 * MPH) == 50 and round(D4) == 260 and round(175 * FT) == 53 and round(200 * FT) == 61
K_TO, K_DOWN, FLIGHT = 6, 9, 12.0      # the line that lifts off, the line that lands, the real length of the flight
SCRIPT = [
 ("The very first powered flight lasted twelve seconds.", "hook", "", 0.0),
 ("So how fast was it really going?", "hook", "", 0.0),
 ("Let's work it out, step by step.", "explain", "Let's <em>work it out</em>,<br>step by step.", 0.3),
 ("Kitty Hawk, December nineteen oh three.", "explain", "Kitty Hawk,<br><em>December 1903</em>.", 0.45),
 ("At the controls, Orville releases the wire.", "explain", "At the controls, <em>Orville</em><br>releases the wire.", 0.1),
 ("Wilbur runs beside the wing.", "explain", "Wilbur runs<br>beside the wing.", 0.2),
 ("And it lifts off the rail!", "explain", "And it <em>lifts off</em><br>the rail!", 0.3),
 ("A twelve horsepower engine. Two propellers.", "explain", "A <em>12 horsepower</em> engine.<br>Two propellers.", 0.0),
 ("Just a few metres above the sand.", "explain", "Just a few metres<br>above the sand.", 0.0),
 ("Twelve seconds, and it's down.", "explain", "<em>Twelve seconds</em>,<br>and it's down.", 0.0),
 ("It flew about thirty-seven metres.", "explain", "It flew about<br><em>37 metres</em>.", 0.5),
 ("Speed is distance divided by time.", "explain", "Speed is <em>distance</em><br>divided by <em>time</em>.", 0.1),
 ("Thirty-seven divided by twelve.", "explain", "<em>37</em> divided by <em>12</em>.", 0.0),
 ("About three metres a second.", "explain", "About <em>3 metres</em><br>a second.", 0.0),
 ("That's eleven kilometres an hour!", "reveal", "That's <em>11 kilometres</em><br>an hour!", 0.2),
 ("You could have jogged beside it.", "explain", "You could have<br><em>jogged</em> beside it.", 0.2),
 ("So how did it stay up?", "hook", "So how did it<br><em>stay up</em>?", 0.5),
 ("It flew into a strong headwind.", "explain", "It flew into a<br>strong <em>headwind</em>.", 0.0),
 ("About forty-three kilometres an hour.", "explain", "About <em>43 kilometres</em><br>an hour.", 0.0),
 ("Wings only feel the air rushing past.", "explain", "Wings only feel<br>the <em>air rushing past</em>.", 0.1),
 ("Through the air, that makes fifty-four.", "explain", "Through the air,<br>that makes <em>54</em>.", 0.1),
 ("The fourth flight lasted fifty-nine seconds.", "explain", "The fourth flight lasted<br><em>59 seconds</em>.", 0.5),
 ("Two hundred and sixty metres.", "explain", "<em>260 metres</em>.", 0.0),
 ("Slow over the ground. Fast through the air.", "explain", "Slow over the ground.<br><em>Fast through the air.</em>", 0.5),
 ("Follow for more.", "offer", "", 0.5)]
if __name__ == "__main__":
    import voice
    from soundlib import SR, place, N, whoosh, hit, chime, tickfx
    os.makedirs(BASE + "/work", exist_ok=True); lines = [(s[0], s[1]) for s in SCRIPT]
    _, tm = voice.speak_lines(lines, out=BASE + "/work/wright-voice.wav", lead=0.35)            # pass 1: natural layout
    at = []; shift = 0.0
    for k, ((s, e), sc) in enumerate(zip(tm, SCRIPT)):
        shift += sc[3]; t = s + shift
        if k == K_TO: TO = round(t + 1.0, 3)                                                     # the skids leave the rail one second into this line
        if k == K_TO + 1: d = (TO + 1.7) - t; shift += max(0, d); t = s + shift
        if k == K_TO + 2: d = (TO + 5.9) - t; shift += max(0, d); t = s + shift
        if k == K_DOWN: d = (TO + FLIGHT - (e - s) + 0.25) - t; shift += max(0, d); t = s + shift      # "...and it's down" ends just after the landing
        at.append(round(t, 3))
    path, tm = voice.speak_lines(lines, out=BASE + "/work/wright-voice.wav", at=at, lead=0.35)
    L = [t[0] for t in tm]; DUR = round(tm[-1][1] + 2.3, 1); n = int(DUR * SR); vo = np.zeros(n); v = voice.load(path)[:n]; vo[:len(v)] = v
    words = sum(len(s[0].split()) for s in SCRIPT); LAND = TO + FLIGHT
    rng = np.random.default_rng(1903)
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
    def wind(d, lvl=0.03, f=700):      # a gusting wind over open sand
        t = np.arange(int(d * SR)) / SR; return (lp(noise(d), f) + 0.35 * bp(noise(d), 900, 2600)) * env(d, 0.4, 0.6) * lvl * (0.6 + 0.4 * np.sin(2 * np.pi * t / 3.7) ** 2 + 0.15 * np.sin(2 * np.pi * t / 1.3))
    def engine(d, f0=24.0, f1=34.0, lvl=0.07):      # a small four-cylinder engine with open exhaust, and two slow propellers beating the air
        m = int(d * SR); t = np.arange(m) / SR; f = f0 + (f1 - f0) * np.clip(t / 2.5, 0, 1); ph = np.cumsum(f) / SR
        pulse = (1 - (ph % 1.0)) ** 6; body = lp(pulse * rng.normal(1, 0.25, m), 900) * 1.4 + 0.5 * np.sin(2 * np.pi * ph) + 0.3 * np.sin(2 * np.pi * ph * 2.01)
        prop = bp(rng.normal(0, 1, m), 120, 700) * (0.5 + 0.5 * np.sin(2 * np.pi * np.cumsum(f * 0.37) / SR)) * 0.5
        return (body + prop) * env(d, 0.5, 0.5) * lvl
    def thump(lvl=0.2): t = np.arange(int(0.5 * SR)) / SR; return np.sin(2 * np.pi * np.cumsum(90 * np.exp(-t * 9) + 38) / SR) * np.exp(-t * 9) * lvl
    def pop(f=700, lvl=0.035): t = np.arange(int(0.09 * SR)) / SR; return np.sin(2 * np.pi * np.cumsum(f * (1 + 0.5 * np.exp(-t * 60))) / SR) * np.exp(-t * 38) * lvl
    def riser(d=1.2, lvl=0.05): m = int(d * SR); t = np.arange(m) / SR; return (bp(noise(d), 1500, 7000) * 0.5 + np.sin(2 * np.pi * np.cumsum(np.linspace(200, 880, m)) / SR) * 0.4) * (t / d) ** 2.2 * lvl
    def steps(d, rate=0.34, lvl=0.03):
        out = np.zeros(int(d * SR)); t0 = 0.1
        while t0 < d - 0.3:
            m = int(0.07 * SR); tt = np.arange(m) / SR; c = lp(rng.normal(0, 1, m), 1400) * np.exp(-tt * 60); i = int(t0 * SR); out[i:i + m] += c[: len(out) - i]; t0 += rate
        return out * lvl
    bed = np.zeros((n, 2)); fx = np.zeros((n, 2))
    # beds: the wind never stops; the dunes (open fifths), the flight (the engine carries it), the sum, the headwind, the long flight, the close
    place(bed, wind(DUR, 0.028), 0.0)
    place(bed, pad(["D3", "A3", "F#4"], L[3] + 0.3, 0.4, 0.6, 0.03), 0.0)
    place(bed, pad(["G2", "D3", "B3"], L[4] - L[3] + 2.4, 0.4, 1.2, 0.03), L[3] - 0.2)
    place(bed, pad(["D2", "A2", "D3", "F#3"], LAND - TO + 0.8, 1.2, 1.0, 0.022), TO - 0.2); place(bed, shimmer(LAND - TO, 0.008, ("D5", "A5", "F#6")), TO)
    place(bed, pad(["B2", "F#3", "D4", "A4"], L[16] - L[10] + 0.4, 0.4, 0.6, 0.032), L[10] - 0.3); place(bed, shimmer(L[16] - L[10], 0.01, ("B4", "F#5", "D6")), L[10])
    place(bed, pad(["E2", "B2", "G3", "D4"], L[21] - L[16] + 0.4, 0.4, 0.6, 0.034), L[16] - 0.3); place(bed, wind(L[21] - L[16], 0.035, 1100), L[16])
    place(bed, pad(["G2", "D3", "B3", "F#4"], L[23] - L[21] + 0.4, 0.4, 0.6, 0.034), L[21] - 0.3)
    place(bed, pad(["D2", "A2", "D3", "F#3", "A3", "E4"], DUR - L[23] + 0.2, 0.5, 2.2, 0.036), L[23] - 0.2); place(bed, shimmer(DUR - L[23] - 0.5, 0.012, ("D5", "F#5", "A5")), L[23])
    # the engine: idling on the rail, pulling down the rail, in the air, cut at the landing; quieter again for the replays
    place(fx, engine(L[4] + 1.0 - L[3] + 0.2, 16, 18, 0.03), L[3] - 0.1)
    place(fx, engine(LAND - (L[4] + 1.0) + 0.3, 20, 34, 0.06), L[4] + 0.9)
    place(fx, steps(TO - L[5] + 1.6, 0.3, 0.03), L[5]); place(fx, thump(0.22), LAND); place(fx, bp(noise(0.9), 400, 3000) * env(0.9, 0.02, 0.8) * 0.06, LAND)
    place(fx, engine(L[16] - L[15] + 0.2, 30, 34, 0.018), L[15]); place(fx, steps(L[16] - L[15], 0.3, 0.03), L[15] + 0.2)
    place(fx, engine(L[21] - L[16], 32, 34, 0.02), L[16]); place(fx, engine(L[23] - L[21], 32, 34, 0.022), L[21])
    for k in (3, 10, 16, 21, 23): place(fx, whoosh(0.5, 0.075), L[k] - 0.3)
    place(fx, whoosh(0.4, 0.05), TO + 6.0)
    for i in range(1, 12): place(fx, tickfx(1568 if i % 2 else 1318, 0.022), TO + i)          # the clock, second by second
    place(fx, chime(("D5", "A5", "D6"), 0.05), TO + 0.1)
    for k in (10, 11, 12, 18, 22): place(fx, tickfx(1568, 0.05), L[k] + 0.5)
    place(fx, pop(900), L[13] + 0.3); place(fx, chime(("E5", "B5", "E6"), 0.055), L[13] + 1.0)
    place(fx, riser(1.3, 0.045), L[14] - 1.1); place(fx, thump(0.2), L[14] + 0.7); place(fx, hit(0.24), L[14] + 0.8); place(fx, chime(("D5", "A5", "D6"), 0.08), L[14] + 0.85)
    place(fx, pop(700), L[18] + 0.3); place(fx, pop(900), L[20] + 0.3); place(fx, chime(("G5", "D6", "G6"), 0.06), L[20] + 1.5)
    place(fx, chime(("A5", "D6", "F#6"), 0.05), L[22] + 0.9)
    place(fx, chime(("D5", "F#5", "A5"), 0.06), L[23] + 1.6)
    place(fx, riser(1.0, 0.03), L[24] - 1.0); place(fx, chime(("D5", "F#5", "A5"), 0.05), L[24] + 0.1)
    e = np.sqrt(lp(vo ** 2, 6, 1).clip(0)); duck = 1 - 0.6 * np.clip(e / 0.05, 0, 1)
    fade = np.ones(n); fade[-int(0.7 * SR):] = np.linspace(1, 0, int(0.7 * SR))
    m = np.tanh(((bed + fx * 0.9) * duck[:, None] + vo[:, None] * 0.9) * fade[:, None] * 1.05); m = m / np.max(np.abs(m)) * 0.85
    with wave.open(BASE + "/work/wright.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
    caps = [[round(s - 0.05, 2), round(min(e + 0.25, (tm[k + 1][0] - 0.06) if k + 1 < len(tm) else e + 0.25), 2), SCRIPT[k][2]] for k, (s, e) in enumerate(tm) if SCRIPT[k][2]]
    p = BASE + "/wright.html"
    if os.path.exists(p):
        s = open(p, encoding="utf-8").read()
        for tag, val in (("L", json.dumps(L)), ("CAPS", json.dumps(caps, ensure_ascii=False)), ("DUR", str(DUR)), ("TO", str(TO))):
            s, k = re.subn(r"/\*%s\*/.*?/\*END\*/" % tag, lambda _: "/*%s*/%s/*END*/" % (tag, val), s, flags=re.S); assert k == 1, tag
        open(p, "w", encoding="utf-8").write(s)
    json.dump(dict(L=L, DUR=DUR, TO=TO, times=tm, caps=caps, engine=voice.engines_used()), open(BASE + "/work/wright-times.json", "w"))
    ok = 45 <= DUR <= 60 and all(e <= tm[k + 1][0] for k, (s, e) in enumerate(tm[:-1])) and abs(tm[K_DOWN][1] - (LAND + 0.25)) < 0.6 and L[K_TO] < TO < L[K_TO + 1]
    print("all lines fit" if ok else "CHECK LENGTH/OVERLAP", "| DUR", DUR, "| TO", TO, "| land", round(LAND, 2), "| 'down' line", tm[K_DOWN], "| words", words, "| voice", "+".join(voice.engines_used()), "\nL =", L)
