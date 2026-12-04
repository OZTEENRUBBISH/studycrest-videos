"""Narration + soundtrack for "The Carrington Event, hour by hour" (the problem: telegraph operators unplugged their batteries and the messages still
went through, so where was the power coming from?). Writes work/carrington.wav, and writes the line times, captions and the length into
carrington.html (between /*L*/, /*CAPS*/, /*DUR*/ markers). The narration is built with ../voice.py (speak_lines): each line is
(spoken text, role, caption html, pause before it).
Numbers and facts (sources in ../../queue/sims/sims.json): Richard Carrington, Redhill, England, 1 Sept 1859, 11:18 am, two patches of white light
on the Sun for about five minutes; the storm reached Earth "about 18 hours later" (National Academies, NOAA; one source says 17.5 h);
150,000,000 km / 18 h = 8.3 million km/h = 2,300 km/s (National Academies gives 2,300 km/s); sparks from telegraph instruments, operators shocked,
paper set alight; auroras seen in Cuba and Jamaica; Boston and Portland (Maine) worked their line on the auroral current alone with the
batteries disconnected on the morning of 2 Sept 1859."""
import os, sys, re, json, wave, numpy as np
from scipy import signal
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(BASE))
SCRIPT = [
 ("Eighteen fifty-nine. Telegraph operators unplug their batteries.", "hook", "", 0.0),
 ("And the messages still go through!", "hook", "", 0.0),
 ("Where's the power coming from?", "hook", "", 0.0),
 ("Let's work it out!", "hook", "", 0.0),
 ("It starts the morning before.", "explain", "It starts<br><em>the morning before</em>.", 0.5),
 ("Astronomer Richard Carrington is sketching sunspots.", "explain", "Astronomer <em>Richard Carrington</em><br>is sketching sunspots.", 0.2),
 ("Two white lights flare on the Sun!", "explain", "<em>Two white lights</em><br>flare on the Sun!", 0.3),
 ("Five minutes later, they're gone.", "explain", "<em>Five minutes</em> later,<br>they're gone.", 0.3),
 ("The Sun has hurled out charged gas.", "explain", "The Sun has hurled out<br><em>charged gas</em>.", 0.6),
 ("It crosses one hundred and fifty million kilometres.", "explain", "It crosses <em>one hundred and fifty<br>million kilometres</em>.", 0.3),
 ("It arrives in about eighteen hours.", "explain", "It arrives in about<br><em>eighteen hours</em>.", 0.3),
 ("That's eight million kilometres an hour!", "explain", "That's <em>eight million</em><br>kilometres an hour!", 0.3),
 ("It slams into Earth's magnetic field and shakes it.", "explain", "It slams into Earth's<br><em>magnetic field</em> and shakes it.", 0.6),
 ("A changing magnetic field pushes current through wires.", "explain", "A changing magnetic field<br><em>pushes current through wires</em>.", 0.3),
 ("Telegraph lines spark. Operators get shocks. Paper catches fire.", "explain", "Telegraph lines <em>spark</em>. Operators<br>get shocks. Paper catches fire.", 0.6),
 ("Auroras glow as far south as Cuba.", "explain", "Auroras glow as far south<br>as <em>Cuba</em>.", 0.5),
 ("Boston and Portland switch their batteries off.", "explain", "Boston and Portland switch<br>their <em>batteries off</em>.", 0.6),
 ("The power was coming from the Sun!", "reveal", "The power was coming<br><em>from the Sun!</em>", 0.4),
 ("They kept sending on the aurora's current alone.", "explain", "They kept sending on the<br><em>aurora's current alone</em>.", 0.6),
 ("A storm on the Sun powered wires on Earth.", "explain", "A storm on the Sun<br><em>powered wires on Earth</em>.", 0.7),
 ("Follow for more.", "offer", "", 0.6)]
if __name__ == "__main__":
    import voice
    from soundlib import SR, place, N, whoosh, hit, chime, tickfx
    os.makedirs(BASE + "/work", exist_ok=True); lines = [(s[0], s[1]) for s in SCRIPT]
    _, tm = voice.speak_lines(lines, out=BASE + "/work/carrington-voice.wav", lead=0.35)            # pass 1: natural layout
    at = []; prev_end = None
    for k, ((s, e), sc) in enumerate(zip(tm, SCRIPT)):
        t = s if k == 0 else prev_end + (s - tm[k - 1][1]) + sc[3]; at.append(round(t, 3)); prev_end = t + (e - s)
    path, tm = voice.speak_lines(lines, out=BASE + "/work/carrington-voice.wav", at=at, lead=0.35)
    L = [t[0] for t in tm]; DUR = round(tm[-1][1] + 2.3, 1); n = int(DUR * SR); vo = np.zeros(n); v = voice.load(path)[:n]; vo[:len(v)] = v
    words = sum(len(s[0].split()) for s in SCRIPT); assert all(abs(a - b) < 0.02 for a, b in zip(at, L)), (at, L)
    rng = np.random.default_rng(1859)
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
    def slosh(d=1.2, lvl=0.05, lo=180, hi=1400): m = int(d * SR); t = np.arange(m) / SR; return bp(noise(d), lo, hi) * np.exp(-t * 3.2) * (1 + 0.5 * np.sin(2 * np.pi * 5 * t)) * lvl      # water closing over you
    def gong(lvl=0.2, f=92, d=2.4): t = np.arange(int(d * SR)) / SR; return sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (1.6 + 0.5 * i)) / (i + 1) for i, k in enumerate((1, 2.01, 2.76, 4.1))) * lvl      # the heavy, metallic body of the carrington
    def hum(d, lvl=0.012): return lp(noise(d), 240) * env(d, 0.6, 0.8) * lvl      # the hall
    bed = np.zeros((n, 2)); fx = np.zeros((n, 2))
    def crackle(d, lvl=0.07):      # sparks jumping from the telegraph key
        m = int(d * SR); x = np.zeros(m)
        for _ in range(int(d * 16)):
            p = int(rng.uniform(0, max(d - 0.05, 0.01)) * SR); q = int(rng.uniform(0.008, 0.03) * SR); x[p:p + q] += (bp(rng.normal(0, 1, q + 64), 1800, 9000)[:q] * np.exp(-np.arange(q) / SR * 140) * rng.uniform(0.4, 1))[:max(0, min(q, m - p))]
        return x * lvl
    def morse(pattern, f=820, unit=0.07, lvl=0.035):      # a telegraph sounder: short clicks and buzzes
        out = []
        for c in pattern:
            d = unit * (3 if c == "-" else 1) if c in ".-" else unit * 2; t = np.arange(int(d * SR)) / SR
            out.append((np.sign(np.sin(2 * np.pi * f * t)) * 0.4 + np.sin(2 * np.pi * f * t)) * np.minimum(1, t / 0.004) * np.minimum(1, (d - t) / 0.006).clip(0) * lvl if c in ".-" else np.zeros(int(d * SR))); out.append(np.zeros(int(unit * SR)))
        return np.concatenate(out)
    def gale(d, lvl=0.02): t = np.arange(int(d * SR)) / SR; return bp(noise(d), 250, 1300) * (1 + 0.45 * np.sin(2 * np.pi * 0.19 * t) + 0.2 * np.sin(2 * np.pi * 0.53 * t + 1)) * env(d, 0.8, 1.0) * lvl
    # beds: a night office for the question, a bright morning for the observatory, a deep drone for the crossing, tension for the storm, a wide chord for the answer
    place(bed, pad(["D2", "A2", "F3", "C4"], L[4] + 0.3, 0.3, 0.6, 0.032), 0.0)
    place(bed, pad(["C3", "G3", "E4", "B4"], L[8] - L[4] + 0.4, 0.4, 0.6, 0.028), L[4] - 0.2)
    place(bed, pad(["A1", "E2", "A2", "C3", "E3"], L[12] - L[8] + 0.4, 0.5, 0.5, 0.036), L[8] - 0.2)
    for k in range(int((L[12] - L[9]) / 0.5)): place(bed, tickfx(880 if k % 4 else 1320, 0.008), L[9] + k * 0.5, pan=(-0.3 if k % 2 else 0.3))
    place(bed, pad(["D2", "A2", "D3", "F3", "A3"], L[16] - L[12] + 0.4, 0.3, 0.6, 0.036), L[12] - 0.2)
    place(bed, pad(["F2", "C3", "F3", "A3"], L[17] - L[16] + 0.3, 0.4, 0.5, 0.03), L[16] - 0.2)
    place(bed, pad(["C2", "G2", "C3", "E3", "G3"], DUR - L[17] + 0.2, 0.3, 2.2, 0.038), L[17] - 0.1)
    place(bed, hum(L[4] + 0.2, 0.012), 0.0); place(bed, gale(L[16] - L[15] + 0.3, 0.012), L[15] - 0.1)
    for k in (4, 8, 12, 14, 15, 16, 19, 20): place(fx, whoosh(0.5, 0.075), L[k] - 0.3)
    place(fx, morse(".- ..-. -.-"), 0.5, pan=0.2); place(fx, morse("-.. .-"), L[1] + 0.3, pan=0.2)
    place(fx, hit(0.2), L[6] + 0.55); place(fx, chime(("E6", "B6"), 0.05), L[6] + 0.6)
    place(fx, riser(L[10] - L[8], 0.03), L[8] + 0.3); place(fx, wind(L[12] - L[10], 0.02), L[10])
    for k, dt in ((9, 1.9), (10, 1.5), (11, 1.4)): place(fx, tickfx(1568, 0.05), L[k] + dt)
    place(fx, thump(0.3, 44, 1.4), L[12] + 0.35); place(fx, gong(0.1, 70, 2.2), L[12] + 0.4)
    place(fx, crackle(L[14] - L[13] - 0.6, 0.03), L[13] + 0.6); place(fx, crackle(L[15] - L[14] - 0.2, 0.085), L[14] + 0.2); place(fx, hit(0.16), L[14] + 1.6)
    place(fx, chime(("G5", "D6"), 0.035), L[15] + 0.9)
    place(fx, tickfx(600, 0.06), L[16] + 1.9); place(fx, tickfx(450, 0.06), L[16] + 2.15)
    place(fx, riser(0.9, 0.04), L[17] - 0.85); place(fx, hit(0.24), L[17] + 0.2); place(fx, chime(("C5", "G5", "C6"), 0.08), L[17] + 0.3)
    place(fx, morse("... ..- -."), L[18] + 0.4, pan=-0.2); place(fx, chime(("G5", "C6", "E6"), 0.05), L[19] + 1.8)
    place(fx, riser(1.0, 0.03), L[20] - 1.0); place(fx, chime(("C5", "E5", "G5"), 0.05), L[20] + 0.1)
    e = np.sqrt(lp(vo ** 2, 6, 1).clip(0)); duck = 1 - 0.6 * np.clip(e / 0.05, 0, 1)
    fade = np.ones(n); fade[-int(0.7 * SR):] = np.linspace(1, 0, int(0.7 * SR))
    m = np.tanh(((bed + fx * 0.9) * duck[:, None] + vo[:, None] * 0.9) * fade[:, None] * 1.05); m = m / np.max(np.abs(m)) * 0.85
    with wave.open(BASE + "/work/carrington.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
    caps = [[round(s - 0.05, 2), round(min(e + 0.25, (tm[k + 1][0] - 0.06) if k + 1 < len(tm) else e + 0.25), 2), SCRIPT[k][2]] for k, (s, e) in enumerate(tm) if SCRIPT[k][2]]
    p = BASE + "/carrington.html"
    if os.path.exists(p):
        s = open(p, encoding="utf-8").read()
        for tag, val in (("L", json.dumps(L)), ("CAPS", json.dumps(caps, ensure_ascii=False)), ("DUR", str(DUR))):
            s, k = re.subn(r"/\*%s\*/.*?/\*END\*/" % tag, lambda _: "/*%s*/%s/*END*/" % (tag, val), s, flags=re.S); assert k == 1, tag
        open(p, "w", encoding="utf-8").write(s)
    json.dump(dict(L=L, DUR=DUR, times=tm, caps=caps, engine=voice.engines_used()), open(BASE + "/work/carrington-times.json", "w"))
    ok = 45 <= DUR <= 60 and all(e <= tm[k + 1][0] for k, (s, e) in enumerate(tm[:-1]))
    print("all lines fit" if ok else "CHECK LENGTH/OVERLAP", "| DUR", DUR, "| words", words, "| voice", "+".join(voice.engines_used()), "\nL =", L)
