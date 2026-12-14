"""Narration + soundtrack for "How many years of your life will you spend asleep?"  Writes work/sleep.wav,
and writes the line times, captions and length into sleep.html (between /*L*/, /*CAPS*/, /*DUR*/ markers).
The narration is built with ../voice.py (speak_lines): each line is (spoken text, role, caption html, pause before it).
Numbers (checked in ../../queue/sims/sims.json): the CDC recommends 7 or more hours of sleep a day for adults aged 18 to 60, 7 to 9 hours at
61 to 64 and 7 to 8 hours at 65 and over; the film takes 8 hours ("about eight"). 8 / 24 = one third of a day. 8 x 365 = 2,920 hours a year
("almost three thousand") = 121.7 days = 4 months (a third of 12). A third of 80 years = 26.7 years ("nearly twenty-seven"; 23.3 years at
7 hours a night, 30 years at 9); 80 - 26.7 = 53.3 years awake. Newborns (0 to 3 months): 14 to 17 hours a day (CDC)."""
import os, sys, re, json, wave, numpy as np
from scipy import signal
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(BASE))
NIGHT_H = 8; YEAR_H = NIGHT_H * 365; YEAR_D = YEAR_H / 24; LIFE = 80; ASLEEP = LIFE * NIGHT_H / 24; AWAKE = LIFE - ASLEEP
assert NIGHT_H * 3 == 24 and YEAR_H == 2920 and 121.6 < YEAR_D < 121.7 and abs(YEAR_D - 365 / 3) < 1e-9 and 12 / 3 == 4
assert 26.6 < ASLEEP < 26.7 and 53.3 < AWAKE < 53.4 and 23.3 < LIFE * 7 / 24 < 23.4 and LIFE * 9 / 24 == 30
SCRIPT = [
 ("Add up every night you'll ever sleep.", "hook", "", 0.0),
 ("How many years is that? Take a guess!", "hook", "", 0.3),
 ("Start with just one night.", "explain", "Start with just<br><em>one night</em>.", 1.0),
 ("Most adults need about eight hours.", "explain", "Most adults need<br>about <em>eight hours</em>.", 0.3),
 ("Some need seven. Some need nine.", "explain", "Some need <em>seven</em>.<br>Some need <em>nine</em>.", 0.3),
 ("Now look at the whole day.", "explain", "Now look at<br>the <em>whole day</em>.", 1.0),
 ("Eight hours, out of twenty-four.", "explain", "<em>Eight hours</em>,<br>out of <em>twenty-four</em>.", 0.2),
 ("That's one third of every single day.", "explain", "That's <em>one third</em><br>of every single day.", 0.3),
 ("Now count a whole year.", "explain", "Now count<br>a <em>whole year</em>.", 1.0),
 ("Eight hours, times three hundred and sixty-five nights.", "explain", "<em>Eight hours</em>, times three<br>hundred and sixty-five nights.", 0.3),
 ("Almost three thousand hours, every year!", "explain", "Almost <em>three thousand<br>hours</em>, every year!", 0.3),
 ("That's four whole months in bed.", "explain", "That's <em>four whole months</em><br>in bed.", 0.3),
 ("Now keep sleeping for eighty years.", "explain", "Now keep sleeping<br>for <em>eighty years</em>.", 1.0),
 ("Take one third of eighty years.", "explain", "Take <em>one third</em><br>of eighty years.", 0.3),
 ("Nearly twenty-seven years, fast asleep!", "reveal", "Nearly <em>twenty-seven years</em>,<br>fast asleep!", 0.9),
 ("Even at seven hours, it's twenty-three years.", "explain", "Even at seven hours,<br>it's <em>twenty-three years</em>.", 0.9),
 ("And as a newborn, you slept even more.", "explain", "And as a newborn,<br>you slept <em>even more</em>.", 1.0),
 ("Fourteen hours a day, or more.", "explain", "<em>Fourteen hours</em> a day,<br>or more.", 0.2),
 ("A third of your life, with your eyes shut.", "explain", "<em>A third of your life</em>,<br>with your eyes shut.", 1.0),
 ("You're awake for the other fifty-three years.", "explain", "You're awake for the other<br><em>fifty-three years</em>.", 0.3),
 ("Follow for more.", "offer", "", 0.6)]
if __name__ == "__main__":
    import voice
    from soundlib import SR, place, N, whoosh, hit, chime, tickfx
    os.makedirs(BASE + "/work", exist_ok=True); lines = [(s[0], s[1]) for s in SCRIPT]
    _, tm = voice.speak_lines(lines, out=BASE + "/work/sleep-voice.wav", lead=0.35)            # pass 1: natural layout
    at = []; shift = 0.0
    for (s, e), sc in zip(tm, SCRIPT): shift += sc[3]; at.append(round(s + shift, 3))              # pass 2: extra air at each scene change
    path, tm = voice.speak_lines(lines, out=BASE + "/work/sleep-voice.wav", at=at, lead=0.35)
    L = [t[0] for t in tm]; DUR = round(tm[-1][1] + 2.3, 1); n = int(DUR * SR); vo = np.zeros(n); v = voice.load(path)[:n]; vo[:len(v)] = v
    words = sum(len(s[0].split()) for s in SCRIPT)
    rng = np.random.default_rng(2920)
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
    def bubbles(d, lvl=0.012):      # soft water blips for the scenes inside the blink
        out = np.zeros(int(d * SR)); t0 = 0.1
        while t0 < d - 0.3:
            m = int(0.07 * SR); t = np.arange(m) / SR; f = rng.uniform(500, 1400); c = np.sin(2 * np.pi * np.cumsum(f * (1 + 6 * t)) / SR) * np.sin(np.pi * t / 0.07) ** 2
            i = int(t0 * SR); out[i:i + m] += c[: len(out) - i]; t0 += rng.uniform(0.12, 0.5)
        return out * lvl
    def blip(lvl=0.03):             # a soft "blink": a quick falling tone
        t = np.arange(int(0.07 * SR)) / SR; return np.sin(2 * np.pi * np.cumsum(900 * np.exp(-t * 22)) / SR) * np.sin(np.pi * t / 0.07) ** 2 * lvl
    def breath(lvl=0.035):          # one slow sleeping breath: soft filtered air in, then out
        x = np.concatenate([bp(noise(1.3), 300, 1100) * env(1.3, 0.6, 0.6), np.zeros(int(0.3 * SR)), lp(noise(1.6), 500) * env(1.6, 0.4, 1.1) * 0.8]); return x * lvl
    # beds: a night-time pad; a soft clock for the one night; the day on the wall; a pulse while the year fills in; the lifetime; a lift on the answer; the newborn; morning
    CUT = [0.0, L[2], L[5], L[8], L[12], L[14], L[16], L[18], DUR]
    CH = [["A2", "E3", "C4", "B4"], ["F2", "C3", "A3", "E4"], ["D2", "A2", "F3", "C4"], ["G2", "D3", "B3", "F#4"], ["A2", "E3", "B3", "D4"], ["C2", "G2", "C3", "E3", "G3", "D4"], ["F2", "C3", "A3", "E4", "G4"], ["C2", "G2", "C3", "E3", "G3", "D4"]]
    for k in range(8): place(bed, pad(CH[k], CUT[k + 1] - CUT[k] + 0.4, 0.4, 2.2 if k == 7 else 0.6, 0.033), max(0, CUT[k] - 0.2))
    place(bed, shimmer(L[2] - 0.6, 0.009, ("E5", "B5", "E6")), 0.2); place(bed, shimmer(L[16] - L[14], 0.011), L[14] + 0.3); place(bed, shimmer(DUR - L[18] - 0.5, 0.010, ("C5", "E5", "G5")), L[18])
    for tb in np.arange(0.5, L[5] - 3.0, 3.6): place(bed, breath(0.03), tb, pan=-0.15)                                                                 # the sleeper breathing
    for tb in np.arange(L[16] + 0.3, L[18] - 3.0, 3.6): place(bed, breath(0.024), tb, pan=-0.15)
    for k in range(int((L[5] - L[2]) / 0.5)): place(bed, tickfx(880 if k % 2 else 1320, 0.010), L[2] + k * 0.5, pan=(-0.3 if k % 2 else 0.3))       # the bedside clock
    for k in range(int((L[11] - L[9] - 0.6) / 0.11)): place(bed, pop(520 + 5 * k, 0.012), L[9] + 0.4 + k * 0.11, pan=rng.uniform(-0.5, 0.5))         # the year's hours filling in
    for k in range(27): place(bed, pop(880 - 12 * k, 0.014), L[14] + 0.2 + k * 0.048, pan=rng.uniform(-0.4, 0.4))                                    # the years going dark
    place(bed, birds(DUR - L[18] - 1.2, 0.008), L[18] + 0.6)                                                                                          # morning
    # effects: a whoosh on each cut, a tick as each number lands, a riser, hit and chime on the answer
    for k in (2, 5, 8, 12, 14, 16, 18): place(fx, whoosh(0.5, 0.075), L[k] - 0.3)
    for k in (3, 4, 6, 7, 10, 11, 13, 15, 17, 19): place(fx, tickfx(1568 if k not in (10, 13) else 2093, 0.05), L[k] + 0.45)
    place(fx, riser(1.0, 0.045), L[14] - 0.8); place(fx, hit(0.24), L[14] + 0.25); place(fx, chime(("C5", "G5", "C6"), 0.08), L[14] + 0.3)
    place(fx, chime(("G5", "C6", "E6"), 0.05), L[19] + 1.4)
    place(fx, riser(1.0, 0.03), L[20] - 1.0); place(fx, chime(("C5", "E5", "G5"), 0.05), L[20] + 0.1)
    e = np.sqrt(lp(vo ** 2, 6, 1).clip(0)); duck = 1 - 0.6 * np.clip(e / 0.05, 0, 1)
    fade = np.ones(n); fade[-int(0.7 * SR):] = np.linspace(1, 0, int(0.7 * SR))
    m = np.tanh(((bed + fx * 0.9) * duck[:, None] + vo[:, None] * 0.9) * fade[:, None] * 1.05); m = m / np.max(np.abs(m)) * 0.85
    with wave.open(BASE + "/work/sleep.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
    caps = [[round(s - 0.05, 2), round(min(e + 0.25, (tm[k + 1][0] - 0.06) if k + 1 < len(tm) else e + 0.25), 2), SCRIPT[k][2]] for k, (s, e) in enumerate(tm) if SCRIPT[k][2]]
    p = BASE + "/sleep.html"
    if os.path.exists(p):
        s = open(p, encoding="utf-8").read()
        for tag, val in (("L", json.dumps(L)), ("CAPS", json.dumps(caps, ensure_ascii=False)), ("DUR", str(DUR))):
            s, k = re.subn(r"/\*%s\*/.*?/\*END\*/" % tag, lambda _: "/*%s*/%s/*END*/" % (tag, val), s, flags=re.S); assert k == 1, tag
        open(p, "w", encoding="utf-8").write(s)
    json.dump(dict(L=L, DUR=DUR, times=tm, caps=caps, engine=voice.engines_used()), open(BASE + "/work/sleep-times.json", "w"))
    ok = 45 <= DUR <= 60 and all(e <= tm[k + 1][0] for k, (s, e) in enumerate(tm[:-1]))
    print("all lines fit" if ok else "CHECK LENGTH/OVERLAP", "| DUR", DUR, "| words", words, "| voice", "+".join(voice.engines_used()), "\nL =", L)
