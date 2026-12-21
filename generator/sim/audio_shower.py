"""Narration + soundtrack for "You take one shower a day. How much water is that in a year?"  Writes work/shower.wav,
and writes the line times, captions and length into shower.html (between /*L*/, /*CAPS*/, /*DUR*/ markers).
The narration is built with ../voice.py (speak_lines): each line is (spoken text, role, caption html, pause before it).
Numbers (checked in ../../queue/sims/sims.json): the Australian Government's water rating scheme (WELS, waterrating.gov.au,
"Compare the water efficiency of products") works its example with a 3-star shower that flows at 9 L/min, an old shower that flows at
15 L/min and a shower of 8 minutes a day. 9 x 8 = 72 L a shower; 72 x 365 = 26,280 L a year = 26.28 m3 = 26.28 tonnes (a cube 2.97 m wide);
a backyard pool 6 m x 3 m x 1.5 m holds 27,000 L, so a year of showers fills 97% of it; the old shower: 15 x 8 x 365 = 43,800 L;
the difference is 17,520 L a year for one person (WELS says 70 kL for a family: 4 x 17,520 = 70,080)."""
import os, sys, re, json, wave, math, numpy as np
from scipy import signal
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(BASE))
FLOW = 9; OLD = 15; MINS = 8; ONE = FLOW * MINS; YEAR = ONE * 365; OLDYEAR = OLD * MINS * 365; SAVED = OLDYEAR - YEAR; POOL = 6 * 3 * 1.5 * 1000
assert ONE == 72 and YEAR == 26280 and OLDYEAR == 43800 and SAVED == 17520 and POOL == 27000 and 0.97 < YEAR / POOL < 0.98 and 4 * SAVED == 70080 and 3.85 < 4 * YEAR / POOL < 3.95 and abs((YEAR / 1000) ** (1 / 3) - 2.97) < 0.01
SCRIPT = [
 ("You take one shower a day.", "hook", "", 0.0),
 ("How much water is that in a year?", "hook", "", 0.0),
 ("A few buckets? A swimming pool? Take a guess!", "hook", "", 0.0),
 ("Start with the shower head.", "explain", "Start with<br><em>the shower head</em>.", 0.5),
 ("An efficient one pours nine litres a minute.", "explain", "An efficient one pours<br><em>nine litres a minute</em>.", 0.0),
 ("That's a full bucket, every single minute.", "explain", "That's a <em>full bucket</em>,<br>every single minute.", 0.2),
 ("Doesn't sound like much, does it?", "explain", "Doesn't sound like much,<br><em>does it?</em>", 0.2),
 ("Now say you stay in for eight minutes.", "explain", "Now say you stay in<br>for <em>eight minutes</em>.", 0.5),
 ("Nine times eight. Seventy-two litres.", "explain", "<em>Nine</em> times <em>eight</em>.<br>Seventy-two litres.", 0.0),
 ("Now shower every day for a year.", "explain", "Now shower <em>every day</em><br>for a year.", 0.6),
 ("Seventy-two, times three hundred and sixty-five.", "explain", "<em>Seventy-two</em>, times <em>three<br>hundred and sixty-five</em>.", 0.0),
 ("Over twenty-six thousand litres!", "reveal", "Over <em>twenty-six<br>thousand litres</em>!", 0.5),
 ("That's twenty-six tonnes of water.", "explain", "That's <em>twenty-six tonnes</em><br>of water.", 0.3),
 ("That nearly fills a backyard pool.", "explain", "That nearly fills<br>a <em>backyard pool</em>.", 0.5),
 ("For a family of four, that is nearly four pools.", "explain", "For a family of four, that is<br><em>nearly four pools</em>.", 0.9),
 ("And here's the twist.", "explain", "And here's <em>the twist</em>.", 0.7),
 ("An old shower head pours fifteen litres a minute.", "explain", "An old shower head pours<br><em>fifteen litres a minute</em>.", 0.0),
 ("Same shower. Almost forty-four thousand litres.", "explain", "Same shower. Almost<br><em>forty-four thousand litres</em>.", 0.2),
 ("Swap it, and you save seventeen thousand litres.", "explain", "Swap it, and you save<br><em>seventeen thousand litres</em>.", 0.3),
 ("One shower a day. Nearly a pool a year.", "explain", "One shower a day.<br><em>Nearly a pool a year</em>.", 0.6),
 ("Follow for more.", "offer", "", 0.6)]
if __name__ == "__main__":
    import voice
    from soundlib import SR, place, N, whoosh, hit, chime, tickfx
    os.makedirs(BASE + "/work", exist_ok=True); lines = [(s[0], s[1]) for s in SCRIPT]
    _, tm = voice.speak_lines(lines, out=BASE + "/work/shower-voice.wav", lead=0.35)            # pass 1: natural layout
    at = []; shift = 0.0
    for (s, e), sc in zip(tm, SCRIPT): shift += sc[3]; at.append(round(s + shift, 3))              # pass 2: extra heart at each scene change
    path, tm = voice.speak_lines(lines, out=BASE + "/work/shower-voice.wav", at=at, lead=0.35)
    L = [t[0] for t in tm]; DUR = round(tm[-1][1] + 2.3, 1); n = int(DUR * SR); vo = np.zeros(n); v = voice.load(path)[:n]; vo[:len(v)] = v
    words = sum(len(s[0].split()) for s in SCRIPT)
    rng = np.random.default_rng(71)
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
    # beds: running shower water in the bathroom scenes, garden birds outside, a pad under each step, a soft pulse while the sums are done
    def spray(d, lvl): return (bp(noise(d), 1800, 9000) * 0.7 + lp(noise(d), 500) * 0.5) * env(d, 0.3, 0.5) * lvl
    place(bed, spray(L[9] + 0.1, 0.022), 0.0); place(bed, birds(L[15] - L[9], 0.006), L[9]); place(bed, spray(L[18] - L[15], 0.014), L[15]); place(bed, birds(DUR - L[19] - 0.3, 0.006), L[19])
    place(bed, pad(["C3", "G3", "E4"], L[3] + 0.3, 0.4, 0.6, 0.032), 0.0)
    place(bed, pad(["A2", "E3", "C4", "G4"], L[7] - L[3] + 0.4, 0.4, 0.6, 0.03), L[3] - 0.2)
    place(bed, pad(["F2", "C3", "A3", "E4"], L[9] - L[7] + 0.4, 0.4, 0.5, 0.032), L[7] - 0.2)
    place(bed, pad(["G2", "D3", "B3", "F#4"], L[15] - L[9] + 0.4, 0.4, 0.5, 0.032), L[9] - 0.2)
    for k in range(int((L[11] - L[4]) / 0.5)): place(bed, tickfx(880 if k % 4 else 1320, 0.006), L[4] + k * 0.5, pan=(-0.3 if k % 2 else 0.3))
    place(bed, pad(["D2", "A2", "D3", "F3", "A3", "E4"], L[19] - L[15] + 0.4, 0.5, 1.2, 0.034), L[15] - 0.2)
    place(bed, pad(["C2", "G2", "C3", "E3", "G3", "D4"], DUR - L[19] + 0.2, 0.5, 2.2, 0.034), L[19] - 0.2); place(bed, shimmer(DUR - L[19] - 0.5, 0.012), L[19])
    # effects: a whoosh on each cut, a tick as each number lands, a pop for each bucket, a riser, hit and chime on the answer
    for k in (3, 7, 9, 13, 15, 19, 20): place(fx, whoosh(0.5, 0.075), L[k] - 0.3)
    for k in (4, 8, 10, 12, 14, 16, 17): place(fx, tickfx(1568 if k != 8 else 2093, 0.05), L[k] + 0.6)
    for q in range(8): place(fx, pop(600 + q * 60, 0.04), L[7] + 0.5 + q * (L[9] - L[7] - 1.2) / 8)
    place(fx, riser(1.0, 0.045), L[11] - 0.8); place(fx, hit(0.24), L[11] + 0.2); place(fx, chime(("C5", "G5", "C6"), 0.08), L[11] + 0.25)
    place(fx, hit(0.12), L[17] + 0.3); place(fx, chime(("D5", "A5", "D6"), 0.06), L[18] + 1.2)
    place(fx, riser(1.0, 0.03), L[20] - 1.0); place(fx, chime(("C5", "E5", "G5"), 0.05), L[20] + 0.1)
    e = np.sqrt(lp(vo ** 2, 6, 1).clip(0)); duck = 1 - 0.6 * np.clip(e / 0.05, 0, 1)
    fade = np.ones(n); fade[-int(0.7 * SR):] = np.linspace(1, 0, int(0.7 * SR))
    m = np.tanh(((bed + fx * 0.9) * duck[:, None] + vo[:, None] * 0.9) * fade[:, None] * 1.05); m = m / np.max(np.abs(m)) * 0.85
    with wave.open(BASE + "/work/shower.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
    caps = [[round(s - 0.05, 2), round(min(e + 0.25, (tm[k + 1][0] - 0.06) if k + 1 < len(tm) else e + 0.25), 2), SCRIPT[k][2]] for k, (s, e) in enumerate(tm) if SCRIPT[k][2]]
    p = BASE + "/shower.html"
    if os.path.exists(p):
        s = open(p, encoding="utf-8").read()
        for tag, val in (("L", json.dumps(L)), ("CAPS", json.dumps(caps, ensure_ascii=False)), ("DUR", str(DUR))):
            s, k = re.subn(r"/\*%s\*/.*?/\*END\*/" % tag, lambda _: "/*%s*/%s/*END*/" % (tag, val), s, flags=re.S); assert k == 1, tag
        open(p, "w", encoding="utf-8").write(s)
    json.dump(dict(L=L, DUR=DUR, times=tm, caps=caps, engine=voice.engines_used()), open(BASE + "/work/shower-times.json", "w"))
    ok = 45 <= DUR <= 60 and all(e <= tm[k + 1][0] for k, (s, e) in enumerate(tm[:-1]))
    print("all lines fit" if ok else "CHECK LENGTH/OVERLAP", "| DUR", DUR, "| words", words, "| voice", "+".join(voice.engines_used()), "\nL =", L)
