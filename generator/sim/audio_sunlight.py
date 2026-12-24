"""Narration + soundtrack for "How old is the sunlight landing on your face?"  Writes work/sunlight.wav,
and writes the line times, captions and length into sunlight.html (between /*L*/, /*CAPS*/, /*DUR*/ markers).
The narration is built with ../voice.py (speak_lines): each line is (spoken text, role, caption html, pause before it).
Numbers (sources in ../../queue/sims/sims.json): the Sun is about 150 million km away (NASA: mean distance 149.60 million km; UCAR: about
150 million km); light travels about 300,000 km a second (299,792.458 km/s exactly, by the definition of the metre).
150,000,000 / 300,000 = 500 s = 8 min 20 s (UCAR: 8 1/3 minutes; Smithsonian: 8 minutes and 20 seconds). With the unrounded figures
149,600,000 / 299,792.458 = 499.0 s = 8 min 19 s, shown on screen as the exact line. Inside the Sun the energy made in the core is carried
out by radiation that "bounces around the radiative zone, taking about 170,000 years to get from the core to the convective zone" (NASA,
Our Star the Sun lithograph; the figure is a model estimate, Mitalas and Sills 1992, and other estimates run from about 10,000 years to a million)."""
import os, sys, re, json, wave, math, numpy as np
from scipy import signal
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(BASE))


D = 150_000_000; C = 300_000; SEC = D / C; EXACT = 149_600_000 / 299_792.458
assert SEC == 500 and divmod(int(SEC), 60) == (8, 20) and round(EXACT) == 499 and divmod(round(EXACT), 60) == (8, 19)
SCRIPT = [
 ("Step outside, into the sunshine.", "hook", "", 0.0),
 ("That light on your face is old.", "hook", "", 0.0),
 ("So how old is it? Work it out.", "hook", "", 0.0),
 ("Start with the distance to the Sun.", "explain", "Start with the<br><em>distance to the Sun</em>.", 0.5),
 ("About one hundred and fifty million kilometres.", "explain", "About <em>one hundred and fifty<br>million</em> kilometres.", 0.1),
 ("Light is the fastest thing there is.", "explain", "Light is the <em>fastest<br>thing</em> there is.", 0.3),
 ("About three hundred thousand kilometres a second.", "explain", "About <em>three hundred thousand</em><br>kilometres a second.", 0.1),
 ("So divide the distance by the speed.", "explain", "So <em>divide</em> the distance<br>by the speed.", 0.5),
 ("You get five hundred seconds.", "explain", "You get<br><em>five hundred seconds</em>.", 0.2),
 ("That's eight minutes and twenty seconds!", "explain", "That's <em>eight minutes</em><br>and <em>twenty seconds</em>!", 0.2),
 ("You're seeing the Sun eight minutes ago.", "explain", "You're seeing the Sun<br><em>eight minutes ago</em>.", 0.6),
 ("If it went dark, you wouldn't know yet.", "explain", "If it went dark,<br>you <em>wouldn't know yet</em>.", 0.2),
 ("But that energy is far older.", "explain", "But that energy<br>is <em>far older</em>.", 0.7),
 ("It was made deep in the Sun's core.", "explain", "It was made deep<br>in the <em>Sun's core</em>.", 0.3),
 ("Light can't fly straight in there.", "explain", "Light <em>can't fly straight</em><br>in there.", 0.1),
 ("It gets bounced around, again and again.", "explain", "It gets <em>bounced around</em>,<br>again and again.", 0.1),
 ("So how long does the way out take?", "explain", "So how long does<br>the <em>way out</em> take?", 0.2),
 ("About one hundred and seventy thousand years!", "reveal", "About <em>one hundred and<br>seventy thousand</em> years!", 0.8),
 ("It set out long before the first cities.", "explain", "It set out long before<br>the <em>first cities</em>.", 0.4),
 ("Eight minutes to reach you. Ages to escape the Sun.", "explain", "Eight minutes to reach you.<br><em>Ages to escape the Sun.</em>", 0.9),
 ("Follow for more.", "offer", "", 0.6)]
if __name__ == "__main__":
    import voice
    from soundlib import SR, place, N, whoosh, hit, chime, tickfx
    os.makedirs(BASE + "/work", exist_ok=True); lines = [(s[0], s[1]) for s in SCRIPT]
    _, tm = voice.speak_lines(lines, out=BASE + "/work/sunlight-voice.wav", lead=0.35)            # pass 1: natural layout
    at = []; shift = 0.0
    for (s, e), sc in zip(tm, SCRIPT): shift += sc[3]; at.append(round(s + shift, 3))              # pass 2: extra heart at each scene change
    path, tm = voice.speak_lines(lines, out=BASE + "/work/sunlight-voice.wav", at=at, lead=0.35)
    L = [t[0] for t in tm]; DUR = round(tm[-1][1] + 2.3, 1); n = int(DUR * SR); vo = np.zeros(n); v = voice.load(path)[:n]; vo[:len(v)] = v
    words = sum(len(s[0].split()) for s in SCRIPT)
    rng = np.random.default_rng(76)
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
    def pop(f=700, lvl=0.035):      # a soft rubbery "boop" as heart join the bunch
        t = np.arange(int(0.09 * SR)) / SR; return np.sin(2 * np.pi * np.cumsum(f * (1 + 0.5 * np.exp(-t * 60))) / SR) * np.exp(-t * 38) * lvl
    def riser(d=1.2, lvl=0.05): m = int(d * SR); t = np.arange(m) / SR; return (bp(noise(d), 1500, 7000) * 0.5 + np.sin(2 * np.pi * np.cumsum(np.linspace(200, 880, m)) / SR) * 0.4) * (t / d) ** 2.2 * lvl
    bed = np.zeros((n, 2)); fx = np.zeros((n, 2))
    def rumble(d, lvl=0.05): t = np.arange(int(d * SR)) / SR; return lp(noise(d), 120, 2) * env(d, 0.6, 0.8) * lvl * (0.8 + 0.2 * np.sin(2 * np.pi * 0.7 * t))
    # beds: birds in the backyard, a cold pad in space, a low rumble inside the Sun, soft ticks while the stopwatch runs
    place(bed, birds(L[3] - 0.3, 0.007), 0.2); place(bed, birds(L[12] - L[10], 0.007), L[10]); place(bed, birds(DUR - L[19] - 0.3, 0.006), L[19])
    place(bed, pad(["C3", "G3", "E4"], L[3] + 0.3, 0.4, 0.6, 0.032), 0.0)
    place(bed, pad(["A2", "E3", "C4", "G4"], L[7] - L[3] + 0.4, 0.4, 0.6, 0.03), L[3] - 0.2); place(bed, shimmer(L[7] - L[3], 0.008), L[3])
    place(bed, pad(["F2", "C3", "A3", "E4"], L[10] - L[7] + 0.4, 0.4, 0.5, 0.032), L[7] - 0.2)
    for k in range(int((L[10] - L[7]) / 0.5)): place(bed, tickfx(880 if k % 4 else 1320, 0.006), L[7] + k * 0.5, pan=(-0.3 if k % 2 else 0.3))
    place(bed, pad(["G2", "D3", "B3", "F#4"], L[12] - L[10] + 0.4, 0.4, 0.5, 0.032), L[10] - 0.2)
    place(bed, pad(["D2", "A2", "D3", "F3", "A3"], L[19] - L[12] + 0.4, 0.5, 1.2, 0.034), L[12] - 0.2); place(bed, rumble(L[19] - L[12], 0.07), L[12])
    for k in range(int((L[17] - L[14]) / 0.22)): place(bed, pop(500 + 60 * (k % 7), 0.012), L[14] + k * 0.22, pan=(-0.4 if k % 2 else 0.4))
    place(bed, pad(["C2", "G2", "C3", "E3", "G3", "D4"], DUR - L[19] + 0.2, 0.5, 2.2, 0.034), L[19] - 0.2); place(bed, shimmer(DUR - L[19] - 0.5, 0.012), L[19])
    # effects: a whoosh on each cut, a tick as each number lands, a riser, hit and chime on the answer
    for k in (3, 7, 10, 12, 19, 20): place(fx, whoosh(0.5, 0.075), L[k] - 0.3)
    for k in (4, 6, 8, 9): place(fx, tickfx(1568, 0.05), L[k] + 0.6)
    place(fx, hit(0.14), L[9] + 0.3); place(fx, chime(("D5", "A5", "D6"), 0.05), L[9] + 0.35)
    place(fx, riser(1.0, 0.045), L[17] - 0.9); place(fx, hit(0.24), L[17] + 0.5); place(fx, chime(("C5", "G5", "C6"), 0.08), L[17] + 0.55)
    place(fx, chime(("D5", "A5", "D6"), 0.06), L[19] + 0.3)
    place(fx, riser(1.0, 0.03), L[20] - 1.0); place(fx, chime(("C5", "E5", "G5"), 0.05), L[20] + 0.1)
    e = np.sqrt(lp(vo ** 2, 6, 1).clip(0)); duck = 1 - 0.6 * np.clip(e / 0.05, 0, 1)
    fade = np.ones(n); fade[-int(0.7 * SR):] = np.linspace(1, 0, int(0.7 * SR))
    m = np.tanh(((bed + fx * 0.9) * duck[:, None] + vo[:, None] * 0.9) * fade[:, None] * 1.05); m = m / np.max(np.abs(m)) * 0.85
    with wave.open(BASE + "/work/sunlight.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
    caps = [[round(s - 0.05, 2), round(min(e + 0.25, (tm[k + 1][0] - 0.06) if k + 1 < len(tm) else e + 0.25), 2), SCRIPT[k][2]] for k, (s, e) in enumerate(tm) if SCRIPT[k][2]]
    p = BASE + "/sunlight.html"
    if os.path.exists(p):
        s = open(p, encoding="utf-8").read()
        for tag, val in (("L", json.dumps(L)), ("CAPS", json.dumps(caps, ensure_ascii=False)), ("DUR", str(DUR))):
            s, k = re.subn(r"/\*%s\*/.*?/\*END\*/" % tag, lambda _: "/*%s*/%s/*END*/" % (tag, val), s, flags=re.S); assert k == 1, tag
        open(p, "w", encoding="utf-8").write(s)
    json.dump(dict(L=L, DUR=DUR, times=tm, caps=caps, engine=voice.engines_used()), open(BASE + "/work/sunlight-times.json", "w"))
    ok = 45 <= DUR <= 60 and all(e <= tm[k + 1][0] for k, (s, e) in enumerate(tm[:-1]))
    print("all lines fit" if ok else "CHECK LENGTH/OVERLAP", "| DUR", DUR, "| words", words, "| voice", "+".join(voice.engines_used()), "\nL =", L)
