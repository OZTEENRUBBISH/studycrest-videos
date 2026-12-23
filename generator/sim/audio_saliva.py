"""Narration + soundtrack for "How much saliva do you make in a lifetime?"  Writes work/saliva.wav,
and writes the line times, captions and length into saliva.html (between /*L*/, /*CAPS*/, /*DUR*/ markers).
The narration is built with ../voice.py (speak_lines): each line is (spoken text, role, caption html, pause before it).
Numbers (sources in ../../queue/sims/sims.json): a healthy adult makes about 0.5 to 1.5 litres of saliva a day (Cleveland Clinic;
Hernandez and Taylor 2020, Salivary Bioscience, Springer), taken here as 1 litre a day (the middle of that range, said in the film).
1 L x 365 = 365 L a year; x 80 years (an assumption, said in the film) = 29,200 L = 29.2 m3, around 29 tonnes (saliva is almost all water).
The backyard pool in the film is 7 m x 3 m x 1.4 m deep = 29.4 m3 = 29,400 L, so a lifetime fills it to 99.3%: 1.39 m deep, 1 cm from the brim."""
import os, sys, re, json, wave, math, numpy as np
from scipy import signal
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(BASE))


DAY = 1; YEAR = DAY * 365; LIFE = YEAR * 80; POOL = 7 * 3 * 1.4 * 1000; LEVEL = LIFE / 1000 / (7 * 3)
assert YEAR == 365 and LIFE == 29200 and round(POOL) == 29400 and round(LIFE / POOL * 100, 1) == 99.3 and round(LEVEL, 2) == 1.39 and 0.5 <= DAY <= 1.5 and round((1.4 - LEVEL) * 100) == 1
SCRIPT = [
 ("Your mouth never stops making saliva.", "hook", "", 0.0),
 ("Now add up your whole lifetime.", "hook", "", 0.0),
 ("Is that enough to fill a swimming pool?", "hook", "", 0.0),
 ("Start with just one day.", "explain", "Start with just<br><em>one day</em>.", 0.5),
 ("Your mouth makes about a litre.", "explain", "Your mouth makes<br><em>about a litre</em>.", 0.0),
 ("Doctors say half a litre to one and a half.", "explain", "Doctors say <em>half a litre</em><br>to <em>one and a half</em>.", 0.2),
 ("So call it one litre a day.", "explain", "So call it<br><em>one litre a day</em>.", 0.2),
 ("Now count a whole year.", "explain", "Now count<br>a <em>whole year</em>.", 0.6),
 ("One litre a day, for three hundred and sixty-five days.", "explain", "<em>One litre</em> a day, for three<br>hundred and sixty-five days.", 0.1),
 ("That's three hundred and sixty-five litres.", "explain", "That's <em>three hundred<br>and sixty-five</em> litres.", 0.1),
 ("Now keep going for eighty years.", "explain", "Now keep going<br>for <em>eighty years</em>.", 0.6),
 ("Three hundred and sixty-five, times eighty.", "explain", "Three hundred and sixty-five,<br>times <em>eighty</em>.", 0.1),
 ("Twenty-nine thousand two hundred litres!", "explain", "<em>Twenty-nine thousand<br>two hundred</em> litres!", 0.2),
 ("That's around twenty-nine tonnes of saliva.", "explain", "That's around <em>twenty-nine<br>tonnes</em> of saliva.", 0.2),
 ("Now pour it into a backyard pool.", "explain", "Now pour it into<br>a <em>backyard pool</em>.", 0.7),
 ("Seven metres long, three metres wide.", "explain", "<em>Seven metres</em> long,<br><em>three metres</em> wide.", 0.1),
 ("One point four metres deep.", "explain", "<em>One point four</em><br>metres deep.", 0.1),
 ("It holds twenty-nine thousand four hundred litres.", "explain", "It holds <em>twenty-nine thousand<br>four hundred</em> litres.", 0.2),
 ("Your saliva fills it. Almost to the brim!", "reveal", "Your saliva fills it.<br><em>Almost to the brim!</em>", 0.9),
 ("One litre a day. A lifetime fills a pool.", "explain", "One litre a day.<br><em>A lifetime fills a pool.</em>", 0.8),
 ("Follow for more.", "offer", "", 0.6)]
if __name__ == "__main__":
    import voice
    from soundlib import SR, place, N, whoosh, hit, chime, tickfx
    os.makedirs(BASE + "/work", exist_ok=True); lines = [(s[0], s[1]) for s in SCRIPT]
    _, tm = voice.speak_lines(lines, out=BASE + "/work/saliva-voice.wav", lead=0.35)            # pass 1: natural layout
    at = []; shift = 0.0
    for (s, e), sc in zip(tm, SCRIPT): shift += sc[3]; at.append(round(s + shift, 3))              # pass 2: extra heart at each scene change
    path, tm = voice.speak_lines(lines, out=BASE + "/work/saliva-voice.wav", at=at, lead=0.35)
    L = [t[0] for t in tm]; DUR = round(tm[-1][1] + 2.3, 1); n = int(DUR * SR); vo = np.zeros(n); v = voice.load(path)[:n]; vo[:len(v)] = v
    words = sum(len(s[0].split()) for s in SCRIPT)
    rng = np.random.default_rng(75)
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
    def scratch(d, lvl=0.02):      # a ballpoint running over paper
        t = np.arange(int(d * SR)) / SR; return bp(noise(d), 2200, 6500) * env(d, 0.08, 0.15) * lvl * (0.7 + 0.3 * np.sin(2 * np.pi * 7 * t))
    # beds: the saliva on paper at the desk, birds in the street, a pad under each step, soft ticks while the sums are done
    def pour(d, lvl=0.05): t = np.arange(int(d * SR)) / SR; return (lp(noise(d), 900) * 0.8 + bp(noise(d), 1500, 5000) * 0.25) * env(d, 0.4, 0.8) * lvl * (0.8 + 0.2 * np.sin(2 * np.pi * 3 * t))
    place(bed, pour(L[19] - L[18] - 0.2, 0.06), L[18] + 0.3); place(bed, birds(L[10] - 0.3, 0.006), 0.2)
    place(bed, birds(L[18] - L[10], 0.006), L[10]); place(bed, birds(DUR - L[18] - 0.3, 0.006), L[18])
    place(bed, pad(["C3", "G3", "E4"], L[3] + 0.3, 0.4, 0.6, 0.032), 0.0)
    place(bed, pad(["A2", "E3", "C4", "G4"], L[7] - L[3] + 0.4, 0.4, 0.6, 0.03), L[3] - 0.2)
    place(bed, pad(["F2", "C3", "A3", "E4"], L[10] - L[7] + 0.4, 0.4, 0.5, 0.032), L[7] - 0.2)
    place(bed, pad(["G2", "D3", "B3", "F#4"], L[14] - L[10] + 0.4, 0.4, 0.5, 0.032), L[10] - 0.2)
    for k in range(int((L[14] - L[12]) / 0.5)): place(bed, tickfx(880 if k % 4 else 1320, 0.006), L[12] + k * 0.5, pan=(-0.3 if k % 2 else 0.3))
    place(bed, pad(["D2", "A2", "D3", "F3", "A3", "E4"], L[18] - L[14] + 0.4, 0.5, 1.2, 0.034), L[14] - 0.2)
    place(bed, pad(["C2", "G2", "C3", "E3", "G3", "D4"], DUR - L[18] + 0.2, 0.5, 2.2, 0.034), L[18] - 0.2); place(bed, shimmer(DUR - L[18] - 0.5, 0.012), L[18])
    # effects: a whoosh on each cut, a tick as each number lands, a riser, hit and chime on the answer
    for k in (3, 7, 10, 14, 18, 19, 20): place(fx, whoosh(0.5, 0.075), L[k] - 0.3)
    for k in (4, 6, 8, 9, 11, 13, 15, 16, 17): place(fx, tickfx(1568 if k != 12 else 2093, 0.05), L[k] + 0.6)
    place(fx, hit(0.14), L[12] + 0.2); place(fx, riser(1.0, 0.045), L[18] - 0.8); place(fx, hit(0.24), L[18] + 1.3); place(fx, chime(("C5", "G5", "C6"), 0.08), L[18] + 1.35)
    place(fx, chime(("D5", "A5", "D6"), 0.06), L[19] + 0.3)
    place(fx, riser(1.0, 0.03), L[20] - 1.0); place(fx, chime(("C5", "E5", "G5"), 0.05), L[20] + 0.1)
    e = np.sqrt(lp(vo ** 2, 6, 1).clip(0)); duck = 1 - 0.6 * np.clip(e / 0.05, 0, 1)
    fade = np.ones(n); fade[-int(0.7 * SR):] = np.linspace(1, 0, int(0.7 * SR))
    m = np.tanh(((bed + fx * 0.9) * duck[:, None] + vo[:, None] * 0.9) * fade[:, None] * 1.05); m = m / np.max(np.abs(m)) * 0.85
    with wave.open(BASE + "/work/saliva.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
    caps = [[round(s - 0.05, 2), round(min(e + 0.25, (tm[k + 1][0] - 0.06) if k + 1 < len(tm) else e + 0.25), 2), SCRIPT[k][2]] for k, (s, e) in enumerate(tm) if SCRIPT[k][2]]
    p = BASE + "/saliva.html"
    if os.path.exists(p):
        s = open(p, encoding="utf-8").read()
        for tag, val in (("L", json.dumps(L)), ("CAPS", json.dumps(caps, ensure_ascii=False)), ("DUR", str(DUR))):
            s, k = re.subn(r"/\*%s\*/.*?/\*END\*/" % tag, lambda _: "/*%s*/%s/*END*/" % (tag, val), s, flags=re.S); assert k == 1, tag
        open(p, "w", encoding="utf-8").write(s)
    json.dump(dict(L=L, DUR=DUR, times=tm, caps=caps, engine=voice.engines_used()), open(BASE + "/work/saliva-times.json", "w"))
    ok = 45 <= DUR <= 60 and all(e <= tm[k + 1][0] for k, (s, e) in enumerate(tm[:-1]))
    print("all lines fit" if ok else "CHECK LENGTH/OVERLAP", "| DUR", DUR, "| words", words, "| voice", "+".join(voice.engines_used()), "\nL =", L)
