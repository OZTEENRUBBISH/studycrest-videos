"""Narration + soundtrack for "You see a flash, then count five seconds to the thunder. How far away was the lightning?"  Writes work/thunder.wav,
and writes the line times, captions, the flash time and the length into thunder.html (between /*L*/, /*CAPS*/, /*T0*/, /*DUR*/ markers).
The narration is built with ../voice.py (speak_lines): each line is (spoken text, role, caption html, pause before it).
The count is real time: the flash is at T0, "One." to "Five." are centred on T0 + 1 ... T0 + 5 and the thunder lands at T0 + 5.
Numbers (checked in ../../queue/sims/sims.json): light 299,792 km/s; sound in air 331.3 x sqrt(1 + T/273.15) = 343 m/s at 20 C ("about 340");
5 s x 340 m/s = 1,700 m = 1.7 km (5 x 343 = 1,715 m); 1 km / 343 m/s = 2.9 s ("three seconds is about one kilometre", NOAA: divide by 3 for km);
lightning can strike more than 10 miles (16 km) from the rain, and if you can hear thunder you are within striking distance (NOAA)."""
import os, sys, re, json, wave, numpy as np
from scipy import signal
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(BASE))
SCRIPT = [
 ("You see lightning. Five seconds later, thunder.", "hook", "", 0.0),
 ("So how far away was it?", "hook", "", 0.0),
 ("Let's work it out!", "hook", "", 0.0),
 ("Light is fast. Three hundred thousand kilometres a second.", "explain", "Light is fast. <em>300,000</em><br>kilometres a second.", 0.55),
 ("The flash reaches you almost instantly.", "explain", "The flash reaches you<br><em>almost instantly</em>.", 0.0),
 ("But sound is slow. It crawls through the air.", "explain", "But sound is slow. It<br><em>crawls</em> through the air.", 0.3),
 ("About three hundred and forty metres a second.", "explain", "About <em>340 metres</em><br>a second.", 0.0),
 ("Start counting when you see the flash.", "explain", "Start counting when<br>you <em>see the flash</em>.", 0.5),
 ("One.", "explain", "<em>One.</em>", 0.0), ("Two.", "explain", "<em>Two.</em>", 0.0), ("Three.", "explain", "<em>Three.</em>", 0.0), ("Four.", "explain", "<em>Four.</em>", 0.0), ("Five.", "explain", "<em>Five.</em>", 0.0),
 ("Thunder! Five seconds at three hundred and forty metres.", "explain", "Thunder! <em>5 seconds</em><br>at <em>340 metres</em>.", 0.0),
 ("That's one thousand seven hundred metres.", "explain", "That's <em>1,700 metres</em>.", 0.0),
 ("The strike was under two kilometres away!", "reveal", "The strike was under<br><em>two kilometres</em> away!", 0.4),
 ("Quick rule: three seconds is about one kilometre.", "explain", "Quick rule: <em>3 seconds</em><br>is about <em>1 kilometre</em>.", 0.9),
 ("But here's the catch.", "explain", "But here's <em>the catch</em>.", 0.7),
 ("Lightning can strike sixteen kilometres from the rain.", "explain", "Lightning can strike<br><em>16 kilometres</em> from the rain.", 0.0),
 ("So if you can hear thunder, you're in range.", "explain", "So if you can hear thunder,<br><em>you're in range</em>.", 0.3),
 ("Count the seconds, then get indoors.", "explain", "Count the seconds,<br>then <em>get indoors</em>.", 0.5),
 ("Follow for more.", "offer", "", 0.6)]
C0 = 8      # index of "One."
if __name__ == "__main__":
    import voice
    from soundlib import SR, place, N, whoosh, hit, chime, tickfx
    os.makedirs(BASE + "/work", exist_ok=True); lines = [(s[0], s[1]) for s in SCRIPT]
    _, tm = voice.speak_lines(lines, out=BASE + "/work/thunder-voice.wav", lead=0.35)            # pass 1: natural layout
    at = []; T0 = None; prev_end = None
    for k, ((s, e), sc) in enumerate(zip(tm, SCRIPT)):
        d = e - s; t = s if k == 0 else prev_end + (s - tm[k - 1][1]) + sc[3]
        if k == C0: T0 = round(at[-1] + (tm[k - 1][1] - tm[k - 1][0]) + 0.75, 2)                  # the flash: just after "...see the flash."
        if C0 <= k < C0 + 5: t = T0 + (k - C0 + 1) - d / 2                                       # each count word centred on its second
        if k == C0 + 5: t = T0 + 5.0 + 1.5                                                       # let the thunder land first
        at.append(round(t, 3)); prev_end = t + d
    path, tm = voice.speak_lines(lines, out=BASE + "/work/thunder-voice.wav", at=at, lead=0.35)
    L = [t[0] for t in tm]; DUR = round(tm[-1][1] + 2.3, 1); n = int(DUR * SR); vo = np.zeros(n); v = voice.load(path)[:n]; vo[:len(v)] = v
    words = sum(len(s[0].split()) for s in SCRIPT); assert all(abs(a - b) < 0.02 for a, b in zip(at, L)), (at, L)
    rng = np.random.default_rng(343)
    def sos(kind, f, order=2): return signal.butter(order, f, kind, fs=SR, output="sos")
    def noise(d): return rng.normal(0, 1, int(d * SR))
    def lp(x, f, o=2): return signal.sosfilt(sos("lowpass", f, o), x)
    def hp(x, f, o=2): return signal.sosfilt(sos("highpass", f, o), x)
    def bp(x, a, b): return signal.sosfilt(sos("bandpass", [a, b]), x)
    def env(d, a, r): t = np.arange(int(d * SR)) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.minimum(1, (d - t) / max(r, 1e-4)).clip(0)
    def pad(notes, d, a=1.0, r=1.4, lvl=0.03):
        t = np.arange(int(d * SR)) / SR; x = sum(np.sin(2 * np.pi * N(nm) * t + k * 1.3) + 0.3 * np.sin(2 * np.pi * N(nm) * 2.003 * t + k) + 0.1 * np.sin(2 * np.pi * N(nm) * 3.01 * t) for k, nm in enumerate(notes))
        return x * env(d, a, r) * lvl * (1 + 0.1 * np.sin(2 * np.pi * 0.23 * t))
    def boom(f=46, d=1.8, lvl=0.5):
        t = np.arange(int(d * SR)) / SR; return (np.sin(2 * np.pi * np.cumsum(f + 70 * np.exp(-t * 14)) / SR) * np.exp(-t * 2.6) + lp(noise(d), 180) * np.exp(-t * 7) * 0.5) * lvl
    def thunder(d=3.2, lvl=0.5):
        t = np.arange(int(d * SR)) / SR; return (lp(noise(d), 110, 3) * 5 * np.exp(-t * 1.5) * (1 + 0.6 * np.sin(2 * np.pi * 3.1 * t) * np.exp(-t)) + boom(42, d, 0.9)[: len(t)]) * lvl * 0.5
    def crack(lvl=0.3): d = 0.5; t = np.arange(int(d * SR)) / SR; return (hp(noise(d), 1800) * np.exp(-t * 16) + bp(noise(d), 300, 2500) * np.exp(-t * 7) * 0.8) * lvl
    def rainb(d, lvl=0.02): return (hp(noise(d), 2200) + bp(noise(d), 500, 1800) * 0.6) * env(d, 0.5, 0.8) * lvl
    def riser(d=1.2, lvl=0.05): m = int(d * SR); t = np.arange(m) / SR; return (bp(noise(d), 1500, 7000) * 0.5 + np.sin(2 * np.pi * np.cumsum(np.linspace(200, 880, m)) / SR) * 0.4) * (t / d) ** 2.2 * lvl
    def zip_(lvl=0.05): m = int(0.14 * SR); t = np.arange(m) / SR; return np.sin(2 * np.pi * np.cumsum(np.linspace(600, 5200, m)) / SR) * np.sin(np.pi * t / 0.14) ** 2 * lvl      # the light pulse
    bed = np.zeros((n, 2)); fx = np.zeros((n, 2))
    # beds: rain on the window all the way through, a dark pad for the storm, a thinking pulse for the sums, held breath for the count, a wide pad after the answer
    place(bed, rainb(DUR, 0.012), 0.0, pan=-0.2); place(bed, rainb(DUR, 0.010), 0.0, pan=0.25)
    place(bed, pad(["D2", "A2", "F3"], L[3] + 0.3, 0.4, 0.6, 0.034), 0.0)
    place(bed, pad(["A2", "E3", "C4", "G4"], L[7] - L[3] + 0.4, 0.4, 0.6, 0.03), L[3] - 0.2)
    for k in range(int((L[7] - L[3]) / 0.5)): place(bed, tickfx(880 if k % 4 else 1320, 0.008), L[3] + k * 0.5, pan=(-0.3 if k % 2 else 0.3))
    place(bed, pad(["D2", "A2"], T0 + 5.2 - L[7], 0.5, 0.3, 0.03), L[7] - 0.2)
    place(bed, pad(["A2", "E3", "C4", "G4"], L[16] - L[13] + 0.6, 0.4, 0.6, 0.03), L[13] - 0.2)
    for k in range(int((L[15] - L[13]) / 0.5)): place(bed, tickfx(880 if k % 4 else 1320, 0.008), L[13] + k * 0.5, pan=(-0.3 if k % 2 else 0.3))
    place(bed, pad(["C2", "G2", "C3", "E3", "G3"], L[17] - L[16] + 0.4, 0.5, 0.8, 0.034), L[16] - 0.2)
    place(bed, pad(["D2", "A2", "D3", "F3", "A3"], DUR - L[17] + 0.2, 0.5, 2.2, 0.036), L[17] - 0.2)
    # the opening strike: a silent flash, and its thunder five real seconds later, kept low under the voice
    place(fx, zip_(0.03), 0.3); place(fx, thunder(3.0, 0.16), 5.3, pan=-0.3)
    for k in (3, 5, 7, 13, 16, 17, 19, 20): place(fx, whoosh(0.5, 0.075), L[k] - 0.3)
    place(fx, zip_(0.06), L[3] + 1.2); place(fx, tickfx(1568, 0.05), L[4] + 0.9); place(fx, tickfx(1568, 0.05), L[6] + 1.0)
    # the count: the flash makes no sound; a soft tick on every second; then the thunder arrives at T0 + 5
    place(fx, zip_(0.045), T0)
    for k in range(1, 5): place(fx, tickfx(1175, 0.035), T0 + k)
    place(fx, crack(0.34), T0 + 5.0); place(fx, thunder(3.4, 0.62), T0 + 5.03); place(fx, boom(40, 2.2, 0.22), T0 + 5.05)
    for k, dt in ((13, 0.5), (14, 0.5)): place(fx, tickfx(1568, 0.05), L[k] + dt)
    place(fx, riser(0.9, 0.04), L[15] - 0.8); place(fx, hit(0.24), L[15] + 0.25); place(fx, chime(("C5", "G5", "C6"), 0.08), L[15] + 0.3)
    place(fx, tickfx(2093, 0.05), L[16] + 0.9); place(fx, chime(("G5", "C6", "E6"), 0.05), L[16] + 2.2)
    place(fx, crack(0.2), L[18] + 1.2); place(fx, thunder(2.6, 0.3), L[18] + 1.25, pan=0.3); place(fx, thunder(2.0, 0.12), L[19] + 0.6, pan=-0.4)
    place(fx, riser(1.0, 0.03), L[21] - 1.0); place(fx, chime(("C5", "E5", "G5"), 0.05), L[21] + 0.1)
    e = np.sqrt(lp(vo ** 2, 6, 1).clip(0)); duck = 1 - 0.6 * np.clip(e / 0.05, 0, 1)
    fade = np.ones(n); fade[-int(0.7 * SR):] = np.linspace(1, 0, int(0.7 * SR))
    m = np.tanh(((bed + fx * 0.9) * duck[:, None] + vo[:, None] * 0.9) * fade[:, None] * 1.05); m = m / np.max(np.abs(m)) * 0.85
    with wave.open(BASE + "/work/thunder.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
    caps = [[round(s - 0.05, 2), round(min(e + 0.25, (tm[k + 1][0] - 0.06) if k + 1 < len(tm) else e + 0.25), 2), SCRIPT[k][2]] for k, (s, e) in enumerate(tm) if SCRIPT[k][2]]
    p = BASE + "/thunder.html"
    if os.path.exists(p):
        s = open(p, encoding="utf-8").read()
        for tag, val in (("L", json.dumps(L)), ("CAPS", json.dumps(caps, ensure_ascii=False)), ("DUR", str(DUR)), ("T0", str(T0))):
            s, k = re.subn(r"/\*%s\*/.*?/\*END\*/" % tag, lambda _: "/*%s*/%s/*END*/" % (tag, val), s, flags=re.S); assert k == 1, tag
        open(p, "w", encoding="utf-8").write(s)
    json.dump(dict(L=L, DUR=DUR, T0=T0, times=tm, caps=caps, engine=voice.engines_used()), open(BASE + "/work/thunder-times.json", "w"))
    ok = 45 <= DUR <= 60 and all(e <= tm[k + 1][0] for k, (s, e) in enumerate(tm[:-1]))
    print("all lines fit" if ok else "CHECK LENGTH/OVERLAP", "| DUR", DUR, "| words", words, "| T0", T0, "| voice", "+".join(voice.engines_used()), "\nL =", L)
