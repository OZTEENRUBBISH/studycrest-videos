"""Narration + soundtrack for "How far away is the horizon?"  Writes work/horizon.wav,
and writes the line times, captions and length into horizon.html (between /*L*/, /*CAPS*/, /*DUR*/ markers).
The narration is built with ../voice.py (speak_lines): each line is (spoken text, role, caption html, pause before it).
Numbers (checked in ../../queue/sims/sims.json): Earth's mean radius R = 6,371 km (NASA Earth fact sheet); eyes h = 1.7 m above the water.
Pythagoras: (R + h)^2 = R^2 + d^2, so d^2 = 2Rh + h^2 and d = sqrt(2 x 6,371,000 x 1.7) = sqrt(21,661,400) = 4,654 m, said "about four point seven
kilometres" (h^2 = 2.89 changes nothing). At 5 km/h that is 56 minutes: "less than an hour's walk". From a 100 m cliff: sqrt(2 x 6,371,000 x 100) =
35,696 m, said "about thirty-six kilometres". Geometry only: the air bends light a little, which puts the real horizon about 8% further."""
import os, sys, re, json, wave, math, numpy as np
from scipy import signal
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(BASE))
R_M = 6371000; D1 = math.sqrt(2 * R_M * 1.7 + 1.7 ** 2); D2 = math.sqrt(2 * R_M * 100 + 100 ** 2)
assert 2 * R_M * 1.7 == 21661400 and round(math.sqrt(21661400)) == 4654 and round(D1 / 1000, 1) == 4.7 and D1 / 5000 < 1 and round(D2 / 1000) == 36
SCRIPT = [
 ("Stand on a beach and look out to sea.", "hook", "", 0.0),
 ("How far away is that horizon?", "hook", "", 0.0),
 ("It looks endless. But it isn't.", "explain", "It looks <em>endless</em>.<br>But it isn't.", 0.25),
 ("The Earth is a ball, so the sea curves away.", "explain", "The Earth is a ball,<br>so the sea <em>curves away</em>.", 0.5),
 ("Your eye line just touches that curve.", "explain", "Your eye line just<br><em>touches</em> that curve.", 0.0),
 ("And that point is your horizon.", "explain", "And that point<br>is <em>your horizon</em>.", 0.0),
 ("It makes a right-angled triangle with the Earth's centre.", "explain", "It makes a <em>right-angled triangle</em><br>with the Earth's centre.", 0.2),
 ("So Pythagoras gives a short rule.", "explain", "So <em>Pythagoras</em><br>gives a short rule.", 0.4),
 ("Two times the radius of the Earth, times your eye height.", "explain", "Two times <em>the radius of the Earth</em>,<br>times <em>your eye height</em>.", 0.0),
 ("Then take the square root.", "explain", "Then take<br><em>the square root</em>.", 0.0),
 ("The radius is six thousand three hundred and seventy-one kilometres.", "explain", "The radius is<br><em>6,371 kilometres</em>.", 0.0),
 ("Your eyes are about one point seven metres up.", "explain", "Your eyes are about<br><em>1.7 metres</em> up.", 0.0),
 ("Work it out, and you get...", "explain", "Work it out,<br>and you get...", 0.0),
 ("Only about four point seven kilometres!", "reveal", "Only about<br><em>4.7 kilometres</em>!", 0.45),
 ("That's less than an hour's walk away.", "explain", "That's less than<br><em>an hour's walk</em> away.", 0.3),
 ("It's why a ship sinks from view, hull first.", "explain", "It's why a ship sinks<br>from view, <em>hull first</em>.", 0.5),
 ("Now climb a cliff one hundred metres high.", "explain", "Now climb a cliff<br><em>100 metres</em> high.", 0.9),
 ("Your horizon jumps to about thirty-six kilometres.", "explain", "Your horizon jumps to<br>about <em>36 kilometres</em>.", 0.6),
 ("The higher you stand, the further you see.", "explain", "The higher you stand,<br><em>the further you see</em>.", 0.5),
 ("Follow for more.", "offer", "", 0.6)]
if __name__ == "__main__":
    import voice
    from soundlib import SR, place, N, whoosh, hit, chime, tickfx
    os.makedirs(BASE + "/work", exist_ok=True); lines = [(s[0], s[1]) for s in SCRIPT]
    _, tm = voice.speak_lines(lines, out=BASE + "/work/horizon-voice.wav", lead=0.35)            # pass 1: natural layout
    at = []; shift = 0.0
    for (s, e), sc in zip(tm, SCRIPT): shift += sc[3]; at.append(round(s + shift, 3))              # pass 2: extra speed at each scene change
    path, tm = voice.speak_lines(lines, out=BASE + "/work/horizon-voice.wav", at=at, lead=0.35)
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
    def surf(d, lvl=0.02):      # slow waves on the sand
        t = np.arange(int(d * SR)) / SR; return lp(noise(d), 900) * (0.55 + 0.45 * np.sin(2 * np.pi * t / 5.5 - 1.2)) ** 2 * env(d, 0.5, 0.8) * lvl
    # beds: surf and a warm pad on the beach; a cooler pad and a pulse while the sum is worked out; a lift from the reveal on
    place(bed, pad(["C3", "G3", "E4"], L[3] + 0.3, 0.4, 0.6, 0.032), 0.0); place(bed, surf(L[3] + 0.2, 0.03), 0.0); place(bed, birds(L[3], 0.004), 0.0)
    place(bed, pad(["A2", "E3", "C4", "G4"], L[7] - L[3] + 0.4, 0.4, 0.6, 0.03), L[3] - 0.2)
    place(bed, pad(["F2", "C3", "A3", "E4"], L[13] - L[7] + 0.4, 0.4, 0.5, 0.034), L[7] - 0.2)
    for k in range(int((L[13] - L[8]) / 0.5)): place(bed, tickfx(880 if k % 4 else 1320, 0.007), L[8] + k * 0.5, pan=(-0.3 if k % 2 else 0.3))
    place(bed, pad(["C2", "G2", "C3", "E3", "G3", "D4"], DUR - L[13] + 0.2, 0.5, 2.2, 0.036), L[13] - 0.2); place(bed, surf(DUR - L[13], 0.022), L[13]); place(bed, shimmer(L[16] - L[13], 0.011), L[13] + 0.3); place(bed, shimmer(DUR - L[16] - 0.5, 0.012, ("C5", "E5", "G5")), L[16])
    # effects: a whoosh on each cut, a tick as each line of the triangle and each number lands, a riser, hit and chime on the answers
    for k in (3, 7, 13, 15, 16): place(fx, whoosh(0.5, 0.075), L[k] - 0.3)
    for k in (4, 5, 6, 8, 9, 10, 11): place(fx, tickfx(1568, 0.05), L[k] + 0.5)
    place(fx, pop(700), L[5] + 0.9)
    place(fx, riser(1.4, 0.045), L[13] - 1.2); place(fx, hit(0.24), L[13] + 0.25); place(fx, chime(("C5", "G5", "C6"), 0.08), L[13] + 0.3)
    place(fx, riser(L[17] - L[16], 0.035), L[16]); place(fx, chime(("G5", "C6", "E6"), 0.06), L[17] + 0.9)
    place(fx, riser(1.0, 0.03), L[19] - 1.0); place(fx, chime(("C5", "E5", "G5"), 0.05), L[19] + 0.1)
    e = np.sqrt(lp(vo ** 2, 6, 1).clip(0)); duck = 1 - 0.6 * np.clip(e / 0.05, 0, 1)
    fade = np.ones(n); fade[-int(0.7 * SR):] = np.linspace(1, 0, int(0.7 * SR))
    m = np.tanh(((bed + fx * 0.9) * duck[:, None] + vo[:, None] * 0.9) * fade[:, None] * 1.05); m = m / np.max(np.abs(m)) * 0.85
    with wave.open(BASE + "/work/horizon.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
    caps = [[round(s - 0.05, 2), round(min(e + 0.25, (tm[k + 1][0] - 0.06) if k + 1 < len(tm) else e + 0.25), 2), SCRIPT[k][2]] for k, (s, e) in enumerate(tm) if SCRIPT[k][2]]
    p = BASE + "/horizon.html"
    if os.path.exists(p):
        s = open(p, encoding="utf-8").read()
        for tag, val in (("L", json.dumps(L)), ("CAPS", json.dumps(caps, ensure_ascii=False)), ("DUR", str(DUR))):
            s, k = re.subn(r"/\*%s\*/.*?/\*END\*/" % tag, lambda _: "/*%s*/%s/*END*/" % (tag, val), s, flags=re.S); assert k == 1, tag
        open(p, "w", encoding="utf-8").write(s)
    json.dump(dict(L=L, DUR=DUR, times=tm, caps=caps, engine=voice.engines_used()), open(BASE + "/work/horizon-times.json", "w"))
    ok = 45 <= DUR <= 60 and all(e <= tm[k + 1][0] for k, (s, e) in enumerate(tm[:-1]))
    print("all lines fit" if ok else "CHECK LENGTH/OVERLAP", "| DUR", DUR, "| words", words, "| voice", "+".join(voice.engines_used()), "\nL =", L)
