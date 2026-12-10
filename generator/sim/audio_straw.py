"""Narration + soundtrack for "How long a straw could you drink through?"  Writes work/straw.wav,
and writes the line times, captions and length into straw.html (between /*L*/, /*CAPS*/, /*DUR*/ markers).
The narration is built with ../voice.py (speak_lines): each line is (spoken text, role, caption html, pause before it).
Numbers (checked in ../../queue/sims/sims.json): standard atmosphere 101,325 Pa (defined); water 1,000 kg/m3; g 9.81 m/s2 (standard 9.80665).
A column of liquid presses with density x g x height, so the tallest column the air can hold up is h = P / (density x g):
101,325 / (1,000 x 9.80665) = 10.33 m ("about ten metres"; spoken sum 101,000 / 9,800 = 10.3). Mercury (13,595.1 kg/m3): 0.760 m = 76 cm, a barometer.
Balconies drawn 2.8 m apart with the mouth 1.55 m above each floor: 4.35, 7.15, 9.95, 12.75, 15.55 m, so the third balcony is the last one under 10.33 m."""
import os, sys, re, json, wave, math, numpy as np
from scipy import signal
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(BASE))
P = 101325; G = 9.80665; HW = P / (1000 * G); HM = P / (13595.1 * G); MOUTH = [2.8 * k + 1.55 for k in range(1, 6)]
assert 10.32 < HW < 10.34 and round(101000 / 9800, 1) == 10.3 and round(P / (1000 * 9.81), 1) == 10.3 and 1000 * 9.8 == 9800 and round(HM * 100) == 76 and MOUTH[2] < HW < MOUTH[3] and round(P, -3) == 101000
SCRIPT = [
 ("How long a straw could you drink through?", "hook", "", 0.0),
 ("Three floors up? Maybe ten?", "hook", "", 0.0),
 ("Let's work it out, step by step.", "explain", "Let's <em>work it out</em>,<br>step by step.", 0.4),
 ("First, you don't pull water up a straw.", "explain", "First, you <em>don't pull</em><br>water up a straw.", 0.45),
 ("You take the air out of it.", "explain", "You take the <em>air out</em> of it.", 0.0),
 ("Then the air outside pushes the water up.", "explain", "Then the air outside<br><em>pushes the water up</em>.", 0.0),
 ("That push is about one hundred and one thousand pascals.", "explain", "That push is about<br><em>101,000 pascals</em>.", 0.1),
 ("The water climbs until its weight pushes back as hard.", "explain", "The water climbs until its<br><em>weight pushes back</em> as hard.", 0.45),
 ("A water column presses with density, times gravity, times height.", "explain", "A water column presses with<br><em>density × gravity × height</em>.", 0.0),
 ("One hundred and one thousand, over nine thousand eight hundred.", "explain", "<em>101,000</em> over <em>9,800</em>.", 0.1),
 ("The limit? About ten metres!", "reveal", "The limit?<br>About <em>ten metres</em>!", 0.3),
 ("That's a balcony three floors up.", "explain", "That's a balcony<br><em>three floors up</em>.", 0.2),
 ("Higher than that, the water simply stops.", "explain", "Higher than that,<br>the water <em>simply stops</em>.", 0.2),
 ("Even a perfect vacuum can't lift it further.", "explain", "Even a <em>perfect vacuum</em><br>can't lift it further.", 0.2),
 ("And your mouth can't make one, so you'd stop sooner.", "explain", "And your mouth can't make one,<br>so you'd <em>stop sooner</em>.", 0.0),
 ("Swap the water for mercury, which is far denser.", "explain", "Swap the water for <em>mercury</em>,<br>which is far denser.", 0.5),
 ("Now the air holds up just seventy-six centimetres.", "explain", "Now the air holds up just<br><em>76 centimetres</em>.", 0.0),
 ("You never suck a drink up. The air pushes it.", "explain", "You never suck a drink up.<br><em>The air pushes it.</em>", 0.55),
 ("Follow for more.", "offer", "", 0.6)]
if __name__ == "__main__":
    import voice
    from soundlib import SR, place, N, whoosh, hit, chime, tickfx
    os.makedirs(BASE + "/work", exist_ok=True); lines = [(s[0], s[1]) for s in SCRIPT]
    _, tm = voice.speak_lines(lines, out=BASE + "/work/straw-voice.wav", lead=0.35)
    at = []; shift = 0.0
    for (s, e), sc in zip(tm, SCRIPT): shift += sc[3]; at.append(round(s + shift, 3))
    path, tm = voice.speak_lines(lines, out=BASE + "/work/straw-voice.wav", at=at, lead=0.35)
    L = [t[0] for t in tm]; DUR = round(tm[-1][1] + 2.3, 1); n = int(DUR * SR); vo = np.zeros(n); v = voice.load(path)[:n]; vo[:len(v)] = v
    words = sum(len(s[0].split()) for s in SCRIPT)
    rng = np.random.default_rng(1033)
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
    def pop(f=700, lvl=0.035): t = np.arange(int(0.09 * SR)) / SR; return np.sin(2 * np.pi * np.cumsum(f * (1 + 0.5 * np.exp(-t * 60))) / SR) * np.exp(-t * 38) * lvl
    def riser(d=1.2, lvl=0.05): m = int(d * SR); t = np.arange(m) / SR; return (bp(noise(d), 1500, 7000) * 0.5 + np.sin(2 * np.pi * np.cumsum(np.linspace(200, 880, m)) / SR) * 0.4) * (t / d) ** 2.2 * lvl
    def thump(lvl=0.2): t = np.arange(int(0.5 * SR)) / SR; return np.sin(2 * np.pi * np.cumsum(90 * np.exp(-t * 9) + 38) / SR) * np.exp(-t * 9) * lvl
    def slurp(d, lvl=0.03):      # water climbing a straw: bubbling band noise with a rising pitch
        m = int(d * SR); t = np.arange(m) / SR; x = bp(noise(d), 300, 1800) * (0.5 + 0.5 * np.sin(2 * np.pi * 17 * t) ** 2) + 0.4 * np.sin(2 * np.pi * np.cumsum(np.linspace(180, 520, m)) / SR); return x * env(d, 0.15, 0.3) * lvl
    bed = np.zeros((n, 2)); fx = np.zeros((n, 2))
    # beds: the street (birds and a warm pad), the close-up (thin high pad), the sum (builds), the answer, mercury, home
    place(bed, pad(["C3", "G3", "E4"], L[3] + 0.3, 0.4, 0.6, 0.03), 0.0); place(bed, birds(L[3], 0.009), 0.0)
    place(bed, pad(["A2", "E3", "C4", "G4"], L[7] - L[3] + 0.4, 0.4, 0.6, 0.03), L[3] - 0.2); place(bed, shimmer(L[7] - L[3], 0.011, ("A5", "E6", "C6")), L[3])
    place(bed, pad(["F2", "C3", "A3", "E4"], L[10] - L[7] + 0.4, 0.4, 0.6, 0.033), L[7] - 0.2)
    place(bed, pad(["G2", "D3", "B3", "F#4"], L[15] - L[10] + 0.4, 0.4, 0.6, 0.036), L[10] - 0.2); place(bed, birds(L[15] - L[10], 0.007), L[10])
    place(bed, pad(["E2", "B2", "G3", "D4"], L[17] - L[15] + 0.4, 0.3, 0.6, 0.034), L[15] - 0.2); place(bed, shimmer(L[17] - L[15], 0.01, ("E5", "B5", "G6")), L[15])
    place(bed, pad(["C2", "G2", "C3", "E3", "G3", "D4"], DUR - L[17] + 0.2, 0.5, 2.2, 0.036), L[17] - 0.2); place(bed, birds(DUR - L[17] - 0.5, 0.008), L[17]); place(bed, shimmer(DUR - L[17] - 0.5, 0.012, ("C5", "E5", "G5")), L[17])
    # effects: a whoosh on each cut, a slurp as water climbs, ticks as numbers land, a riser and hit on the answer, a chime on the summary
    for k in (3, 7, 15, 17): place(fx, whoosh(0.5, 0.075), L[k] - 0.3)
    place(fx, slurp(1.6, 0.03), L[5] + 0.3); place(fx, tickfx(1568, 0.05), L[6] + 0.6)
    place(fx, slurp(tm[9][1] - L[7], 0.022), L[7] + 0.2)
    for k in (8, 9): place(fx, tickfx(1760, 0.05), L[k] + 0.5)
    place(fx, riser(1.4, 0.045), L[10] - 1.2); place(fx, thump(0.2), L[10] + 0.75); place(fx, hit(0.24), L[10] + 0.85); place(fx, chime(("C5", "G5", "C6"), 0.08), L[10] + 0.9)
    place(fx, pop(900), L[11] + 0.5); place(fx, tickfx(2093, 0.05), L[13] + 0.6)
    place(fx, slurp(1.0, 0.02), L[16] + 0.2); place(fx, chime(("E5", "B5", "E6"), 0.06), L[16] + 1.5)
    place(fx, chime(("G5", "C6", "E6"), 0.06), L[17] + 1.6)
    place(fx, riser(1.0, 0.03), L[18] - 1.0); place(fx, chime(("C5", "E5", "G5"), 0.05), L[18] + 0.1)
    e = np.sqrt(lp(vo ** 2, 6, 1).clip(0)); duck = 1 - 0.6 * np.clip(e / 0.05, 0, 1)
    fade = np.ones(n); fade[-int(0.7 * SR):] = np.linspace(1, 0, int(0.7 * SR))
    m = np.tanh(((bed + fx * 0.9) * duck[:, None] + vo[:, None] * 0.9) * fade[:, None] * 1.05); m = m / np.max(np.abs(m)) * 0.85
    with wave.open(BASE + "/work/straw.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
    caps = [[round(s - 0.05, 2), round(min(e + 0.25, (tm[k + 1][0] - 0.06) if k + 1 < len(tm) else e + 0.25), 2), SCRIPT[k][2]] for k, (s, e) in enumerate(tm) if SCRIPT[k][2]]
    p = BASE + "/straw.html"
    if os.path.exists(p):
        s = open(p, encoding="utf-8").read()
        for tag, val in (("L", json.dumps(L)), ("CAPS", json.dumps(caps, ensure_ascii=False)), ("DUR", str(DUR))):
            s, k = re.subn(r"/\*%s\*/.*?/\*END\*/" % tag, lambda _: "/*%s*/%s/*END*/" % (tag, val), s, flags=re.S); assert k == 1, tag
        open(p, "w", encoding="utf-8").write(s)
    json.dump(dict(L=L, DUR=DUR, times=tm, caps=caps, engine=voice.engines_used()), open(BASE + "/work/straw-times.json", "w"))
    ok = 45 <= DUR <= 60 and all(e <= tm[k + 1][0] for k, (s, e) in enumerate(tm[:-1]))
    print("all lines fit" if ok else "CHECK LENGTH/OVERLAP", "| DUR", DUR, "| words", words, "| voice", "+".join(voice.engines_used()), "\nL =", L)
