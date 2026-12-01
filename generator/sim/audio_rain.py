"""Narration + soundtrack for "What if rain fell with no air? How fast would it hit you?"  Writes work/rain.wav,
and writes the line times, captions and the length into rain.html (between /*L*/, /*CAPS*/, /*DUR*/ markers).
The narration is built with ../voice.py (speak_lines): each line is (spoken text, role, caption html, pause before it).
Numbers (checked in ../../queue/sims/sims.json): cloud base 2,000 m (rain clouds sit at 2,000 to 10,000 ft, Met Office; 2 km is inside that range);
g = 9.8 m/s^2 ("about ten metres a second, every second"); with no air t = sqrt(2h/g) = 20.2 s and v = sqrt(2gh) = 198 m/s = 713 km/h
("two hundred metres a second", "seven hundred kilometres an hour"); with air a large drop (about 5 mm) falls at about 9 m/s (NASA GPM: at most
about 10 m/s) = 32 km/h ("about thirty"); 198 / 9 = 22 ("over twenty times slower")."""
import os, sys, re, json, wave, numpy as np
from scipy import signal
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(BASE))
SCRIPT = [
 ("What if rain fell with no air?", "hook", "", 0.0),
 ("How fast would it hit you?", "hook", "", 0.0),
 ("Let's work it out!", "hook", "", 0.0),
 ("Start with the cloud. Two kilometres up.", "explain", "Start with the cloud.<br><em>Two kilometres</em> up.", 0.55),
 ("Gravity adds ten metres a second, every second.", "explain", "Gravity adds <em>10 metres a<br>second</em>, every second.", 0.3),
 ("With no air, nothing slows the drop.", "explain", "With <em>no air</em>, nothing<br>slows the drop.", 0.8),
 ("The fall takes twenty seconds.", "explain", "The fall takes<br><em>twenty seconds</em>.", 0.3),
 ("So it lands at two hundred metres a second.", "explain", "So it lands at <em>200 metres<br>a second</em>.", 0.4),
 ("That's seven hundred kilometres an hour!", "reveal", "That's <em>700 kilometres<br>an hour!</em>", 0.5),
 ("Every drop, big or small, lands that fast.", "explain", "Every drop, big or small,<br>lands <em>that fast</em>.", 0.9),
 ("Now bring back the air.", "explain", "Now bring back the <em>air</em>.", 1.0),
 ("Air pushes back harder as the drop speeds up.", "explain", "Air <em>pushes back harder</em><br>as the drop speeds up.", 0.3),
 ("Soon that push matches the pull of gravity.", "explain", "Soon that push <em>matches</em><br>the pull of gravity.", 0.3),
 ("Now the drop stays at one speed.", "explain", "Now the drop stays<br>at <em>one speed</em>.", 0.3),
 ("A big drop tops out at nine metres a second.", "explain", "A big drop tops out at<br><em>9 metres a second</em>.", 0.4),
 ("That's about thirty kilometres an hour.", "explain", "That's about <em>30 kilometres<br>an hour</em>.", 0.3),
 ("Over twenty times slower, thanks to air.", "explain", "Over <em>twenty times slower</em>,<br>thanks to air.", 0.5),
 ("Air is what makes rain gentle.", "explain", "<em>Air</em> is what makes<br>rain gentle.", 0.9),
 ("Follow for more.", "offer", "", 0.6)]
if __name__ == "__main__":
    import voice
    from soundlib import SR, place, N, whoosh, hit, chime, tickfx
    os.makedirs(BASE + "/work", exist_ok=True); lines = [(s[0], s[1]) for s in SCRIPT]
    _, tm = voice.speak_lines(lines, out=BASE + "/work/rain-voice.wav", lead=0.35)            # pass 1: natural layout
    at = []; prev_end = None
    for k, ((s, e), sc) in enumerate(zip(tm, SCRIPT)):
        t = s if k == 0 else prev_end + (s - tm[k - 1][1]) + sc[3]; at.append(round(t, 3)); prev_end = t + (e - s)
    path, tm = voice.speak_lines(lines, out=BASE + "/work/rain-voice.wav", at=at, lead=0.35)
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
    # beds: soft rain under the opening, a thinking pulse for the sums, rising wind while the drop falls, hard rain at the answer, soft rain again at the end
    place(bed, rain(L[3] + 0.3, 0.02), 0.0, pan=-0.2); place(bed, rain(L[3] + 0.3, 0.017), 0.0, pan=0.25)
    place(bed, pad(["C3", "G3", "E4"], L[3] + 0.3, 0.3, 0.6, 0.03), 0.0)
    place(bed, pad(["A2", "E3", "C4", "G4"], L[5] - L[3] + 0.4, 0.4, 0.6, 0.03), L[3] - 0.2)
    for k in range(int((L[5] - L[3]) / 0.5)): place(bed, tickfx(880 if k % 4 else 1320, 0.008), L[3] + k * 0.5, pan=(-0.3 if k % 2 else 0.3))
    place(bed, pad(["D2", "A2", "F3", "C4"], L[8] - L[5] + 0.4, 0.5, 0.5, 0.034), L[5] - 0.2); place(bed, wind(L[8] - L[5], 0.035), L[5])
    place(bed, pad(["C2", "G2", "C3", "E3", "G3"], L[10] - L[8] + 0.4, 0.3, 0.8, 0.036), L[8] - 0.1)
    place(bed, rain(L[10] - L[8] + 0.2, 0.05, 700, 8000), L[8] - 0.1, pan=-0.25); place(bed, rain(L[10] - L[8] + 0.2, 0.045, 500, 7000), L[8] - 0.1, pan=0.25)
    place(bed, pad(["A2", "E3", "C4", "G4"], L[17] - L[10] + 0.3, 0.4, 0.5, 0.03), L[10] - 0.2)
    for k in range(int((L[17] - L[14]) / 0.5)): place(bed, tickfx(880 if k % 4 else 1320, 0.008), L[14] + k * 0.5, pan=(-0.3 if k % 2 else 0.3))
    place(bed, pad(["D2", "A2", "D3", "F3", "A3"], DUR - L[17] + 0.2, 0.5, 2.2, 0.036), L[17] - 0.2)
    place(bed, rain(DUR - L[17], 0.02), L[17] - 0.1, pan=-0.2); place(bed, rain(DUR - L[17], 0.017), L[17] - 0.1, pan=0.25)
    for k in (3, 5, 8, 10, 14, 17, 18): place(fx, whoosh(0.5, 0.075), L[k] - 0.3)
    for k, dt in ((3, 1.5), (4, 0.9), (6, 0.9), (7, 1.2), (14, 1.3), (15, 1.0), (16, 0.7)): place(fx, tickfx(1568, 0.05), L[k] + dt)
    place(fx, riser(0.9, 0.04), L[8] - 0.85); place(fx, hit(0.24), L[8] + 0.2); place(fx, chime(("C5", "G5", "C6"), 0.08), L[8] + 0.3)
    place(fx, chime(("G5", "C6", "E6"), 0.05), L[16] + 1.0)
    place(fx, riser(1.0, 0.03), L[18] - 1.0); place(fx, chime(("C5", "E5", "G5"), 0.05), L[18] + 0.1)
    e = np.sqrt(lp(vo ** 2, 6, 1).clip(0)); duck = 1 - 0.6 * np.clip(e / 0.05, 0, 1)
    fade = np.ones(n); fade[-int(0.7 * SR):] = np.linspace(1, 0, int(0.7 * SR))
    m = np.tanh(((bed + fx * 0.9) * duck[:, None] + vo[:, None] * 0.9) * fade[:, None] * 1.05); m = m / np.max(np.abs(m)) * 0.85
    with wave.open(BASE + "/work/rain.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
    caps = [[round(s - 0.05, 2), round(min(e + 0.25, (tm[k + 1][0] - 0.06) if k + 1 < len(tm) else e + 0.25), 2), SCRIPT[k][2]] for k, (s, e) in enumerate(tm) if SCRIPT[k][2]]
    p = BASE + "/rain.html"
    if os.path.exists(p):
        s = open(p, encoding="utf-8").read()
        for tag, val in (("L", json.dumps(L)), ("CAPS", json.dumps(caps, ensure_ascii=False)), ("DUR", str(DUR))):
            s, k = re.subn(r"/\*%s\*/.*?/\*END\*/" % tag, lambda _: "/*%s*/%s/*END*/" % (tag, val), s, flags=re.S); assert k == 1, tag
        open(p, "w", encoding="utf-8").write(s)
    json.dump(dict(L=L, DUR=DUR, times=tm, caps=caps, engine=voice.engines_used()), open(BASE + "/work/rain-times.json", "w"))
    ok = 45 <= DUR <= 60 and all(e <= tm[k + 1][0] for k, (s, e) in enumerate(tm[:-1]))
    print("all lines fit" if ok else "CHECK LENGTH/OVERLAP", "| DUR", DUR, "| words", words, "| voice", "+".join(voice.engines_used()), "\nL =", L)
