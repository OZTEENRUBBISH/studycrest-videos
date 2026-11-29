"""Narration + soundtrack for "You drop a hammer and a feather on the Moon. Which lands first?"  Writes work/hammer.wav,
and writes the line times, captions and length into hammer.html (between /*L*/, /*CAPS*/, /*DUR*/ markers).
The narration is built with ../voice.py (speak_lines): each line is (spoken text, role, caption html, pause before it).
Numbers (checked in ../../queue/sims/sims.json): g = 1.62 m/s2, h = 1.6 m, t = sqrt(2 x 1.6 / 1.62) = 1.405 s; Earth, no air: sqrt(3.2 / 9.80) = 0.571 s."""
import os, sys, re, json, wave, numpy as np
from scipy import signal
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(BASE))
SCRIPT = [
 ("You drop a hammer and a feather on the Moon.", "hook", "", 0.0),
 ("Which one lands first?", "hook", "", 0.0),
 ("On Earth, that's easy. The hammer wins.", "explain", "On Earth, that's easy.<br>The <em>hammer</em> wins.", 0.55),
 ("But only because air holds the feather back.", "explain", "But only because <em>air</em><br>holds the feather back.", 0.0),
 ("The Moon has almost no air at all.", "explain", "The Moon has<br>almost <em>no air</em> at all.", 0.55),
 ("So let's work it out.", "explain", "So let's <em>work it out</em>.", 0.0),
 ("Moon gravity is one point six two metres per second squared.", "explain", "Moon gravity is<br><em>1.62 m/s²</em>.", 0.3),
 ("You let go from one point six metres up.", "explain", "You let go from<br><em>1.6 metres</em> up.", 0.0),
 ("Fall time is the square root of two h over g.", "explain", "Fall time is the square root<br>of <em>2h over g</em>.", 0.0),
 ("That gives about one point four seconds.", "explain", "That gives about<br><em>1.4 seconds</em>.", 0.0),
 ("Now look. There's no mass in that equation!", "explain", "Now look. There's <em>no mass</em><br>in that equation!", 0.0),
 ("So they land at the very same moment.", "reveal", "So they land at the<br><em>very same moment</em>.", 0.45),
 ("In nineteen seventy one, Apollo fifteen tried it for real.", "explain", "In <em>1971</em>, Apollo 15<br>tried it for real.", 1.1),
 ("Commander David Scott let go of both together.", "explain", "Commander David Scott<br>let go of both together.", 0.0),
 ("Hammer and feather hit the dust side by side.", "explain", "Hammer and feather hit<br>the dust <em>side by side</em>.", 0.0),
 ("In a vacuum on Earth, it takes under point six seconds.", "explain", "In a vacuum on Earth, it takes<br>under <em>0.6 seconds</em>.", 0.8),
 ("Gravity doesn't care how heavy you are.", "explain", "Gravity doesn't care<br><em>how heavy you are</em>.", 0.8),
 ("Follow for more.", "offer", "", 0.6)]
if __name__ == "__main__":
    import voice
    from soundlib import SR, place, N, whoosh, hit, chime, tickfx
    os.makedirs(BASE + "/work", exist_ok=True); lines = [(s[0], s[1]) for s in SCRIPT]
    _, tm = voice.speak_lines(lines, out=BASE + "/work/hammer-voice.wav", lead=0.35)            # pass 1: natural layout
    at = []; shift = 0.0
    for (s, e), sc in zip(tm, SCRIPT): shift += sc[3]; at.append(round(s + shift, 3))            # pass 2: extra air at each scene change
    path, tm = voice.speak_lines(lines, out=BASE + "/work/hammer-voice.wav", at=at, lead=0.35)
    L = [t[0] for t in tm]; DUR = round(tm[-1][1] + 2.3, 1); n = int(DUR * SR); vo = np.zeros(n); v = voice.load(path)[:n]; vo[:len(v)] = v
    words = sum(len(s[0].split()) for s in SCRIPT)
    rng = np.random.default_rng(1971)
    def sos(kind, f, order=2): return signal.butter(order, f, kind, fs=SR, output="sos")
    def noise(d): return rng.normal(0, 1, int(d * SR))
    def lp(x, f, o=2): return signal.sosfilt(sos("lowpass", f, o), x)
    def bp(x, a, b): return signal.sosfilt(sos("bandpass", [a, b]), x)
    def env(d, a, r): t = np.arange(int(d * SR)) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.minimum(1, (d - t) / max(r, 1e-4)).clip(0)
    def pad(notes, d, a=1.0, r=1.4, lvl=0.03):
        t = np.arange(int(d * SR)) / SR; x = sum(np.sin(2 * np.pi * N(nm) * t + k * 1.3) + 0.3 * np.sin(2 * np.pi * N(nm) * 2.003 * t + k) + 0.1 * np.sin(2 * np.pi * N(nm) * 3.01 * t) for k, nm in enumerate(notes))
        return x * env(d, a, r) * lvl * (1 + 0.1 * np.sin(2 * np.pi * 0.23 * t))
    def shimmer(d, lvl=0.014, notes=("D5", "A5", "E6")):
        t = np.arange(int(d * SR)) / SR; return sum(np.sin(2 * np.pi * N(nm) * t * (1 + 0.002 * np.sin(2 * np.pi * (0.3 + k * 0.11) * t))) for k, nm in enumerate(notes)) * env(d, 0.8, 1.0) * lvl
    def hum(d, lvl=0.012): return lp(noise(d), 160, 3) * 3 * env(d, 0.6, 0.6) * lvl                   # the suit's own quiet rumble: the Moon itself is silent
    def birds(d, lvl=0.012):
        out = np.zeros(int(d * SR)); t0 = 0.2
        while t0 < d - 0.4:
            m = int(0.12 * SR); t = np.arange(m) / SR; f = rng.uniform(2600, 3900); c = np.sin(2 * np.pi * (f + 900 * np.sin(2 * np.pi * 14 * t)) * t) * np.sin(np.pi * t / 0.12) ** 2
            i = int(t0 * SR); out[i:i + m] += c[: len(out) - i]; t0 += rng.uniform(0.18, 0.7)
        return out * lvl
    def thud(lvl=0.5): t = np.arange(int(0.5 * SR)) / SR; return (np.sin(2 * np.pi * np.cumsum(70 + 90 * np.exp(-t * 30)) / SR) * np.exp(-t * 9) + bp(noise(0.5), 200, 1400) * np.exp(-t * 30) * 0.4) * lvl
    def riser(d=1.2, lvl=0.05): m = int(d * SR); t = np.arange(m) / SR; return (bp(noise(d), 1500, 7000) * 0.5 + np.sin(2 * np.pi * np.cumsum(np.linspace(200, 880, m)) / SR) * 0.4) * (t / d) ** 2.2 * lvl
    bed = np.zeros((n, 2)); fx = np.zeros((n, 2))
    # beds: space pad on the Moon, a brighter major pad and birds on Earth, a lift from the reveal on
    place(bed, pad(["D2", "A2", "F3", "C4"], L[2] + 0.3, 0.4, 0.6, 0.036), 0.0); place(bed, hum(L[2] + 0.2), 0.0)
    place(bed, pad(["F2", "C3", "A3", "E4"], L[4] - L[2] + 0.3, 0.4, 0.6, 0.03), L[2] - 0.2); place(bed, birds(L[4] - L[2] - 0.3), L[2])
    place(bed, pad(["D2", "A2", "F3", "A3"], L[11] - L[4] + 0.4, 0.5, 0.6, 0.034), L[4] - 0.2); place(bed, hum(L[11] - L[4]), L[4])
    for k in range(int((L[10] - L[6]) / 0.5)): place(bed, tickfx(880 if k % 4 else 1320, 0.008), L[6] + k * 0.5, pan=(-0.3 if k % 2 else 0.3))      # a soft pulse while the sum is worked out
    place(bed, pad(["D2", "A2", "D3", "F#3", "A3", "E4"], DUR - L[11] + 0.2, 0.5, 2.2, 0.036), L[11] - 0.2); place(bed, shimmer(L[15] - L[11], 0.011), L[11] + 0.3); place(bed, shimmer(DUR - L[16] - 0.5, 0.012, ("D5", "F#5", "A5")), L[16])
    # effects: a whoosh on each cut, ticks as each number lands, hits and chimes on the landings
    for k in (2, 4, 6, 11, 12, 15, 16): place(fx, whoosh(0.5, 0.075), L[k] - 0.3)
    place(fx, thud(0.45), L[2] + 1.95 + 0.571)                      # Earth: the hammer lands 0.57 s after the drop (drop at L[2] + 1.95 in hammer.html)
    for k in (6, 7, 8, 9): place(fx, tickfx(1568 if k < 9 else 2093, 0.05), L[k] + 0.25)
    place(fx, hit(0.26), L[10] + 0.9); place(fx, riser(1.0, 0.045), L[11] - 0.75)
    place(fx, thud(0.36), L[11] + 0.45 + 1.405); place(fx, chime(("D5", "A5", "D6"), 0.08), L[11] + 0.45 + 1.405 + 0.05)      # the Moon drop: 1.4 s, both together
    place(fx, tickfx(1175, 0.04), L[12] + 0.2); place(fx, thud(0.3), L[14] + 1.7); place(fx, chime(("A5", "D6", "F#6"), 0.06), L[14] + 1.75)
    place(fx, tickfx(1568, 0.05), L[15] + 1.6); place(fx, riser(1.0, 0.035), L[17] - 1.0); place(fx, chime(("D5", "F#5", "A5"), 0.05), L[17] + 0.1)
    e = np.sqrt(lp(vo ** 2, 6, 1).clip(0)); duck = 1 - 0.6 * np.clip(e / 0.05, 0, 1)
    fade = np.ones(n); fade[-int(0.7 * SR):] = np.linspace(1, 0, int(0.7 * SR))
    m = np.tanh(((bed + fx * 0.9) * duck[:, None] + vo[:, None] * 0.9) * fade[:, None] * 1.05); m = m / np.max(np.abs(m)) * 0.85
    with wave.open(BASE + "/work/hammer.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
    caps = [[round(s - 0.05, 2), round(min(e + 0.25, (tm[k + 1][0] - 0.06) if k + 1 < len(tm) else e + 0.25), 2), SCRIPT[k][2]] for k, (s, e) in enumerate(tm) if SCRIPT[k][2]]
    p = BASE + "/hammer.html"
    if os.path.exists(p):
        s = open(p, encoding="utf-8").read()
        for tag, val in (("L", json.dumps(L)), ("CAPS", json.dumps(caps, ensure_ascii=False)), ("DUR", str(DUR))):
            s, k = re.subn(r"/\*%s\*/.*?/\*END\*/" % tag, lambda _: "/*%s*/%s/*END*/" % (tag, val), s, flags=re.S); assert k == 1, tag
        open(p, "w", encoding="utf-8").write(s)
    json.dump(dict(L=L, DUR=DUR, times=tm, engine=voice.engines_used()), open(BASE + "/work/hammer-times.json", "w"))
    ok = 45 <= DUR <= 60 and all(e <= tm[k + 1][0] for k, (s, e) in enumerate(tm[:-1]))
    print("all lines fit" if ok else "CHECK LENGTH/OVERLAP", "| DUR", DUR, "| words", words, "| voice", "+".join(voice.engines_used()), "\nL =", L)
