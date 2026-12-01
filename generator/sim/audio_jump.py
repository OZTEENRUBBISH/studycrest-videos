"""Narration + soundtrack for "Everyone on Earth jumps at the same time. How far does the planet move?"  Writes work/jump.wav,
and writes the line times, captions and the length into jump.html (between /*L*/, /*CAPS*/, /*DUR*/ markers).
The narration is built with ../voice.py (speak_lines): each line is (spoken text, role, caption html, pause before it).
Numbers (checked in ../../queue/sims/sims.json): about 8 billion people (8.2 to 8.3 billion in 2026) x 60 kg (a round assumption, said as "say")
= 480 billion kg ("nearly 500 billion"); Earth 5.9722 x 10^24 kg (NASA) = "six trillion trillion"; 5.9722e24 / 4.8e11 = 1.24 x 10^13 ("twelve trillion
times heavier"); momentum is conserved, so while we rise 0.30 m the Earth moves 0.30 / 1.24e13 = 2.4 x 10^-14 m; a hydrogen atom is two Bohr radii
= 1.06 x 10^-10 m wide, 4,400 times more ("four thousand times smaller than an atom"); when we land the Earth moves back by the same amount."""
import os, sys, re, json, wave, numpy as np
from scipy import signal
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(BASE))
SCRIPT = [
 ("Everyone on Earth jumps at the same time.", "hook", "", 0.0),
 ("How far does the planet move?", "hook", "", 0.0),
 ("Let's work it out!", "hook", "", 0.0),
 ("Start with us. About eight billion people.", "explain", "Start with us. About<br><em>8 billion</em> people.", 0.55),
 ("Call it sixty kilograms each.", "explain", "Call it <em>60 kilograms</em> each.", 0.1),
 ("That's nearly five hundred billion kilograms.", "explain", "That's nearly <em>500 billion</em><br>kilograms.", 0.15),
 ("Now the Earth. Six trillion trillion kilograms.", "explain", "Now the Earth. <em>6 trillion<br>trillion</em> kilograms.", 0.9),
 ("That's twelve trillion times heavier than all of us.", "explain", "That's <em>12 trillion times</em><br>heavier than all of us.", 0.2),
 ("Now gather everyone in one place.", "explain", "Now gather everyone<br>in <em>one place</em>.", 0.6),
 ("When we push up, the Earth gets pushed down.", "explain", "When we push up, the Earth<br>gets <em>pushed down</em>.", 0.3),
 ("All of us rise thirty centimetres.", "explain", "All of us rise<br><em>30 centimetres</em>.", 0.25),
 ("The Earth moves twelve trillion times less.", "explain", "The Earth moves<br><em>12 trillion times less</em>.", 0.5),
 ("That's thirteen zeros after the decimal point.", "explain", "That's <em>thirteen zeros</em> after<br>the decimal point.", 0.3),
 ("That's four thousand times smaller than an atom!", "reveal", "That's <em>4,000 times smaller</em><br>than an atom!", 0.5),
 ("Then we land, and it moves straight back.", "explain", "Then we land, and it<br><em>moves straight back</em>.", 1.5),
 ("So the total movement is zero.", "explain", "So the total movement<br>is <em>zero</em>.", 0.2),
 ("Spread around the globe, our jumps cancel out.", "explain", "Spread around the globe,<br>our jumps <em>cancel out</em>.", 0.9),
 ("We're just too small to move a planet.", "explain", "We're just <em>too small</em><br>to move a planet.", 0.7),
 ("Follow for more.", "offer", "", 0.6)]
if __name__ == "__main__":
    import voice
    from soundlib import SR, place, N, whoosh, hit, chime, tickfx
    os.makedirs(BASE + "/work", exist_ok=True); lines = [(s[0], s[1]) for s in SCRIPT]
    _, tm = voice.speak_lines(lines, out=BASE + "/work/jump-voice.wav", lead=0.35)            # pass 1: natural layout
    at = []; prev_end = None
    for k, ((s, e), sc) in enumerate(zip(tm, SCRIPT)):
        t = s if k == 0 else prev_end + (s - tm[k - 1][1]) + sc[3]; at.append(round(t, 3)); prev_end = t + (e - s)
    path, tm = voice.speak_lines(lines, out=BASE + "/work/jump-voice.wav", at=at, lead=0.35)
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
    bed = np.zeros((n, 2)); fx = np.zeros((n, 2))
    # beds: the crowd under the opening, a thinking pulse for the sums, space for the Earth, held breath before the answer, a wide pad after it
    place(bed, crowd(L[6] + 0.2, 0.012), 0.0, pan=-0.2); place(bed, crowd(L[6] + 0.2, 0.010), 0.0, pan=0.25)
    place(bed, pad(["C3", "G3", "E4"], L[3] + 0.3, 0.3, 0.6, 0.03), 0.0)
    place(bed, pad(["A2", "E3", "C4", "G4"], L[6] - L[3] + 0.4, 0.4, 0.6, 0.03), L[3] - 0.2)
    for k in range(int((L[6] - L[3]) / 0.5)): place(bed, tickfx(880 if k % 4 else 1320, 0.008), L[3] + k * 0.5, pan=(-0.3 if k % 2 else 0.3))
    place(bed, pad(["D2", "A2", "F3", "C4"], L[9] - L[6] + 0.4, 0.5, 0.7, 0.034), L[6] - 0.2)
    place(bed, pad(["A2", "E3", "C4", "G4"], L[13] - L[9] + 0.3, 0.4, 0.5, 0.03), L[9] - 0.2)
    for k in range(int((L[13] - L[10]) / 0.5)): place(bed, tickfx(880 if k % 4 else 1320, 0.008), L[10] + k * 0.5, pan=(-0.3 if k % 2 else 0.3))
    place(bed, pad(["C2", "G2", "C3", "E3", "G3"], L[16] - L[13] + 0.4, 0.4, 0.8, 0.036), L[13] - 0.1)
    place(bed, pad(["D2", "A2", "D3", "F3", "A3"], DUR - L[16] + 0.2, 0.5, 2.2, 0.036), L[16] - 0.2)
    JUMPS = [0.55, 2.75, L[9] + 0.8]; LAND = L[14] + 0.55      # the same times drive the picture (jump.html)
    for j in JUMPS[:2]: place(fx, swish(0.05), j); place(fx, thump(0.3), j + 0.5)
    place(fx, swish(0.06, 0.5), JUMPS[2]); place(fx, thump(0.42), LAND); place(fx, thump(0.2, 44), LAND + 0.08, pan=0.3)
    for k in (3, 6, 8, 11, 14, 16, 17, 18): place(fx, whoosh(0.5, 0.075), L[k] - 0.3)
    for k, dt in ((3, 1.4), (4, 0.6), (5, 0.9), (6, 1.3), (7, 0.8), (10, 0.9), (11, 0.9), (12, 1.6)): place(fx, tickfx(1568, 0.05), L[k] + dt)
    place(fx, riser(0.9, 0.04), L[13] - 0.85); place(fx, hit(0.24), L[13] + 0.2); place(fx, chime(("C5", "G5", "C6"), 0.08), L[13] + 0.3)
    place(fx, tickfx(2093, 0.05), L[15] + 1.2); place(fx, chime(("G5", "C6", "E6"), 0.05), L[15] + 1.4)
    place(fx, riser(1.0, 0.03), L[18] - 1.0); place(fx, chime(("C5", "E5", "G5"), 0.05), L[18] + 0.1)
    e = np.sqrt(lp(vo ** 2, 6, 1).clip(0)); duck = 1 - 0.6 * np.clip(e / 0.05, 0, 1)
    fade = np.ones(n); fade[-int(0.7 * SR):] = np.linspace(1, 0, int(0.7 * SR))
    m = np.tanh(((bed + fx * 0.9) * duck[:, None] + vo[:, None] * 0.9) * fade[:, None] * 1.05); m = m / np.max(np.abs(m)) * 0.85
    with wave.open(BASE + "/work/jump.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
    caps = [[round(s - 0.05, 2), round(min(e + 0.25, (tm[k + 1][0] - 0.06) if k + 1 < len(tm) else e + 0.25), 2), SCRIPT[k][2]] for k, (s, e) in enumerate(tm) if SCRIPT[k][2]]
    p = BASE + "/jump.html"
    if os.path.exists(p):
        s = open(p, encoding="utf-8").read()
        for tag, val in (("L", json.dumps(L)), ("CAPS", json.dumps(caps, ensure_ascii=False)), ("DUR", str(DUR))):
            s, k = re.subn(r"/\*%s\*/.*?/\*END\*/" % tag, lambda _: "/*%s*/%s/*END*/" % (tag, val), s, flags=re.S); assert k == 1, tag
        open(p, "w", encoding="utf-8").write(s)
    json.dump(dict(L=L, DUR=DUR, times=tm, caps=caps, engine=voice.engines_used()), open(BASE + "/work/jump-times.json", "w"))
    ok = 45 <= DUR <= 60 and all(e <= tm[k + 1][0] for k, (s, e) in enumerate(tm[:-1]))
    print("all lines fit" if ok else "CHECK LENGTH/OVERLAP", "| DUR", DUR, "| words", words, "| voice", "+".join(voice.engines_used()), "\nL =", L)
