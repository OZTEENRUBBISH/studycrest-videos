"""Narration + soundtrack for "How many party balloons would it take to lift you?"  Writes work/balloons.wav,
and writes the line times, captions and length into balloons.html (between /*L*/, /*CAPS*/, /*DUR*/ markers).
The narration is built with ../voice.py (speak_lines): each line is (spoken text, role, caption html, pause before it).
Numbers (checked in ../../queue/sims/sims.json): air 1.18 g/L, helium 0.164 g/L, lift 1.02 g per litre (1 atm, 300 K);
an 11 inch (28 cm) latex balloon holds 0.5 cubic feet = 14.2 L and has a lift ability of 10 g (maker's chart); 60 kg = 60,000 g; 60,000 / 10 = 6,000."""
import os, sys, re, json, wave, numpy as np
from scipy import signal
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(BASE))
SCRIPT = [
 ("How many party balloons would it take to lift you?", "hook", "", 0.0),
 ("Go on, take a guess!", "hook", "", 0.0),
 ("Helium floats because it's lighter than air.", "explain", "Helium floats because<br>it's <em>lighter than air</em>.", 0.55),
 ("Each litre of air weighs about one point two grams.", "explain", "Each litre of air weighs<br>about <em>1.2 grams</em>.", 0.0),
 ("Helium weighs much less than that.", "explain", "Helium weighs<br><em>much less</em> than that.", 0.0),
 ("So each litre of helium lifts about one gram.", "explain", "So each litre of helium<br>lifts about <em>one gram</em>.", 0.0),
 ("A party balloon holds about fourteen litres.", "explain", "A party balloon holds<br>about <em>14 litres</em>.", 0.5),
 ("That's about fourteen grams of lift.", "explain", "That's about<br><em>14 grams</em> of lift.", 0.0),
 ("But the balloon has to carry its own skin.", "explain", "But the balloon has to<br>carry its <em>own skin</em>.", 0.0),
 ("So each one lifts only about ten grams.", "explain", "So each one lifts<br>only about <em>10 grams</em>.", 0.0),
 ("That's about two sheets of paper.", "explain", "That's about<br><em>two sheets of paper</em>.", 0.0),
 ("Let's say you weigh sixty kilograms.", "explain", "Let's say you weigh<br><em>60 kilograms</em>.", 0.6),
 ("That's sixty thousand grams, at ten grams each.", "explain", "That's <em>60,000 grams</em>,<br>at 10 grams each.", 0.0),
 ("You would need six thousand balloons!", "reveal", "You would need<br><em>6,000 balloons</em>!", 0.45),
 ("A bunch about six metres across.", "explain", "A bunch about<br><em>six metres</em> across.", 1.3),
 ("And that only just balances your weight.", "explain", "And that only just<br><em>balances</em> your weight.", 0.0),
 ("Add a few more, and up you go!", "explain", "Add a few more,<br>and <em>up you go</em>!", 0.3),
 ("But within a day, they start to sink.", "explain", "But within a day,<br>they <em>start to sink</em>.", 1.3),
 ("Helium lifts very little, because air is so light.", "explain", "Helium lifts very little,<br>because <em>air is so light</em>.", 0.9),
 ("Follow for more.", "offer", "", 0.6)]
if __name__ == "__main__":
    import voice
    from soundlib import SR, place, N, whoosh, hit, chime, tickfx
    os.makedirs(BASE + "/work", exist_ok=True); lines = [(s[0], s[1]) for s in SCRIPT]
    _, tm = voice.speak_lines(lines, out=BASE + "/work/balloons-voice.wav", lead=0.35)            # pass 1: natural layout
    at = []; shift = 0.0
    for (s, e), sc in zip(tm, SCRIPT): shift += sc[3]; at.append(round(s + shift, 3))              # pass 2: extra air at each scene change
    path, tm = voice.speak_lines(lines, out=BASE + "/work/balloons-voice.wav", at=at, lead=0.35)
    L = [t[0] for t in tm]; DUR = round(tm[-1][1] + 2.3, 1); n = int(DUR * SR); vo = np.zeros(n); v = voice.load(path)[:n]; vo[:len(v)] = v
    words = sum(len(s[0].split()) for s in SCRIPT)
    rng = np.random.default_rng(6000)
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
    def pop(f=700, lvl=0.035):      # a soft rubbery "boop" as balloons join the bunch
        t = np.arange(int(0.09 * SR)) / SR; return np.sin(2 * np.pi * np.cumsum(f * (1 + 0.5 * np.exp(-t * 60))) / SR) * np.exp(-t * 38) * lvl
    def riser(d=1.2, lvl=0.05): m = int(d * SR); t = np.arange(m) / SR; return (bp(noise(d), 1500, 7000) * 0.5 + np.sin(2 * np.pi * np.cumsum(np.linspace(200, 880, m)) / SR) * 0.4) * (t / d) ** 2.2 * lvl
    bed = np.zeros((n, 2)); fx = np.zeros((n, 2))
    # beds: a bright park pad with birds; a lift from the reveal on
    place(bed, pad(["C3", "G3", "E4"], L[2] + 0.3, 0.4, 0.6, 0.034), 0.0); place(bed, birds(DUR - 1.0), 0.0)
    place(bed, pad(["A2", "E3", "C4", "G4"], L[11] - L[2] + 0.4, 0.4, 0.6, 0.03), L[2] - 0.2)
    place(bed, pad(["F2", "C3", "A3", "E4"], L[13] - L[11] + 0.4, 0.4, 0.5, 0.032), L[11] - 0.2)
    for k in range(int((L[11] - L[3]) / 0.5)): place(bed, tickfx(880 if k % 4 else 1320, 0.008), L[3] + k * 0.5, pan=(-0.3 if k % 2 else 0.3))      # a soft pulse while the sum is worked out
    place(bed, pad(["C2", "G2", "C3", "E3", "G3", "D4"], DUR - L[13] + 0.2, 0.5, 2.2, 0.036), L[13] - 0.2); place(bed, shimmer(L[18] - L[13], 0.011), L[13] + 0.3); place(bed, shimmer(DUR - L[18] - 0.5, 0.012, ("C5", "E5", "G5")), L[18])
    # effects: a whoosh on each cut, ticks as each number lands, pops while the bunch grows, a riser and chime on the answer
    for k in (2, 6, 11, 13, 14, 15, 17, 18): place(fx, whoosh(0.5, 0.075), L[k] - 0.3)
    for k in (3, 4, 5, 6, 7, 9, 10, 11, 12): place(fx, tickfx(1568 if k not in (5, 9) else 2093, 0.05), L[k] + 0.3)
    g0, g1 = L[11] + 0.2, L[13] + 0.2; tt = g0; k = 0
    while tt < g1: u = (tt - g0) / (g1 - g0); place(fx, pop(520 + 500 * rng.random(), 0.02 + 0.02 * u), tt, pan=rng.uniform(-0.6, 0.6)); tt += 0.22 * (1 - u) + 0.035; k += 1
    place(fx, riser(1.0, 0.045), L[13] - 0.8); place(fx, hit(0.24), L[13] + 0.25); place(fx, chime(("C5", "G5", "C6"), 0.08), L[13] + 0.3)
    place(fx, tickfx(1175, 0.04), L[14] + 0.3); place(fx, riser(1.4, 0.04), L[16] + 0.2); place(fx, chime(("G5", "C6", "E6"), 0.06), L[16] + 1.5)
    place(fx, riser(1.0, 0.03), L[19] - 1.0); place(fx, chime(("C5", "E5", "G5"), 0.05), L[19] + 0.1)
    e = np.sqrt(lp(vo ** 2, 6, 1).clip(0)); duck = 1 - 0.6 * np.clip(e / 0.05, 0, 1)
    fade = np.ones(n); fade[-int(0.7 * SR):] = np.linspace(1, 0, int(0.7 * SR))
    m = np.tanh(((bed + fx * 0.9) * duck[:, None] + vo[:, None] * 0.9) * fade[:, None] * 1.05); m = m / np.max(np.abs(m)) * 0.85
    with wave.open(BASE + "/work/balloons.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
    caps = [[round(s - 0.05, 2), round(min(e + 0.25, (tm[k + 1][0] - 0.06) if k + 1 < len(tm) else e + 0.25), 2), SCRIPT[k][2]] for k, (s, e) in enumerate(tm) if SCRIPT[k][2]]
    p = BASE + "/balloons.html"
    if os.path.exists(p):
        s = open(p, encoding="utf-8").read()
        for tag, val in (("L", json.dumps(L)), ("CAPS", json.dumps(caps, ensure_ascii=False)), ("DUR", str(DUR))):
            s, k = re.subn(r"/\*%s\*/.*?/\*END\*/" % tag, lambda _: "/*%s*/%s/*END*/" % (tag, val), s, flags=re.S); assert k == 1, tag
        open(p, "w", encoding="utf-8").write(s)
    json.dump(dict(L=L, DUR=DUR, times=tm, caps=caps, engine=voice.engines_used()), open(BASE + "/work/balloons-times.json", "w"))
    ok = 45 <= DUR <= 60 and all(e <= tm[k + 1][0] for k, (s, e) in enumerate(tm[:-1]))
    print("all lines fit" if ok else "CHECK LENGTH/OVERLAP", "| DUR", DUR, "| words", words, "| voice", "+".join(voice.engines_used()), "\nL =", L)
