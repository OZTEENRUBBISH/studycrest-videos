"""Narration + soundtrack for "What if the Earth had rings like Saturn? What would you see from your city?"  Writes work/rings.wav,
and writes the line times, captions and the length into rings.html (between /*L*/, /*CAPS*/, /*DUR*/ markers).
The narration is built with ../voice.py (speak_lines): each line is (spoken text, role, caption html, pause before it).
Numbers (checked in ../../queue/sims/sims.json): Saturn's main rings run from 74,491 km (inner edge of the C ring) to 136,770 km (outer edge of the
A ring) from the centre of a planet 60,268 km in radius: 1.236 to 2.269 radii. On an Earth of radius 6,378 km that is 7,883 to 14,474 km from
the centre: 1,505 km ("fifteen hundred") to 8,096 km ("eight thousand") above the ground, over the equator. From latitude p the edge at r radii
stands atan((r cos p - 1) / (r sin p)) above the horizon: at Sydney (33.9 S) 2.2 and 35.0 degrees ("thirty-five degrees high"), a band 32.8
degrees wide = 63 full Moons of 0.52 degrees ("over sixty"). Beyond acos(1 / 2.269) = 63.9 degrees ("sixty-four") the whole ring is below the
horizon. At the June solstice the rings' noon shadow covers 6 S to 41 S, which includes Sydney."""
import os, sys, re, json, wave, numpy as np
from scipy import signal
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(BASE))
SCRIPT = [
 ("What if the Earth had rings like Saturn?", "hook", "", 0.0),
 ("What would you see from your city?", "hook", "", 0.0),
 ("Let's work it out!", "hook", "", 0.0),
 ("Scale Saturn's rings down to fit the Earth.", "explain", "Scale <em>Saturn's rings</em> down<br>to fit the Earth.", 0.55),
 ("They'd start fifteen hundred kilometres up.", "explain", "They'd start<br><em>1,500 kilometres</em> up.", 0.3),
 ("And they'd reach out to eight thousand.", "explain", "And they'd reach out<br>to <em>eight thousand</em>.", 0.3),
 ("The rings sit right above the equator.", "explain", "The rings sit right above<br>the <em>equator</em>.", 0.3),
 ("So stand on the equator and look up.", "explain", "So stand on the equator<br>and <em>look up</em>.", 0.7),
 ("You see them edge on. One thin line!", "explain", "You see them edge on.<br><em>One thin line!</em>", 0.3),
 ("It runs from east to west, right overhead.", "explain", "It runs from east to west,<br><em>right overhead</em>.", 0.3),
 ("Now head south to Sydney.", "explain", "Now head south<br>to <em>Sydney</em>.", 0.8),
 ("That's thirty-four degrees from the equator.", "explain", "That's <em>34 degrees</em><br>from the equator.", 0.3),
 ("Now the whole band comes into view.", "explain", "Now the whole band<br><em>comes into view</em>.", 0.6),
 ("A giant arch, thirty-five degrees high!", "reveal", "A giant arch,<br><em>35 degrees high!</em>", 0.5),
 ("That's wider than sixty full moons.", "explain", "That's wider than<br><em>sixty full Moons</em>.", 0.7),
 ("And it shines all night with sunlight.", "explain", "And it shines all night<br>with <em>sunlight</em>.", 0.5),
 ("Then at midnight, Earth's shadow takes a bite.", "explain", "Then at midnight, Earth's<br>shadow <em>takes a bite</em>.", 0.6),
 ("Every winter, their shadow falls on Sydney.", "explain", "Every winter, <em>their shadow</em><br>falls on Sydney.", 0.7),
 ("Go past sixty-four degrees, and they're gone.", "explain", "Go past <em>64 degrees</em>,<br>and they're gone.", 0.8),
 ("Same rings. A different sky in every city.", "explain", "Same rings. A <em>different sky</em><br>in every city.", 0.9),
 ("Follow for more.", "offer", "", 0.6)]
if __name__ == "__main__":
    import voice
    from soundlib import SR, place, N, whoosh, hit, chime, tickfx
    os.makedirs(BASE + "/work", exist_ok=True); lines = [(s[0], s[1]) for s in SCRIPT]
    _, tm = voice.speak_lines(lines, out=BASE + "/work/rings-voice.wav", lead=0.35)            # pass 1: natural layout
    at = []; prev_end = None
    for k, ((s, e), sc) in enumerate(zip(tm, SCRIPT)):
        t = s if k == 0 else prev_end + (s - tm[k - 1][1]) + sc[3]; at.append(round(t, 3)); prev_end = t + (e - s)
    path, tm = voice.speak_lines(lines, out=BASE + "/work/rings-voice.wav", at=at, lead=0.35)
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
    bed = np.zeros((n, 2)); fx = np.zeros((n, 2))
    def shimmer(d, lvl=0.012): m = int(d * SR); t = np.arange(m) / SR; return bp(noise(d), 3000, 9000) * env(d, 1.0, 1.2) * lvl * (1 + 0.5 * np.sin(2 * np.pi * 0.4 * t))
    # beds: a wide space pad for the opening, a thinking pulse for the sums, night air on the ground, a low pad for the shadows, the opening pad again at the end
    place(bed, pad(["C2", "G2", "E3", "B3"], L[3] + 0.3, 0.3, 0.6, 0.036), 0.0); place(bed, shimmer(L[3] + 0.3), 0.0, pan=0.2)
    place(bed, pad(["A2", "E3", "C4", "G4"], L[7] - L[3] + 0.4, 0.4, 0.6, 0.03), L[3] - 0.2)
    for k in range(int((L[7] - L[3]) / 0.5)): place(bed, tickfx(880 if k % 4 else 1320, 0.008), L[3] + k * 0.5, pan=(-0.3 if k % 2 else 0.3))
    place(bed, pad(["F2", "C3", "A3", "E4"], L[10] - L[7] + 0.4, 0.4, 0.6, 0.032), L[7] - 0.2); place(bed, wind(L[10] - L[7], 0.012), L[7])
    place(bed, pad(["A2", "E3", "C4", "G4"], L[12] - L[10] + 0.4, 0.4, 0.6, 0.03), L[10] - 0.2)
    for k in range(int((L[12] - L[10]) / 0.5)): place(bed, tickfx(880 if k % 4 else 1320, 0.008), L[10] + k * 0.5, pan=(-0.3 if k % 2 else 0.3))
    place(bed, pad(["C2", "G2", "C3", "E3", "G3", "D4"], L[16] - L[12] + 0.4, 0.4, 0.8, 0.036), L[12] - 0.2); place(bed, shimmer(L[16] - L[12] + 0.4, 0.014), L[12] - 0.2, pan=-0.2)
    place(bed, pad(["D2", "A2", "F3", "C4"], L[19] - L[16] + 0.4, 0.5, 0.6, 0.034), L[16] - 0.2)
    place(bed, pad(["C2", "G2", "E3", "B3", "D4"], DUR - L[19] + 0.2, 0.5, 2.2, 0.036), L[19] - 0.2); place(bed, shimmer(DUR - L[19], 0.012), L[19] - 0.1, pan=0.2)
    for k in (3, 4, 7, 10, 12, 16, 17, 18, 19, 20): place(fx, whoosh(0.5, 0.075), L[k] - 0.3)
    for k, dt in ((4, 1.0), (5, 1.2), (6, 1.2), (11, 0.9), (14, 1.2), (18, 0.9)): place(fx, tickfx(1568, 0.05), L[k] + dt)
    place(fx, chime(("G5", "C6"), 0.04), L[8] + 1.3)
    place(fx, riser(0.9, 0.04), L[13] - 0.85); place(fx, hit(0.24), L[13] + 0.15); place(fx, chime(("C5", "G5", "C6"), 0.08), L[13] + 0.3)
    place(fx, hit(0.14), L[16] + 1.4)
    place(fx, riser(1.0, 0.03), L[20] - 1.0); place(fx, chime(("C5", "E5", "G5"), 0.05), L[20] + 0.1)
    e = np.sqrt(lp(vo ** 2, 6, 1).clip(0)); duck = 1 - 0.6 * np.clip(e / 0.05, 0, 1)
    fade = np.ones(n); fade[-int(0.7 * SR):] = np.linspace(1, 0, int(0.7 * SR))
    m = np.tanh(((bed + fx * 0.9) * duck[:, None] + vo[:, None] * 0.9) * fade[:, None] * 1.05); m = m / np.max(np.abs(m)) * 0.85
    with wave.open(BASE + "/work/rings.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
    caps = [[round(s - 0.05, 2), round(min(e + 0.25, (tm[k + 1][0] - 0.06) if k + 1 < len(tm) else e + 0.25), 2), SCRIPT[k][2]] for k, (s, e) in enumerate(tm) if SCRIPT[k][2]]
    p = BASE + "/rings.html"
    if os.path.exists(p):
        s = open(p, encoding="utf-8").read()
        for tag, val in (("L", json.dumps(L)), ("CAPS", json.dumps(caps, ensure_ascii=False)), ("DUR", str(DUR))):
            s, k = re.subn(r"/\*%s\*/.*?/\*END\*/" % tag, lambda _: "/*%s*/%s/*END*/" % (tag, val), s, flags=re.S); assert k == 1, tag
        open(p, "w", encoding="utf-8").write(s)
    json.dump(dict(L=L, DUR=DUR, times=tm, caps=caps, engine=voice.engines_used()), open(BASE + "/work/rings-times.json", "w"))
    ok = 45 <= DUR <= 60 and all(e <= tm[k + 1][0] for k, (s, e) in enumerate(tm[:-1]))
    print("all lines fit" if ok else "CHECK LENGTH/OVERLAP", "| DUR", DUR, "| words", words, "| voice", "+".join(voice.engines_used()), "\nL =", L)
