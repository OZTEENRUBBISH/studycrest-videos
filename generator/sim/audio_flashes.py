"""Narration + soundtrack for "How many lightning flashes happen during this video?"  Writes work/flashes.wav,
and writes the line times, captions and length into flashes.html (between /*L*/, /*CAPS*/, /*DUR*/ markers).
The narration is built with ../voice.py (speak_lines): each line is (spoken text, role, caption html, pause before it).
Numbers (checked in ../../queue/sims/sims.json): satellites counting lightning from orbit (NASA's Optical Transient Detector, launched April
1995) found "an average of 44 +/- 5 lightning flashes (intracloud and cloud-to-ground combined) occurring around the globe every second" and
"nearly 1.4 billion flashes" a year (Christian et al., NASA NTRS 20020051098). 44 x 60 = 2,640 a minute; x 1,440 minutes = 3,801,600 a day
(about 3.8 million); 44 x 31,557,600 s = 1.39 billion a year. Cloud-to-ground lightning is "only about 25% of all lightning activity"
(NASA Earthdata), so about three in four flashes stay in the clouds. Land:ocean ratio 10:1 (same NASA paper) = 10/11 = about nine in ten
over land. The old estimate, "100 flashes per second", was "derived in 1925 from world thunder-day records" (same paper).
44 x 25% = 11 ground flashes a second. The line "Since this video started? About two thousand flashes." must be spoken when 44 x t is between 1,900 and 2,200."""
import os, sys, re, json, wave, numpy as np
from scipy import signal
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(BASE))
RATE = 44; MIN = RATE * 60; DAY = MIN * 24 * 60; YEAR = RATE * 365.25 * 86400; CG = 0.25; LAND = 10 / 11
assert RATE * CG == 11 and MIN == 2640 and 24 * 60 == 1440 and DAY == 3801600 and round(DAY / 1e6, 1) == 3.8 and 1.35e9 < YEAR < 1.4e9 and 1 - CG == 0.75 and round(LAND, 1) == 0.9
SCRIPT = [
 ("How many times will lightning flash during this video?", "hook", "", 0.0),
 ("Ten times? Maybe one hundred?", "hook", "", 0.0),
 ("Let's work it out.", "explain", "Let's <em>work it out</em>.", 0.4),
 ("Satellites have counted lightning from orbit.", "explain", "Satellites have counted<br>lightning <em>from orbit</em>.", 0.7),
 ("The average? Forty-four flashes every second.", "explain", "The average? <em>Forty-four</em><br>flashes <em>every second</em>.", 0.3),
 ("The old guess was one hundred a second.", "explain", "The old guess was<br><em>one hundred</em> a second.", 0.4),
 ("That's all over the Earth, day and night.", "explain", "That's all over the Earth,<br><em>day and night</em>.", 0.3),
 ("For one minute, multiply by sixty.", "explain", "For <em>one minute</em>,<br>multiply by <em>sixty</em>.", 0.7),
 ("Two thousand six hundred and forty flashes.", "explain", "<em>Two thousand six hundred<br>and forty</em> flashes.", 0.3),
 ("A day has one thousand four hundred and forty minutes.", "explain", "A day has <em>one thousand four<br>hundred and forty</em> minutes.", 0.6),
 ("That makes about three point eight million a day!", "reveal", "That makes about <em>three point<br>eight million</em> a day!", 0.8),
 ("And in a year? Nearly one point four billion.", "explain", "And in a year? Nearly<br><em>one point four billion</em>.", 0.8),
 ("Here's the twist. Most never touch the ground.", "explain", "Here's the twist. Most<br><em>never touch the ground</em>.", 1.0),
 ("Three out of four stay inside the clouds.", "explain", "<em>Three out of four</em><br>stay inside the clouds.", 0.4),
 ("Only about eleven a second hit the ground.", "explain", "Only about <em>eleven a second</em><br>hit the ground.", 0.4),
 ("And nine out of ten are over land.", "explain", "And <em>nine out of ten</em><br>are <em>over land</em>.", 0.9),
 ("Since this video started? About two thousand flashes.", "explain", "Since this video started?<br>About <em>two thousand</em> flashes.", 1.0),
 ("The sky is never really quiet.", "explain", "The sky is <em>never<br>really quiet</em>.", 0.7),
 ("Follow for more.", "offer", "", 0.6)]
if __name__ == "__main__":
    import voice
    from soundlib import SR, place, N, whoosh, hit, chime, tickfx
    os.makedirs(BASE + "/work", exist_ok=True); lines = [(s[0], s[1]) for s in SCRIPT]
    _, tm = voice.speak_lines(lines, out=BASE + "/work/flashes-voice.wav", lead=0.35)            # pass 1: natural layout
    at = []; shift = 0.0
    for (s, e), sc in zip(tm, SCRIPT): shift += sc[3]; at.append(round(s + shift, 3))              # pass 2: extra air at each scene change
    path, tm = voice.speak_lines(lines, out=BASE + "/work/flashes-voice.wav", at=at, lead=0.35)
    L = [t[0] for t in tm]; DUR = round(tm[-1][1] + 2.3, 1); n = int(DUR * SR); vo = np.zeros(n); v = voice.load(path)[:n]; vo[:len(v)] = v
    nwords = sum(len(s[0].split()) for s in SCRIPT)
    rng = np.random.default_rng(100000)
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
    def snip(lvl=0.05):             # scissors: two quick metallic clicks
        m = int(0.05 * SR); t = np.arange(m) / SR; c = bp(rng.normal(0, 1, m), 2500, 9000) * np.exp(-t * 90); out = np.zeros(int(0.2 * SR)); out[:m] += c; out[int(0.09 * SR):int(0.09 * SR) + m] += c * 0.8; return out * lvl
    def rumble(d=2.6, lvl=0.05):    # distant thunder: low noise that rolls and dies away
        m = int(d * SR); t = np.arange(m) / SR; return lp(noise(d), 110, 2)[:m] * np.exp(-t * 1.6) * (1 + 0.5 * np.sin(2 * np.pi * 3.1 * t)) * np.minimum(1, t / 0.05) * lvl * 6
    def crackle(lvl=0.012):         # one far-off flash: a tiny dry tick
        m = int(0.03 * SR); t = np.arange(m) / SR; return bp(rng.normal(0, 1, m), 3000, 9000) * np.exp(-t * 160) * lvl
    # beds: the Earth at night, the satellite, the sum (a pulse that builds), the storm, the land, the answer
    CUT = [0.0, L[3], L[7], L[10], L[12], L[15], L[16], DUR]
    CH = [["A2", "E3", "C4"], ["F2", "C3", "A3", "E4"], ["D2", "A2", "F3", "C4"], ["G2", "D3", "B3", "F#4"], ["E2", "B2", "G3"], ["A2", "E3", "B3", "D4"], ["C2", "G2", "C3", "E3", "G3", "D4"]]
    for k in range(7): place(bed, pad(CH[k], CUT[k + 1] - CUT[k] + 0.4, 0.4, 2.2 if k == 6 else 0.6, 0.033), max(0, CUT[k] - 0.2))
    place(bed, shimmer(L[12] - L[10], 0.011), L[10] + 0.3); place(bed, shimmer(DUR - L[16] - 0.5, 0.010, ("C5", "E5", "G5")), L[16])
    tt = 0.1
    while tt < DUR - 1.5: place(bed, crackle(rng.uniform(0.006, 0.014)), tt, pan=rng.uniform(-0.8, 0.8)); tt += rng.exponential(1 / 14)      # the planet's flashes, far away
    for k in range(int((L[10] - L[7]) / 0.25)): place(bed, tickfx(880 if k % 2 else 1320, 0.008), L[7] + k * 0.25, pan=(-0.3 if k % 2 else 0.3))   # the sum counting up
    for tr in (0.5, L[12] + 0.5, L[12] + 2.2, L[13] + 0.6, L[14] + 0.5, L[17] + 0.4): place(fx, rumble(2.6, 0.05), tr, pan=rng.uniform(-0.4, 0.4))
    for k in (3, 7, 12, 15, 16, 18): place(fx, whoosh(0.5, 0.075), L[k] - 0.3)
    for k in (4, 5, 8, 9, 11, 13, 14, 15): place(fx, tickfx(1568 if k not in (11, 15) else 2093, 0.05), L[k] + 0.45)
    place(fx, riser(1.0, 0.045), L[10] - 0.8); place(fx, hit(0.24), L[10] + 0.25); place(fx, chime(("C5", "G5", "C6"), 0.08), L[10] + 0.3)
    place(fx, chime(("G5", "C6", "E6"), 0.05), L[11] + 1.6); place(fx, chime(("E5", "B5", "E6"), 0.06), L[16] + 2.2)
    place(fx, riser(1.0, 0.03), L[18] - 1.0); place(fx, chime(("C5", "E5", "G5"), 0.05), L[18] + 0.1)
    e = np.sqrt(lp(vo ** 2, 6, 1).clip(0)); duck = 1 - 0.6 * np.clip(e / 0.05, 0, 1)
    fade = np.ones(n); fade[-int(0.7 * SR):] = np.linspace(1, 0, int(0.7 * SR))
    m = np.tanh(((bed + fx * 0.9) * duck[:, None] + vo[:, None] * 0.9) * fade[:, None] * 1.05); m = m / np.max(np.abs(m)) * 0.85
    with wave.open(BASE + "/work/flashes.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
    caps = [[round(s - 0.05, 2), round(min(e + 0.25, (tm[k + 1][0] - 0.06) if k + 1 < len(tm) else e + 0.25), 2), SCRIPT[k][2]] for k, (s, e) in enumerate(tm) if SCRIPT[k][2]]
    p = BASE + "/flashes.html"
    if os.path.exists(p):
        s = open(p, encoding="utf-8").read()
        for tag, val in (("L", json.dumps(L)), ("CAPS", json.dumps(caps, ensure_ascii=False)), ("DUR", str(DUR))):
            s, k = re.subn(r"/\*%s\*/.*?/\*END\*/" % tag, lambda _: "/*%s*/%s/*END*/" % (tag, val), s, flags=re.S); assert k == 1, tag
        open(p, "w", encoding="utf-8").write(s)
    json.dump(dict(L=L, DUR=DUR, times=tm, caps=caps, engine=voice.engines_used()), open(BASE + "/work/flashes-times.json", "w"))
    assert 1900 <= 44 * (L[16] + 2.0) <= 2200, ("the two-thousand line is spoken at", L[16])
    ok = 45 <= DUR <= 60 and all(e <= tm[k + 1][0] for k, (s, e) in enumerate(tm[:-1]))
    print("all lines fit" if ok else "CHECK LENGTH/OVERLAP", "| DUR", DUR, "| words", nwords, "| voice", "+".join(voice.engines_used()), "\nL =", L)

