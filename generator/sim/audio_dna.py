"""Narration + soundtrack for "How long is all the DNA in your body?"  Writes work/dna.wav,
and writes the line times, captions and length into dna.html (between /*L*/, /*CAPS*/, /*DUR*/ markers).
Numbers (sources in ../../queue/sims/sims.json): about 2 metres of DNA in the nucleus of one human cell (BioNumbers 104208; NIH: 6 to 6.5 feet).
About 30 trillion human cells in a 70 kg adult, 25 trillion of them red blood cells (84%), which have no nucleus; about 26 trillion cells have no
nucleus (red blood cells and platelets) and about 3 trillion do (Sender, Fuchs and Milo, PLoS Biology 2016). 2 m x 3 trillion = 6 trillion m =
6 billion km. The Sun is about 150 million km away (1 AU, NASA): 6 billion / 150 million = 40 one-way trips = there and back 20 times.
Pluto is on average 5.9 billion km from the Sun (NASA), so 6 billion km is about as far as Pluto."""
import os, sys, re, json, wave, math, numpy as np
from scipy import signal
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(BASE))
CELL_M = 2; CELLS = 30e12; RBC = 25e12; NUC = 3e12; TOTAL_M = CELL_M * NUC; TOTAL_KM = TOTAL_M / 1000; AU = 150e6; TRIPS = TOTAL_KM / AU; PLUTO = 5.9e9
assert TOTAL_M == 6e12 and TOTAL_KM == 6e9 and TRIPS == 40 and TRIPS / 2 == 20 and 0.83 <= RBC / CELLS <= 0.84 and NUC / CELLS == 0.1 and 1.0 < TOTAL_KM / PLUTO < 1.03 and 1.9 < 6.5 * 0.3048 < 2.0
SCRIPT = [
 ("How long is all the DNA in your body?", "hook", "", 0.0),
 ("Imagine it all in one long line.", "hook", "", 0.0),
 ("Let's work it out, one cell first.", "explain", "Let's <em>work it out</em>,<br>one cell first.", 0.45),
 ("Every cell holds a tiny thread of DNA.", "explain", "Every cell holds<br>a tiny <em>thread of DNA</em>.", 0.3),
 ("Stretch it out. It's about two metres long.", "explain", "Stretch it out. It's about<br><em>two metres</em> long.", 0.1),
 ("Two metres, inside something you can't even see.", "explain", "Two metres, inside something<br>you <em>can't even see</em>.", 0.2),
 ("It's coiled up tight, like thread on a spool.", "explain", "It's <em>coiled up tight</em>,<br>like thread on a spool.", 0.1),
 ("So how many cells do you have?", "hook", "So <em>how many cells</em><br>do you have?", 0.5),
 ("The best estimate is about thirty trillion.", "explain", "The best estimate is about<br><em>30 trillion</em>.", 0.0),
 ("That's a three with thirteen zeros.", "explain", "That's a three with<br><em>thirteen zeros</em>.", 0.1),
 ("But here's the catch.", "explain", "But here's <em>the catch</em>.", 0.35),
 ("Most of them are red blood cells.", "explain", "Most of them are<br><em>red blood cells</em>.", 0.0),
 ("And red blood cells carry no DNA.", "explain", "And red blood cells<br>carry <em>no DNA</em>.", 0.1),
 ("Only about three trillion cells have any.", "explain", "Only about <em>3 trillion</em><br>cells have any.", 0.35),
 ("Now multiply two metres by three trillion.", "explain", "Now multiply <em>two metres</em><br>by <em>three trillion</em>.", 0.45),
 ("You get six trillion metres.", "explain", "You get<br><em>six trillion metres</em>.", 0.1),
 ("That's six billion kilometres of DNA!", "reveal", "That's <em>6 billion kilometres</em><br>of DNA!", 0.4),
 ("So how far is that?", "hook", "So <em>how far</em> is that?", 0.6),
 ("The Sun is one hundred and fifty million kilometres away.", "explain", "The Sun is<br><em>150 million kilometres</em> away.", 0.1),
 ("Your DNA could go there and back twenty times.", "explain", "Your DNA could go<br><em>there and back 20 times</em>.", 0.1),
 ("It would reach about as far as Pluto.", "explain", "It would reach about<br>as far as <em>Pluto</em>.", 0.3),
 ("That's almost six billion kilometres from the Sun.", "explain", "That's almost <em>6 billion</em><br>kilometres from the Sun.", 0.1),
 ("All of it, folded up inside you.", "explain", "All of it,<br><em>folded up inside you</em>.", 0.55),
 ("Follow for more.", "offer", "", 0.6)]
if __name__ == "__main__":
    import voice
    from soundlib import SR, place, N, whoosh, hit, chime, tickfx
    os.makedirs(BASE + "/work", exist_ok=True); lines = [(s[0], s[1]) for s in SCRIPT]
    _, tm = voice.speak_lines(lines, out=BASE + "/work/dna-voice.wav", lead=0.35)            # pass 1: natural layout
    at = []; shift = 0.0
    for (s, e), sc in zip(tm, SCRIPT): shift += sc[3]; at.append(round(s + shift, 3))              # pass 2: extra speed at each scene change
    path, tm = voice.speak_lines(lines, out=BASE + "/work/dna-voice.wav", at=at, lead=0.35)
    L = [t[0] for t in tm]; DUR = round(tm[-1][1] + 2.3, 1); n = int(DUR * SR); vo = np.zeros(n); v = voice.load(path)[:n]; vo[:len(v)] = v
    words = sum(len(s[0].split()) for s in SCRIPT)
    rng = np.random.default_rng(3012)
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
    # beds: night beach (surf and a warm pad), the map (thin high pad), the long steps (a steady pulse that builds), the answer, home again
    def surf(d, lvl=0.03): t = np.arange(int(d * SR)) / SR; return lp(noise(d), 900) * (0.45 + 0.55 * np.sin(2 * np.pi * t / 5.2) ** 2) * env(d, 0.3, 0.6) * lvl
    def steps(d, lvl=0.035):
        out = np.zeros(int(d * SR)); t0 = 0.1
        while t0 < d - 0.3:
            m = int(0.07 * SR); tt = np.arange(m) / SR; c = lp(rng.normal(0, 1, m), 1400) * np.exp(-tt * 60); i = int(t0 * SR); out[i:i + m] += c[: len(out) - i]; t0 += 0.52
        return out * lvl
    def chirp(d): return birds(d, 0.008)
    def seg_bed(a, b, notes, lvl, sh=None):
        place(bed, pad(notes, L[b] - L[a] + 0.4 if b is not None else DUR - L[a] + 0.2, 0.4, 0.6 if b is not None else 2.2, lvl), max(0.0, L[a] - 0.2))
        if sh: place(bed, shimmer((L[b] if b is not None else DUR - 0.5) - L[a], 0.011, sh), L[a])
    place(bed, pad(["C3", "G3", "E4"], L[2] + 0.3, 0.4, 0.6, 0.03), 0.0); place(bed, shimmer(L[2], 0.008), 0.0)
    seg_bed(2, 7, ["F2", "C3", "A3", "E4"], 0.032, ("F5", "C6", "A5"))
    seg_bed(7, 14, ["D2", "A2", "F3", "C4"], 0.034)
    seg_bed(14, 17, ["G2", "D3", "B3", "F#4"], 0.035, ("D5", "A5", "F#6"))
    seg_bed(17, 22, ["A2", "E3", "C4", "G4"], 0.036, ("A5", "E6", "C6")); place(bed, wind(L[22] - L[17], 0.012, 300), L[17])
    seg_bed(22, None, ["C2", "G2", "C3", "E3", "G3", "D4"], 0.036, ("C5", "E5", "G5"))
    for k in (2, 7, 14, 17, 22): place(fx, whoosh(0.5, 0.075), L[k] - 0.3)
    for k in (3, 9, 13, 15, 21): place(fx, tickfx(1568, 0.05), L[k] + 0.5)
    place(fx, riser(0.9, 0.03), L[4] + 0.1); place(fx, chime(("D5", "A5", "D6"), 0.06), L[4] + 1.7)
    for j in range(8): place(fx, pop(500 + 60 * j, 0.022), L[8] + 0.3 + j * 0.16)
    place(fx, hit(0.2), L[10] + 0.7)
    for j in range(10): place(fx, pop(420 - 20 * j, 0.02), L[12] + 0.5 + j * 0.13)
    place(fx, chime(("E5", "B5", "E6"), 0.055), L[13] + 1.2)
    place(fx, riser(1.5, 0.045), L[16] - 1.3); place(fx, thump(0.2), L[16] + 0.75); place(fx, hit(0.24), L[16] + 0.85); place(fx, chime(("C5", "G5", "C6"), 0.08), L[16] + 0.9)
    for j in range(6): place(fx, pop(700 + 90 * j, 0.026), L[19] + 0.4 + j * 0.33)
    place(fx, chime(("F5", "C6", "F6"), 0.05), L[20] + 1.2)
    place(fx, chime(("G5", "C6", "E6"), 0.06), L[22] + 1.2)
    place(fx, riser(1.0, 0.03), L[23] - 1.0); place(fx, chime(("C5", "E5", "G5"), 0.05), L[23] + 0.1)
    e = np.sqrt(lp(vo ** 2, 6, 1).clip(0)); duck = 1 - 0.6 * np.clip(e / 0.05, 0, 1)
    fade = np.ones(n); fade[-int(0.7 * SR):] = np.linspace(1, 0, int(0.7 * SR))
    m = np.tanh(((bed + fx * 0.9) * duck[:, None] + vo[:, None] * 0.9) * fade[:, None] * 1.05); m = m / np.max(np.abs(m)) * 0.85
    with wave.open(BASE + "/work/dna.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
    caps = [[round(s - 0.05, 2), round(min(e + 0.25, (tm[k + 1][0] - 0.06) if k + 1 < len(tm) else e + 0.25), 2), SCRIPT[k][2]] for k, (s, e) in enumerate(tm) if SCRIPT[k][2]]
    p = BASE + "/dna.html"
    if os.path.exists(p):
        s = open(p, encoding="utf-8").read()
        for tag, val in (("L", json.dumps(L)), ("CAPS", json.dumps(caps, ensure_ascii=False)), ("DUR", str(DUR))):
            s, k = re.subn(r"/\*%s\*/.*?/\*END\*/" % tag, lambda _: "/*%s*/%s/*END*/" % (tag, val), s, flags=re.S); assert k == 1, tag
        open(p, "w", encoding="utf-8").write(s)
    json.dump(dict(L=L, DUR=DUR, times=tm, caps=caps, engine=voice.engines_used()), open(BASE + "/work/dna-times.json", "w"))
    ok = 45 <= DUR <= 60 and all(e <= tm[k + 1][0] for k, (s, e) in enumerate(tm[:-1]))
    print("all lines fit" if ok else "CHECK LENGTH/OVERLAP", "| DUR", DUR, "| words", words, "| voice", "+".join(voice.engines_used()), "\nL =", L)
