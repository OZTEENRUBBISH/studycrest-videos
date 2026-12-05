"""Narration + soundtrack for "You fly at 99% of the speed of light for one year. How much time passes on Earth?"  Writes work/lightspeed.wav,
and writes the line times, captions and the length into lightspeed.html (between /*L*/, /*CAPS*/, /*DUR*/ markers).
The narration is built with ../voice.py (speak_lines): each line is (spoken text, role, caption html, pause before it).
Numbers (checked in ../../queue/sims/sims.json): v/c = 0.99; 0.99 squared = 0.9801; 1 - 0.9801 = 0.0199 ("about 0.02"); square root 0.14107 ("about 0.14");
1 / 0.14107 = 7.089 ("about seven"): one year on board is about 7.09 years on Earth (the Lorentz factor, OpenStax University Physics vol. 3, 5.3).
Hafele and Keating, October 1971: four caesium clocks flown twice round the world on airliners came back 59 ns behind (eastward) and 273 ns ahead
(westward) of the U.S. Naval Observatory clocks."""
import os, sys, re, json, wave, numpy as np
from scipy import signal
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(BASE))
SCRIPT = [
 ("You fly at ninety-nine percent of light speed.", "hook", "", 0.0),
 ("After one year, you fly back home.", "hook", "", 0.0),
 ("How many years went by on Earth?", "hook", "", 0.0),
 ("Let's work it out!", "hook", "", 0.15),
 ("Einstein's rule: a moving clock ticks slower.", "explain", "Einstein's rule: a moving<br>clock <em>ticks slower</em>.", 0.5),
 ("Take your speed as a fraction of light.", "explain", "Take your speed as<br>a <em>fraction of light</em>.", 0.5),
 ("That's zero point nine nine.", "explain", "That's <em>0.99</em>.", 0.0),
 ("Square it, then take that away from one.", "explain", "Square it, then take<br>that <em>away from one</em>.", 0.2),
 ("You're left with about zero point zero two.", "explain", "You're left with<br>about <em>0.02</em>.", 0.0),
 ("Its square root is about zero point one four.", "explain", "Its square root<br>is about <em>0.14</em>.", 0.2),
 ("Divide one by that. You get about seven.", "explain", "Divide one by that.<br>You get <em>about seven</em>.", 0.2),
 ("One year for you is seven years on Earth!", "reveal", "One year for you is<br><em>seven years on Earth!</em>", 0.5),
 ("Everyone at home is seven years older.", "explain", "Everyone at home is<br><em>seven years older</em>.", 0.7),
 ("You've only aged one.", "explain", "You've only <em>aged one</em>.", 0.2),
 ("And on board, nothing felt strange at all.", "explain", "And on board, nothing<br>felt <em>strange</em> at all.", 0.5),
 ("This is real, and it's been measured.", "explain", "This is real, and<br>it's been <em>measured</em>.", 0.8),
 ("In nineteen seventy-one, atomic clocks flew around the world.", "explain", "In <em>1971</em>, atomic clocks<br>flew around the world.", 0.2),
 ("They no longer agreed with clocks on the ground.", "explain", "They <em>no longer agreed</em> with<br>clocks on the ground.", 0.3),
 ("Go fast enough, and time itself slows down.", "explain", "Go fast enough, and<br><em>time itself slows down</em>.", 0.9),
 ("Follow for more.", "offer", "", 0.6)]
if __name__ == "__main__":
    import voice
    from soundlib import SR, place, N, whoosh, hit, chime, tickfx
    os.makedirs(BASE + "/work", exist_ok=True); lines = [(s[0], s[1]) for s in SCRIPT]
    _, tm = voice.speak_lines(lines, out=BASE + "/work/lightspeed-voice.wav", lead=0.35)            # pass 1: natural layout
    at = []; prev_end = None
    for k, ((s, e), sc) in enumerate(zip(tm, SCRIPT)):
        t = s if k == 0 else prev_end + (s - tm[k - 1][1]) + sc[3]; at.append(round(t, 3)); prev_end = t + (e - s)
    path, tm = voice.speak_lines(lines, out=BASE + "/work/lightspeed-voice.wav", at=at, lead=0.35)
    L = [t[0] for t in tm]; DUR = round(tm[-1][1] + 2.3, 1); n = int(DUR * SR); vo = np.zeros(n); v = voice.load(path)[:n]; vo[:len(v)] = v
    words = sum(len(s[0].split()) for s in SCRIPT); assert all(abs(a - b) < 0.02 for a, b in zip(at, L)), (at, L)
    rng = np.random.default_rng(3512)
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
    def gong(lvl=0.2, f=92, d=2.4): t = np.arange(int(d * SR)) / SR; return sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (1.6 + 0.5 * i)) / (i + 1) for i, k in enumerate((1, 2.01, 2.76, 4.1))) * lvl      # the heavy, metallic body of the lightspeed
    def hum(d, lvl=0.012): return lp(noise(d), 240) * env(d, 0.6, 0.8) * lvl      # the hall
    bed = np.zeros((n, 2)); fx = np.zeros((n, 2))
    def surf(d, lvl=0.02): t = np.arange(int(d * SR)) / SR; return bp(noise(d), 180, 1500) * (0.55 + 0.45 * np.sin(2 * np.pi * 0.17 * t) ** 2) * env(d, 0.8, 1.0) * lvl      # slow swell against the raft
    def drip(f=900, lvl=0.05): q = int(0.09 * SR); t = np.arange(q) / SR; return np.sin(2 * np.pi * (f + 1400 * t) * t) * np.exp(-t * 55) * lvl
    def engine(d, lvl=0.02): t = np.arange(int(d * SR)) / SR; return (lp(noise(d), 120, 3) * 3 + 0.4 * np.sin(2 * np.pi * 55 * t) + 0.2 * np.sin(2 * np.pi * 82.4 * t)) * env(d, 0.5, 0.8) * lvl      # the ship
    def clocktick(lvl=0.03, f=2400): q = int(0.03 * SR); t = np.arange(q) / SR; return np.sin(2 * np.pi * f * t) * np.exp(-t * 220) * lvl
    # beds: an open chord and the engine for the question, a thinking pulse for the sums, a big chord for the answer, a warm one at home, then the lift
    place(bed, pad(["D2", "A2", "F3", "C4"], L[4] + 0.3, 0.3, 0.6, 0.034), 0.0); place(bed, engine(L[4] + 0.2, 0.02), 0.0)
    place(bed, pad(["A2", "E3", "C4", "G4"], L[11] - L[4] + 0.4, 0.4, 0.6, 0.03), L[4] - 0.2)
    for k in range(int((L[11] - L[5]) / 0.5)): place(bed, tickfx(880 if k % 4 else 1320, 0.008), L[5] + k * 0.5, pan=(-0.3 if k % 2 else 0.3))
    place(bed, pad(["C2", "G2", "C3", "E3", "G3"], L[12] - L[11] + 0.4, 0.3, 0.8, 0.038), L[11] - 0.1)
    place(bed, pad(["F2", "C3", "A3", "E4"], L[15] - L[12] + 0.4, 0.4, 0.6, 0.03), L[12] - 0.2)
    place(bed, pad(["A2", "E3", "A3", "C4"], L[18] - L[15] + 0.3, 0.4, 0.5, 0.03), L[15] - 0.2); place(bed, engine(L[18] - L[16], 0.012), L[16])
    place(bed, pad(["D2", "A2", "D3", "F3", "A3"], DUR - L[18] + 0.2, 0.5, 2.2, 0.038), L[18] - 0.2); place(bed, engine(DUR - L[18], 0.016), L[18])
    for k in (4, 5, 11, 12, 14, 15, 16, 18, 19): place(fx, whoosh(0.5, 0.075), L[k] - 0.3)
    place(fx, whoosh(0.9, 0.09), L[0] + 0.5)
    for k, dt in ((6, 0.9), (7, 1.0), (8, 1.4), (9, 1.6), (10, 1.3)): place(fx, tickfx(1568, 0.05), L[k] + dt)
    for k in range(int((L[11] - L[4]) / 1.0)): place(fx, clocktick(0.012), L[4] + k * 1.0, pan=0.4)
    place(fx, riser(0.9, 0.04), L[11] - 0.85); place(fx, hit(0.24), L[11] + 0.15); place(fx, chime(("C5", "G5", "C6"), 0.08), L[11] + 0.3)
    place(fx, chime(("F5", "A5", "C6"), 0.05), L[12] + 0.9); place(fx, tickfx(1568, 0.05), L[13] + 0.6)
    place(fx, chime(("G5", "C6", "E6"), 0.05), L[17] + 1.4)
    place(fx, riser(1.0, 0.03), L[19] - 1.0); place(fx, chime(("C5", "E5", "G5"), 0.05), L[19] + 0.1)
    e = np.sqrt(lp(vo ** 2, 6, 1).clip(0)); duck = 1 - 0.6 * np.clip(e / 0.05, 0, 1)
    fade = np.ones(n); fade[-int(0.7 * SR):] = np.linspace(1, 0, int(0.7 * SR))
    m = np.tanh(((bed + fx * 0.9) * duck[:, None] + vo[:, None] * 0.9) * fade[:, None] * 1.05); m = m / np.max(np.abs(m)) * 0.85
    with wave.open(BASE + "/work/lightspeed.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
    caps = [[round(s - 0.05, 2), round(min(e + 0.25, (tm[k + 1][0] - 0.06) if k + 1 < len(tm) else e + 0.25), 2), SCRIPT[k][2]] for k, (s, e) in enumerate(tm) if SCRIPT[k][2]]
    p = BASE + "/lightspeed.html"
    if os.path.exists(p):
        s = open(p, encoding="utf-8").read()
        for tag, val in (("L", json.dumps(L)), ("CAPS", json.dumps(caps, ensure_ascii=False)), ("DUR", str(DUR))):
            s, k = re.subn(r"/\*%s\*/.*?/\*END\*/" % tag, lambda _: "/*%s*/%s/*END*/" % (tag, val), s, flags=re.S); assert k == 1, tag
        open(p, "w", encoding="utf-8").write(s)
    json.dump(dict(L=L, DUR=DUR, times=tm, caps=caps, engine=voice.engines_used()), open(BASE + "/work/lightspeed-times.json", "w"))
    ok = 45 <= DUR <= 60 and all(e <= tm[k + 1][0] for k, (s, e) in enumerate(tm[:-1]))
    print("all lines fit" if ok else "CHECK LENGTH/OVERLAP", "| DUR", DUR, "| words", words, "| voice", "+".join(voice.engines_used()), "\nL =", L)
