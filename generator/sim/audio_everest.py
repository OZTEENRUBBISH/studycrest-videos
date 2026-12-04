"""Narration + soundtrack for "What if you made tea on top of Everest? How hot would your boiling water get?"  Writes work/everest.wav,
and writes the line times, captions and the length into everest.html (between /*L*/, /*CAPS*/, /*DUR*/ markers).
The narration is built with ../voice.py (speak_lines): each line is (spoken text, role, caption html, pause before it).
Numbers (checked in ../../queue/sims/sims.json): sea level 760 Torr, water boils at 100 C; Everest 8,848.86 m (China and Nepal, 8 Dec 2020), "almost
nine kilometres"; summit pressure measured directly at 253 Torr (J B West, J Appl Physiol 1999) = 33.7 kPa = 33.3% of sea level ("one third", so
two thirds of the air by weight is below); water's vapour pressure reaches 253 Torr at 71.8 to 71.9 C (Buck and Antoine equations), "seventy-two
degrees"; 28.2 C over 8,849 m is one degree every 314 m ("about every three hundred metres"; the USDA rule is just under 1 F per 500 ft);
black tea: 90 to 98 C (UK Tea & Infusions Association); pressure cookers at altitude (USDA FSIS)."""
import os, sys, re, json, wave, numpy as np
from scipy import signal
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(BASE))
SCRIPT = [
 ("What if you made tea on top of Everest?", "hook", "", 0.0),
 ("How hot would your boiling water get?", "hook", "", 0.0),
 ("Let's work it out!", "hook", "", 0.0),
 ("At sea level, water boils at a hundred degrees.", "explain", "At sea level, water boils<br>at <em>a hundred degrees</em>.", 0.5),
 ("That's because all the air above presses down.", "explain", "That's because all the air<br>above <em>presses down</em>.", 0.3),
 ("Water boils when its steam can push back.", "explain", "Water boils when its steam<br>can <em>push back</em>.", 0.3),
 ("Now climb. Everest is almost nine kilometres high.", "explain", "Now climb. Everest is almost<br><em>nine kilometres</em> high.", 0.8),
 ("Up here, two thirds of the air is below you.", "explain", "Up here, <em>two thirds</em> of<br>the air is below you.", 0.5),
 ("So the air pressure drops to just one third.", "explain", "So the air pressure drops<br>to just <em>one third</em>.", 0.3),
 ("Less pressure means water boils sooner.", "explain", "Less pressure means<br>water <em>boils sooner</em>.", 0.4),
 ("About one degree lower every three hundred metres.", "explain", "About <em>one degree lower</em><br>every three hundred metres.", 0.3),
 ("So your water boils at just seventy-two degrees!", "reveal", "So your water boils at just<br><em>seventy-two degrees!</em>", 0.5),
 ("It's bubbling hard, but it can't get any hotter.", "explain", "It's bubbling hard, but it<br><em>can't get any hotter</em>.", 0.7),
 ("Black tea brews best above ninety degrees.", "explain", "Black tea brews best<br>above <em>ninety degrees</em>.", 0.5),
 ("So your summit tea comes out thin and pale.", "explain", "So your summit tea comes<br>out <em>thin and pale</em>.", 0.4),
 ("That's why high camps cook in pressure cookers.", "explain", "That's why high camps cook<br>in <em>pressure cookers</em>.", 0.7),
 ("Boiling isn't just about heat. It's about pressure.", "explain", "Boiling isn't just about heat.<br>It's about <em>pressure</em>.", 0.8),
 ("Follow for more.", "offer", "", 0.6)]
if __name__ == "__main__":
    import voice
    from soundlib import SR, place, N, whoosh, hit, chime, tickfx
    os.makedirs(BASE + "/work", exist_ok=True); lines = [(s[0], s[1]) for s in SCRIPT]
    _, tm = voice.speak_lines(lines, out=BASE + "/work/everest-voice.wav", lead=0.35)            # pass 1: natural layout
    at = []; prev_end = None
    for k, ((s, e), sc) in enumerate(zip(tm, SCRIPT)):
        t = s if k == 0 else prev_end + (s - tm[k - 1][1]) + sc[3]; at.append(round(t, 3)); prev_end = t + (e - s)
    path, tm = voice.speak_lines(lines, out=BASE + "/work/everest-voice.wav", at=at, lead=0.35)
    L = [t[0] for t in tm]; DUR = round(tm[-1][1] + 2.3, 1); n = int(DUR * SR); vo = np.zeros(n); v = voice.load(path)[:n]; vo[:len(v)] = v
    words = sum(len(s[0].split()) for s in SCRIPT); assert all(abs(a - b) < 0.02 for a, b in zip(at, L)), (at, L)
    rng = np.random.default_rng(8849)
    def sos(kind, f, order=2): return signal.butter(order, f, kind, fs=SR, output="sos")
    def noise(d): return rng.normal(0, 1, int(d * SR))
    def lp(x, f, o=2): return signal.sosfilt(sos("lowpass", f, o), x)
    def bp(x, a, b): return signal.sosfilt(sos("bandpass", [a, b]), x)
    def env(d, a, r): t = np.arange(int(d * SR)) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.minimum(1, (d - t) / max(r, 1e-4)).clip(0)
    def pad(notes, d, a=1.0, r=1.4, lvl=0.03):
        t = np.arange(int(d * SR)) / SR; x = sum(np.sin(2 * np.pi * N(nm) * t + k * 1.3) + 0.3 * np.sin(2 * np.pi * N(nm) * 2.003 * t + k) + 0.1 * np.sin(2 * np.pi * N(nm) * 3.01 * t) for k, nm in enumerate(notes))
        return x * env(d, a, r) * lvl * (1 + 0.1 * np.sin(2 * np.pi * 0.23 * t))
    def thump(lvl=0.4, f=50, d=1.1):      # eight billion pairs of feet
        t = np.arange(int(d * SR)) / SR; return (np.sin(2 * np.pi * np.cumsum(f + 60 * np.exp(-t * 16)) / SR) * np.exp(-t * 4.2) + lp(noise(d), 240) * np.exp(-t * 9) * 0.6 + bp(noise(d), 600, 2600) * np.exp(-t * 26) * 0.12) * lvl
    def swish(lvl=0.05, d=0.3): m = int(d * SR); t = np.arange(m) / SR; return bp(noise(d), 900, 5200) * np.sin(np.pi * t / d) ** 2 * lvl      # the push-off
    def crowd(d, lvl=0.012): return (bp(noise(d), 350, 1700) * (1 + 0.5 * np.sin(2 * np.pi * 0.7 * np.arange(int(d * SR)) / SR))) * env(d, 0.6, 0.8) * lvl
    def riser(d=1.2, lvl=0.05): m = int(d * SR); t = np.arange(m) / SR; return (bp(noise(d), 1500, 7000) * 0.5 + np.sin(2 * np.pi * np.cumsum(np.linspace(200, 880, m)) / SR) * 0.4) * (t / d) ** 2.2 * lvl
    def rain(d, lvl=0.02, lo=1800, hi=9000): return bp(noise(d), lo, hi) * env(d, 0.4, 0.6) * lvl * (1 + 0.15 * np.sin(2 * np.pi * 0.31 * np.arange(int(d * SR)) / SR))
    def wind(d, lvl=0.03): m = int(d * SR); t = np.arange(m) / SR; return bp(noise(d), 200, 1400) * (t / d) ** 1.6 * lvl
    def slosh(d=1.2, lvl=0.05, lo=180, hi=1400): m = int(d * SR); t = np.arange(m) / SR; return bp(noise(d), lo, hi) * np.exp(-t * 3.2) * (1 + 0.5 * np.sin(2 * np.pi * 5 * t)) * lvl      # water closing over you
    def gong(lvl=0.2, f=92, d=2.4): t = np.arange(int(d * SR)) / SR; return sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (1.6 + 0.5 * i)) / (i + 1) for i, k in enumerate((1, 2.01, 2.76, 4.1))) * lvl      # the heavy, metallic body of the everest
    def hum(d, lvl=0.012): return lp(noise(d), 240) * env(d, 0.6, 0.8) * lvl      # the hall
    bed = np.zeros((n, 2)); fx = np.zeros((n, 2))
    # beds: the hall and an open chord for the question, a thinking pulse for the sums, a low chord for the thin air, a bright one from the answer on
    place(bed, pad(["C3", "G3", "E4"], L[3] + 0.3, 0.3, 0.6, 0.03), 0.0)
    place(bed, pad(["A2", "E3", "C4", "G4"], L[7] - L[3] + 0.4, 0.4, 0.6, 0.03), L[3] - 0.2)
    for k in range(int((L[6] - L[3]) / 0.5)): place(bed, tickfx(880 if k % 4 else 1320, 0.008), L[3] + k * 0.5, pan=(-0.3 if k % 2 else 0.3))
    place(bed, pad(["D2", "A2", "F3", "C4"], L[11] - L[7] + 0.4, 0.5, 0.5, 0.034), L[7] - 0.2)
    for k in range(int((L[11] - L[7]) / 0.5)): place(bed, tickfx(880 if k % 4 else 1320, 0.008), L[7] + k * 0.5, pan=(-0.3 if k % 2 else 0.3))
    place(bed, pad(["C2", "G2", "C3", "E3", "G3"], L[15] - L[11] + 0.4, 0.3, 0.8, 0.036), L[11] - 0.1)
    place(bed, pad(["A2", "E3", "A3", "C4"], L[16] - L[15] + 0.3, 0.4, 0.5, 0.03), L[15] - 0.2)
    place(bed, pad(["D2", "A2", "D3", "F3", "A3"], DUR - L[16] + 0.2, 0.5, 2.2, 0.036), L[16] - 0.2)
    def bubble(d, lvl=0.035):      # a rolling boil: many small blips
        m = int(d * SR); x = np.zeros(m); k = int(d * 26)
        for _ in range(k):
            p = int(rng.uniform(0, max(d - 0.08, 0.01)) * SR); f = rng.uniform(260, 900); q = int(0.06 * SR); t = np.arange(q) / SR
            x[p:p + q] += (np.sin(2 * np.pi * (f + 900 * t) * t) * np.exp(-t * 60) * rng.uniform(0.4, 1))[:max(0, min(q, m - p))]
        return x * env(d, 0.3, 0.4) * lvl
    def gale(d, lvl=0.02): t = np.arange(int(d * SR)) / SR; return bp(noise(d), 250, 1300) * (1 + 0.45 * np.sin(2 * np.pi * 0.19 * t) + 0.2 * np.sin(2 * np.pi * 0.53 * t + 1)) * env(d, 0.8, 1.0) * lvl
    place(bed, gale(L[3] + 0.2, 0.016), 0.0); place(bed, gale(L[16] - L[6] + 0.5, 0.02), L[6] - 0.1)
    for k in (3, 6, 7, 11, 13, 15, 16, 17): place(fx, whoosh(0.5, 0.075), L[k] - 0.3)
    for k, dt in ((3, 1.6), (7, 1.6), (8, 1.6), (10, 1.7)): place(fx, tickfx(1568, 0.05), L[k] + dt)
    place(fx, bubble(L[6] - L[3] - 0.5, 0.03), L[3] + 0.2); place(fx, riser(1.6, 0.035), L[6] + 0.4)
    place(fx, riser(0.9, 0.04), L[11] - 0.85); place(fx, hit(0.24), L[11] + 0.2); place(fx, chime(("C5", "G5", "C6"), 0.08), L[11] + 0.3)
    place(fx, bubble(L[13] - L[11] - 0.4, 0.035), L[11] + 0.4); place(fx, hit(0.16), L[14] + 0.4)
    place(fx, swish(0.035, 0.9), L[15] + 0.9); place(fx, chime(("G5", "C6", "E6"), 0.05), L[16] + 1.6)
    place(fx, riser(1.0, 0.03), L[17] - 1.0); place(fx, chime(("C5", "E5", "G5"), 0.05), L[17] + 0.1)
    e = np.sqrt(lp(vo ** 2, 6, 1).clip(0)); duck = 1 - 0.6 * np.clip(e / 0.05, 0, 1)
    fade = np.ones(n); fade[-int(0.7 * SR):] = np.linspace(1, 0, int(0.7 * SR))
    m = np.tanh(((bed + fx * 0.9) * duck[:, None] + vo[:, None] * 0.9) * fade[:, None] * 1.05); m = m / np.max(np.abs(m)) * 0.85
    with wave.open(BASE + "/work/everest.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
    caps = [[round(s - 0.05, 2), round(min(e + 0.25, (tm[k + 1][0] - 0.06) if k + 1 < len(tm) else e + 0.25), 2), SCRIPT[k][2]] for k, (s, e) in enumerate(tm) if SCRIPT[k][2]]
    p = BASE + "/everest.html"
    if os.path.exists(p):
        s = open(p, encoding="utf-8").read()
        for tag, val in (("L", json.dumps(L)), ("CAPS", json.dumps(caps, ensure_ascii=False)), ("DUR", str(DUR))):
            s, k = re.subn(r"/\*%s\*/.*?/\*END\*/" % tag, lambda _: "/*%s*/%s/*END*/" % (tag, val), s, flags=re.S); assert k == 1, tag
        open(p, "w", encoding="utf-8").write(s)
    json.dump(dict(L=L, DUR=DUR, times=tm, caps=caps, engine=voice.engines_used()), open(BASE + "/work/everest-times.json", "w"))
    ok = 45 <= DUR <= 60 and all(e <= tm[k + 1][0] for k, (s, e) in enumerate(tm[:-1]))
    print("all lines fit" if ok else "CHECK LENGTH/OVERLAP", "| DUR", DUR, "| words", words, "| voice", "+".join(voice.engines_used()), "\nL =", L)
