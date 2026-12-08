"""Narration + soundtrack for "How tall a mirror do you need to see your whole body?"  Writes work/mirror.wav,
and writes the line times, captions and length into mirror.html (between /*L*/, /*CAPS*/, /*DUR*/ markers).
The narration is built with ../voice.py (speak_lines): each line is (spoken text, role, caption html, pause before it).
Numbers (checked in ../../queue/sims/sims.json): the law of reflection (angle in = angle out) puts the bounce point level with the midpoint
between the thing you look at and your eye, because both are the same distance from the mirror. You: 170 cm tall, eyes at 160 cm.
Shoes (0) to eyes (160): bounce at 80 cm. Hair (170) to eyes (160): bounce at 165 cm. Mirror needed: 165 - 80 = 85 cm = 170 / 2, at any distance."""
import os, sys, re, json, wave, math, numpy as np
from scipy import signal
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(BASE))
HT, EYE = 170, 160; LO = (0 + EYE) / 2; HI = (HT + EYE) / 2
assert LO == 80 and HI == 165 and HI - LO == 85 == HT / 2
for d in (0.5, 1.2, 3.0, 10.0):      # any distance d: the ray from height h reflects at x = 0 where the angles are equal, i.e. on the line from the eye to the image point (-d, h)
    for h, want in ((0, 80), (HT, 165)): y = EYE + (h - EYE) * d / (2 * d); assert abs(y - want) < 1e-9
SCRIPT = [
 ("You want to see yourself, head to toe.", "hook", "", 0.0),
 ("How tall does the mirror have to be?", "hook", "", 0.0),
 ("As tall as you? Not even close!", "hook", "", 0.0),
 ("One rule solves it.", "explain", "<em>One rule</em> solves it.", 0.45),
 ("Light leaves a mirror at the angle it arrives.", "explain", "Light leaves a mirror<br><em>at the angle it arrives</em>.", 0.0),
 ("Say you're one hundred and seventy centimetres tall.", "explain", "Say you're<br><em>170 centimetres</em> tall.", 0.5),
 ("Your eyes are at one hundred and sixty.", "explain", "Your eyes are at<br><em>160 centimetres</em>.", 0.0),
 ("Light from your shoes has to reach your eyes.", "explain", "Light from <em>your shoes</em><br>has to reach your eyes.", 0.5),
 ("So it bounces exactly halfway up.", "explain", "So it bounces<br>exactly <em>halfway up</em>.", 0.0),
 ("That's eighty centimetres off the floor.", "explain", "That's <em>80 centimetres</em><br>off the floor.", 0.0),
 ("The mirror below that is wasted.", "explain", "The mirror below that<br>is <em>wasted</em>.", 0.1),
 ("It only shows you the floor.", "explain", "It only shows you<br><em>the floor</em>.", 0.0),
 ("Light from your hair bounces halfway too.", "explain", "Light from <em>your hair</em><br>bounces halfway too.", 0.5),
 ("That's at one hundred and sixty-five centimetres.", "explain", "That's at<br><em>165 centimetres</em>.", 0.0),
 ("One hundred and sixty-five minus eighty is...", "explain", "<em>165 − 80</em> is...", 0.3),
 ("Eighty-five centimetres. Exactly half your height!", "reveal", "<em>85 centimetres</em>. Exactly<br>half your height!", 0.45),
 ("Now step back. Does it change?", "explain", "Now <em>step back</em>.<br>Does it change?", 0.55),
 ("No! The bounce points never move.", "explain", "No! The bounce points<br><em>never move</em>.", 0.2),
 ("The light still bounces halfway up.", "explain", "The light still bounces<br><em>halfway up</em>.", 0.0),
 ("Half your height, wherever you stand.", "explain", "<em>Half your height</em>,<br>wherever you stand.", 0.5),
 ("Follow for more.", "offer", "", 0.6)]
if __name__ == "__main__":
    import voice
    from soundlib import SR, place, N, whoosh, hit, chime, tickfx
    os.makedirs(BASE + "/work", exist_ok=True); lines = [(s[0], s[1]) for s in SCRIPT]
    _, tm = voice.speak_lines(lines, out=BASE + "/work/mirror-voice.wav", lead=0.35)            # pass 1: natural layout
    at = []; shift = 0.0
    for (s, e), sc in zip(tm, SCRIPT): shift += sc[3]; at.append(round(s + shift, 3))              # pass 2: extra speed at each scene change
    path, tm = voice.speak_lines(lines, out=BASE + "/work/mirror-voice.wav", at=at, lead=0.35)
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
    def wind(d, lvl=0.02, f=500): return lp(noise(d), f) * env(d, 0.4, 0.6) * lvl * (0.7 + 0.3 * np.sin(2 * np.pi * np.arange(int(d * SR)) / SR / 3.1))
    def thump(lvl=0.2): t = np.arange(int(0.5 * SR)) / SR; return np.sin(2 * np.pi * np.cumsum(90 * np.exp(-t * 9) + 38) / SR) * np.exp(-t * 9) * lvl
    # beds: a warm shop pad for the question; a clear pad while the rays are worked out; a lift from the answer to the end
    place(bed, pad(["C3", "G3", "E4"], L[3] + 0.3, 0.4, 0.6, 0.032), 0.0)
    place(bed, pad(["A2", "E3", "C4", "G4"], L[7] - L[3] + 0.4, 0.4, 0.6, 0.03), L[3] - 0.2)
    place(bed, pad(["F2", "C3", "A3", "E4"], L[12] - L[7] + 0.4, 0.4, 0.6, 0.03), L[7] - 0.2)
    place(bed, pad(["G2", "D3", "B3", "F#4"], L[15] - L[12] + 0.4, 0.4, 0.6, 0.03), L[12] - 0.2); place(bed, shimmer(L[15] - L[12], 0.008, ("G5", "D6", "B5")), L[12])
    place(bed, pad(["C2", "G2", "C3", "E3", "G3", "D4"], DUR - L[15] + 0.2, 0.5, 2.2, 0.036), L[15] - 0.2); place(bed, shimmer(DUR - L[15] - 0.5, 0.012, ("C5", "E5", "G5")), L[15])
    # effects: a whoosh on each cut, a tick as each number lands, a pop where each ray bounces, a chime on each bounce height, a riser and hit on the answer
    for k in (3, 7, 12, 16, 19): place(fx, whoosh(0.5, 0.075), L[k] - 0.3)
    for k in (5, 6, 14): place(fx, tickfx(1568, 0.05), L[k] + 0.6)
    place(fx, pop(800), L[4] + 0.9)
    place(fx, pop(700), L[8] + 0.5); place(fx, chime(("D5", "A5", "D6"), 0.06), L[9] + 0.5); place(fx, whoosh(0.35, 0.04), L[10] + 0.7)
    place(fx, pop(1000), L[12] + 1.4); place(fx, chime(("E5", "B5", "E6"), 0.06), L[13] + 0.9)
    place(fx, riser(1.5, 0.045), L[15] - 1.3); place(fx, thump(0.16), L[15] + 0.1); place(fx, hit(0.22), L[15] + 0.2); place(fx, chime(("C5", "G5", "C6"), 0.08), L[15] + 0.3)
    place(fx, chime(("G5", "C6", "E6"), 0.06), L[17] + 0.4)
    place(fx, riser(1.0, 0.03), L[20] - 1.0); place(fx, chime(("C5", "E5", "G5"), 0.05), L[20] + 0.1)
    e = np.sqrt(lp(vo ** 2, 6, 1).clip(0)); duck = 1 - 0.6 * np.clip(e / 0.05, 0, 1)
    fade = np.ones(n); fade[-int(0.7 * SR):] = np.linspace(1, 0, int(0.7 * SR))
    m = np.tanh(((bed + fx * 0.9) * duck[:, None] + vo[:, None] * 0.9) * fade[:, None] * 1.05); m = m / np.max(np.abs(m)) * 0.85
    with wave.open(BASE + "/work/mirror.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
    caps = [[round(s - 0.05, 2), round(min(e + 0.25, (tm[k + 1][0] - 0.06) if k + 1 < len(tm) else e + 0.25), 2), SCRIPT[k][2]] for k, (s, e) in enumerate(tm) if SCRIPT[k][2]]
    p = BASE + "/mirror.html"
    if os.path.exists(p):
        s = open(p, encoding="utf-8").read()
        for tag, val in (("L", json.dumps(L)), ("CAPS", json.dumps(caps, ensure_ascii=False)), ("DUR", str(DUR))):
            s, k = re.subn(r"/\*%s\*/.*?/\*END\*/" % tag, lambda _: "/*%s*/%s/*END*/" % (tag, val), s, flags=re.S); assert k == 1, tag
        open(p, "w", encoding="utf-8").write(s)
    json.dump(dict(L=L, DUR=DUR, times=tm, caps=caps, engine=voice.engines_used()), open(BASE + "/work/mirror-times.json", "w"))
    ok = 45 <= DUR <= 60 and all(e <= tm[k + 1][0] for k, (s, e) in enumerate(tm[:-1]))
    print("all lines fit" if ok else "CHECK LENGTH/OVERLAP", "| DUR", DUR, "| words", words, "| voice", "+".join(voice.engines_used()), "\nL =", L)
