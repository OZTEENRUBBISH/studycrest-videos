"""Narration + soundtrack for "You charge your phone every night. What does a whole year of charging cost?"  Writes work/phone.wav,
and writes the line times, captions and length into phone.html (between /*L*/, /*CAPS*/, /*DUR*/ markers).
The narration is built with ../voice.py (speak_lines): each line is (spoken text, role, caption html, pause before it).
Numbers (checked in ../../queue/sims/sims.json): a phone battery holds about 15 Wh (iPhone 17: 14.35 Wh; recent iPhones run from about
12 to 22 Wh); a 2,000 W kettle uses 15 Wh in 15 / 2000 h = 27 s; a full charge every night for a year is 15 x 365 = 5,475 Wh = 5.475 kWh,
about five and a half; at an example price of 50 cents a kWh (on the expensive side: the Australian Energy Regulator's 2026-27 default
offers work out at about 43 to 58 cents a kWh with the daily charges included) that is 5.475 x 0.50 = $2.74, under three dollars; a
2,000 W heater uses 5.475 kWh in 2.74 hours, under three."""
import os, sys, re, json, wave, math, numpy as np
from scipy import signal
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(BASE))
WH = 15; YEAR_WH = WH * 365; KWH = YEAR_WH / 1000; PRICE = 0.50; COST = KWH * PRICE; KETTLE_S = WH / 2000 * 3600; HEATER_H = KWH / 2.0
assert COST / 365 < 0.01 and YEAR_WH == 5475 and abs(KWH - 5.5) < 0.05 and 2.7 < COST < 3.0 and round(COST, 2) == 2.74 and 26 < KETTLE_S < 30 and 2.7 < HEATER_H < 3.0
for dollars, kwh in ((1899, 3900), (2328, 4900), (2604, 4600), (1988, 4600), (2334, 4000)): assert 0.42 < dollars / kwh < 0.59      # AER default market offer 2026-27
SCRIPT = [
 ("You charge your phone every single night.", "hook", "", 0.0),
 ("So what does a whole year cost you?", "hook", "", 0.0),
 ("Fifty dollars? A hundred? Take a guess!", "hook", "", 0.0),
 ("Start with the battery.", "explain", "Start with <em>the battery</em>.", 0.5),
 ("It holds about fifteen watt-hours.", "explain", "It holds about<br><em>fifteen watt-hours</em>.", 0.0),
 ("Sounds like a lot? It isn't.", "explain", "Sounds like a lot?<br><em>It isn't.</em>", 0.2),
 ("An electric kettle uses that in about thirty seconds.", "explain", "An electric kettle uses that<br>in about <em>thirty seconds</em>.", 0.0),
 ("Now fill it every night for a year.", "explain", "Now fill it <em>every night</em><br>for a year.", 0.6),
 ("Fifteen times three hundred and sixty-five.", "explain", "<em>Fifteen</em> times <em>three hundred<br>and sixty-five</em>.", 0.0),
 ("That's about five point five kilowatt-hours.", "explain", "That's about<br><em>5.5 kilowatt-hours</em>.", 0.3),
 ("Let's say power costs fifty cents a kilowatt-hour.", "explain", "Let's say power costs<br><em>fifty cents</em> a kilowatt-hour.", 0.6),
 ("That's on the expensive side.", "explain", "That's on the<br><em>expensive side</em>.", 0.0),
 ("Now multiply five point five by fifty cents.", "explain", "Now multiply <em>5.5</em><br>by <em>fifty cents</em>.", 0.3),
 ("Under three dollars. For the whole year!", "reveal", "<em>Under three dollars.</em><br>For the whole year!", 0.5),
 ("That's less than one cent a night.", "explain", "That's less than<br><em>one cent a night</em>.", 0.3),
 ("And here's the twist.", "explain", "And here's <em>the twist</em>.", 0.7),
 ("A small heater burns that much in under three hours.", "explain", "A small heater burns that much<br>in <em>under three hours</em>.", 0.0),
 ("Your phone's whole year. One chilly evening.", "explain", "Your phone's <em>whole year</em>.<br>One chilly evening.", 0.3),
 ("A year of charging costs less than a coffee.", "explain", "A year of charging costs<br><em>less than a coffee</em>.", 0.6),
 ("Follow for more.", "offer", "", 0.6)]
if __name__ == "__main__":
    import voice
    from soundlib import SR, place, N, whoosh, hit, chime, tickfx
    os.makedirs(BASE + "/work", exist_ok=True); lines = [(s[0], s[1]) for s in SCRIPT]
    _, tm = voice.speak_lines(lines, out=BASE + "/work/phone-voice.wav", lead=0.35)            # pass 1: natural layout
    at = []; shift = 0.0
    for (s, e), sc in zip(tm, SCRIPT): shift += sc[3]; at.append(round(s + shift, 3))              # pass 2: extra heart at each scene change
    path, tm = voice.speak_lines(lines, out=BASE + "/work/phone-voice.wav", at=at, lead=0.35)
    L = [t[0] for t in tm]; DUR = round(tm[-1][1] + 2.3, 1); n = int(DUR * SR); vo = np.zeros(n); v = voice.load(path)[:n]; vo[:len(v)] = v
    words = sum(len(s[0].split()) for s in SCRIPT)
    rng = np.random.default_rng(69)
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
    # beds: a quiet night-room tone, a pad under each step, a soft pulse while the sums are done, crickets outside at the start and end
    def room(d, lvl): return lp(noise(d), 260) * env(d, 0.5, 0.6) * lvl
    def crickets(d, lvl=0.006):
        t = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 38 * t) > 0.2) * (np.sin(2 * np.pi * 1.6 * t) > 0.1) * env(d, 0.5, 0.6) * lvl
    place(bed, room(DUR, 0.02), 0.0); place(bed, crickets(L[3] + 0.2), 0.0); place(bed, crickets(DUR - L[18] - 0.3, 0.004), L[18])
    place(bed, pad(["C3", "G3", "E4"], L[3] + 0.3, 0.4, 0.6, 0.032), 0.0)
    place(bed, pad(["A2", "E3", "C4", "G4"], L[7] - L[3] + 0.4, 0.4, 0.6, 0.03), L[3] - 0.2)
    place(bed, pad(["F2", "C3", "A3", "E4"], L[10] - L[7] + 0.4, 0.4, 0.5, 0.032), L[7] - 0.2)
    place(bed, pad(["G2", "D3", "B3", "F#4"], L[15] - L[10] + 0.4, 0.4, 0.5, 0.032), L[10] - 0.2)
    for k in range(int((L[13] - L[4]) / 0.5)): place(bed, tickfx(880 if k % 4 else 1320, 0.006), L[4] + k * 0.5, pan=(-0.3 if k % 2 else 0.3))
    place(bed, pad(["D2", "A2", "D3", "F3", "A3", "E4"], L[18] - L[15] + 0.4, 0.5, 1.2, 0.034), L[15] - 0.2)
    place(bed, pad(["C2", "G2", "C3", "E3", "G3", "D4"], DUR - L[18] + 0.2, 0.5, 2.2, 0.034), L[18] - 0.2); place(bed, shimmer(DUR - L[18] - 0.5, 0.012), L[18])
    # effects: a whoosh on each cut, a tick as each number lands, a riser, hit and chime on the answer, a kettle click and three coins
    for k in (3, 7, 10, 15, 18, 19): place(fx, whoosh(0.5, 0.075), L[k] - 0.3)
    for k in (4, 6, 8, 9, 11, 16): place(fx, tickfx(1568 if k != 9 else 2093, 0.05), L[k] + 0.6)
    place(fx, pop(900, 0.05), L[6] + 2.2)
    place(fx, riser(1.0, 0.045), L[13] - 0.8); place(fx, hit(0.24), L[13] + 0.2); place(fx, chime(("C5", "G5", "C6"), 0.08), L[13] + 0.25)
    for q in range(3): place(fx, tickfx(2637, 0.06), L[13] + 0.9 + q * 0.22)
    place(fx, hit(0.12), L[16] + 0.3); place(fx, chime(("D5", "A5", "D6"), 0.06), L[18] + 1.4)
    place(fx, riser(1.0, 0.03), L[19] - 1.0); place(fx, chime(("C5", "E5", "G5"), 0.05), L[19] + 0.1)
    e = np.sqrt(lp(vo ** 2, 6, 1).clip(0)); duck = 1 - 0.6 * np.clip(e / 0.05, 0, 1)
    fade = np.ones(n); fade[-int(0.7 * SR):] = np.linspace(1, 0, int(0.7 * SR))
    m = np.tanh(((bed + fx * 0.9) * duck[:, None] + vo[:, None] * 0.9) * fade[:, None] * 1.05); m = m / np.max(np.abs(m)) * 0.85
    with wave.open(BASE + "/work/phone.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
    caps = [[round(s - 0.05, 2), round(min(e + 0.25, (tm[k + 1][0] - 0.06) if k + 1 < len(tm) else e + 0.25), 2), SCRIPT[k][2]] for k, (s, e) in enumerate(tm) if SCRIPT[k][2]]
    p = BASE + "/phone.html"
    if os.path.exists(p):
        s = open(p, encoding="utf-8").read()
        for tag, val in (("L", json.dumps(L)), ("CAPS", json.dumps(caps, ensure_ascii=False)), ("DUR", str(DUR))):
            s, k = re.subn(r"/\*%s\*/.*?/\*END\*/" % tag, lambda _: "/*%s*/%s/*END*/" % (tag, val), s, flags=re.S); assert k == 1, tag
        open(p, "w", encoding="utf-8").write(s)
    json.dump(dict(L=L, DUR=DUR, times=tm, caps=caps, engine=voice.engines_used()), open(BASE + "/work/phone-times.json", "w"))
    ok = 45 <= DUR <= 60 and all(e <= tm[k + 1][0] for k, (s, e) in enumerate(tm[:-1]))
    print("all lines fit" if ok else "CHECK LENGTH/OVERLAP", "| DUR", DUR, "| words", words, "| voice", "+".join(voice.engines_used()), "\nL =", L)
