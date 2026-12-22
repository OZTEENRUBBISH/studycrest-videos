"""Narration + soundtrack for "How much blood does your heart pump in one day?"  Writes work/pump.wav,
and writes the line times, captions and length into pump.html (between /*L*/, /*CAPS*/, /*DUR*/ markers).
The narration is built with ../voice.py (speak_lines): each line is (spoken text, role, caption html, pause before it).
Numbers (checked in ../../queue/sims/sims.json): OpenStax Anatomy and Physiology 19.4, "A mean SV for a resting 70-kg (150-lb) individual
would be approximately 70 mL", "An average resting HR would be approximately 75 bpm", "the mean CO is 5.25 L/min".
70 mL x 75 = 5,250 mL = 5.25 L a minute; x 1,440 minutes = 7,560 L a day = 7.56 m3 (a cube 1.96 m wide; over 7 tonnes even as water);
the body holds about 5 L (4.5 to 5.5), so 7,560 / 5 = 1,512 laps a day and one lap takes 5 / 5.25 = 0.95 minutes."""
import os, sys, re, json, wave, math, numpy as np
from scipy import signal
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(BASE))
SV = 70; HR = 75; MINUTE = SV * HR; DAY = MINUTE * 1440 / 1000; BODY = 5; LAPS = DAY / BODY; SIDE = DAY ** (1 / 3) / 10
assert MINUTE == 5250 and DAY == 7560 and LAPS == 1512 and abs(SIDE - 1.962) < 0.002 and 0.9 < BODY / (MINUTE / 1000) < 1.0 and DAY > 7000 and 60 * 24 == 1440
SCRIPT = [
 ("Your heart never stops.", "hook", "", 0.0),
 ("How much blood does it pump in a day?", "hook", "", 0.0),
 ("A bucket? A bathtub? Take a guess!", "hook", "", 0.0),
 ("Start with a single beat.", "explain", "Start with<br><em>a single beat</em>.", 0.5),
 ("One beat pushes out seventy millilitres.", "explain", "One beat pushes out<br><em>seventy millilitres</em>.", 0.0),
 ("That's just a few tablespoons.", "explain", "That's just<br><em>a few tablespoons</em>.", 0.2),
 ("Doesn't sound like much, does it?", "explain", "Doesn't sound like much,<br><em>does it?</em>", 0.2),
 ("Now count the beats in one minute.", "explain", "Now count the beats<br>in <em>one minute</em>.", 0.5),
 ("When you rest, about seventy-five.", "explain", "When you rest, about<br><em>seventy-five</em>.", 0.0),
 ("That's over five litres, every minute.", "explain", "That's over <em>five litres</em>,<br>every minute.", 0.2),
 ("Now keep going for a whole day.", "explain", "Now keep going<br>for <em>a whole day</em>.", 0.6),
 ("A day has one thousand four hundred and forty minutes.", "explain", "A day has <em>one thousand four<br>hundred and forty</em> minutes.", 0.0),
 ("Over seven thousand five hundred litres!", "reveal", "Over <em>seven thousand<br>five hundred litres</em>!", 0.5),
 ("That's a cube of blood taller than you.", "explain", "That's a cube of blood<br><em>taller than you</em>.", 0.4),
 ("And here's the twist.", "explain", "And here's <em>the twist</em>.", 0.9),
 ("Your body only holds about five litres.", "explain", "Your body only holds<br>about <em>five litres</em>.", 0.0),
 ("So it's the same blood, again and again.", "explain", "So it's the <em>same blood</em>,<br>again and again.", 0.2),
 ("Every drop goes round about once a minute.", "explain", "Every drop goes round<br>about <em>once a minute</em>.", 0.2),
 ("That's around fifteen hundred laps a day.", "explain", "That's around <em>fifteen<br>hundred laps</em> a day.", 0.2),
 ("One small pump. Over seven tonnes a day.", "explain", "One small pump.<br><em>Over seven tonnes a day</em>.", 0.7),
 ("Follow for more.", "offer", "", 0.6)]
if __name__ == "__main__":
    import voice
    from soundlib import SR, place, N, whoosh, hit, chime, tickfx
    os.makedirs(BASE + "/work", exist_ok=True); lines = [(s[0], s[1]) for s in SCRIPT]
    _, tm = voice.speak_lines(lines, out=BASE + "/work/pump-voice.wav", lead=0.35)            # pass 1: natural layout
    at = []; shift = 0.0
    for (s, e), sc in zip(tm, SCRIPT): shift += sc[3]; at.append(round(s + shift, 3))              # pass 2: extra heart at each scene change
    path, tm = voice.speak_lines(lines, out=BASE + "/work/pump-voice.wav", at=at, lead=0.35)
    L = [t[0] for t in tm]; DUR = round(tm[-1][1] + 2.3, 1); n = int(DUR * SR); vo = np.zeros(n); v = voice.load(path)[:n]; vo[:len(v)] = v
    words = sum(len(s[0].split()) for s in SCRIPT)
    rng = np.random.default_rng(73)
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
    # beds: running pump water in the bathroom scenes, garden birds outside, a pad under each step, a soft pulse while the sums are done
    def thump(lvl=0.05):
        t = np.arange(int(0.16 * SR)) / SR; return np.sin(2 * np.pi * np.cumsum(70 * (1 + 0.8 * np.exp(-t * 40))) / SR) * np.exp(-t * 22) * lvl
    def beats(t0, t1, lvl):      # lub-dub at 75 a minute
        k = 0
        while t0 + k * 0.8 < t1 - 0.3: place(bed, thump(lvl), t0 + k * 0.8); place(bed, thump(lvl * 0.6), t0 + k * 0.8 + 0.26); k += 1
    beats(0.1, L[10] - 0.2, 0.05); beats(L[14], L[19] - 0.2, 0.045); place(bed, birds(L[14] - L[10], 0.006), L[10]); place(bed, birds(DUR - L[19] - 0.3, 0.006), L[19])
    place(bed, pad(["C3", "G3", "E4"], L[3] + 0.3, 0.4, 0.6, 0.032), 0.0)
    place(bed, pad(["A2", "E3", "C4", "G4"], L[7] - L[3] + 0.4, 0.4, 0.6, 0.03), L[3] - 0.2)
    place(bed, pad(["F2", "C3", "A3", "E4"], L[10] - L[7] + 0.4, 0.4, 0.5, 0.032), L[7] - 0.2)
    place(bed, pad(["G2", "D3", "B3", "F#4"], L[14] - L[10] + 0.4, 0.4, 0.5, 0.032), L[10] - 0.2)
    for k in range(int((L[12] - L[10]) / 0.5)): place(bed, tickfx(880 if k % 4 else 1320, 0.006), L[10] + k * 0.5, pan=(-0.3 if k % 2 else 0.3))
    place(bed, pad(["D2", "A2", "D3", "F3", "A3", "E4"], L[19] - L[14] + 0.4, 0.5, 1.2, 0.034), L[14] - 0.2)
    place(bed, pad(["C2", "G2", "C3", "E3", "G3", "D4"], DUR - L[19] + 0.2, 0.5, 2.2, 0.034), L[19] - 0.2); place(bed, shimmer(DUR - L[19] - 0.5, 0.012), L[19])
    # effects: a whoosh on each cut, a tick as each number lands, a pop for each bucket, a riser, hit and chime on the answer
    for k in (3, 7, 10, 14, 19, 20): place(fx, whoosh(0.5, 0.075), L[k] - 0.3)
    for k in (4, 8, 9, 11, 13, 15, 17, 18): place(fx, tickfx(1568 if k != 9 else 2093, 0.05), L[k] + 0.6)
    for q in range(6): place(fx, pop(600 + q * 60, 0.04), L[8] + 0.2 + q * (L[10] - L[8] - 1.0) / 6)
    place(fx, riser(1.0, 0.045), L[12] - 0.8); place(fx, hit(0.24), L[12] + 0.2); place(fx, chime(("C5", "G5", "C6"), 0.08), L[12] + 0.25)
    place(fx, hit(0.12), L[15] + 0.3); place(fx, chime(("D5", "A5", "D6"), 0.06), L[18] + 1.2)
    place(fx, riser(1.0, 0.03), L[20] - 1.0); place(fx, chime(("C5", "E5", "G5"), 0.05), L[20] + 0.1)
    e = np.sqrt(lp(vo ** 2, 6, 1).clip(0)); duck = 1 - 0.6 * np.clip(e / 0.05, 0, 1)
    fade = np.ones(n); fade[-int(0.7 * SR):] = np.linspace(1, 0, int(0.7 * SR))
    m = np.tanh(((bed + fx * 0.9) * duck[:, None] + vo[:, None] * 0.9) * fade[:, None] * 1.05); m = m / np.max(np.abs(m)) * 0.85
    with wave.open(BASE + "/work/pump.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
    caps = [[round(s - 0.05, 2), round(min(e + 0.25, (tm[k + 1][0] - 0.06) if k + 1 < len(tm) else e + 0.25), 2), SCRIPT[k][2]] for k, (s, e) in enumerate(tm) if SCRIPT[k][2]]
    p = BASE + "/pump.html"
    if os.path.exists(p):
        s = open(p, encoding="utf-8").read()
        for tag, val in (("L", json.dumps(L)), ("CAPS", json.dumps(caps, ensure_ascii=False)), ("DUR", str(DUR))):
            s, k = re.subn(r"/\*%s\*/.*?/\*END\*/" % tag, lambda _: "/*%s*/%s/*END*/" % (tag, val), s, flags=re.S); assert k == 1, tag
        open(p, "w", encoding="utf-8").write(s)
    json.dump(dict(L=L, DUR=DUR, times=tm, caps=caps, engine=voice.engines_used()), open(BASE + "/work/pump-times.json", "w"))
    ok = 45 <= DUR <= 60 and all(e <= tm[k + 1][0] for k, (s, e) in enumerate(tm[:-1]))
    print("all lines fit" if ok else "CHECK LENGTH/OVERLAP", "| DUR", DUR, "| words", words, "| voice", "+".join(voice.engines_used()), "\nL =", L)
