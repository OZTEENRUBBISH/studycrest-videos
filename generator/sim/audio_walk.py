"""Narration + soundtrack for "How long would it take to walk to the Moon?"  Writes work/walk.wav,
and writes the line times, captions and length into walk.html (between /*L*/, /*CAPS*/, /*DUR*/ markers).
The narration is built with ../voice.py (speak_lines): each line is (spoken text, role, caption html, pause before it).
Numbers (checked in ../../queue/sims/sims.json): the Moon is on average 384,400 km away (NASA Moon Facts). Walking pace taken as 5 km/h (an assumption,
said as such). 384,400 / 5 = 76,880 hours; / 24 = 3,203.3 days; / 365.25 = 8.77 years ("almost nine") with no stops. At 8 hours a day:
76,880 / 8 = 9,610 days = 26.3 years ("about twenty-six"); 15 + 26 = 41. Apollo 11: lunar orbit insertion 75 h 50 min after launch ("about three days")."""
import os, sys, re, json, wave, math, numpy as np
from scipy import signal
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(BASE))
D = 384400; V5 = 5; H = D / V5; DAYS = H / 24; YRS = DAYS / 365.25; D8 = H / 8; Y8 = D8 / 365.25; AP = 75 + 49 / 60 + 50 / 3600
assert H == 76880 and int(DAYS) == 3203 and round(DAYS) == 3203 and 8.7 < YRS < 8.8 and D8 == 9610 and round(Y8) == 26 and 26.2 < Y8 < 26.4 and 15 + 26 == 41 and 3.1 < AP / 24 < 3.2 and 1.2 < D / 299792.458 < 1.3
SCRIPT = [
 ("The Moon is right there. Could you walk it?", "hook", "", 0.0),
 ("So how long would that walk take?", "hook", "", 0.0),
 ("Let's work it out, step by step.", "explain", "Let's <em>work it out</em>,<br>step by step.", 0.45),
 ("Start with the distance to the Moon.", "explain", "Start with the <em>distance</em><br>to the Moon.", 0.3),
 ("On average, three hundred and eighty-four thousand four hundred kilometres.", "explain", "On average,<br><em>384,400 kilometres</em>.", 0.0),
 ("A brisk walk is five kilometres an hour.", "explain", "A brisk walk is<br><em>5 kilometres an hour</em>.", 0.5),
 ("Time is distance divided by speed.", "explain", "Time is <em>distance</em><br>divided by <em>speed</em>.", 0.0),
 ("Now divide the distance by five.", "explain", "Now divide the distance<br><em>by five</em>.", 0.0),
 ("Seventy-six thousand eight hundred and eighty hours.", "explain", "<em>76,880 hours</em>.", 0.1),
 ("Divide by twenty-four to get days.", "explain", "Divide by <em>24</em><br>to get days.", 0.45),
 ("That's three thousand two hundred and three days.", "explain", "That's<br><em>3,203 days</em>.", 0.0),
 ("Almost nine years, without a single stop.", "explain", "Almost <em>nine years</em>,<br>without a single stop.", 0.1),
 ("No sleep. No meals. No rest days.", "explain", "No sleep. No meals.<br>No rest days.", 0.0),
 ("Nobody could keep that up.", "explain", "Nobody could<br>keep that up.", 0.0),
 ("Walk eight hours a day instead?", "explain", "Walk <em>eight hours a day</em><br>instead?", 0.5),
 ("That's nine thousand six hundred and ten days.", "explain", "That's<br><em>9,610 days</em>.", 0.0),
 ("Then it takes about twenty-six years!", "reveal", "Then it takes about<br><em>26 years</em>!", 0.4),
 ("Set off at fifteen. Arrive at forty-one.", "explain", "Set off at <em>15</em>.<br>Arrive at <em>41</em>.", 0.2),
 ("The Apollo eleven crew took about three days.", "explain", "The Apollo 11 crew took<br>about <em>three days</em>.", 0.55),
 ("Light makes the trip in just over a second.", "explain", "Light makes the trip in<br><em>just over a second</em>.", 0.1),
 ("The Moon looks close. It really isn't.", "explain", "The Moon looks close.<br>It <em>really isn't</em>.", 0.55),
 ("Follow for more.", "offer", "", 0.6)]
if __name__ == "__main__":
    import voice
    from soundlib import SR, place, N, whoosh, hit, chime, tickfx
    os.makedirs(BASE + "/work", exist_ok=True); lines = [(s[0], s[1]) for s in SCRIPT]
    _, tm = voice.speak_lines(lines, out=BASE + "/work/walk-voice.wav", lead=0.35)            # pass 1: natural layout
    at = []; shift = 0.0
    for (s, e), sc in zip(tm, SCRIPT): shift += sc[3]; at.append(round(s + shift, 3))              # pass 2: extra speed at each scene change
    path, tm = voice.speak_lines(lines, out=BASE + "/work/walk-voice.wav", at=at, lead=0.35)
    L = [t[0] for t in tm]; DUR = round(tm[-1][1] + 2.3, 1); n = int(DUR * SR); vo = np.zeros(n); v = voice.load(path)[:n]; vo[:len(v)] = v
    words = sum(len(s[0].split()) for s in SCRIPT)
    rng = np.random.default_rng(384)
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
    def pop(f=700, lvl=0.035):      # a soft rubbery "boop" as speed join the bunch
        t = np.arange(int(0.09 * SR)) / SR; return np.sin(2 * np.pi * np.cumsum(f * (1 + 0.5 * np.exp(-t * 60))) / SR) * np.exp(-t * 38) * lvl
    def riser(d=1.2, lvl=0.05): m = int(d * SR); t = np.arange(m) / SR; return (bp(noise(d), 1500, 7000) * 0.5 + np.sin(2 * np.pi * np.cumsum(np.linspace(200, 880, m)) / SR) * 0.4) * (t / d) ** 2.2 * lvl
    bed = np.zeros((n, 2)); fx = np.zeros((n, 2))
    def wind(d, lvl=0.02, f=500): return lp(noise(d), f) * env(d, 0.4, 0.6) * lvl * (0.7 + 0.3 * np.sin(2 * np.pi * np.arange(int(d * SR)) / SR / 3.1))
    def thump(lvl=0.2): t = np.arange(int(0.5 * SR)) / SR; return np.sin(2 * np.pi * np.cumsum(90 * np.exp(-t * 9) + 38) / SR) * np.exp(-t * 9) * lvl
    # beds: night beach (surf and a warm pad), the map (thin high pad), the long walk (a steady pulse that builds), the answer, home again
    def surf(d, lvl=0.03): t = np.arange(int(d * SR)) / SR; return lp(noise(d), 900) * (0.45 + 0.55 * np.sin(2 * np.pi * t / 5.2) ** 2) * env(d, 0.3, 0.6) * lvl
    def steps(d, lvl=0.035):
        out = np.zeros(int(d * SR)); t0 = 0.1
        while t0 < d - 0.3:
            m = int(0.07 * SR); tt = np.arange(m) / SR; c = lp(rng.normal(0, 1, m), 1400) * np.exp(-tt * 60); i = int(t0 * SR); out[i:i + m] += c[: len(out) - i]; t0 += 0.52
        return out * lvl
    place(bed, pad(["C3", "G3", "E4"], L[3] + 0.3, 0.4, 0.6, 0.03), 0.0); place(bed, surf(L[3] + 0.2, 0.03), 0.0)
    place(bed, pad(["A2", "E3", "C4", "G4"], L[5] - L[3] + 0.4, 0.4, 0.6, 0.03), L[3] - 0.2); place(bed, shimmer(L[5] - L[3], 0.012, ("A5", "E6", "C6")), L[3])
    place(bed, pad(["F2", "C3", "A3", "E4"], L[9] - L[5] + 0.4, 0.4, 0.6, 0.032), L[5] - 0.2); place(bed, steps(L[9] - L[5], 0.03), L[5])
    place(bed, pad(["D2", "A2", "F3", "C4"], L[14] - L[9] + 0.4, 0.4, 0.6, 0.034), L[9] - 0.2); place(bed, steps(L[14] - L[9], 0.03), L[9]); place(bed, shimmer(L[14] - L[9], 0.01, ("D5", "A5", "F6")), L[9])
    place(bed, pad(["G2", "D3", "B3", "F#4"], L[18] - L[14] + 0.4, 0.4, 0.6, 0.036), L[14] - 0.2); place(bed, steps(L[18] - L[14], 0.03), L[14])
    place(bed, pad(["E2", "B2", "G3", "D4"], L[20] - L[18] + 0.4, 0.3, 0.6, 0.036), L[18] - 0.2)
    place(bed, pad(["C2", "G2", "C3", "E3", "G3", "D4"], DUR - L[20] + 0.2, 0.5, 2.2, 0.036), L[20] - 0.2); place(bed, surf(DUR - L[20], 0.022), L[20]); place(bed, shimmer(DUR - L[20] - 0.5, 0.012, ("C5", "E5", "G5")), L[20])
    # effects: a whoosh on each cut, a tick as each number lands, chimes on the results, a riser and hit on the answer, a rocket pass for Apollo
    for k in (3, 5, 9, 14, 18, 20): place(fx, whoosh(0.5, 0.075), L[k] - 0.3)
    for k in (4, 6, 7, 9, 15): place(fx, tickfx(1568, 0.05), L[k] + 0.5)
    place(fx, pop(900), L[8] + 0.2); place(fx, chime(("D5", "A5", "D6"), 0.06), L[8] + 1.2)
    place(fx, pop(700), L[10] + 0.2); place(fx, chime(("E5", "B5", "E6"), 0.06), L[10] + 1.2)
    place(fx, chime(("F5", "C6", "F6"), 0.05), L[11] + 0.5)
    place(fx, riser(1.5, 0.045), L[16] - 1.3); place(fx, thump(0.2), L[16] + 0.9); place(fx, hit(0.24), L[16] + 1.0); place(fx, chime(("C5", "G5", "C6"), 0.08), L[16] + 1.05)
    place(fx, tickfx(1760, 0.05), L[17] + 0.4); place(fx, tickfx(2093, 0.05), L[17] + 1.3)
    place(fx, bp(noise(2.2), 300, 3000) * env(2.2, 1.0, 1.1) * 0.05, L[18] + 0.3)
    place(fx, tickfx(2349, 0.05), L[19] + 1.0)
    place(fx, chime(("G5", "C6", "E6"), 0.06), L[20] + 1.6)
    place(fx, riser(1.0, 0.03), L[21] - 1.0); place(fx, chime(("C5", "E5", "G5"), 0.05), L[21] + 0.1)
    e = np.sqrt(lp(vo ** 2, 6, 1).clip(0)); duck = 1 - 0.6 * np.clip(e / 0.05, 0, 1)
    fade = np.ones(n); fade[-int(0.7 * SR):] = np.linspace(1, 0, int(0.7 * SR))
    m = np.tanh(((bed + fx * 0.9) * duck[:, None] + vo[:, None] * 0.9) * fade[:, None] * 1.05); m = m / np.max(np.abs(m)) * 0.85
    with wave.open(BASE + "/work/walk.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
    caps = [[round(s - 0.05, 2), round(min(e + 0.25, (tm[k + 1][0] - 0.06) if k + 1 < len(tm) else e + 0.25), 2), SCRIPT[k][2]] for k, (s, e) in enumerate(tm) if SCRIPT[k][2]]
    p = BASE + "/walk.html"
    if os.path.exists(p):
        s = open(p, encoding="utf-8").read()
        for tag, val in (("L", json.dumps(L)), ("CAPS", json.dumps(caps, ensure_ascii=False)), ("DUR", str(DUR))):
            s, k = re.subn(r"/\*%s\*/.*?/\*END\*/" % tag, lambda _: "/*%s*/%s/*END*/" % (tag, val), s, flags=re.S); assert k == 1, tag
        open(p, "w", encoding="utf-8").write(s)
    json.dump(dict(L=L, DUR=DUR, times=tm, caps=caps, engine=voice.engines_used()), open(BASE + "/work/walk-times.json", "w"))
    ok = 45 <= DUR <= 60 and all(e <= tm[k + 1][0] for k, (s, e) in enumerate(tm[:-1]))
    print("all lines fit" if ok else "CHECK LENGTH/OVERLAP", "| DUR", DUR, "| words", words, "| voice", "+".join(voice.engines_used()), "\nL =", L)
