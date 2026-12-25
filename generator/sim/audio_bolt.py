"""Narration + soundtrack for "One bolt of lightning. How many times could it charge your phone?"  Writes work/bolt.wav,
and writes the line times, captions and length into bolt.html (between /*L*/, /*CAPS*/, /*DUR*/ markers).
The narration is built with ../voice.py (speak_lines): each line is (spoken text, role, caption html, pause before it).
Numbers (checked in ../../queue/sims/sims.json): the U.S. National Weather Service gives a typical flash as about 300 million volts and
30,000 amps; NOAA's Don MacGorman (in National Geographic, 2012) puts the energy of a flash at 100 to 30,000 megajoules, typically 1,000 to
5,000 MJ, so the film takes the low end of typical, 1 billion joules
(and 30,000 MJ is thirty times that). A phone battery of about 15 Wh holds 15 x 3,600 = 54,000 J.
1,000,000,000 / 54,000 = 18,518 full charges; one a night is 18,518 / 365 = 50.7 years."""
import os, sys, re, json, wave, math, numpy as np
from scipy import signal
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(BASE))
E_J = 1_000_000_000; WH = 15; J_WH = 3600; CHARGE_J = WH * J_WH; CHARGES = E_J / CHARGE_J; YEARS = CHARGES / 365
assert CHARGE_J == 54000 and 18518 < CHARGES < 18519 and CHARGES > 18000 and 50.7 < YEARS < 50.8 and 1000e6 == E_J and 100e6 <= E_J <= 30000e6
SCRIPT = [
 ("One bolt of lightning hits the ground.", "hook", "", 0.0),
 ("How many times could it charge your phone?", "hook", "", 0.0),
 ("Go on, take a guess!", "hook", "", 0.0),
 ("Start with the lightning.", "explain", "Start with<br><em>the lightning</em>.", 0.5),
 ("A typical flash is three hundred million volts.", "explain", "A typical flash is<br><em>three hundred million volts</em>.", 0.0),
 ("Its energy? Around one billion joules.", "explain", "Its energy? Around<br><em>one billion joules</em>.", 0.2),
 ("And that's on the low side.", "explain", "And that's on<br><em>the low side</em>.", 0.2),
 ("A big one carries thirty times more.", "explain", "A big one carries<br><em>thirty times more</em>.", 0.2),
 ("Now look at your phone.", "explain", "Now look at<br><em>your phone</em>.", 0.7),
 ("A full battery holds about fifteen watt-hours.", "explain", "A full battery holds about<br><em>fifteen watt-hours</em>.", 0.0),
 ("That's fifty-four thousand joules.", "explain", "That's <em>fifty-four<br>thousand joules</em>.", 0.2),
 ("So divide one billion by fifty-four thousand.", "explain", "So divide <em>one billion</em><br>by <em>fifty-four thousand</em>.", 0.5),
 ("Over eighteen thousand charges!", "reveal", "Over <em>eighteen thousand</em><br>charges!", 0.5),
 ("One charge a night? That's fifty years.", "explain", "One charge a night?<br>That's <em>fifty years</em>.", 0.4),
 ("All from a single flash.", "explain", "All from<br><em>a single flash</em>.", 0.3),
 ("But here's the catch.", "explain", "But here's <em>the catch</em>.", 0.8),
 ("The whole flash is over in under a second.", "explain", "The whole flash is over<br>in <em>under a second</em>.", 0.0),
 ("It heats the air to tens of thousands of degrees.", "explain", "It heats the air to<br><em>tens of thousands of degrees</em>.", 0.2),
 ("That sudden heat makes the thunder.", "explain", "That sudden heat<br>makes <em>the thunder</em>.", 0.2),
 ("One flash. Fifty years of charging. Gone in a blink.", "explain", "One flash. <em>Fifty years of charging.</em><br>Gone in a blink.", 0.6),
 ("Follow for more.", "offer", "", 0.6)]
if __name__ == "__main__":
    import voice
    from soundlib import SR, place, N, whoosh, hit, chime, tickfx
    os.makedirs(BASE + "/work", exist_ok=True); lines = [(s[0], s[1]) for s in SCRIPT]
    _, tm = voice.speak_lines(lines, out=BASE + "/work/bolt-voice.wav", lead=0.35)            # pass 1: natural layout
    at = []; shift = 0.0
    for (s, e), sc in zip(tm, SCRIPT): shift += sc[3]; at.append(round(s + shift, 3))              # pass 2: extra heart at each scene change
    path, tm = voice.speak_lines(lines, out=BASE + "/work/bolt-voice.wav", at=at, lead=0.35)
    L = [t[0] for t in tm]; DUR = round(tm[-1][1] + 2.3, 1); n = int(DUR * SR); vo = np.zeros(n); v = voice.load(path)[:n]; vo[:len(v)] = v
    words = sum(len(s[0].split()) for s in SCRIPT)
    rng = np.random.default_rng(78)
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
    def thunder(d=3.2, lvl=0.16):     # a crack, then a long low rumble
        m = int(d * SR); t = np.arange(m) / SR; x = lp(noise(d), 160, 2) * 6 * np.exp(-t * 1.1) * (1 + 0.5 * np.sin(2 * np.pi * 2.3 * t + 1)) + bp(noise(d), 900, 5000) * np.exp(-t * 26) * 0.9
        return x * np.minimum(1, t / 0.01) * lvl
    def rain(d, lvl=0.012): return bp(noise(d), 2500, 9000) * env(d, 0.6, 0.8) * lvl
    # beds: rain in the storm scenes, a pad under each step, a soft pulse while the sum is done
    place(bed, rain(L[8] + 0.2, 0.012), 0.0); place(bed, rain(DUR - L[15] + 0.2, 0.012), L[15] - 0.2)
    place(bed, pad(["C3", "G3", "E4"], L[3] + 0.3, 0.4, 0.6, 0.032), 0.0)
    place(bed, pad(["A2", "E3", "C4", "G4"], L[8] - L[3] + 0.4, 0.4, 0.6, 0.03), L[3] - 0.2)
    place(bed, pad(["F2", "C3", "A3", "E4"], L[11] - L[8] + 0.4, 0.4, 0.5, 0.032), L[8] - 0.2)
    place(bed, pad(["G2", "D3", "B3", "F#4"], L[15] - L[11] + 0.4, 0.4, 0.5, 0.032), L[11] - 0.2)
    for k in range(int((L[12] - L[11]) / 0.4)): place(bed, tickfx(880 if k % 4 else 1320, 0.006), L[11] + k * 0.4, pan=(-0.3 if k % 2 else 0.3))
    place(bed, pad(["D2", "A2", "D3", "F3", "A3", "E4"], L[19] - L[15] + 0.4, 0.5, 1.2, 0.034), L[15] - 0.2)
    place(bed, pad(["C2", "G2", "C3", "E3", "G3", "D4"], DUR - L[19] + 0.2, 0.5, 2.2, 0.034), L[19] - 0.2); place(bed, shimmer(DUR - L[19] - 0.5, 0.012), L[19])
    # effects: thunder with each strike, a whoosh on each cut, a tick as each number lands, a riser, hit and chime on the answer
    for tt, lv in ((0.45, 0.2), (L[3] + 0.35, 0.12), (L[16] + 0.3, 0.16), (L[19] + 0.25, 0.14)): place(fx, thunder(3.0, lv), tt)
    for k in (3, 8, 11, 15, 19, 20): place(fx, whoosh(0.5, 0.075), L[k] - 0.3)
    for k in (4, 5, 7, 9, 10, 17): place(fx, tickfx(1568 if k != 10 else 2093, 0.05), L[k] + 0.6)
    place(fx, riser(1.0, 0.045), L[12] - 0.8); place(fx, hit(0.24), L[12] + 0.2); place(fx, chime(("C5", "G5", "C6"), 0.08), L[12] + 0.25)
    place(fx, hit(0.12), L[13] + 1.3); place(fx, chime(("D5", "A5", "D6"), 0.06), L[13] + 1.35)
    place(fx, riser(1.0, 0.03), L[20] - 1.0); place(fx, chime(("C5", "E5", "G5"), 0.05), L[20] + 0.1)
    e = np.sqrt(lp(vo ** 2, 6, 1).clip(0)); duck = 1 - 0.6 * np.clip(e / 0.05, 0, 1)
    fade = np.ones(n); fade[-int(0.7 * SR):] = np.linspace(1, 0, int(0.7 * SR))
    m = np.tanh(((bed + fx * 0.9) * duck[:, None] + vo[:, None] * 0.9) * fade[:, None] * 1.05); m = m / np.max(np.abs(m)) * 0.85
    with wave.open(BASE + "/work/bolt.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
    caps = [[round(s - 0.05, 2), round(min(e + 0.25, (tm[k + 1][0] - 0.06) if k + 1 < len(tm) else e + 0.25), 2), SCRIPT[k][2]] for k, (s, e) in enumerate(tm) if SCRIPT[k][2]]
    p = BASE + "/bolt.html"
    if os.path.exists(p):
        s = open(p, encoding="utf-8").read()
        for tag, val in (("L", json.dumps(L)), ("CAPS", json.dumps(caps, ensure_ascii=False)), ("DUR", str(DUR))):
            s, k = re.subn(r"/\*%s\*/.*?/\*END\*/" % tag, lambda _: "/*%s*/%s/*END*/" % (tag, val), s, flags=re.S); assert k == 1, tag
        open(p, "w", encoding="utf-8").write(s)
    json.dump(dict(L=L, DUR=DUR, times=tm, caps=caps, engine=voice.engines_used()), open(BASE + "/work/bolt-times.json", "w"))
    ok = 45 <= DUR <= 60 and all(e <= tm[k + 1][0] for k, (s, e) in enumerate(tm[:-1]))
    print("all lines fit" if ok else "CHECK LENGTH/OVERLAP", "| DUR", DUR, "| words", words, "| voice", "+".join(voice.engines_used()), "\nL =", L)
