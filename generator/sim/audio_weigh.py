"""Narration + soundtrack for "How much would you weigh on the Moon, Mars and Jupiter?"  Writes work/weigh.wav,
and writes the line times, captions and length into weigh.html (between /*L*/, /*CAPS*/, /*DUR*/ markers).
The narration is built with ../voice.py (speak_lines): each line is (spoken text, role, caption html, pause before it).
Numbers (checked in ../../queue/sims/sims.json): NASA Planetary Fact Sheet, ratio to Earth, row "Gravity": Moon 0.166, Mars 0.377, Jupiter 2.36
(Jupiter's is the effective pull at the one-bar level on the equator, 23.12 against Earth's 9.78 m/s2, spin included). A bathroom scale shows
kilograms for the force on it, so a 60 kg person reads 60 x 0.166 = 9.96 ("about ten"), 60 x 0.377 = 22.62 ("about twenty-three") and
60 x 2.36 = 141.6 ("about one hundred and forty-two") kilograms. The mass is 60 kg everywhere."""
import os, sys, re, json, wave, math, numpy as np
from scipy import signal
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(BASE))
M = 60; G = dict(moon=0.166, mars=0.377, jup=2.36); RD = {k: M * v for k, v in G.items()}
assert abs(RD["moon"] - 9.96) < 1e-9 and round(RD["moon"]) == 10 and abs(RD["mars"] - 22.62) < 1e-9 and round(RD["mars"]) == 23 and abs(RD["jup"] - 141.6) < 1e-9 and round(RD["jup"]) == 142
assert abs(G["moon"] - 1 / 6) < 0.002 and 1 / 3 < G["mars"] < 0.4 and abs(23.12 / 9.78 - G["jup"]) < 0.005
SCRIPT = [
 ("You weigh sixty kilograms on Earth.", "hook", "", 0.0),
 ("What would the scale say on the Moon?", "hook", "", 0.0),
 ("On Mars? Or on giant Jupiter?", "hook", "", 0.0),
 ("A bathroom scale doesn't really measure you.", "explain", "A bathroom scale doesn't<br>really <em>measure you</em>.", 0.45),
 ("It measures how hard gravity pulls you down.", "explain", "It measures how hard<br><em>gravity pulls you down</em>.", 0.0),
 ("Compare each world's gravity with Earth's.", "explain", "Compare each world's<br>gravity <em>with Earth's</em>.", 0.0),
 ("The Moon pulls about one sixth as hard.", "explain", "The Moon pulls about<br><em>one sixth</em> as hard.", 0.55),
 ("Sixty times zero point one six six.", "explain", "<em>60 × 0.166</em>", 0.0),
 ("The scale says about ten kilograms!", "explain", "The scale says about<br><em>10 kilograms</em>!", 0.1),
 ("Mars pulls a bit more than a third.", "explain", "Mars pulls a bit more<br>than <em>a third</em>.", 0.55),
 ("Sixty times zero point three seven seven.", "explain", "<em>60 × 0.377</em>", 0.0),
 ("That's about twenty-three kilograms.", "explain", "That's about<br><em>23 kilograms</em>.", 0.1),
 ("Now Jupiter, at the top of the clouds.", "explain", "Now <em>Jupiter</em>, at the top<br>of the clouds.", 0.55),
 ("It pulls two point three six times harder.", "explain", "It pulls <em>2.36 times</em><br>harder.", 0.0),
 ("Sixty times two point three six is...", "explain", "<em>60 × 2.36</em> is...", 0.0),
 ("About one hundred and forty-two kilograms!", "reveal", "About<br><em>142 kilograms</em>!", 0.45),
 ("You would struggle just to stand up.", "explain", "You would struggle<br>just to <em>stand up</em>.", 0.3),
 ("But you haven't gained a single gram.", "explain", "But you haven't gained<br><em>a single gram</em>.", 0.55),
 ("Your mass is the same on every world.", "explain", "Your <em>mass</em> is the same<br>on every world.", 0.0),
 ("Only the pull on it changes.", "explain", "Only <em>the pull on it</em><br>changes.", 0.1),
 ("Follow for more.", "offer", "", 0.6)]
if __name__ == "__main__":
    import voice
    from soundlib import SR, place, N, whoosh, hit, chime, tickfx
    os.makedirs(BASE + "/work", exist_ok=True); lines = [(s[0], s[1]) for s in SCRIPT]
    _, tm = voice.speak_lines(lines, out=BASE + "/work/weigh-voice.wav", lead=0.35)            # pass 1: natural layout
    at = []; shift = 0.0
    for (s, e), sc in zip(tm, SCRIPT): shift += sc[3]; at.append(round(s + shift, 3))              # pass 2: extra speed at each scene change
    path, tm = voice.speak_lines(lines, out=BASE + "/work/weigh-voice.wav", at=at, lead=0.35)
    L = [t[0] for t in tm]; DUR = round(tm[-1][1] + 2.3, 1); n = int(DUR * SR); vo = np.zeros(n); v = voice.load(path)[:n]; vo[:len(v)] = v
    words = sum(len(s[0].split()) for s in SCRIPT)
    rng = np.random.default_rng(36)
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
    # beds: a warm pad at home; a thin high pad on the Moon; a dusty wind on Mars; a low heavy pad and wind on Jupiter; a lift for the ending
    place(bed, pad(["C3", "G3", "E4"], L[3] + 0.3, 0.4, 0.6, 0.032), 0.0); place(bed, birds(L[3], 0.003), 0.0)
    place(bed, pad(["A2", "E3", "C4", "G4"], L[6] - L[3] + 0.4, 0.4, 0.6, 0.03), L[3] - 0.2)
    place(bed, pad(["G3", "D4", "B4"], L[9] - L[6] + 0.4, 0.5, 0.6, 0.026), L[6] - 0.2); place(bed, shimmer(L[9] - L[6], 0.012, ("G5", "D6", "B5")), L[6])
    place(bed, pad(["E2", "B2", "G3", "D4"], L[12] - L[9] + 0.4, 0.4, 0.6, 0.03), L[9] - 0.2); place(bed, wind(L[12] - L[9], 0.03, 700), L[9])
    place(bed, pad(["D2", "A2", "F3", "C4"], L[17] - L[12] + 0.4, 0.4, 0.6, 0.04), L[12] - 0.2); place(bed, wind(L[17] - L[12], 0.045, 320), L[12])
    place(bed, pad(["C2", "G2", "C3", "E3", "G3", "D4"], DUR - L[17] + 0.2, 0.5, 2.2, 0.036), L[17] - 0.2); place(bed, shimmer(DUR - L[17] - 0.5, 0.012, ("C5", "E5", "G5")), L[17])
    # effects: a whoosh on each cut, a tick as each sum lands, a chime on each reading, a riser, thump and hit on the big one
    for k in (3, 6, 9, 12, 17): place(fx, whoosh(0.5, 0.075), L[k] - 0.3)
    for k in (4, 5, 7, 10, 13, 14): place(fx, tickfx(1568, 0.05), L[k] + 0.5)
    place(fx, pop(900), L[8] + 0.2); place(fx, chime(("D5", "A5", "D6"), 0.06), L[8] + 0.9)
    place(fx, pop(700), L[11] + 0.2); place(fx, chime(("E5", "B5", "E6"), 0.06), L[11] + 0.9)
    place(fx, riser(1.5, 0.045), L[15] - 1.3); place(fx, thump(0.22), L[15] + 0.15); place(fx, hit(0.24), L[15] + 0.25); place(fx, chime(("C5", "G5", "C6"), 0.08), L[15] + 0.3)
    place(fx, thump(0.12), L[16] + 0.9)
    place(fx, chime(("G5", "C6", "E6"), 0.06), L[18] + 1.2)
    place(fx, riser(1.0, 0.03), L[20] - 1.0); place(fx, chime(("C5", "E5", "G5"), 0.05), L[20] + 0.1)
    e = np.sqrt(lp(vo ** 2, 6, 1).clip(0)); duck = 1 - 0.6 * np.clip(e / 0.05, 0, 1)
    fade = np.ones(n); fade[-int(0.7 * SR):] = np.linspace(1, 0, int(0.7 * SR))
    m = np.tanh(((bed + fx * 0.9) * duck[:, None] + vo[:, None] * 0.9) * fade[:, None] * 1.05); m = m / np.max(np.abs(m)) * 0.85
    with wave.open(BASE + "/work/weigh.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
    caps = [[round(s - 0.05, 2), round(min(e + 0.25, (tm[k + 1][0] - 0.06) if k + 1 < len(tm) else e + 0.25), 2), SCRIPT[k][2]] for k, (s, e) in enumerate(tm) if SCRIPT[k][2]]
    p = BASE + "/weigh.html"
    if os.path.exists(p):
        s = open(p, encoding="utf-8").read()
        for tag, val in (("L", json.dumps(L)), ("CAPS", json.dumps(caps, ensure_ascii=False)), ("DUR", str(DUR))):
            s, k = re.subn(r"/\*%s\*/.*?/\*END\*/" % tag, lambda _: "/*%s*/%s/*END*/" % (tag, val), s, flags=re.S); assert k == 1, tag
        open(p, "w", encoding="utf-8").write(s)
    json.dump(dict(L=L, DUR=DUR, times=tm, caps=caps, engine=voice.engines_used()), open(BASE + "/work/weigh-times.json", "w"))
    ok = 45 <= DUR <= 60 and all(e <= tm[k + 1][0] for k, (s, e) in enumerate(tm[:-1]))
    print("all lines fit" if ok else "CHECK LENGTH/OVERLAP", "| DUR", DUR, "| words", words, "| voice", "+".join(voice.engines_used()), "\nL =", L)
