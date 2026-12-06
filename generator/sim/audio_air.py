"""Narration + soundtrack for "How much does the air in your bedroom weigh?"  Writes work/air.wav,
and writes the line times, captions and length into air.html (between /*L*/, /*CAPS*/, /*DUR*/ markers).
The narration is built with ../voice.py (speak_lines): each line is (spoken text, role, caption html, pause before it).
Numbers (checked in ../../queue/sims/sims.json): air about 1.2 kg per cubic metre (1.204 at 20 C and 101.325 kPa); a litre of water about 1 kg;
room 4 x 3 x 2.5 m = 30 cubic metres; 30 x 1.2 = 36 kg = the mass of 36 one-litre bottles of water."""
import os, sys, re, json, wave, numpy as np
from scipy import signal
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(BASE))
SCRIPT = [
 ("How much does the air in your bedroom weigh?", "hook", "", 0.0),
 ("Nothing at all? Take a guess!", "hook", "", 0.0),
 ("Air is made of molecules, and molecules have mass.", "explain", "Air is made of molecules,<br>and molecules <em>have mass</em>.", 0.55),
 ("Take one cubic metre of air.", "explain", "Take <em>one cubic metre</em><br>of air.", 0.3),
 ("It weighs about one point two kilograms.", "explain", "It weighs about<br><em>1.2 kilograms</em>.", 0.0),
 ("That's heavier than a litre of water!", "explain", "That's heavier than<br>a <em>litre of water</em>!", 0.0),
 ("So how much air is in your room?", "explain", "So how much air<br>is in <em>your room</em>?", 0.55),
 ("Now measure your bedroom.", "explain", "Now <em>measure</em><br>your bedroom.", 0.0),
 ("Say four metres long and three metres wide.", "explain", "Say <em>4 metres</em> long<br>and <em>3 metres</em> wide.", 0.0),
 ("And two point five metres high.", "explain", "And <em>2.5 metres</em> high.", 0.0),
 ("Four times three times two point five.", "explain", "<em>4 × 3 × 2.5</em>", 0.0),
 ("That's thirty cubic metres of air.", "explain", "That's <em>30 cubic metres</em><br>of air.", 0.0),
 ("Now multiply thirty by one point two.", "explain", "Now multiply<br><em>30 by 1.2</em>.", 0.4),
 ("Your bedroom air weighs thirty-six kilograms!", "reveal", "Your bedroom air weighs<br><em>36 kilograms</em>!", 0.45),
 ("That's thirty-six one-litre bottles of water.", "explain", "That's <em>36 one-litre bottles</em><br>of water.", 1.0),
 ("So why don't you feel it?", "explain", "So why don't you<br><em>feel it</em>?", 0.8),
 ("The weight is spread across the whole room.", "explain", "The weight is spread<br>across the <em>whole room</em>.", 0.0),
 ("The floor carries it, not you.", "explain", "The <em>floor</em> carries it,<br>not you.", 0.0),
 ("And it pushes on you evenly, from every side.", "explain", "And it pushes on you evenly,<br>from <em>every side</em>.", 0.0),
 ("Air looks like nothing, but it has real weight.", "explain", "Air looks like nothing,<br>but it has <em>real weight</em>.", 0.8),
 ("Follow for more.", "offer", "", 0.6)]
if __name__ == "__main__":
    import voice
    from soundlib import SR, place, N, whoosh, hit, chime, tickfx
    os.makedirs(BASE + "/work", exist_ok=True); lines = [(s[0], s[1]) for s in SCRIPT]
    _, tm = voice.speak_lines(lines, out=BASE + "/work/air-voice.wav", lead=0.35)            # pass 1: natural layout
    at = []; shift = 0.0
    for (s, e), sc in zip(tm, SCRIPT): shift += sc[3]; at.append(round(s + shift, 3))              # pass 2: extra air at each scene change
    path, tm = voice.speak_lines(lines, out=BASE + "/work/air-voice.wav", at=at, lead=0.35)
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
    def pop(f=700, lvl=0.035):      # a soft rubbery "boop" as air join the bunch
        t = np.arange(int(0.09 * SR)) / SR; return np.sin(2 * np.pi * np.cumsum(f * (1 + 0.5 * np.exp(-t * 60))) / SR) * np.exp(-t * 38) * lvl
    def riser(d=1.2, lvl=0.05): m = int(d * SR); t = np.arange(m) / SR; return (bp(noise(d), 1500, 7000) * 0.5 + np.sin(2 * np.pi * np.cumsum(np.linspace(200, 880, m)) / SR) * 0.4) * (t / d) ** 2.2 * lvl
    bed = np.zeros((n, 2)); fx = np.zeros((n, 2))
    # beds: a soft bedroom pad with birds outside the window; a pulse while the sum is worked out; a lift from the reveal on
    place(bed, pad(["C3", "G3", "E4"], L[2] + 0.3, 0.4, 0.6, 0.034), 0.0); place(bed, birds(DUR - 1.0, 0.006), 0.0)
    place(bed, pad(["A2", "E3", "C4", "G4"], L[7] - L[2] + 0.4, 0.4, 0.6, 0.03), L[2] - 0.2)
    place(bed, pad(["F2", "C3", "A3", "E4"], L[13] - L[7] + 0.4, 0.4, 0.5, 0.032), L[7] - 0.2)
    for k in range(int((L[13] - L[3]) / 0.5)): place(bed, tickfx(880 if k % 4 else 1320, 0.008), L[3] + k * 0.5, pan=(-0.3 if k % 2 else 0.3))
    place(bed, pad(["C2", "G2", "C3", "E3", "G3", "D4"], DUR - L[13] + 0.2, 0.5, 2.2, 0.036), L[13] - 0.2); place(bed, shimmer(L[19] - L[13], 0.011), L[13] + 0.3); place(bed, shimmer(DUR - L[19] - 0.5, 0.012, ("C5", "E5", "G5")), L[19])
    # effects: a whoosh on each cut, a tick as each number lands, soft pops as the cubes and bottles appear, a riser, hit and chime on the answer
    for k in (2, 3, 6, 12, 13, 14, 15, 19): place(fx, whoosh(0.5, 0.075), L[k] - 0.3)
    for k in (4, 5, 8, 9, 11, 12): place(fx, tickfx(1568 if k not in (5, 11) else 2093, 0.05), L[k] + 0.35)
    place(fx, tickfx(1568, 0.05), L[8] + 1.6)
    g0, g1 = L[10] + 0.1, L[11] + 0.2
    for k in range(30): place(fx, pop(480 + 14 * k, 0.03), g0 + (g1 - g0) * k / 30, pan=rng.uniform(-0.6, 0.6))
    b0, b1 = L[14] + 0.2, L[14] + 2.0
    for k in range(36): place(fx, pop(900 + 300 * rng.random(), 0.022), b0 + (b1 - b0) * k / 36, pan=rng.uniform(-0.5, 0.5))
    place(fx, riser(1.0, 0.045), L[13] - 0.8); place(fx, hit(0.24), L[13] + 0.25); place(fx, chime(("C5", "G5", "C6"), 0.08), L[13] + 0.3)
    place(fx, riser(1.2, 0.035), L[18] - 0.2); place(fx, chime(("G5", "C6", "E6"), 0.05), L[19] + 0.2)
    place(fx, riser(1.0, 0.03), L[20] - 1.0); place(fx, chime(("C5", "E5", "G5"), 0.05), L[20] + 0.1)
    e = np.sqrt(lp(vo ** 2, 6, 1).clip(0)); duck = 1 - 0.6 * np.clip(e / 0.05, 0, 1)
    fade = np.ones(n); fade[-int(0.7 * SR):] = np.linspace(1, 0, int(0.7 * SR))
    m = np.tanh(((bed + fx * 0.9) * duck[:, None] + vo[:, None] * 0.9) * fade[:, None] * 1.05); m = m / np.max(np.abs(m)) * 0.85
    with wave.open(BASE + "/work/air.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
    caps = [[round(s - 0.05, 2), round(min(e + 0.25, (tm[k + 1][0] - 0.06) if k + 1 < len(tm) else e + 0.25), 2), SCRIPT[k][2]] for k, (s, e) in enumerate(tm) if SCRIPT[k][2]]
    p = BASE + "/air.html"
    if os.path.exists(p):
        s = open(p, encoding="utf-8").read()
        for tag, val in (("L", json.dumps(L)), ("CAPS", json.dumps(caps, ensure_ascii=False)), ("DUR", str(DUR))):
            s, k = re.subn(r"/\*%s\*/.*?/\*END\*/" % tag, lambda _: "/*%s*/%s/*END*/" % (tag, val), s, flags=re.S); assert k == 1, tag
        open(p, "w", encoding="utf-8").write(s)
    json.dump(dict(L=L, DUR=DUR, times=tm, caps=caps, engine=voice.engines_used()), open(BASE + "/work/air-times.json", "w"))
    ok = 45 <= DUR <= 60 and all(e <= tm[k + 1][0] for k, (s, e) in enumerate(tm[:-1]))
    print("all lines fit" if ok else "CHECK LENGTH/OVERLAP", "| DUR", DUR, "| words", words, "| voice", "+".join(voice.engines_used()), "\nL =", L)
