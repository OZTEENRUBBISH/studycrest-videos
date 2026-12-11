"""Narration + soundtrack for "How much does a cloud weigh?"  Writes work/cloud.wav,
and writes the line times, captions and length into cloud.html (between /*L*/, /*CAPS*/, /*DUR*/ markers).
The narration is built with ../voice.py (speak_lines): each line is (spoken text, role, caption html, pause before it).
Numbers (checked in ../../queue/sims/sims.json): a fair-weather cumulus about 1 km long, wide and tall is 1,000 x 1,000 x 1,000 =
1,000,000,000 cubic metres; it holds about 0.5 g of water droplets in each cubic metre (USGS, Library of Congress), so
1,000,000,000 x 0.5 g = 500,000,000 g = 500,000 kg = 500 tonnes; an African bush elephant weighs about 4.5 to 6.1 tonnes (Britannica),
so 500 / 5 = 100 five-tonne elephants; an average cloud droplet is about 0.02 mm across (fifty side by side span one millimetre) and by Stokes' law
falls at about 1.2 cm/s; the air in the same cubic kilometre, at about 1 kg per cubic metre, weighs 1,000,000 tonnes, so the water is
500 / 1,000,000 = one part in 2,000."""
import os, sys, re, json, wave, numpy as np
from scipy import signal
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(BASE))
VOL = 1000 * 1000 * 1000; WATER_G = VOL * 0.5; WATER_T = WATER_G / 1e6; ELE = WATER_T / 5; AIR_T = VOL * 1.0 / 1000
R_M = 10e-6; V_STOKES = 2 * R_M ** 2 * 9.81 * (1000 - 1) / (9 * 1.8e-5) * 100; V_BOOK = 1.19e8 * R_M ** 2 * 100       # cm/s, two ways
assert VOL == 1_000_000_000 and WATER_T == 500 and ELE == 100 and 4.5 <= 5 <= 6.1 and AIR_T == 1_000_000 and AIR_T / WATER_T == 2000
assert abs(1 / 50 - 0.02) < 1e-12 and 1.0 < V_STOKES < 1.4 and 1.0 < V_BOOK < 1.4
SCRIPT = [
 ("How much does one fluffy cloud weigh?", "hook", "", 0.0),
 ("More than a car? Take a guess!", "hook", "", 0.0),
 ("First, measure the cloud by its shadow.", "explain", "First, measure the cloud<br>by its <em>shadow</em>.", 0.7),
 ("It's about one kilometre long, wide and tall.", "explain", "It's about <em>one kilometre</em><br>long, wide and tall.", 0.2),
 ("That's one billion cubic metres of cloud.", "explain", "That's <em>one billion</em><br>cubic metres of cloud.", 0.0),
 ("Now, how much water is in each one?", "explain", "Now, how much <em>water</em><br>is in each one?", 0.7),
 ("Only about half a gram of tiny droplets.", "explain", "Only about <em>half a gram</em><br>of tiny droplets.", 0.2),
 ("So multiply a billion by half a gram.", "explain", "So multiply <em>a billion</em><br>by <em>half a gram</em>.", 0.5),
 ("Five hundred tonnes of water, floating over your street!", "reveal", "<em>Five hundred tonnes</em> of water,<br>floating over your street!", 0.5),
 ("That's as heavy as one hundred elephants!", "explain", "That's as heavy as<br><em>a hundred elephants</em>!", 0.9),
 ("So why doesn't it fall on you?", "explain", "So why doesn't it<br><em>fall on you</em>?", 0.8),
 ("Fifty droplets in a row make a millimetre.", "explain", "<em>Fifty</em> droplets in a row<br>make a millimetre.", 0.3),
 ("It sinks about a centimetre every second.", "explain", "It sinks about<br><em>a centimetre</em> every second.", 0.3),
 ("And rising warm air pushes it back up.", "explain", "And <em>rising warm air</em><br>pushes it back up.", 0.3),
 ("The air inside that cloud weighs a million tonnes.", "explain", "The air inside that cloud<br>weighs <em>a million tonnes</em>.", 0.8),
 ("The water is just one part in two thousand.", "explain", "The water is just<br><em>one part in two thousand</em>.", 0.2),
 ("Clouds aren't light. They're just spread out.", "explain", "Clouds aren't light.<br>They're just <em>spread out</em>.", 0.8),
 ("Follow for more.", "offer", "", 0.6)]
if __name__ == "__main__":
    import voice
    from soundlib import SR, place, N, whoosh, hit, chime, tickfx
    os.makedirs(BASE + "/work", exist_ok=True); lines = [(s[0], s[1]) for s in SCRIPT]
    _, tm = voice.speak_lines(lines, out=BASE + "/work/cloud-voice.wav", lead=0.35)            # pass 1: natural layout
    at = []; shift = 0.0
    for (s, e), sc in zip(tm, SCRIPT): shift += sc[3]; at.append(round(s + shift, 3))              # pass 2: extra air at each scene change
    path, tm = voice.speak_lines(lines, out=BASE + "/work/cloud-voice.wav", at=at, lead=0.35)
    L = [t[0] for t in tm]; DUR = round(tm[-1][1] + 2.3, 1); n = int(DUR * SR); vo = np.zeros(n); v = voice.load(path)[:n]; vo[:len(v)] = v
    words = sum(len(s[0].split()) for s in SCRIPT)
    rng = np.random.default_rng(53)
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
    def wind(d, lvl=0.012): m = int(d * SR); t = np.arange(m) / SR; return bp(noise(d), 180, 900) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.17 * t)) * env(d, 1.0, 1.0) * lvl
    # beds: a bright summer-afternoon pad with birds on the street; airy wind up beside the cloud; a pulse while the sum is done; a lift from the reveal on
    place(bed, pad(["C3", "G3", "E4"], L[2] + 0.3, 0.4, 0.6, 0.034), 0.0); place(bed, birds(L[2] - 0.2, 0.007), 0.1)
    place(bed, pad(["A2", "E3", "C4", "G4"], L[5] - L[2] + 0.4, 0.4, 0.6, 0.03), L[2] - 0.2); place(bed, wind(L[5] - L[2], 0.012), L[2])
    place(bed, pad(["F2", "C3", "A3", "E4"], L[7] - L[5] + 0.4, 0.4, 0.5, 0.032), L[5] - 0.2); place(bed, shimmer(L[7] - L[5], 0.008, ("A5", "E6", "C6")), L[5])
    place(bed, pad(["G2", "D3", "B3", "F#4"], L[8] - L[7] + 0.4, 0.4, 0.5, 0.032), L[7] - 0.2)
    for k in range(int((L[8] - L[3]) / 0.5)): place(bed, tickfx(880 if k % 4 else 1320, 0.006), L[3] + k * 0.5, pan=(-0.3 if k % 2 else 0.3))
    place(bed, pad(["C2", "G2", "C3", "E3", "G3", "D4"], L[10] - L[8] + 0.4, 0.5, 0.8, 0.036), L[8] - 0.2); place(bed, shimmer(L[10] - L[8], 0.011), L[8] + 0.3)
    place(bed, pad(["D3", "A3", "F4", "C5"], L[14] - L[10] + 0.4, 0.5, 0.6, 0.028), L[10] - 0.2); place(bed, wind(L[14] - L[10], 0.010), L[10])
    place(bed, pad(["F2", "C3", "A3", "E4"], L[16] - L[14] + 0.4, 0.4, 0.5, 0.032), L[14] - 0.2)
    place(bed, pad(["C2", "G2", "C3", "E3", "G3", "D4"], DUR - L[16] + 0.2, 0.5, 2.2, 0.036), L[16] - 0.2); place(bed, shimmer(DUR - L[16] - 0.5, 0.012, ("C5", "E5", "G5")), L[16]); place(bed, birds(L[17] - L[16], 0.005), L[16])
    # effects: a whoosh on each cut, a tick as each number lands, pops as the sum counts up and the elephants line up, a riser, hit and chime on the answer
    for k in (2, 5, 7, 9, 10, 12, 14, 16): place(fx, whoosh(0.5, 0.075), L[k] - 0.3)
    for k in (3, 4, 6, 11, 12, 14, 15): place(fx, tickfx(1568 if k not in (4, 15) else 2093, 0.05), L[k] + 0.45)
    b0, b1 = L[7] + 0.3, L[8] + 0.3
    for k in range(28): place(fx, pop(480 + 24 * k, 0.026), b0 + (b1 - b0) * k / 28, pan=rng.uniform(-0.5, 0.5))
    g0, g1 = L[9] + 0.2, L[9] + 1.8
    for k in range(20): place(fx, pop(300 + 14 * k, 0.034), g0 + (g1 - g0) * k / 20, pan=rng.uniform(-0.5, 0.5))
    place(fx, riser(1.0, 0.045), L[8] - 0.8); place(fx, hit(0.24), L[8] + 0.25); place(fx, chime(("C5", "G5", "C6"), 0.08), L[8] + 0.3)
    place(fx, chime(("G5", "C6", "E6"), 0.05), L[15] + 1.4); place(fx, riser(1.2, 0.03), L[16] - 0.4)
    place(fx, riser(1.0, 0.03), L[17] - 1.0); place(fx, chime(("C5", "E5", "G5"), 0.05), L[17] + 0.1)
    e = np.sqrt(lp(vo ** 2, 6, 1).clip(0)); duck = 1 - 0.6 * np.clip(e / 0.05, 0, 1)
    fade = np.ones(n); fade[-int(0.7 * SR):] = np.linspace(1, 0, int(0.7 * SR))
    m = np.tanh(((bed + fx * 0.9) * duck[:, None] + vo[:, None] * 0.9) * fade[:, None] * 1.05); m = m / np.max(np.abs(m)) * 0.85
    with wave.open(BASE + "/work/cloud.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
    caps = [[round(s - 0.05, 2), round(min(e + 0.25, (tm[k + 1][0] - 0.06) if k + 1 < len(tm) else e + 0.25), 2), SCRIPT[k][2]] for k, (s, e) in enumerate(tm) if SCRIPT[k][2]]
    p = BASE + "/cloud.html"
    if os.path.exists(p):
        s = open(p, encoding="utf-8").read()
        for tag, val in (("L", json.dumps(L)), ("CAPS", json.dumps(caps, ensure_ascii=False)), ("DUR", str(DUR))):
            s, k = re.subn(r"/\*%s\*/.*?/\*END\*/" % tag, lambda _: "/*%s*/%s/*END*/" % (tag, val), s, flags=re.S); assert k == 1, tag
        open(p, "w", encoding="utf-8").write(s)
    json.dump(dict(L=L, DUR=DUR, times=tm, caps=caps, engine=voice.engines_used()), open(BASE + "/work/cloud-times.json", "w"))
    ok = 45 <= DUR <= 60 and all(e <= tm[k + 1][0] for k, (s, e) in enumerate(tm[:-1]))
    print("all lines fit" if ok else "CHECK LENGTH/OVERLAP", "| DUR", DUR, "| words", words, "| voice", "+".join(voice.engines_used()), "\nL =", L)
