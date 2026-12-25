"""Narration + soundtrack for "All the gold ever mined, melted into one cube. How big is it?"  Writes work/gold.wav,
and writes the line times, captions and length into gold.html (between /*L*/, /*CAPS*/, /*DUR*/ markers).
The narration is built with ../voice.py (speak_lines): each line is (spoken text, role, caption html, pause before it).
Numbers (checked in ../../queue/sims/sims.json): the World Gold Council (page dated 3 Nov 2026) says around 222,600 tonnes of gold has been mined
throughout history, around two-thirds of it since 1950, and that the cube of it "would only measure around 22.6 metres on each side".
Gold's density is 19.3 tonnes per cubic metre. 222,600 / 19.3 = 11,534 m3; the cube root is 22.59 m. A tennis court is 23.77 m long.
The twist: more than 99 percent of Earth's gold is in the core (Bernard Wood, Macquarie University, reported by Discover), enough to
coat the surface about half a metre deep (Discover: 1.5 feet; Live Science: 0.5 m)."""
import os, sys, re, json, wave, math, numpy as np
from scipy import signal
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(BASE))
TONNES = 222_600; RHO = 19.3; VOL = TONNES / RHO; SIDE = VOL ** (1 / 3); COURT = 23.77
assert 11533 < VOL < 11534 and 22.58 < SIDE < 22.60 and SIDE < 23 and SIDE < COURT and abs(22.6 ** 3 * RHO - TONNES) / TONNES < 0.01 and 11000 < VOL < 12000
SCRIPT = [
 ("Take all the gold ever dug up.", "hook", "", 0.0),
 ("Melt it down into one solid cube.", "hook", "", 0.0),
 ("How big is that cube? Take a guess!", "hook", "", 0.0),
 ("Start with how much gold there is.", "explain", "Start with <em>how much<br>gold</em> there is.", 0.5),
 ("Around two hundred and twenty-two thousand tonnes.", "explain", "Around <em>two hundred and<br>twenty-two thousand tonnes</em>.", 0.0),
 ("That's every ring, coin and bar on Earth.", "explain", "That's every <em>ring, coin<br>and bar</em> on Earth.", 0.2),
 ("And most of it was mined after nineteen fifty.", "explain", "And most of it was mined<br>after <em>nineteen fifty</em>.", 0.2),
 ("Gold is incredibly heavy.", "explain", "Gold is<br><em>incredibly heavy</em>.", 0.7),
 ("One cubic metre weighs over nineteen tonnes.", "explain", "One cubic metre weighs<br><em>over nineteen tonnes</em>.", 0.0),
 ("So divide the tonnes by nineteen point three.", "explain", "So divide the tonnes by<br><em>nineteen point three</em>.", 0.3),
 ("You get about eleven and a half thousand cubic metres.", "explain", "About <em>eleven and a half<br>thousand</em> cubic metres.", 0.2),
 ("Now take the cube root.", "explain", "Now take<br><em>the cube root</em>.", 0.6),
 ("The cube is under twenty-three metres wide!", "reveal", "The cube is under<br><em>twenty-three metres</em> wide!", 0.5),
 ("A tennis court is longer than that.", "explain", "A <em>tennis court</em><br>is longer than that.", 0.4),
 ("The whole world's gold fits in one city square.", "explain", "The whole world's gold fits<br>in <em>one city square</em>.", 0.3),
 ("But here's the twist.", "explain", "But here's <em>the twist</em>.", 0.8),
 ("Most of Earth's gold was never mined.", "explain", "Most of Earth's gold<br>was <em>never mined</em>.", 0.0),
 ("Over ninety-nine percent sank into the core.", "explain", "Over <em>ninety-nine percent</em><br>sank into the core.", 0.2),
 ("Enough to coat the planet half a metre deep.", "explain", "Enough to coat the planet<br><em>half a metre deep</em>.", 0.3),
 ("All our gold is one cube. The rest stays buried.", "explain", "All our gold is <em>one cube</em>.<br>The rest stays buried.", 0.6),
 ("Follow for more.", "offer", "", 0.6)]
if __name__ == "__main__":
    import voice
    from soundlib import SR, place, N, whoosh, hit, chime, tickfx
    os.makedirs(BASE + "/work", exist_ok=True); lines = [(s[0], s[1]) for s in SCRIPT]
    _, tm = voice.speak_lines(lines, out=BASE + "/work/gold-voice.wav", lead=0.35)            # pass 1: natural layout
    at = []; shift = 0.0
    for (s, e), sc in zip(tm, SCRIPT): shift += sc[3]; at.append(round(s + shift, 3))              # pass 2: extra heart at each scene change
    path, tm = voice.speak_lines(lines, out=BASE + "/work/gold-voice.wav", at=at, lead=0.35)
    L = [t[0] for t in tm]; DUR = round(tm[-1][1] + 2.3, 1); n = int(DUR * SR); vo = np.zeros(n); v = voice.load(path)[:n]; vo[:len(v)] = v
    words = sum(len(s[0].split()) for s in SCRIPT)
    rng = np.random.default_rng(79)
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
    def thunder(d=3.2, lvl=0.16):     # a crack, then a long low rumble
        m = int(d * SR); t = np.arange(m) / SR; x = lp(noise(d), 160, 2) * 6 * np.exp(-t * 1.1) * (1 + 0.5 * np.sin(2 * np.pi * 2.3 * t + 1)) + bp(noise(d), 900, 5000) * np.exp(-t * 26) * 0.9
        return x * np.minimum(1, t / 0.01) * lvl
    def rain(d, lvl=0.012): return bp(noise(d), 2500, 9000) * env(d, 0.6, 0.8) * lvl
    # beds: rain in the storm scenes, a pad under each step, a soft pulse while the sum is done
    place(bed, birds(L[3], 0.008), 0.0); place(bed, birds(L[15] - L[11], 0.008), L[11]); place(bed, birds(DUR - L[19] - 1.0, 0.007), L[19])
    place(bed, pad(["C3", "G3", "E4"], L[3] + 0.3, 0.4, 0.6, 0.032), 0.0)
    place(bed, pad(["A2", "E3", "C4", "G4"], L[7] - L[3] + 0.4, 0.4, 0.6, 0.03), L[3] - 0.2)
    place(bed, pad(["F2", "C3", "A3", "E4"], L[11] - L[7] + 0.4, 0.4, 0.5, 0.032), L[7] - 0.2)
    place(bed, pad(["G2", "D3", "B3", "F#4"], L[15] - L[11] + 0.4, 0.4, 0.5, 0.032), L[11] - 0.2)
    for k in range(int((L[11] - L[9]) / 0.4)): place(bed, tickfx(880 if k % 4 else 1320, 0.006), L[9] + k * 0.4, pan=(-0.3 if k % 2 else 0.3))
    place(bed, pad(["D2", "A2", "D3", "F3", "A3", "E4"], L[19] - L[15] + 0.4, 0.5, 1.2, 0.034), L[15] - 0.2)
    place(bed, pad(["C2", "G2", "C3", "E3", "G3", "D4"], DUR - L[19] + 0.2, 0.5, 2.2, 0.034), L[19] - 0.2); place(bed, shimmer(DUR - L[19] - 0.5, 0.012), L[19])
    # effects: thunder with each strike, a whoosh on each cut, a tick as each number lands, a riser, hit and chime on the answer
    def clink(lvl=0.05):      # a bright metal clink as gold lands
        t = np.arange(int(0.5 * SR)) / SR; return sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, d in ((2637, 9), (3951, 12), (5274, 16), (1760, 7))) * lvl
    for k, d in ((0, 0.5), (1, 1.2), (5, 0.4), (5, 0.9), (5, 1.4), (8, 0.3)): place(fx, clink(0.035), L[k] + d, pan=(-0.2 if k % 2 else 0.2))
    place(fx, hit(0.2), L[8] + 0.9); place(fx, hit(0.14), L[18] + 0.5)
    for k in (3, 7, 11, 15, 18, 19, 20): place(fx, whoosh(0.5, 0.075), L[k] - 0.3)
    for k in (4, 6, 9, 10, 17): place(fx, tickfx(1568 if k != 10 else 2093, 0.05), L[k] + 0.6)
    place(fx, riser(1.0, 0.045), L[12] - 0.8); place(fx, hit(0.24), L[12] + 0.2); place(fx, chime(("C5", "G5", "C6"), 0.08), L[12] + 0.25)
    place(fx, hit(0.12), L[13] + 1.3); place(fx, chime(("D5", "A5", "D6"), 0.06), L[13] + 1.35)
    place(fx, riser(1.0, 0.03), L[20] - 1.0); place(fx, chime(("C5", "E5", "G5"), 0.05), L[20] + 0.1)
    e = np.sqrt(lp(vo ** 2, 6, 1).clip(0)); duck = 1 - 0.6 * np.clip(e / 0.05, 0, 1)
    fade = np.ones(n); fade[-int(0.7 * SR):] = np.linspace(1, 0, int(0.7 * SR))
    m = np.tanh(((bed + fx * 0.9) * duck[:, None] + vo[:, None] * 0.9) * fade[:, None] * 1.05); m = m / np.max(np.abs(m)) * 0.85
    with wave.open(BASE + "/work/gold.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
    caps = [[round(s - 0.05, 2), round(min(e + 0.25, (tm[k + 1][0] - 0.06) if k + 1 < len(tm) else e + 0.25), 2), SCRIPT[k][2]] for k, (s, e) in enumerate(tm) if SCRIPT[k][2]]
    p = BASE + "/gold.html"
    if os.path.exists(p):
        s = open(p, encoding="utf-8").read()
        for tag, val in (("L", json.dumps(L)), ("CAPS", json.dumps(caps, ensure_ascii=False)), ("DUR", str(DUR))):
            s, k = re.subn(r"/\*%s\*/.*?/\*END\*/" % tag, lambda _: "/*%s*/%s/*END*/" % (tag, val), s, flags=re.S); assert k == 1, tag
        open(p, "w", encoding="utf-8").write(s)
    json.dump(dict(L=L, DUR=DUR, times=tm, caps=caps, engine=voice.engines_used()), open(BASE + "/work/gold-times.json", "w"))
    ok = 45 <= DUR <= 60 and all(e <= tm[k + 1][0] for k, (s, e) in enumerate(tm[:-1]))
    print("all lines fit" if ok else "CHECK LENGTH/OVERLAP", "| DUR", DUR, "| words", words, "| voice", "+".join(voice.engines_used()), "\nL =", L)
