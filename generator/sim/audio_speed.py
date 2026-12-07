"""Narration + soundtrack for "How fast are you moving right now, sitting still?"  Writes work/speed.wav,
and writes the line times, captions and length into speed.html (between /*L*/, /*CAPS*/, /*DUR*/ markers).
The narration is built with ../voice.py (speak_lines): each line is (spoken text, role, caption html, pause before it).
Numbers (checked in ../../queue/sims/sims.json): equator 40,075 km, one turn in 24 h -> 40,075 / 24 = 1,670 km/h (sound: 343 m/s = 1,235 km/h);
one orbit 940,000,000 km, one year 365.25 x 24 = 8,766 h -> 940,000,000 / 8,766 = 107,232 km/h (said "about a hundred and seven thousand"),
/ 3,600 = 29.8 km every second (said "about thirty")."""
import os, sys, re, json, wave, numpy as np
from scipy import signal
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(BASE))
assert round(40075 / 24) == 1670 and 343 * 3.6 < 1670 and 365.25 * 24 == 8766 and 107000 < 940e6 / 8766 < 107500 and 29.5 < 940e6 / 8766 / 3600 < 30
SCRIPT = [
 ("You're sitting perfectly still. Or are you?", "hook", "", 0.0),
 ("How fast are you really moving right now?", "hook", "", 0.0),
 ("Start with the spin. Say you're on the equator.", "explain", "Start with <em>the spin</em>.<br>Say you're on the equator.", 0.5),
 ("Round the equator is about forty thousand kilometres.", "explain", "Round the equator is about<br><em>40,000 kilometres</em>.", 0.0),
 ("And the Earth turns once every twenty-four hours.", "explain", "And the Earth turns once<br>every <em>24 hours</em>.", 0.0),
 ("So divide the distance by the time.", "explain", "So divide <em>the distance</em><br>by <em>the time</em>.", 0.0),
 ("About one thousand six hundred and seventy kilometres an hour!", "explain", "About <em>1,670 kilometres</em><br>an hour!", 0.0),
 ("That's faster than the speed of sound!", "explain", "That's faster than<br><em>the speed of sound</em>!", 0.0),
 ("But the Earth is also racing around the Sun.", "explain", "But the Earth is also<br>racing <em>around the Sun</em>.", 0.5),
 ("One lap is nine hundred and forty million kilometres.", "explain", "One lap is<br><em>940 million kilometres</em>.", 0.0),
 ("One year is eight thousand seven hundred and sixty-six hours.", "explain", "One year is<br><em>8,766 hours</em>.", 0.0),
 ("Divide the lap by the hours.", "explain", "Divide <em>the lap</em><br>by <em>the hours</em>.", 0.0),
 ("About a hundred and seven thousand kilometres an hour!", "reveal", "About <em>107,000 kilometres</em><br>an hour!", 0.45),
 ("That's about thirty kilometres every second.", "explain", "That's about <em>30 kilometres</em><br>every second.", 0.5),
 ("So why can't you feel any of it?", "explain", "So why can't you<br><em>feel</em> any of it?", 0.7),
 ("Because the speed is steady. Nothing's changing.", "explain", "Because the speed is <em>steady</em>.<br>Nothing's changing.", 0.0),
 ("Like a smooth flight, you only feel changes.", "explain", "Like a smooth flight,<br>you only feel <em>changes</em>.", 0.0),
 ("Sitting still? You never have, not once.", "explain", "Sitting still? You never have,<br><em>not once</em>.", 0.6),
 ("Follow for more.", "offer", "", 0.6)]
if __name__ == "__main__":
    import voice
    from soundlib import SR, place, N, whoosh, hit, chime, tickfx
    os.makedirs(BASE + "/work", exist_ok=True); lines = [(s[0], s[1]) for s in SCRIPT]
    _, tm = voice.speak_lines(lines, out=BASE + "/work/speed-voice.wav", lead=0.35)            # pass 1: natural layout
    at = []; shift = 0.0
    for (s, e), sc in zip(tm, SCRIPT): shift += sc[3]; at.append(round(s + shift, 3))              # pass 2: extra speed at each scene change
    path, tm = voice.speak_lines(lines, out=BASE + "/work/speed-voice.wav", at=at, lead=0.35)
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
    def pop(f=700, lvl=0.035):      # a soft rubbery "boop" as speed join the bunch
        t = np.arange(int(0.09 * SR)) / SR; return np.sin(2 * np.pi * np.cumsum(f * (1 + 0.5 * np.exp(-t * 60))) / SR) * np.exp(-t * 38) * lvl
    def riser(d=1.2, lvl=0.05): m = int(d * SR); t = np.arange(m) / SR; return (bp(noise(d), 1500, 7000) * 0.5 + np.sin(2 * np.pi * np.cumsum(np.linspace(200, 880, m)) / SR) * 0.4) * (t / d) ** 2.2 * lvl
    bed = np.zeros((n, 2)); fx = np.zeros((n, 2))
    # beds: a calm living-room pad; a pulse while each sum is worked out; a deep space pad for the orbit; a lift from the reveal on
    place(bed, pad(["C3", "G3", "E4"], L[2] + 0.3, 0.4, 0.6, 0.034), 0.0); place(bed, birds(L[2], 0.005), 0.0)
    place(bed, pad(["A2", "E3", "C4", "G4"], L[8] - L[2] + 0.4, 0.4, 0.6, 0.03), L[2] - 0.2)
    place(bed, pad(["F2", "C3", "A3", "E4"], L[12] - L[8] + 0.4, 0.4, 0.5, 0.034), L[8] - 0.2)
    for k in range(int((L[7] - L[3]) / 0.5)): place(bed, tickfx(880 if k % 4 else 1320, 0.007), L[3] + k * 0.5, pan=(-0.3 if k % 2 else 0.3))
    for k in range(int((L[12] - L[9]) / 0.5)): place(bed, tickfx(880 if k % 4 else 1320, 0.007), L[9] + k * 0.5, pan=(-0.3 if k % 2 else 0.3))
    place(bed, pad(["C2", "G2", "C3", "E3", "G3", "D4"], DUR - L[12] + 0.2, 0.5, 2.2, 0.036), L[12] - 0.2); place(bed, shimmer(L[14] - L[12], 0.011), L[12] + 0.3); place(bed, shimmer(DUR - L[17] - 0.5, 0.012, ("C5", "E5", "G5")), L[17]); place(bed, birds(L[17] - L[14], 0.005), L[14])
    # effects: a whoosh on each cut, a tick as each number lands, a riser, hit and chime on each answer
    for k in (2, 8, 12, 14, 17): place(fx, whoosh(0.5, 0.075), L[k] - 0.3)
    for k in (3, 4, 9, 10): place(fx, tickfx(1568, 0.05), L[k] + 0.6)
    place(fx, riser(0.8, 0.03), L[6] - 0.7); place(fx, chime(("G5", "C6", "E6"), 0.06), L[6] + 0.3); place(fx, whoosh(0.7, 0.05), L[7] + 0.2)
    place(fx, riser(1.0, 0.045), L[12] - 0.8); place(fx, hit(0.24), L[12] + 0.25); place(fx, chime(("C5", "G5", "C6"), 0.08), L[12] + 0.3)
    place(fx, whoosh(0.9, 0.05), L[13] + 0.3); place(fx, riser(1.2, 0.03), L[17] - 0.4)
    place(fx, riser(1.0, 0.03), L[18] - 1.0); place(fx, chime(("C5", "E5", "G5"), 0.05), L[18] + 0.1)
    e = np.sqrt(lp(vo ** 2, 6, 1).clip(0)); duck = 1 - 0.6 * np.clip(e / 0.05, 0, 1)
    fade = np.ones(n); fade[-int(0.7 * SR):] = np.linspace(1, 0, int(0.7 * SR))
    m = np.tanh(((bed + fx * 0.9) * duck[:, None] + vo[:, None] * 0.9) * fade[:, None] * 1.05); m = m / np.max(np.abs(m)) * 0.85
    with wave.open(BASE + "/work/speed.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
    caps = [[round(s - 0.05, 2), round(min(e + 0.25, (tm[k + 1][0] - 0.06) if k + 1 < len(tm) else e + 0.25), 2), SCRIPT[k][2]] for k, (s, e) in enumerate(tm) if SCRIPT[k][2]]
    p = BASE + "/speed.html"
    if os.path.exists(p):
        s = open(p, encoding="utf-8").read()
        for tag, val in (("L", json.dumps(L)), ("CAPS", json.dumps(caps, ensure_ascii=False)), ("DUR", str(DUR))):
            s, k = re.subn(r"/\*%s\*/.*?/\*END\*/" % tag, lambda _: "/*%s*/%s/*END*/" % (tag, val), s, flags=re.S); assert k == 1, tag
        open(p, "w", encoding="utf-8").write(s)
    json.dump(dict(L=L, DUR=DUR, times=tm, caps=caps, engine=voice.engines_used()), open(BASE + "/work/speed-times.json", "w"))
    ok = 45 <= DUR <= 60 and all(e <= tm[k + 1][0] for k, (s, e) in enumerate(tm[:-1]))
    print("all lines fit" if ok else "CHECK LENGTH/OVERLAP", "| DUR", DUR, "| words", words, "| voice", "+".join(voice.engines_used()), "\nL =", L)
