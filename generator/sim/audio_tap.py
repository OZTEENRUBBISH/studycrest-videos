"""Narration + soundtrack for "A tap drips once a second. How much water is that in a year?"  Writes work/tap.wav,
and writes the line times, captions and length into tap.html (between /*L*/, /*CAPS*/, /*DUR*/ markers).
The narration is built with ../voice.py (speak_lines): each line is (spoken text, role, caption html, pause before it).
Numbers (checked in ../../queue/sims/sims.json): the U.S. Geological Survey's Water Science School drip calculator uses 1/4 mL as the volume
of a faucet drip, so "One liter: 4,000 drips". One drip a second: 86,400 drips a day / 4,000 = 21.6 L a day (2.4 nine-litre buckets);
x 365 = 31,536,000 drips = 7,884 L a year = 7.884 m3 = 7.884 tonnes (a cube 1.99 m wide). Unitywater's water usage table gives a full bath
as 140 L, so 7,884 / 140 = 56.3 full baths a year, more than one a week (52)."""
import os, sys, re, json, wave, math, numpy as np
from scipy import signal
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(BASE))
DRIP = 0.25; PERL = 1000 / DRIP; DAY = 24 * 3600; DAYL = DAY / PERL; YEARDRIPS = DAY * 365; YEARL = YEARDRIPS / PERL; BATH = 140; BATHS = YEARL / BATH
assert PERL == 4000 and DAY == 86400 and DAYL == 21.6 and 2 < DAYL / 9 < 2.5 and YEARDRIPS == 31536000 and YEARL == 7884 and abs((YEARL / 1000) ** (1 / 3) - 1.99) < 0.01 and 56 < BATHS < 56.5 and BATHS > 52
SCRIPT = [
 ("Your tap drips once every second.", "hook", "", 0.0),
 ("How much water is that in a year?", "hook", "", 0.0),
 ("One bucket? Ten buckets? Take a guess!", "hook", "", 0.0),
 ("Start with a single drip.", "explain", "Start with<br><em>a single drip</em>.", 0.5),
 ("It's about a quarter of a millilitre.", "explain", "It's about <em>a quarter<br>of a millilitre</em>.", 0.0),
 ("So four thousand drips make one litre.", "explain", "So <em>four thousand drips</em><br>make one litre.", 0.2),
 ("Sounds like nothing, doesn't it?", "explain", "Sounds like nothing,<br><em>doesn't it?</em>", 0.2),
 ("Now count the seconds in one day.", "explain", "Now count the seconds<br>in <em>one day</em>.", 0.5),
 ("Eighty-six thousand four hundred drips.", "explain", "<em>Eighty-six thousand<br>four hundred</em> drips.", 0.0),
 ("That's over twenty-one litres a day.", "explain", "That's over<br><em>twenty-one litres</em> a day.", 0.2),
 ("More than two full buckets.", "explain", "More than<br><em>two full buckets</em>.", 0.2),
 ("Now leave it dripping all year.", "explain", "Now leave it dripping<br><em>all year</em>.", 0.6),
 ("Over thirty-one million drips.", "explain", "Over <em>thirty-one<br>million</em> drips.", 0.0),
 ("Nearly eight thousand litres!", "reveal", "Nearly <em>eight<br>thousand litres</em>!", 0.5),
 ("That's almost eight tonnes of water.", "explain", "That's almost<br><em>eight tonnes</em> of water.", 0.3),
 ("So how many bathtubs is that?", "explain", "So how many<br><em>bathtubs</em> is that?", 0.6),
 ("A full bath holds one hundred and forty litres.", "explain", "A full bath holds<br><em>one hundred and forty litres</em>.", 0.0),
 ("That's fifty-six full baths.", "explain", "That's <em>fifty-six</em><br>full baths.", 0.3),
 ("More than one bath every week.", "explain", "More than <em>one bath</em><br>every week.", 0.4),
 ("All from one slow, quiet drip.", "explain", "All from one slow,<br><em>quiet drip</em>.", 0.4),
 ("One tiny drip. Fifty-six baths a year.", "explain", "One tiny drip.<br><em>Fifty-six baths a year</em>.", 0.6),
 ("Follow for more.", "offer", "", 0.6)]
if __name__ == "__main__":
    import voice
    from soundlib import SR, place, N, whoosh, hit, chime, tickfx
    os.makedirs(BASE + "/work", exist_ok=True); lines = [(s[0], s[1]) for s in SCRIPT]
    _, tm = voice.speak_lines(lines, out=BASE + "/work/tap-voice.wav", lead=0.35)            # pass 1: natural layout
    at = []; shift = 0.0
    for (s, e), sc in zip(tm, SCRIPT): shift += sc[3]; at.append(round(s + shift, 3))              # pass 2: extra heart at each scene change
    path, tm = voice.speak_lines(lines, out=BASE + "/work/tap-voice.wav", at=at, lead=0.35)
    L = [t[0] for t in tm]; DUR = round(tm[-1][1] + 2.3, 1); n = int(DUR * SR); vo = np.zeros(n); v = voice.load(path)[:n]; vo[:len(v)] = v
    words = sum(len(s[0].split()) for s in SCRIPT)
    rng = np.random.default_rng(77)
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
    # beds: running tap water in the bathroom scenes, garden birds outside, a pad under each step, a soft pulse while the sums are done
    def plink(lvl=0.03):            # one drip landing in the basin
        t = np.arange(int(0.16 * SR)) / SR; return np.sin(2 * np.pi * np.cumsum(1500 + 1400 * np.exp(-t * 55)) / SR) * np.exp(-t * 30) * lvl
    k = 0
    while 0.2 + k < L[11] - 0.4: place(fx, plink(0.03 if k % 2 else 0.036), 0.2 + k, pan=0.15); k += 1          # the tap: one drip a second, in every bathroom scene
    k = 0
    while L[19] + k < L[20] - 0.3: place(fx, plink(0.03), L[19] + 0.2 + k, pan=0.15); k += 1
    place(bed, birds(L[19] - L[11], 0.006), L[11]); place(bed, birds(DUR - L[20] - 0.3, 0.006), L[20])
    place(bed, pad(["C3", "G3", "E4"], L[3] + 0.3, 0.4, 0.6, 0.032), 0.0)
    place(bed, pad(["A2", "E3", "C4", "G4"], L[7] - L[3] + 0.4, 0.4, 0.6, 0.03), L[3] - 0.2)
    place(bed, pad(["F2", "C3", "A3", "E4"], L[11] - L[7] + 0.4, 0.4, 0.5, 0.032), L[7] - 0.2)
    place(bed, pad(["G2", "D3", "B3", "F#4"], L[15] - L[11] + 0.4, 0.4, 0.5, 0.032), L[11] - 0.2)
    for k in range(int((L[13] - L[8]) / 0.5)): place(bed, tickfx(880 if k % 4 else 1320, 0.006), L[8] + k * 0.5, pan=(-0.3 if k % 2 else 0.3))
    place(bed, pad(["D2", "A2", "D3", "F3", "A3", "E4"], L[20] - L[15] + 0.4, 0.5, 1.2, 0.034), L[15] - 0.2)
    place(bed, pad(["C2", "G2", "C3", "E3", "G3", "D4"], DUR - L[20] + 0.2, 0.5, 2.2, 0.034), L[20] - 0.2); place(bed, shimmer(DUR - L[20] - 0.5, 0.012), L[20])
    # effects: a whoosh on each cut, a tick as each number lands, a pop as each row of baths fills, a riser, hit and chime on the answer
    for k in (3, 7, 11, 15, 19, 20, 21): place(fx, whoosh(0.5, 0.075), L[k] - 0.3)
    for k in (4, 5, 8, 9, 10, 12, 14, 16, 18): place(fx, tickfx(1568 if k != 9 else 2093, 0.05), L[k] + 0.6)
    for q in range(7): place(fx, pop(600 + q * 60, 0.04), L[16] + 0.6 + q * (L[18] - L[16] - 1.0) / 7)
    place(fx, riser(1.0, 0.045), L[13] - 0.8); place(fx, hit(0.24), L[13] + 0.2); place(fx, chime(("C5", "G5", "C6"), 0.08), L[13] + 0.25)
    place(fx, hit(0.12), L[17] + 0.3); place(fx, chime(("D5", "A5", "D6"), 0.06), L[17] + 0.35)
    place(fx, riser(1.0, 0.03), L[21] - 1.0); place(fx, chime(("C5", "E5", "G5"), 0.05), L[21] + 0.1)
    e = np.sqrt(lp(vo ** 2, 6, 1).clip(0)); duck = 1 - 0.6 * np.clip(e / 0.05, 0, 1)
    fade = np.ones(n); fade[-int(0.7 * SR):] = np.linspace(1, 0, int(0.7 * SR))
    m = np.tanh(((bed + fx * 0.9) * duck[:, None] + vo[:, None] * 0.9) * fade[:, None] * 1.05); m = m / np.max(np.abs(m)) * 0.85
    with wave.open(BASE + "/work/tap.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
    caps = [[round(s - 0.05, 2), round(min(e + 0.25, (tm[k + 1][0] - 0.06) if k + 1 < len(tm) else e + 0.25), 2), SCRIPT[k][2]] for k, (s, e) in enumerate(tm) if SCRIPT[k][2]]
    p = BASE + "/tap.html"
    if os.path.exists(p):
        s = open(p, encoding="utf-8").read()
        for tag, val in (("L", json.dumps(L)), ("CAPS", json.dumps(caps, ensure_ascii=False)), ("DUR", str(DUR))):
            s, k = re.subn(r"/\*%s\*/.*?/\*END\*/" % tag, lambda _: "/*%s*/%s/*END*/" % (tag, val), s, flags=re.S); assert k == 1, tag
        open(p, "w", encoding="utf-8").write(s)
    json.dump(dict(L=L, DUR=DUR, times=tm, caps=caps, engine=voice.engines_used()), open(BASE + "/work/tap-times.json", "w"))
    ok = 45 <= DUR <= 60 and all(e <= tm[k + 1][0] for k, (s, e) in enumerate(tm[:-1]))
    print("all lines fit" if ok else "CHECK LENGTH/OVERLAP", "| DUR", DUR, "| words", words, "| voice", "+".join(voice.engines_used()), "\nL =", L)
