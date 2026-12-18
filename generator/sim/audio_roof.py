"""Narration + soundtrack for "How much rain just landed on your roof?"  Writes work/roof.wav,
and writes the line times, captions and length into roof.html (between /*L*/, /*CAPS*/, /*DUR*/ markers).
The narration is built with ../voice.py (speak_lines): each line is (spoken text, role, caption html, pause before it).
Numbers (checked in ../../queue/sims/sims.json): 1 mm of rain on 1 square metre is 1 litre (Bureau of Meteorology: "One millimetre (mm) of
rain falling on one square metre produces one litre of water"), so the example storm of 10 mm (1 cm) leaves 10 litres on every square metre:
1 m x 1 m x 0.01 m = 0.01 cubic metres = 10 L. The example roof covers 15 m x 10 m = 150 square metres of ground (plan area, which is what
catches rain): 150 x 10 L = 1,500 L. A litre of water has a mass of 1 kg, so 1,500 kg = 1.5 tonnes; the average new car registered in Europe
in 2023 had a mass of 1,545 kg (European Environment Agency), so "about as heavy as a typical new car". One square kilometre is
1,000,000 square metres: x 10 L = 10,000,000 L = 10,000 tonnes."""
import os, sys, re, json, wave, numpy as np
from scipy import signal
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(BASE))
MM = 10; ROOF = 15 * 10; SQM_L = 1 * 1 * (MM / 1000) * 1000; ROOF_L = ROOF * SQM_L; ROOF_T = ROOF_L * 1 / 1000; CAR = 1545; KM2_T = 1000 * 1000 * SQM_L / 1000
assert SQM_L == 10 and ROOF == 150 and ROOF_L == 1500 and ROOF_T == 1.5 and KM2_T == 10000 and abs(ROOF_L / CAR - 1) < 0.05 and MM / 10 == 1
SCRIPT = [
 ("How much rain just landed on your roof?", "hook", "", 0.0),
 ("A few buckets, maybe?", "hook", "", 0.0),
 ("Let's work it out.", "explain", "Let's <em>work it out</em>.", 0.5),
 ("The rain gauge says ten millimetres.", "explain", "The rain gauge says<br><em>ten millimetres</em>.", 0.7),
 ("That's a layer just a centimetre deep.", "explain", "That's a layer just<br><em>a centimetre</em> deep.", 0.3),
 ("Sounds like nothing, right?", "explain", "Sounds like <em>nothing</em>, right?", 0.3),
 ("Now take one square metre of ground.", "explain", "Now take <em>one square metre</em><br>of ground.", 0.7),
 ("A centimetre deep makes ten litres.", "explain", "A centimetre deep<br>makes <em>ten litres</em>.", 0.4),
 ("Your roof covers one hundred and fifty square metres.", "explain", "Your roof covers <em>one hundred<br>and fifty</em> square metres.", 0.7),
 ("So multiply ten litres by one hundred and fifty.", "explain", "So multiply <em>ten litres</em> by<br><em>one hundred and fifty</em>.", 0.4),
 ("That's one thousand five hundred litres!", "reveal", "That's <em>one thousand<br>five hundred</em> litres!", 0.9),
 ("Each litre of water weighs a kilogram.", "explain", "Each litre of water<br>weighs <em>a kilogram</em>.", 1.0),
 ("So that's one and a half tonnes.", "explain", "So that's <em>one and<br>a half tonnes</em>.", 0.3),
 ("About as heavy as a typical new car.", "explain", "About as heavy as<br>a typical <em>new car</em>.", 0.4),
 ("Now zoom out to one square kilometre.", "explain", "Now zoom out to<br><em>one square kilometre</em>.", 1.0),
 ("Same storm. Ten thousand tonnes of water.", "explain", "Same storm. <em>Ten thousand<br>tonnes</em> of water.", 0.4),
 ("A little rain weighs as much as a car.", "explain", "A <em>little rain</em> weighs<br>as much as <em>a car</em>.", 1.1),
 ("Follow for more.", "offer", "", 0.6)]
if __name__ == "__main__":
    import voice
    from soundlib import SR, place, N, whoosh, hit, chime, tickfx
    os.makedirs(BASE + "/work", exist_ok=True); lines = [(s[0], s[1]) for s in SCRIPT]
    _, tm = voice.speak_lines(lines, out=BASE + "/work/roof-voice.wav", lead=0.35)            # pass 1: natural layout
    at = []; shift = 0.0
    for (s, e), sc in zip(tm, SCRIPT): shift += sc[3]; at.append(round(s + shift, 3))              # pass 2: extra air at each scene change
    path, tm = voice.speak_lines(lines, out=BASE + "/work/roof-voice.wav", at=at, lead=0.35)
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
    # beds: the barber shop (warm pad), the close-up (thin pad), the whole head, the long road of hair (a pulse that builds), the answer, home again
    CUT = [0.0, L[3], L[6], L[8], L[11], L[14], L[16], DUR]
    CH = [["C3", "G3", "E4"], ["A2", "E3", "C4", "G4"], ["F2", "C3", "A3", "E4"], ["G2", "D3", "B3", "F#4"], ["D2", "A2", "F3", "C4"], ["A2", "E3", "B3", "D4"], ["C2", "G2", "C3", "E3", "G3", "D4"]]
    for k in range(7): place(bed, pad(CH[k], CUT[k + 1] - CUT[k] + 0.4, 0.4, 2.2 if k == 6 else 0.6, 0.033), max(0, CUT[k] - 0.2))
    place(bed, shimmer(L[11] - L[10], 0.011), L[10] + 0.3); place(bed, shimmer(DUR - L[16] - 0.5, 0.010, ("C5", "E5", "G5")), L[16])
    rn = np.stack([bp(noise(DUR), 900, 6500), bp(noise(DUR), 900, 6500)], 1)[:n] * 0.016; g = np.ones(n); g[int(L[14] * SR):] = 0.75; g[int(L[16] * SR):] = np.linspace(0.75, 0.3, n - int(L[16] * SR)); bed += rn * g[:, None]      # the rain itself, easing off at the end
    for k in range(int((L[8] - L[3]) / 0.45)): place(bed, pop(900 + 60 * (k % 5), 0.010), L[3] + 0.2 + k * 0.45, pan=rng.uniform(-0.5, 0.5))       # drips into the gauge and the bottles
    for k in range(int((L[11] - L[9]) / 0.25)): place(bed, tickfx(880 if k % 2 else 1320, 0.008), L[9] + k * 0.25, pan=(-0.3 if k % 2 else 0.3))   # the litre counter
    for k in (3, 6, 8, 11, 14, 16): place(fx, whoosh(0.5, 0.075), L[k] - 0.3)
    for k in (4, 7, 9, 12, 13, 15): place(fx, tickfx(1568 if k not in (13, 15) else 2093, 0.05), L[k] + 0.45)
    place(fx, riser(1.0, 0.045), L[10] - 0.8); place(fx, hit(0.24), L[10] + 0.25); place(fx, chime(("C5", "G5", "C6"), 0.08), L[10] + 0.3)
    place(fx, chime(("G5", "C6", "E6"), 0.05), L[13] + 1.0); place(fx, chime(("E5", "B5", "E6"), 0.06), L[15] + 1.4)
    place(fx, riser(1.0, 0.03), L[17] - 1.0); place(fx, chime(("C5", "E5", "G5"), 0.05), L[17] + 0.1)
    e = np.sqrt(lp(vo ** 2, 6, 1).clip(0)); duck = 1 - 0.6 * np.clip(e / 0.05, 0, 1)
    fade = np.ones(n); fade[-int(0.7 * SR):] = np.linspace(1, 0, int(0.7 * SR))
    m = np.tanh(((bed + fx * 0.9) * duck[:, None] + vo[:, None] * 0.9) * fade[:, None] * 1.05); m = m / np.max(np.abs(m)) * 0.85
    with wave.open(BASE + "/work/roof.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
    caps = [[round(s - 0.05, 2), round(min(e + 0.25, (tm[k + 1][0] - 0.06) if k + 1 < len(tm) else e + 0.25), 2), SCRIPT[k][2]] for k, (s, e) in enumerate(tm) if SCRIPT[k][2]]
    p = BASE + "/roof.html"
    if os.path.exists(p):
        s = open(p, encoding="utf-8").read()
        for tag, val in (("L", json.dumps(L)), ("CAPS", json.dumps(caps, ensure_ascii=False)), ("DUR", str(DUR))):
            s, k = re.subn(r"/\*%s\*/.*?/\*END\*/" % tag, lambda _: "/*%s*/%s/*END*/" % (tag, val), s, flags=re.S); assert k == 1, tag
        open(p, "w", encoding="utf-8").write(s)
    json.dump(dict(L=L, DUR=DUR, times=tm, caps=caps, engine=voice.engines_used()), open(BASE + "/work/roof-times.json", "w"))
    ok = 45 <= DUR <= 60 and all(e <= tm[k + 1][0] for k, (s, e) in enumerate(tm[:-1]))
    print("all lines fit" if ok else "CHECK LENGTH/OVERLAP", "| DUR", DUR, "| words", nwords, "| voice", "+".join(voice.engines_used()), "\nL =", L)

