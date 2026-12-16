"""Narration + soundtrack for "How long would your fingernails get if you never cut them?"  Writes work/nails.wav,
and writes the line times, captions and length into nails.html (between /*L*/, /*CAPS*/, /*DUR*/ markers).
The narration is built with ../voice.py (speak_lines): each line is (spoken text, role, caption html, pause before it).
Numbers (checked in ../../queue/sims/sims.json): fingernails grow 3.47 mm a month on average (Yaemsiri, Hou, Slining and He, J Eur Acad
Dermatol Venereol 2010; BioNumbers 112380), said as "about three and a half": 3.5 / 30.4 days = 0.115 mm a day ("about a tenth of a
millimetre"). 3.5 x 12 = 42 mm a year; 42 x 80 = 3,360 mm = 3.36 m from one nail ("over three metres"); x 10 nails = 33.6 m ("about
thirty-four metres"). With the unrounded 3.47 the totals are 3.33 m and 33.3 m, so everything is said as "about". The record: Guinness World
Records, Diana Armstrong (USA), 1,306.58 cm across both hands, measured 13 March 2022, not cut since 1997 (25 years)."""
import os, sys, re, json, wave, numpy as np
from scipy import signal
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(BASE))
MM_MONTH = 3.5; MM_YEAR = MM_MONTH * 12; MM_LIFE = MM_YEAR * 80; M_LIFE = MM_LIFE / 1000; M_TEN = M_LIFE * 10; MM_DAY = MM_MONTH / (365 / 12)
assert MM_YEAR == 42 and MM_LIFE == 3360 and M_LIFE == 3.36 and abs(M_TEN - 33.6) < 1e-9 and 0.10 < MM_DAY < 0.12 and 3.3 < 3.47 * 12 * 80 / 1000 < 3.36
assert 2022 - 1997 == 25 and 13.0 < 1306.58 / 100 < 13.1 and M_LIFE > 2.04
SCRIPT = [
 ("How long would your fingernails get?", "hook", "", 0.0),
 ("If you never cut them. Take a guess!", "hook", "", 0.0),
 ("Start with just one nail.", "explain", "Start with just<br><em>one nail</em>.", 0.7),
 ("It grows about three point five millimetres a month.", "explain", "It grows about <em>three point five<br>millimetres</em> a month.", 0.3),
 ("That's about a tenth of a millimetre a day.", "explain", "That's about <em>a tenth of<br>a millimetre</em> a day.", 0.3),
 ("Much too slow for you to watch.", "explain", "Much too slow<br>for you to <em>watch</em>.", 0.3),
 ("Now multiply by twelve months.", "explain", "Now multiply by<br><em>twelve months</em>.", 0.6),
 ("That's forty-two millimetres a year.", "explain", "That's <em>forty-two<br>millimetres</em> a year.", 0.3),
 ("Now keep that going for eighty years.", "explain", "Now keep that going<br>for <em>eighty years</em>.", 0.8),
 ("Forty-two times eighty.", "explain", "<em>Forty-two</em> times <em>eighty</em>.", 0.3),
 ("Three thousand three hundred and sixty millimetres.", "explain", "<em>Three thousand three hundred<br>and sixty</em> millimetres.", 0.3),
 ("That's over three metres, from one nail!", "reveal", "That's over <em>three metres</em>,<br>from one nail!", 0.6),
 ("Far taller than the doorway beside you.", "explain", "Far taller than<br>the <em>doorway</em> beside you.", 0.4),
 ("But you have ten fingernails.", "explain", "But you have<br><em>ten</em> fingernails.", 0.8),
 ("End to end, that's about thirty-four metres.", "explain", "End to end, that's about<br><em>thirty-four metres</em>.", 0.3),
 ("Has anyone actually tried it?", "explain", "Has anyone<br>actually <em>tried</em> it?", 0.7),
 ("One woman didn't cut hers for twenty-five years.", "explain", "One woman didn't cut hers<br>for <em>twenty-five years</em>.", 0.3),
 ("Her nails measured just over thirteen metres.", "explain", "Her nails measured<br>just over <em>thirteen metres</em>.", 0.3),
 ("Millimetres a month. Metres in a lifetime.", "explain", "Millimetres a month.<br><em>Metres</em> in a lifetime.", 0.8),
 ("Follow for more.", "offer", "", 0.6)]
if __name__ == "__main__":
    import voice
    from soundlib import SR, place, N, whoosh, hit, chime, tickfx
    os.makedirs(BASE + "/work", exist_ok=True); lines = [(s[0], s[1]) for s in SCRIPT]
    _, tm = voice.speak_lines(lines, out=BASE + "/work/nails-voice.wav", lead=0.35)            # pass 1: natural layout
    at = []; shift = 0.0
    for (s, e), sc in zip(tm, SCRIPT): shift += sc[3]; at.append(round(s + shift, 3))              # pass 2: extra air at each scene change
    path, tm = voice.speak_lines(lines, out=BASE + "/work/nails-voice.wav", at=at, lead=0.35)
    L = [t[0] for t in tm]; DUR = round(tm[-1][1] + 2.3, 1); n = int(DUR * SR); vo = np.zeros(n); v = voice.load(path)[:n]; vo[:len(v)] = v
    words = sum(len(s[0].split()) for s in SCRIPT)
    rng = np.random.default_rng(100000)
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
    def pop(f=700, lvl=0.035):      # a soft rubbery "boop" as the tiles fill in
        t = np.arange(int(0.09 * SR)) / SR; return np.sin(2 * np.pi * np.cumsum(f * (1 + 0.5 * np.exp(-t * 60))) / SR) * np.exp(-t * 38) * lvl
    def riser(d=1.2, lvl=0.05): m = int(d * SR); t = np.arange(m) / SR; return (bp(noise(d), 1500, 7000) * 0.5 + np.sin(2 * np.pi * np.cumsum(np.linspace(200, 880, m)) / SR) * 0.4) * (t / d) ** 2.2 * lvl
    bed = np.zeros((n, 2)); fx = np.zeros((n, 2))
    def snip(lvl=0.05):             # scissors: two quick metallic clicks
        m = int(0.05 * SR); t = np.arange(m) / SR; c = bp(rng.normal(0, 1, m), 2500, 9000) * np.exp(-t * 90); out = np.zeros(int(0.2 * SR)); out[:m] += c; out[int(0.09 * SR):int(0.09 * SR) + m] += c * 0.8; return out * lvl
    # beds: the barber shop (warm pad), the close-up (thin pad), the whole head, the long road of hair (a pulse that builds), the answer, home again
    CUT = [0.0, L[2], L[6], L[8], L[13], L[15], L[18], DUR]
    CH = [["C3", "G3", "E4"], ["A2", "E3", "C4", "G4"], ["F2", "C3", "A3", "E4"], ["G2", "D3", "B3", "F#4"], ["D2", "A2", "F3", "C4"], ["A2", "E3", "B3", "D4"], ["C2", "G2", "C3", "E3", "G3", "D4"]]
    for k in range(7): place(bed, pad(CH[k], CUT[k + 1] - CUT[k] + 0.4, 0.4, 2.2 if k == 6 else 0.6, 0.033), max(0, CUT[k] - 0.2))
    place(bed, shimmer(L[13] - L[11], 0.011), L[11] + 0.3); place(bed, shimmer(DUR - L[18] - 0.5, 0.010, ("C5", "E5", "G5")), L[18])
    for k in range(12): place(bed, pop(520 + 30 * k, 0.012), L[6] + 0.5 + k * (L[8] - L[6] - 1.0) / 12, pan=rng.uniform(-0.4, 0.4))        # hairs popping up
    for k in range(int((L[15] - L[8]) / 0.5)): place(bed, tickfx(880 if k % 2 else 1320, 0.009), L[8] + k * 0.5, pan=(-0.3 if k % 2 else 0.3))    # the distance counter
    # effects: scissors in the shop, a whoosh on each cut, a tick as each number lands, a riser, hit and chime on the answer
    for tb in (0.9, 1.5, L[1] + 0.8, L[18] + 0.5): place(fx, snip(0.05), tb)
    for k in (2, 8, 13, 18): place(fx, whoosh(0.5, 0.075), L[k] - 0.3)
    for k in (3, 4, 7, 9, 10, 14, 16): place(fx, tickfx(1568 if k not in (14, 16) else 2093, 0.05), L[k] + 0.45)
    place(fx, riser(1.0, 0.045), L[11] - 0.8); place(fx, hit(0.24), L[11] + 0.25); place(fx, chime(("C5", "G5", "C6"), 0.08), L[11] + 0.3)
    place(fx, chime(("G5", "C6", "E6"), 0.05), L[14] + 1.2); place(fx, chime(("E5", "B5", "E6"), 0.06), L[17] + 1.6)
    place(fx, riser(1.0, 0.03), L[19] - 1.0); place(fx, chime(("C5", "E5", "G5"), 0.05), L[19] + 0.1)
    e = np.sqrt(lp(vo ** 2, 6, 1).clip(0)); duck = 1 - 0.6 * np.clip(e / 0.05, 0, 1)
    fade = np.ones(n); fade[-int(0.7 * SR):] = np.linspace(1, 0, int(0.7 * SR))
    m = np.tanh(((bed + fx * 0.9) * duck[:, None] + vo[:, None] * 0.9) * fade[:, None] * 1.05); m = m / np.max(np.abs(m)) * 0.85
    with wave.open(BASE + "/work/nails.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
    caps = [[round(s - 0.05, 2), round(min(e + 0.25, (tm[k + 1][0] - 0.06) if k + 1 < len(tm) else e + 0.25), 2), SCRIPT[k][2]] for k, (s, e) in enumerate(tm) if SCRIPT[k][2]]
    p = BASE + "/nails.html"
    if os.path.exists(p):
        s = open(p, encoding="utf-8").read()
        for tag, val in (("L", json.dumps(L)), ("CAPS", json.dumps(caps, ensure_ascii=False)), ("DUR", str(DUR))):
            s, k = re.subn(r"/\*%s\*/.*?/\*END\*/" % tag, lambda _: "/*%s*/%s/*END*/" % (tag, val), s, flags=re.S); assert k == 1, tag
        open(p, "w", encoding="utf-8").write(s)
    json.dump(dict(L=L, DUR=DUR, times=tm, caps=caps, engine=voice.engines_used()), open(BASE + "/work/nails-times.json", "w"))
    ok = 45 <= DUR <= 60 and all(e <= tm[k + 1][0] for k, (s, e) in enumerate(tm[:-1]))
    print("all lines fit" if ok else "CHECK LENGTH/OVERLAP", "| DUR", DUR, "| words", words, "| voice", "+".join(voice.engines_used()), "\nL =", L)

