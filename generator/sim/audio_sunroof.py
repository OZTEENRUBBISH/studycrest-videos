"""Narration + soundtrack for "The Sun shines on your roof all day. How much energy lands on it?"  Writes work/sunroof.wav,
and writes the line times, captions and length into sunroof.html (between /*L*/, /*CAPS*/, /*DUR*/ markers).
The narration is built with ../voice.py (speak_lines): each line is (spoken text, role, caption html, pause before it).
Numbers (checked in ../../queue/sims/sims.json): the Bureau of Meteorology's climate statistics for Sydney (Observatory Hill, 066062) give a
mean daily solar exposure of 16.3 MJ/m2 over the year (satellite-derived, 1990 to 2026); the Bureau's conversion is 1 kWh/m2 = 3.6 MJ/m2, so
16.3 / 3.6 = 4.53 kWh on each square metre on an average day (said and shown as 4.5). An example roof covering 15 m x 10 m = 150 m2 (the same
example house as sim-65): 4.5 x 150 = 675 kWh a day (679 with 4.53). YourHome (Australian Government): "a typical home uses 15 to 20 kWh per
day", so 675 / 20 = 33.75 and 675 / 15 = 45: more than thirty homes. Monocrystalline panels are "15-20%" efficient (YourHome): a fifth of
675 is 135 kWh, still more than 20. A 2,000 W kettle runs 4.5 / 2 = 2.25 hours on 4.5 kWh."""
import os, sys, re, json, wave, math, numpy as np
from scipy import signal
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(BASE))
MJ = 16.3; SQM = round(MJ / 3.6, 1); AREA = 15 * 10; ROOF = SQM * AREA; USE_LO, USE_HI = 15, 20; PANEL = ROOF / 5; KETTLE_KW = 2.0
assert SQM == 4.5 and abs(MJ / 3.6 - 4.528) < 0.001 and AREA == 150 and ROOF == 675 and 33 < ROOF / USE_HI < 34 and ROOF / USE_LO == 45 and PANEL == 135 and PANEL > USE_HI * 6 and 2 < SQM / KETTLE_KW < 2.5 and 675 < MJ / 3.6 * AREA < 680
SCRIPT = [
 ("The Sun shines on your roof all day.", "hook", "", 0.0),
 ("How much energy actually lands on it?", "hook", "", 0.0),
 ("Enough for a kettle? A whole house? Guess!", "hook", "", 0.0),
 ("Start with one square metre.", "explain", "Start with<br><em>one square metre</em>.", 0.5),
 ("On an average day in Sydney,", "explain", "On an <em>average day</em><br>in Sydney,", 0.0),
 ("it catches four point five kilowatt-hours.", "explain", "it catches <em>four point five</em><br>kilowatt-hours.", 0.0),
 ("That runs a kettle for over two hours.", "explain", "That runs a kettle<br>for <em>over two hours</em>.", 0.2),
 ("Now take a roof. One hundred and fifty square metres.", "explain", "Now take a roof. <em>One hundred<br>and fifty</em> square metres.", 0.5),
 ("Four point five, times one hundred and fifty.", "explain", "<em>Four point five</em>, times<br><em>one hundred and fifty</em>.", 0.0),
 ("Six hundred and seventy-five kilowatt-hours!", "reveal", "<em>Six hundred and seventy-five</em><br>kilowatt-hours!", 0.5),
 ("Every single day. For free.", "explain", "<em>Every single day</em>. For free.", 0.3),
 ("How much does the home under it use?", "explain", "How much does the home<br><em>under it</em> use?", 0.6),
 ("About fifteen to twenty kilowatt-hours a day.", "explain", "About <em>fifteen to twenty</em><br>kilowatt-hours a day.", 0.0),
 ("Your roof catches enough for thirty homes!", "explain", "Your roof catches enough<br>for <em>thirty homes</em>!", 0.4),
 ("But here's the catch.", "explain", "But here's <em>the catch</em>.", 0.7),
 ("Solar panels turn only a fifth into electricity.", "explain", "Solar panels turn only<br><em>a fifth</em> into electricity.", 0.0),
 ("A fifth of that is one hundred and thirty-five.", "explain", "A fifth of that is<br><em>one hundred and thirty-five</em>.", 0.2),
 ("Still far more than your home needs.", "explain", "Still <em>far more</em> than<br>your home needs.", 0.2),
 ("One roof. Thirty homes' worth of sunshine.", "explain", "One roof. <em>Thirty homes' worth</em><br>of sunshine.", 0.6),
 ("Follow for more.", "offer", "", 0.6)]
if __name__ == "__main__":
    import voice
    from soundlib import SR, place, N, whoosh, hit, chime, tickfx
    os.makedirs(BASE + "/work", exist_ok=True); lines = [(s[0], s[1]) for s in SCRIPT]
    _, tm = voice.speak_lines(lines, out=BASE + "/work/sunroof-voice.wav", lead=0.35)            # pass 1: natural layout
    at = []; shift = 0.0
    for (s, e), sc in zip(tm, SCRIPT): shift += sc[3]; at.append(round(s + shift, 3))              # pass 2: extra heart at each scene change
    path, tm = voice.speak_lines(lines, out=BASE + "/work/sunroof-voice.wav", at=at, lead=0.35)
    L = [t[0] for t in tm]; DUR = round(tm[-1][1] + 2.3, 1); n = int(DUR * SR); vo = np.zeros(n); v = voice.load(path)[:n]; vo[:len(v)] = v
    words = sum(len(s[0].split()) for s in SCRIPT)
    rng = np.random.default_rng(72)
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
    # beds: garden birds all day, a warm pad under each step, a soft pulse while the sums are done, a shimmer of sunlight on the answer
    place(bed, birds(DUR - 0.5, 0.006), 0.1)
    place(bed, pad(["C3", "G3", "E4"], L[3] + 0.3, 0.4, 0.6, 0.032), 0.0)
    place(bed, pad(["A2", "E3", "C4", "G4"], L[7] - L[3] + 0.4, 0.4, 0.6, 0.03), L[3] - 0.2)
    place(bed, pad(["F2", "C3", "A3", "E4"], L[9] - L[7] + 0.4, 0.4, 0.5, 0.032), L[7] - 0.2)
    place(bed, pad(["G2", "D3", "B3", "F#4"], L[14] - L[9] + 0.4, 0.4, 0.5, 0.032), L[9] - 0.2); place(bed, shimmer(L[11] - L[9], 0.010), L[9] + 0.3)
    for k in range(int((L[9] - L[4]) / 0.5)): place(bed, tickfx(880 if k % 4 else 1320, 0.006), L[4] + k * 0.5, pan=(-0.3 if k % 2 else 0.3))
    place(bed, pad(["D2", "A2", "D3", "F3", "A3", "E4"], L[18] - L[14] + 0.4, 0.5, 1.2, 0.034), L[14] - 0.2)
    place(bed, pad(["C2", "G2", "C3", "E3", "G3", "D4"], DUR - L[18] + 0.2, 0.5, 2.2, 0.034), L[18] - 0.2); place(bed, shimmer(DUR - L[18] - 0.5, 0.012), L[18])
    # effects: a whoosh on each cut, a tick as each number lands, a pop for each home, a riser, hit and chime on the answer
    for k in (3, 7, 9, 11, 13, 14, 18, 19): place(fx, whoosh(0.5, 0.075), L[k] - 0.3)
    for k in (5, 6, 8, 12, 15, 16): place(fx, tickfx(1568 if k != 8 else 2093, 0.05), L[k] + 0.6)
    for q in range(10): place(fx, pop(600 + q * 50, 0.035), L[13] + 0.4 + q * 0.16)
    place(fx, riser(1.0, 0.045), L[9] - 0.8); place(fx, hit(0.24), L[9] + 0.2); place(fx, chime(("C5", "G5", "C6"), 0.08), L[9] + 0.25)
    place(fx, hit(0.12), L[14] + 0.3); place(fx, chime(("D5", "A5", "D6"), 0.06), L[17] + 1.0)
    place(fx, riser(1.0, 0.03), L[19] - 1.0); place(fx, chime(("C5", "E5", "G5"), 0.05), L[19] + 0.1)
    e = np.sqrt(lp(vo ** 2, 6, 1).clip(0)); duck = 1 - 0.6 * np.clip(e / 0.05, 0, 1)
    fade = np.ones(n); fade[-int(0.7 * SR):] = np.linspace(1, 0, int(0.7 * SR))
    m = np.tanh(((bed + fx * 0.9) * duck[:, None] + vo[:, None] * 0.9) * fade[:, None] * 1.05); m = m / np.max(np.abs(m)) * 0.85
    with wave.open(BASE + "/work/sunroof.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
    caps = [[round(s - 0.05, 2), round(min(e + 0.25, (tm[k + 1][0] - 0.06) if k + 1 < len(tm) else e + 0.25), 2), SCRIPT[k][2]] for k, (s, e) in enumerate(tm) if SCRIPT[k][2]]
    p = BASE + "/sunroof.html"
    if os.path.exists(p):
        s = open(p, encoding="utf-8").read()
        for tag, val in (("L", json.dumps(L)), ("CAPS", json.dumps(caps, ensure_ascii=False)), ("DUR", str(DUR))):
            s, k = re.subn(r"/\*%s\*/.*?/\*END\*/" % tag, lambda _: "/*%s*/%s/*END*/" % (tag, val), s, flags=re.S); assert k == 1, tag
        open(p, "w", encoding="utf-8").write(s)
    json.dump(dict(L=L, DUR=DUR, times=tm, caps=caps, engine=voice.engines_used()), open(BASE + "/work/sunroof-times.json", "w"))
    ok = 45 <= DUR <= 60 and all(e <= tm[k + 1][0] for k, (s, e) in enumerate(tm[:-1]))
    print("all lines fit" if ok else "CHECK LENGTH/OVERLAP", "| DUR", DUR, "| words", words, "| voice", "+".join(voice.engines_used()), "\nL =", L)
