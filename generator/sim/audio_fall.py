"""Narration + soundtrack for "You step out of a plane at cruising height. How long until you reach the ground?"  Writes work/fall.wav,
and writes the line times, captions and length into fall.html (between /*L*/, /*CAPS*/, /*DUR*/ markers).
The narration is built with ../voice.py (speak_lines): each line is (spoken text, role, caption html, pause before it).
Numbers (checked in ../../queue/sims/sims.json): cruising height about 35,000 ft = 10,668 m; with no air t = sqrt(2h/g) = 46.6 s and
v = g t = 457 m/s = 1,647 km/h (sound: 343 m/s = 1,235 km/h); with air a skydiver's terminal speed is about 200 km/h = 55.6 m/s, so
10,668 / 55.6 = 192 s = 3 min 12 s; with the thinner air of the standard atmosphere (terminal speed rising as 1/sqrt(density)) the fall
peaks near 330 km/h and takes about 152 s = 2 min 32 s."""
import os, sys, re, json, wave, math, numpy as np
from scipy import signal
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(BASE))
H = 35000 * 0.3048; G = 9.81; VT = 200 / 3.6
assert abs(H - 10668) < 1e-6 and 46.5 < math.sqrt(2 * H / G) < 46.8 and 1640 < G * math.sqrt(2 * H / G) * 3.6 < 1655 and G * math.sqrt(2 * H / G) > 343
assert 191.5 < H / VT < 192.5
def rho(z): T0, Lr = 288.15, 0.0065; return 1.225 * ((T0 - Lr * z) / T0) ** (9.80665 / (287.05 * Lr) - 1)      # standard atmosphere, below 11 km
def real_fall():
    z, v, t, dt, vmax = H, 0.0, 0.0, 0.01, 0.0
    while z > 0: vt = VT * math.sqrt(1.225 / rho(z)); v += G * (1 - (v / vt) ** 2) * dt; z -= v * dt; t += dt; vmax = max(vmax, v)
    return t, vmax * 3.6, v * 3.6
RT, RVMAX, RVEND = real_fall()
assert 150 < RT < 154 and 320 < RVMAX < 335 and 199 < RVEND < 204
SCRIPT = [
 ("You step out of a plane at cruising height.", "hook", "", 0.0),
 ("How long until you reach the ground?", "hook", "", 0.0),
 ("Seconds? Go on, take a guess!", "hook", "", 0.0),
 ("Start with the height.", "explain", "Start with <em>the height</em>.", 0.5),
 ("Airliners cruise at about thirty-five thousand feet.", "explain", "Airliners cruise at about<br><em>35,000 feet</em>.", 0.0),
 ("That's nearly eleven kilometres up.", "explain", "That's nearly<br><em>11 kilometres</em> up.", 0.0),
 ("First, pretend there's no air at all.", "explain", "First, pretend there's<br><em>no air</em> at all.", 0.5),
 ("Gravity speeds you up the whole way down.", "explain", "Gravity <em>speeds you up</em><br>the whole way down.", 0.0),
 ("You'd land in just forty-seven seconds.", "explain", "You'd land in just<br><em>47 seconds</em>.", 0.0),
 ("Going faster than the speed of sound!", "explain", "Going faster than<br><em>the speed of sound</em>!", 0.0),
 ("But the air pushes back.", "explain", "But the air<br><em>pushes back</em>.", 0.6),
 ("Soon it balances your weight exactly.", "explain", "Soon it <em>balances</em><br>your weight exactly.", 0.0),
 ("Your speed stops rising, near two hundred kilometres an hour.", "explain", "Your speed stops rising,<br>near <em>200 km/h</em>.", 0.0),
 ("So divide the height by that speed.", "explain", "So divide <em>the height</em><br>by that speed.", 0.5),
 ("That's just over three minutes of falling!", "reveal", "That's just over<br><em>3 minutes</em> of falling!", 0.45),
 ("And here's the twist.", "explain", "And here's <em>the twist</em>.", 0.7),
 ("High up, the thin air lets you fall faster.", "explain", "High up, the <em>thin air</em><br>lets you fall faster.", 0.0),
 ("Over three hundred kilometres an hour, at first.", "explain", "Over <em>300 km/h</em>,<br>at first.", 0.0),
 ("As the air thickens, you actually slow down!", "explain", "As the air thickens,<br>you actually <em>slow down</em>!", 0.0),
 ("The real fall is nearer two and a half minutes.", "explain", "The real fall is nearer<br><em>2½ minutes</em>.", 0.3),
 ("Follow for more.", "offer", "", 0.6)]
if __name__ == "__main__":
    import voice
    from soundlib import SR, place, N, whoosh, hit, chime, tickfx
    os.makedirs(BASE + "/work", exist_ok=True); lines = [(s[0], s[1]) for s in SCRIPT]
    _, tm = voice.speak_lines(lines, out=BASE + "/work/fall-voice.wav", lead=0.35)            # pass 1: natural layout
    at = []; shift = 0.0
    for (s, e), sc in zip(tm, SCRIPT): shift += sc[3]; at.append(round(s + shift, 3))              # pass 2: extra heart at each scene change
    path, tm = voice.speak_lines(lines, out=BASE + "/work/fall-voice.wav", at=at, lead=0.35)
    L = [t[0] for t in tm]; DUR = round(tm[-1][1] + 2.3, 1); n = int(DUR * SR); vo = np.zeros(n); v = voice.load(path)[:n]; vo[:len(v)] = v
    words = sum(len(s[0].split()) for s in SCRIPT)
    rng = np.random.default_rng(68)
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
    # beds: high wind all the way down (louder in the falling scenes), a pad under each step, a pulse while the sums are done
    def wind(d, lvl, lo=250, hi=1400):
        t = np.arange(int(d * SR)) / SR; x = bp(noise(d), lo, hi) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.31 * t + 1.0) + 0.15 * np.sin(2 * np.pi * 0.83 * t)); return x * env(d, 0.4, 0.5) * lvl
    place(bed, wind(L[3] + 0.2, 0.030), 0.0); place(bed, wind(L[6] - L[3], 0.010), L[3]); place(bed, wind(L[10] - L[6], 0.022, 300, 2200), L[6])
    place(bed, wind(L[13] - L[10], 0.032), L[10]); place(bed, wind(L[15] - L[13], 0.014), L[13]); place(bed, wind(L[19] - L[15] + 0.4, 0.034, 250, 1800), L[15]); place(bed, wind(DUR - L[19] - 0.4, 0.010), L[19] + 0.4)
    place(bed, pad(["C3", "G3", "E4"], L[3] + 0.3, 0.4, 0.6, 0.032), 0.0)
    place(bed, pad(["A2", "E3", "C4", "G4"], L[6] - L[3] + 0.4, 0.4, 0.6, 0.03), L[3] - 0.2)
    place(bed, pad(["F2", "C3", "A3", "E4"], L[10] - L[6] + 0.4, 0.4, 0.5, 0.032), L[6] - 0.2)
    place(bed, pad(["G2", "D3", "B3", "F#4"], L[13] - L[10] + 0.4, 0.4, 0.5, 0.032), L[10] - 0.2)
    for k in range(int((L[14] - L[4]) / 0.5)): place(bed, tickfx(880 if k % 4 else 1320, 0.006), L[4] + k * 0.5, pan=(-0.3 if k % 2 else 0.3))
    place(bed, pad(["C2", "G2", "C3", "E3", "G3", "D4"], L[15] - L[13] + 0.4, 0.5, 1.2, 0.036), L[13] - 0.2); place(bed, shimmer(L[15] - L[14], 0.011), L[14] + 0.3)
    place(bed, pad(["D2", "A2", "D3", "F3", "A3", "E4"], DUR - L[15] + 0.2, 0.5, 2.2, 0.034), L[15] - 0.2); place(bed, shimmer(DUR - L[19] - 0.5, 0.012, ("D5", "F5", "A5")), L[19])
    # effects: a whoosh on each cut, a tick as each number lands, a riser, hit and chime on the answers, a soft thump as the parachute opens
    for k in (3, 6, 10, 13, 15, 20): place(fx, whoosh(0.5, 0.075), L[k] - 0.3)
    for k in (4, 5, 8, 9, 12, 17): place(fx, tickfx(1568 if k not in (8, 12) else 2093, 0.05), L[k] + 0.6)
    place(fx, riser(1.6, 0.04), L[8] - 0.3); place(fx, hit(0.16), L[8] + 1.5)
    place(fx, riser(1.0, 0.045), L[14] - 0.8); place(fx, hit(0.24), L[14] + 0.25); place(fx, chime(("C5", "G5", "C6"), 0.08), L[14] + 0.3)
    place(fx, hit(0.14), L[18] + 0.3); place(fx, chime(("D5", "A5", "D6"), 0.06), L[19] + 1.6)
    place(fx, whoosh(0.7, 0.09), L[19] + 0.2); place(fx, hit(0.12), L[19] + 0.75)
    place(fx, riser(1.0, 0.03), L[20] - 1.0); place(fx, chime(("C5", "E5", "G5"), 0.05), L[20] + 0.1)
    e = np.sqrt(lp(vo ** 2, 6, 1).clip(0)); duck = 1 - 0.6 * np.clip(e / 0.05, 0, 1)
    fade = np.ones(n); fade[-int(0.7 * SR):] = np.linspace(1, 0, int(0.7 * SR))
    m = np.tanh(((bed + fx * 0.9) * duck[:, None] + vo[:, None] * 0.9) * fade[:, None] * 1.05); m = m / np.max(np.abs(m)) * 0.85
    with wave.open(BASE + "/work/fall.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
    caps = [[round(s - 0.05, 2), round(min(e + 0.25, (tm[k + 1][0] - 0.06) if k + 1 < len(tm) else e + 0.25), 2), SCRIPT[k][2]] for k, (s, e) in enumerate(tm) if SCRIPT[k][2]]
    p = BASE + "/fall.html"
    if os.path.exists(p):
        s = open(p, encoding="utf-8").read()
        for tag, val in (("L", json.dumps(L)), ("CAPS", json.dumps(caps, ensure_ascii=False)), ("DUR", str(DUR))):
            s, k = re.subn(r"/\*%s\*/.*?/\*END\*/" % tag, lambda _: "/*%s*/%s/*END*/" % (tag, val), s, flags=re.S); assert k == 1, tag
        open(p, "w", encoding="utf-8").write(s)
    json.dump(dict(L=L, DUR=DUR, times=tm, caps=caps, engine=voice.engines_used()), open(BASE + "/work/fall-times.json", "w"))
    ok = 45 <= DUR <= 60 and all(e <= tm[k + 1][0] for k, (s, e) in enumerate(tm[:-1]))
    print("all lines fit" if ok else "CHECK LENGTH/OVERLAP", "| DUR", DUR, "| words", words, "| voice", "+".join(voice.engines_used()), "\nL =", L)
