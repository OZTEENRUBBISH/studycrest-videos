"""Narration + soundtrack for "How hard would you have to throw a ball so it never came down?"  Writes work/orbit.wav,
and writes the line times, captions and length into orbit.html (between /*L*/, /*CAPS*/, /*DUR*/ markers).
The narration is built with ../voice.py (speak_lines): each line is (spoken text, role, caption html, pause before it).
Numbers (checked in ../../queue/sims/sims.json): g = 9.81 m/s2, so a ball falls 4.9 m in its first second; Earth's radius 6,371 km, so the ground
drops 8000^2 / (2 x 6,371,000) = 5.0 m below a level line every 8 km; orbital speed at the surface sqrt(g R) = 7.9 km/s = 28,460 km/h; one lap
2 pi R / v = 84.4 min; fastest recorded pitch 105.8 mph = 170.3 km/h (Guinness); space station about 28,000 km/h, a lap about every 90 minutes (NASA)."""
import os, sys, re, json, wave, numpy as np
from scipy import signal
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(BASE))
SCRIPT = [
 ("Could you throw a ball so hard it never lands?", "hook", "", 0.0),
 ("Let's work it out!", "hook", "", 0.0),
 ("Throw a ball sideways, and gravity pulls it down.", "explain", "Throw a ball sideways,<br>and <em>gravity</em> pulls it down.", 0.55),
 ("In one second, it falls about five metres.", "explain", "In one second, it falls<br>about <em>five metres</em>.", 0.0),
 ("Throw harder, and it lands further away.", "explain", "Throw harder, and it<br>lands <em>further away</em>.", 0.0),
 ("But the Earth isn't flat. It curves!", "explain", "But the Earth isn't flat.<br>It <em>curves</em>!", 0.55),
 ("Every eight kilometres, the ground drops five metres.", "explain", "Every <em>8 kilometres</em>, the<br>ground drops <em>5 metres</em>.", 0.0),
 ("So cover eight kilometres in that one second.", "explain", "So cover <em>8 kilometres</em><br>in that one second.", 0.3),
 ("The ball falls five metres. So does the ground!", "explain", "The ball falls 5 metres.<br><em>So does the ground</em>!", 0.0),
 ("It keeps falling, but never gets any closer.", "explain", "It keeps falling, but<br><em>never gets any closer</em>.", 0.0),
 ("That's eight kilometres every single second.", "explain", "That's <em>8 kilometres</em><br>every single second.", 0.3),
 ("About twenty-eight thousand kilometres an hour!", "reveal", "About <em>28,000</em><br>kilometres an hour!", 0.45),
 ("The fastest pitch ever was about a hundred and seventy.", "explain", "The fastest pitch ever<br>was about <em>170</em>.", 1.0),
 ("With no air, your ball would circle the Earth.", "explain", "With no air, your ball<br>would <em>circle the Earth</em>.", 0.6),
 ("One lap takes about eighty-four minutes.", "explain", "One lap takes about<br><em>84 minutes</em>.", 0.0),
 ("That's all an orbit is. Falling, and missing the ground.", "explain", "That's all an orbit is. Falling,<br>and <em>missing the ground</em>.", 0.7),
 ("The space station is doing it right now.", "explain", "The <em>space station</em><br>is doing it right now.", 0.7),
 ("Astronauts float because they never stop falling.", "explain", "Astronauts float because<br>they <em>never stop falling</em>.", 0.5),
 ("Follow for more.", "offer", "", 0.6)]
if __name__ == "__main__":
    import voice
    from soundlib import SR, place, N, whoosh, hit, chime, tickfx
    os.makedirs(BASE + "/work", exist_ok=True); lines = [(s[0], s[1]) for s in SCRIPT]
    _, tm = voice.speak_lines(lines, out=BASE + "/work/orbit-voice.wav", lead=0.35)            # pass 1: natural layout
    at = []; shift = 0.0
    for (s, e), sc in zip(tm, SCRIPT): shift += sc[3]; at.append(round(s + shift, 3))              # pass 2: extra air at each scene change
    path, tm = voice.speak_lines(lines, out=BASE + "/work/orbit-voice.wav", at=at, lead=0.35)
    L = [t[0] for t in tm]; DUR = round(tm[-1][1] + 2.3, 1); n = int(DUR * SR); vo = np.zeros(n); v = voice.load(path)[:n]; vo[:len(v)] = v
    words = sum(len(s[0].split()) for s in SCRIPT)
    rng = np.random.default_rng(7906)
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
    def pop(f=700, lvl=0.035):      # a soft rubbery "boop" as orbit join the bunch
        t = np.arange(int(0.09 * SR)) / SR; return np.sin(2 * np.pi * np.cumsum(f * (1 + 0.5 * np.exp(-t * 60))) / SR) * np.exp(-t * 38) * lvl
    def riser(d=1.2, lvl=0.05): m = int(d * SR); t = np.arange(m) / SR; return (bp(noise(d), 1500, 7000) * 0.5 + np.sin(2 * np.pi * np.cumsum(np.linspace(200, 880, m)) / SR) * 0.4) * (t / d) ** 2.2 * lvl
    def surf(d, lvl=0.02):      # slow waves on the beach
        t = np.arange(int(d * SR)) / SR; return lp(noise(d), 900) * (0.55 + 0.45 * np.sin(2 * np.pi * 0.13 * t - 1.2)) ** 2 * env(d, 0.5, 0.8) * lvl
    def swish(lvl=0.06): m = int(0.32 * SR); t = np.arange(m) / SR; return bp(noise(0.32), 900, 5200) * np.sin(np.pi * t / 0.32) ** 2 * lvl      # the arm coming over
    def thud(lvl=0.05): t = np.arange(int(0.16 * SR)) / SR; return (np.sin(2 * np.pi * 110 * t) * np.exp(-t * 30) + lp(noise(0.16), 700) * np.exp(-t * 45) * 0.6) * lvl
    bed = np.zeros((n, 2)); fx = np.zeros((n, 2))
    # beds: a bright beach pad with surf; a thinking pulse while the sum is worked out; a wide space pad from the reveal on
    place(bed, pad(["C3", "G3", "E4"], L[5] + 0.3, 0.4, 0.6, 0.032), 0.0); place(bed, surf(L[5] + 0.2, 0.05), 0.0)
    place(bed, pad(["A2", "E3", "C4", "G4"], L[11] - L[5] + 0.4, 0.4, 0.6, 0.03), L[5] - 0.2)
    for k in range(int((L[11] - L[5]) / 0.5)): place(bed, tickfx(880 if k % 4 else 1320, 0.008), L[5] + k * 0.5, pan=(-0.3 if k % 2 else 0.3))
    place(bed, pad(["C2", "G2", "C3", "E3", "G3", "D4"], DUR - L[11] + 0.2, 0.5, 2.2, 0.036), L[11] - 0.2); place(bed, shimmer(L[16] - L[11], 0.011), L[11] + 0.3); place(bed, shimmer(DUR - L[16] - 0.5, 0.012, ("C5", "E5", "G5")), L[16])
    # effects: a whoosh on each cut, the throws, ticks as each number lands, a riser and chime on the answer
    for k in (2, 5, 7, 11, 12, 13, 15, 16, 17): place(fx, whoosh(0.5, 0.075), L[k] - 0.3)
    for tt in (L[2] + 0.35, L[4] + 0.3): place(fx, swish(), tt); place(fx, thud(), tt + 1.25)
    for k in (3, 6, 8, 10, 12, 14): place(fx, tickfx(1568 if k not in (8, 10) else 2093, 0.05), L[k] + 0.35)
    place(fx, swish(0.07), L[7] + 0.3); place(fx, riser(1.0, 0.045), L[11] - 0.8); place(fx, hit(0.24), L[11] + 0.25); place(fx, chime(("C5", "G5", "C6"), 0.08), L[11] + 0.3)
    place(fx, riser(1.4, 0.035), L[13] + 0.2); place(fx, chime(("G5", "C6", "E6"), 0.06), L[15] + 1.4)
    place(fx, riser(1.0, 0.03), L[18] - 1.0); place(fx, chime(("C5", "E5", "G5"), 0.05), L[18] + 0.1)
    e = np.sqrt(lp(vo ** 2, 6, 1).clip(0)); duck = 1 - 0.6 * np.clip(e / 0.05, 0, 1)
    fade = np.ones(n); fade[-int(0.7 * SR):] = np.linspace(1, 0, int(0.7 * SR))
    m = np.tanh(((bed + fx * 0.9) * duck[:, None] + vo[:, None] * 0.9) * fade[:, None] * 1.05); m = m / np.max(np.abs(m)) * 0.85
    with wave.open(BASE + "/work/orbit.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
    caps = [[round(s - 0.05, 2), round(min(e + 0.25, (tm[k + 1][0] - 0.06) if k + 1 < len(tm) else e + 0.25), 2), SCRIPT[k][2]] for k, (s, e) in enumerate(tm) if SCRIPT[k][2]]
    p = BASE + "/orbit.html"
    if os.path.exists(p):
        s = open(p, encoding="utf-8").read()
        for tag, val in (("L", json.dumps(L)), ("CAPS", json.dumps(caps, ensure_ascii=False)), ("DUR", str(DUR))):
            s, k = re.subn(r"/\*%s\*/.*?/\*END\*/" % tag, lambda _: "/*%s*/%s/*END*/" % (tag, val), s, flags=re.S); assert k == 1, tag
        open(p, "w", encoding="utf-8").write(s)
    json.dump(dict(L=L, DUR=DUR, times=tm, caps=caps, engine=voice.engines_used()), open(BASE + "/work/orbit-times.json", "w"))
    ok = 45 <= DUR <= 60 and all(e <= tm[k + 1][0] for k, (s, e) in enumerate(tm[:-1]))
    print("all lines fit" if ok else "CHECK LENGTH/OVERLAP", "| DUR", DUR, "| words", words, "| voice", "+".join(voice.engines_used()), "\nL =", L)
