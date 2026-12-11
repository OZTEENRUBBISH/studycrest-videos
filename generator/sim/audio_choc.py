"""Narration + soundtrack for "How high could one chocolate bar lift you?"  Writes work/choc.wav,
and writes the line times, captions and length into choc.html (between /*L*/, /*CAPS*/, /*DUR*/ markers).
The narration is built with ../voice.py (speak_lines): each line is (spoken text, role, caption html, pause before it).
Numbers (checked in ../../queue/sims/sims.json): milk chocolate is about 2,256 kJ per 100 g, so a 45 g bar holds 1,015 kJ
("about a thousand kilojoules" = 1,000,000 J); you weigh 60 kg, so gravity pulls with 60 x 9.8 = 588 N and each metre up costs 588 J;
1,000,000 / 588 = 1,701 m ("about one thousand seven hundred metres"), 2.05 times the 828 m of the world's tallest building;
muscles turn only about a quarter of food energy into work: 0.25 x 1,701 = 425 m ("about four hundred"), 0.51 of 828 m ("halfway")."""
import os, sys, re, json, wave, numpy as np
from scipy import signal
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(BASE))
BAR_KJ = 45 / 100 * 2256; E = 1_000_000; WGT = 60 * 9.8; HGT = E / WGT; REAL = 0.25 * HGT; TALL = 828
assert 1000 <= BAR_KJ < 1030 and abs(WGT - 588) < 1e-9 and round(HGT) == 1701 and 1.95 < HGT / TALL < 2.1 and round(REAL) == 425 and 0.48 < REAL / TALL < 0.53
SCRIPT = [
 ("How high could one chocolate bar lift you?", "hook", "", 0.0),
 ("All of its energy, nothing wasted. Take a guess!", "hook", "", 0.0),
 ("First, read the label on the wrapper.", "explain", "First, read the <em>label</em><br>on the wrapper.", 0.5),
 ("One bar holds about one thousand kilojoules.", "explain", "One bar holds about<br><em>1,000 kilojoules</em>.", 0.0),
 ("That's one million joules of energy.", "explain", "That's <em>one million joules</em><br>of energy.", 0.0),
 ("So how much energy does climbing cost?", "explain", "So how much energy<br>does <em>climbing</em> cost?", 0.5),
 ("Let's say you weigh sixty kilograms.", "explain", "Let's say you weigh<br><em>sixty kilograms</em>.", 0.0),
 ("Your weight is five hundred and eighty-eight newtons.", "explain", "Your weight is<br><em>588 newtons</em>.", 0.0),
 ("So each metre up costs five hundred and eighty-eight joules.", "explain", "So each metre up<br>costs <em>588 joules</em>.", 0.0),
 ("Now divide a million by five hundred and eighty-eight.", "explain", "Now divide <em>a million</em><br>by <em>588</em>.", 0.5),
 ("About one thousand seven hundred metres, straight up!", "reveal", "About <em>1,700 metres</em>,<br>straight up!", 0.45),
 ("That's about twice the world's tallest building!", "explain", "That's about <em>twice</em> the<br>world's tallest building!", 0.7),
 ("But your muscles waste most of it as heat.", "explain", "But your muscles waste<br>most of it as <em>heat</em>.", 0.6),
 ("Only about a quarter does the lifting.", "explain", "Only about <em>a quarter</em><br>does the lifting.", 0.0),
 ("So the real climb is about four hundred metres.", "explain", "So the real climb is about<br><em>four hundred metres</em>.", 0.3),
 ("Still halfway up the tallest building on Earth!", "explain", "Still <em>halfway up</em> the tallest<br>building on Earth!", 0.0),
 ("Food packs far more energy than you'd think.", "explain", "Food packs <em>far more energy</em><br>than you'd think.", 0.6),
 ("Follow for more.", "offer", "", 0.6)]
if __name__ == "__main__":
    import voice
    from soundlib import SR, place, N, whoosh, hit, chime, tickfx
    os.makedirs(BASE + "/work", exist_ok=True); lines = [(s[0], s[1]) for s in SCRIPT]
    _, tm = voice.speak_lines(lines, out=BASE + "/work/choc-voice.wav", lead=0.35)            # pass 1: natural layout
    at = []; shift = 0.0
    for (s, e), sc in zip(tm, SCRIPT): shift += sc[3]; at.append(round(s + shift, 3))              # pass 2: extra air at each scene change
    path, tm = voice.speak_lines(lines, out=BASE + "/work/choc-voice.wav", at=at, lead=0.35)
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
    def pop(f=700, lvl=0.035):      # a soft rubbery "boop" as the tiles fill in
        t = np.arange(int(0.09 * SR)) / SR; return np.sin(2 * np.pi * np.cumsum(f * (1 + 0.5 * np.exp(-t * 60))) / SR) * np.exp(-t * 38) * lvl
    def riser(d=1.2, lvl=0.05): m = int(d * SR); t = np.arange(m) / SR; return (bp(noise(d), 1500, 7000) * 0.5 + np.sin(2 * np.pi * np.cumsum(np.linspace(200, 880, m)) / SR) * 0.4) * (t / d) ** 2.2 * lvl
    bed = np.zeros((n, 2)); fx = np.zeros((n, 2))
    # beds: a cosy evening-room pad; a clock ticking once a second all through (one number a second); a pulse while each sum is done; a lift from the reveal on
    def tock(f=1900, lvl=0.02):
        t = np.arange(int(0.05 * SR)) / SR; return (np.sin(2 * np.pi * f * t) * 0.6 + bp(noise(0.05), 2500, 8000) * 0.5) * np.exp(-t * 110) * lvl
    k = 0
    while L[9] + k * 0.25 < L[10] + 0.2: place(bed, tock(700 if k % 2 else 560, 0.02), L[9] + k * 0.25, pan=(-0.25 if k % 2 else 0.25)); k += 1
    place(bed, pad(["C3", "G3", "E4"], L[2] + 0.3, 0.4, 0.6, 0.034), 0.0)
    place(bed, pad(["A2", "E3", "C4", "G4"], L[5] - L[2] + 0.4, 0.4, 0.6, 0.03), L[2] - 0.2)
    place(bed, pad(["F2", "C3", "A3", "E4"], L[8] - L[5] + 0.4, 0.4, 0.5, 0.032), L[5] - 0.2)
    place(bed, pad(["G2", "D3", "B3", "F#4"], L[10] - L[8] + 0.4, 0.4, 0.5, 0.032), L[8] - 0.2)
    for k in range(int((L[10] - L[3]) / 0.5)): place(bed, tickfx(880 if k % 4 else 1320, 0.006), L[3] + k * 0.5, pan=(-0.3 if k % 2 else 0.3))
    place(bed, pad(["C2", "G2", "C3", "E3", "G3", "D4"], DUR - L[10] + 0.2, 0.5, 2.2, 0.036), L[10] - 0.2); place(bed, shimmer(L[16] - L[10], 0.011), L[10] + 0.3); place(bed, shimmer(DUR - L[16] - 0.5, 0.012, ("C5", "E5", "G5")), L[16])
    place(bed, birds(L[12] - L[11] - 0.2, 0.006), L[11] + 0.1)                         # morning comes round at the end of the day that goes by
    # effects: a whoosh on each cut, a tick as each number lands, soft pops as the days and the years fill in, a riser, hit and chime on the answer
    for k in (2, 5, 9, 11, 12, 14, 16): place(fx, whoosh(0.5, 0.075), L[k] - 0.3)
    for k in (3, 4, 6, 7, 8, 13): place(fx, tickfx(1568 if k not in (4, 8) else 2093, 0.05), L[k] + 0.45)
    g0, g1 = L[14] + 0.2, L[15] - 0.1
    for k in range(12): place(fx, pop(520 + 30 * k, 0.03), g0 + (g1 - g0) * k / 12, pan=rng.uniform(-0.5, 0.5))
    b0, b1 = L[9] + 0.3, L[10] + 0.3
    for k in range(32): place(fx, pop(480 + 22 * k, 0.026), b0 + (b1 - b0) * k / 32, pan=rng.uniform(-0.5, 0.5))
    place(fx, riser(1.0, 0.045), L[10] - 0.8); place(fx, hit(0.24), L[10] + 0.25); place(fx, chime(("C5", "G5", "C6"), 0.08), L[10] + 0.3)
    place(fx, chime(("G5", "C6", "E6"), 0.05), L[15] + 1.6); place(fx, riser(1.2, 0.03), L[16] - 0.4)
    place(fx, riser(1.0, 0.03), L[17] - 1.0); place(fx, chime(("C5", "E5", "G5"), 0.05), L[17] + 0.1)
    e = np.sqrt(lp(vo ** 2, 6, 1).clip(0)); duck = 1 - 0.6 * np.clip(e / 0.05, 0, 1)
    fade = np.ones(n); fade[-int(0.7 * SR):] = np.linspace(1, 0, int(0.7 * SR))
    m = np.tanh(((bed + fx * 0.9) * duck[:, None] + vo[:, None] * 0.9) * fade[:, None] * 1.05); m = m / np.max(np.abs(m)) * 0.85
    with wave.open(BASE + "/work/choc.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
    caps = [[round(s - 0.05, 2), round(min(e + 0.25, (tm[k + 1][0] - 0.06) if k + 1 < len(tm) else e + 0.25), 2), SCRIPT[k][2]] for k, (s, e) in enumerate(tm) if SCRIPT[k][2]]
    p = BASE + "/choc.html"
    if os.path.exists(p):
        s = open(p, encoding="utf-8").read()
        for tag, val in (("L", json.dumps(L)), ("CAPS", json.dumps(caps, ensure_ascii=False)), ("DUR", str(DUR))):
            s, k = re.subn(r"/\*%s\*/.*?/\*END\*/" % tag, lambda _: "/*%s*/%s/*END*/" % (tag, val), s, flags=re.S); assert k == 1, tag
        open(p, "w", encoding="utf-8").write(s)
    json.dump(dict(L=L, DUR=DUR, times=tm, caps=caps, engine=voice.engines_used()), open(BASE + "/work/choc-times.json", "w"))
    ok = 45 <= DUR <= 60 and all(e <= tm[k + 1][0] for k, (s, e) in enumerate(tm[:-1]))
    print("all lines fit" if ok else "CHECK LENGTH/OVERLAP", "| DUR", DUR, "| words", words, "| voice", "+".join(voice.engines_used()), "\nL =", L)
