"""Narration + soundtrack for "What if you stepped into a pool of mercury? How deep would you sink?"  Writes work/mercury.wav,
and writes the line times, captions and the length into mercury.html (between /*L*/, /*CAPS*/, /*DUR*/ markers).
The narration is built with ../voice.py (speak_lines): each line is (spoken text, role, caption html, pause before it).
Numbers (checked in ../../queue/sims/sims.json): you = 70 kg; the body is about as dense as water (about 1 kg per litre), so about 70 litres, and in
water nearly all of you goes under; mercury is 13.5336 g/cm3 (Royal Society of Chemistry), "thirteen and a half times denser than water"; you float
when the liquid pushed aside weighs what you weigh (Archimedes): 70 / 13.5336 = 5.17 litres ("just five litres"), 5.17 / 70 = 7.4% ("only seven
percent"); iron is 7.87 g/cm3, less than mercury, so it floats (58% under); to hold all 70 litres under: 70 x 13.5336 - 70 = 877 kg
("nearly nine hundred kilograms"); mercury gives off a vapour that is harmful to breathe (ATSDR/CDC ToxFAQs)."""
import os, sys, re, json, wave, numpy as np
from scipy import signal
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(BASE))
SCRIPT = [
 ("What if you stepped into a pool of mercury?", "hook", "", 0.0),
 ("How far down would you sink?", "hook", "", 0.0),
 ("Let's work it out!", "hook", "", 0.0),
 ("Start with you. Say seventy kilograms.", "explain", "Start with you.<br>Say <em>seventy kilograms</em>.", 0.5),
 ("Your body is about as dense as water.", "explain", "Your body is about<br><em>as dense as water</em>.", 0.3),
 ("So you take up about seventy litres.", "explain", "So you take up about<br><em>seventy litres</em>.", 0.3),
 ("In water, nearly all of you goes under.", "explain", "In water, <em>nearly all<br>of you</em> goes under.", 0.6),
 ("Now swap the water for liquid mercury.", "explain", "Now swap the water<br>for <em>liquid mercury</em>.", 0.9),
 ("It's thirteen and a half times denser than water.", "explain", "It's <em>thirteen and a half<br>times denser</em> than water.", 0.3),
 ("You float once you push aside your own weight.", "explain", "You float once you push<br>aside <em>your own weight</em>.", 0.4),
 ("Seventy kilograms of mercury is just five litres!", "explain", "Seventy kilograms of mercury<br>is just <em>five litres!</em>", 0.4),
 ("So only seven percent of you goes under!", "reveal", "So only <em>seven percent</em><br>of you goes under!", 0.5),
 ("You'd sit right on top of the pool.", "explain", "You'd sit <em>right on top</em><br>of the pool.", 0.8),
 ("Even a solid iron cannonball floats on it.", "explain", "Even a solid <em>iron<br>cannonball</em> floats on it.", 0.6),
 ("It takes nearly nine hundred kilos to push you under.", "explain", "It takes nearly <em>900 kilograms</em><br>to push you under.", 0.6),
 ("But never try it. Mercury vapor is poisonous.", "explain", "But never try it. Mercury<br>vapour is <em>poisonous</em>.", 0.8),
 ("Floating isn't about weight. It's about density.", "explain", "Floating isn't about weight.<br>It's about <em>density</em>.", 0.8),
 ("Follow for more.", "offer", "", 0.6)]
if __name__ == "__main__":
    import voice
    from soundlib import SR, place, N, whoosh, hit, chime, tickfx
    os.makedirs(BASE + "/work", exist_ok=True); lines = [(s[0], s[1]) for s in SCRIPT]
    _, tm = voice.speak_lines(lines, out=BASE + "/work/mercury-voice.wav", lead=0.35)            # pass 1: natural layout
    at = []; prev_end = None
    for k, ((s, e), sc) in enumerate(zip(tm, SCRIPT)):
        t = s if k == 0 else prev_end + (s - tm[k - 1][1]) + sc[3]; at.append(round(t, 3)); prev_end = t + (e - s)
    path, tm = voice.speak_lines(lines, out=BASE + "/work/mercury-voice.wav", at=at, lead=0.35)
    L = [t[0] for t in tm]; DUR = round(tm[-1][1] + 2.3, 1); n = int(DUR * SR); vo = np.zeros(n); v = voice.load(path)[:n]; vo[:len(v)] = v
    words = sum(len(s[0].split()) for s in SCRIPT); assert all(abs(a - b) < 0.02 for a, b in zip(at, L)), (at, L)
    rng = np.random.default_rng(812)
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
    def gong(lvl=0.2, f=92, d=2.4): t = np.arange(int(d * SR)) / SR; return sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (1.6 + 0.5 * i)) / (i + 1) for i, k in enumerate((1, 2.01, 2.76, 4.1))) * lvl      # the heavy, metallic body of the mercury
    def hum(d, lvl=0.012): return lp(noise(d), 240) * env(d, 0.6, 0.8) * lvl      # the hall
    bed = np.zeros((n, 2)); fx = np.zeros((n, 2))
    # beds: the hall and an open chord for the question, a thinking pulse for the sums, a low metallic chord for the mercury, a bright one from the answer on
    place(bed, hum(DUR, 0.012), 0.0)
    place(bed, pad(["C3", "G3", "E4"], L[3] + 0.3, 0.3, 0.6, 0.03), 0.0)
    place(bed, pad(["A2", "E3", "C4", "G4"], L[7] - L[3] + 0.4, 0.4, 0.6, 0.03), L[3] - 0.2)
    for k in range(int((L[6] - L[3]) / 0.5)): place(bed, tickfx(880 if k % 4 else 1320, 0.008), L[3] + k * 0.5, pan=(-0.3 if k % 2 else 0.3))
    place(bed, pad(["D2", "A2", "F3", "C4"], L[11] - L[7] + 0.4, 0.5, 0.5, 0.034), L[7] - 0.2)
    for k in range(int((L[11] - L[8]) / 0.5)): place(bed, tickfx(880 if k % 4 else 1320, 0.008), L[8] + k * 0.5, pan=(-0.3 if k % 2 else 0.3))
    place(bed, pad(["C2", "G2", "C3", "E3", "G3"], L[15] - L[11] + 0.4, 0.3, 0.8, 0.036), L[11] - 0.1)
    place(bed, pad(["A2", "E3", "A3", "C4"], L[16] - L[15] + 0.3, 0.4, 0.5, 0.03), L[15] - 0.2)
    place(bed, pad(["D2", "A2", "D3", "F3", "A3"], DUR - L[16] + 0.2, 0.5, 2.2, 0.036), L[16] - 0.2)
    for k in (3, 6, 7, 11, 13, 14, 15, 16, 17): place(fx, whoosh(0.5, 0.075), L[k] - 0.3)
    for k, dt in ((3, 1.4), (4, 1.2), (5, 1.2), (8, 1.4), (9, 1.4), (10, 1.6)): place(fx, tickfx(1568, 0.05), L[k] + dt)
    place(fx, slosh(1.3, 0.07), L[6] + 0.25); place(fx, gong(0.1), L[7] + 0.5)
    place(fx, riser(0.9, 0.04), L[11] - 0.85); place(fx, hit(0.24), L[11] + 0.2); place(fx, gong(0.16), L[11] + 0.2); place(fx, chime(("C5", "G5", "C6"), 0.08), L[11] + 0.3)
    place(fx, gong(0.14, 130, 1.6), L[13] + 1.1); place(fx, hit(0.2), L[14] + 0.5); place(fx, thump(0.2), L[14] + 0.5)
    place(fx, hit(0.18), L[15] + 0.1); place(fx, chime(("G5", "C6", "E6"), 0.05), L[16] + 1.6)
    place(fx, riser(1.0, 0.03), L[17] - 1.0); place(fx, chime(("C5", "E5", "G5"), 0.05), L[17] + 0.1)
    e = np.sqrt(lp(vo ** 2, 6, 1).clip(0)); duck = 1 - 0.6 * np.clip(e / 0.05, 0, 1)
    fade = np.ones(n); fade[-int(0.7 * SR):] = np.linspace(1, 0, int(0.7 * SR))
    m = np.tanh(((bed + fx * 0.9) * duck[:, None] + vo[:, None] * 0.9) * fade[:, None] * 1.05); m = m / np.max(np.abs(m)) * 0.85
    with wave.open(BASE + "/work/mercury.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
    caps = [[round(s - 0.05, 2), round(min(e + 0.25, (tm[k + 1][0] - 0.06) if k + 1 < len(tm) else e + 0.25), 2), SCRIPT[k][2]] for k, (s, e) in enumerate(tm) if SCRIPT[k][2]]
    p = BASE + "/mercury.html"
    if os.path.exists(p):
        s = open(p, encoding="utf-8").read()
        for tag, val in (("L", json.dumps(L)), ("CAPS", json.dumps(caps, ensure_ascii=False)), ("DUR", str(DUR))):
            s, k = re.subn(r"/\*%s\*/.*?/\*END\*/" % tag, lambda _: "/*%s*/%s/*END*/" % (tag, val), s, flags=re.S); assert k == 1, tag
        open(p, "w", encoding="utf-8").write(s)
    json.dump(dict(L=L, DUR=DUR, times=tm, caps=caps, engine=voice.engines_used()), open(BASE + "/work/mercury-times.json", "w"))
    ok = 45 <= DUR <= 60 and all(e <= tm[k + 1][0] for k, (s, e) in enumerate(tm[:-1]))
    print("all lines fit" if ok else "CHECK LENGTH/OVERLAP", "| DUR", DUR, "| words", words, "| voice", "+".join(voice.engines_used()), "\nL =", L)
