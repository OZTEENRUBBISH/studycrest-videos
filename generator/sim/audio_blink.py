"""Narration + soundtrack for "How long are your eyes shut from blinking each day?"  Writes work/blink.wav,
and writes the line times, captions and length into blink.html (between /*L*/, /*CAPS*/, /*DUR*/ markers).
The narration is built with ../voice.py (speak_lines): each line is (spoken text, role, caption html, pause before it).
Numbers (checked in ../../queue/sims/sims.json): most adults blink about 14 to 17 times a minute (Cleveland Clinic), the film takes 15;
16 hours awake x 60 = 960 minutes; 15 x 960 = 14,400 blinks a day (Cleveland Clinic gives 13,440 to 16,320); each blink covers the pupil
and interrupts vision for 100 to 150 ms (Volkmann 1986, via Harvard BioNumbers 113196), the film takes the low end, a tenth of a second;
14,400 / 10 = 1,440 seconds = 24 minutes a day (36 minutes at 150 ms); 24 x 365 = 8,760 minutes = 146 hours = 6.08 days a year;
"we are seldom aware of this blackout" (Volkmann 1986)."""
import os, sys, re, json, wave, numpy as np
from scipy import signal
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(BASE))
BPM = 15; AWAKE_MIN = 16 * 60; BLINKS = BPM * AWAKE_MIN; DARK_S = BLINKS / 10; DARK_MIN = DARK_S / 60; YEAR_D = DARK_MIN * 365 / 60 / 24
assert AWAKE_MIN == 960 and BLINKS == 14400 and DARK_S == 1440 and DARK_MIN == 24 and 14 * 960 == 13440 and 17 * 960 == 16320
assert 24 * 365 == 8760 and 8760 / 60 == 146 and 6.0 < YEAR_D < 6.1 and BLINKS * 0.15 / 60 == 36
SCRIPT = [
 ("Each day, how long are your eyes closed?", "hook", "", 0.0),
 ("From blinking alone. Take a guess!", "hook", "", 0.0),
 ("First, count your blinks for one minute.", "explain", "First, count your blinks<br>for <em>one minute</em>.", 0.7),
 ("Most adults blink about fifteen times.", "explain", "Most adults blink<br>about <em>fifteen times</em>.", 0.3),
 ("Now, how many minutes are you awake?", "explain", "Now, how many <em>minutes</em><br>are you awake?", 0.7),
 ("Sixteen hours, times sixty minutes an hour.", "explain", "<em>Sixteen hours</em>, times<br><em>sixty minutes</em> an hour.", 0.2),
 ("That's nine hundred and sixty minutes.", "explain", "That's <em>nine hundred<br>and sixty</em> minutes.", 0.3),
 ("Multiply fifteen blinks by nine hundred and sixty.", "explain", "Multiply <em>fifteen blinks</em> by<br><em>nine hundred and sixty</em>.", 0.7),
 ("Over fourteen thousand blinks, every single day!", "explain", "Over <em>fourteen thousand</em> blinks,<br>every single day!", 0.3),
 ("Every blink cuts off your vision.", "explain", "Every blink <em>cuts off</em><br>your vision.", 0.8),
 ("And that takes a tenth of a second.", "explain", "And that takes <em>a tenth<br>of a second</em>.", 0.2),
 ("So divide all those blinks by ten.", "explain", "So divide all those blinks<br>by <em>ten</em>.", 0.7),
 ("That's one thousand four hundred and forty seconds.", "explain", "That's <em>one thousand four hundred<br>and forty</em> seconds.", 0.3),
 ("Twenty-four minutes in the dark, every day!", "reveal", "<em>Twenty-four minutes</em><br>in the dark, every day!", 0.6),
 ("Over a year, that's six whole days.", "explain", "Over a year, that's<br><em>six whole days</em>.", 0.8),
 ("So why do you never notice?", "explain", "So why do you<br><em>never notice</em>?", 0.8),
 ("Your brain quietly covers up each one.", "explain", "Your brain quietly<br><em>covers up</em> each one.", 0.2),
 ("You just blinked, and missed it again.", "explain", "You just blinked,<br>and <em>missed it</em> again.", 0.6),
 ("Follow for more.", "offer", "", 0.6)]
if __name__ == "__main__":
    import voice
    from soundlib import SR, place, N, whoosh, hit, chime, tickfx
    os.makedirs(BASE + "/work", exist_ok=True); lines = [(s[0], s[1]) for s in SCRIPT]
    _, tm = voice.speak_lines(lines, out=BASE + "/work/blink-voice.wav", lead=0.35)            # pass 1: natural layout
    at = []; shift = 0.0
    for (s, e), sc in zip(tm, SCRIPT): shift += sc[3]; at.append(round(s + shift, 3))              # pass 2: extra air at each scene change
    path, tm = voice.speak_lines(lines, out=BASE + "/work/blink-voice.wav", at=at, lead=0.35)
    L = [t[0] for t in tm]; DUR = round(tm[-1][1] + 2.3, 1); n = int(DUR * SR); vo = np.zeros(n); v = voice.load(path)[:n]; vo[:len(v)] = v
    words = sum(len(s[0].split()) for s in SCRIPT)
    rng = np.random.default_rng(55)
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
    # beds: a warm room pad; a ticking clock while the day is counted; a pulse while the tiles fill; a low hush in the slow blink; a lift on the answer; home again
    CUT = [0.0, L[2], L[4], L[7], L[9], L[11], L[13], L[14], L[15], DUR]
    CH = [["C3", "G3", "E4"], ["A2", "E3", "C4", "G4"], ["F2", "C3", "A3", "E4"], ["G2", "D3", "B3", "F#4"], ["D2", "A2", "F3", "C4"], ["A2", "E3", "B3", "D4"], ["C2", "G2", "C3", "E3", "G3", "D4"], ["D2", "A2", "F3", "C4", "E4"], ["C2", "G2", "C3", "E3", "G3", "D4"]]
    for k in range(9): place(bed, pad(CH[k], CUT[k + 1] - CUT[k] + 0.4, 0.4, 2.2 if k == 8 else 0.6, 0.033), max(0, CUT[k] - 0.2))
    place(bed, shimmer(L[14] - L[13], 0.011), L[13] + 0.3); place(bed, shimmer(DUR - L[15] - 0.5, 0.010, ("C5", "E5", "G5")), L[15])
    for k in range(int((L[7] - L[4]) / 0.5)): place(bed, tickfx(880 if k % 2 else 1320, 0.012), L[4] + k * 0.5, pan=(-0.3 if k % 2 else 0.3))        # the clock
    for k in range(int((L[9] - L[7] - 0.6) / 0.11)): place(bed, pop(520 + 6 * k, 0.012), L[7] + 0.4 + k * 0.11, pan=rng.uniform(-0.5, 0.5))          # tiles filling in
    for k in range(int((L[13] - L[11] - 0.6) / 0.14)): place(bed, pop(900 - 5 * k, 0.010), L[11] + 0.4 + k * 0.14, pan=rng.uniform(-0.5, 0.5))       # tiles going dark
    # effects: a whoosh on each cut, a tick as each number lands, a blip on each blink, a riser, hit and chime on the answer
    for k in (2, 4, 7, 9, 11, 13, 14, 15): place(fx, whoosh(0.5, 0.075), L[k] - 0.3)
    for k in (3, 6, 8, 10, 12, 14): place(fx, tickfx(1568 if k not in (8, 12) else 2093, 0.05), L[k] + 0.45)
    b0, b1 = L[2] + 0.3, L[4] - 0.6
    for k in range(15): place(fx, blip(0.035), b0 + (b1 - b0) * k / 14, pan=(-0.2 if k % 2 else 0.2))                                               # the fifteen blinks of one minute
    for tb in (1.25, L[1] + 0.9, L[15] + 0.9, L[16] + 1.2, L[17] + 0.2): place(fx, blip(0.03), tb)
    place(fx, lp(noise(1.6), 300) * env(1.6, 0.5, 0.8) * 0.06, L[9] + 0.6)                                                                         # the slow blink: a soft hush as the lids close
    place(fx, riser(1.0, 0.045), L[13] - 0.8); place(fx, hit(0.24), L[13] + 0.25); place(fx, chime(("C5", "G5", "C6"), 0.08), L[13] + 0.3)
    place(fx, chime(("G5", "C6", "E6"), 0.05), L[14] + 1.2); place(fx, hit(0.18), L[17] + 0.2)
    place(fx, riser(1.0, 0.03), L[18] - 1.0); place(fx, chime(("C5", "E5", "G5"), 0.05), L[18] + 0.1)
    e = np.sqrt(lp(vo ** 2, 6, 1).clip(0)); duck = 1 - 0.6 * np.clip(e / 0.05, 0, 1)
    fade = np.ones(n); fade[-int(0.7 * SR):] = np.linspace(1, 0, int(0.7 * SR))
    m = np.tanh(((bed + fx * 0.9) * duck[:, None] + vo[:, None] * 0.9) * fade[:, None] * 1.05); m = m / np.max(np.abs(m)) * 0.85
    with wave.open(BASE + "/work/blink.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
    caps = [[round(s - 0.05, 2), round(min(e + 0.25, (tm[k + 1][0] - 0.06) if k + 1 < len(tm) else e + 0.25), 2), SCRIPT[k][2]] for k, (s, e) in enumerate(tm) if SCRIPT[k][2]]
    p = BASE + "/blink.html"
    if os.path.exists(p):
        s = open(p, encoding="utf-8").read()
        for tag, val in (("L", json.dumps(L)), ("CAPS", json.dumps(caps, ensure_ascii=False)), ("DUR", str(DUR))):
            s, k = re.subn(r"/\*%s\*/.*?/\*END\*/" % tag, lambda _: "/*%s*/%s/*END*/" % (tag, val), s, flags=re.S); assert k == 1, tag
        open(p, "w", encoding="utf-8").write(s)
    json.dump(dict(L=L, DUR=DUR, times=tm, caps=caps, engine=voice.engines_used()), open(BASE + "/work/blink-times.json", "w"))
    ok = 45 <= DUR <= 60 and all(e <= tm[k + 1][0] for k, (s, e) in enumerate(tm[:-1]))
    print("all lines fit" if ok else "CHECK LENGTH/OVERLAP", "| DUR", DUR, "| words", words, "| voice", "+".join(voice.engines_used()), "\nL =", L)
