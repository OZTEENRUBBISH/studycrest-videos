"""Narration + soundtrack for "You're on a life raft with no fresh water. What if you drank the sea instead?"  Writes work/seawater.wav,
and writes the line times, captions and the length into seawater.html (between /*L*/, /*CAPS*/, /*DUR*/ markers).
The narration is built with ../voice.py (speak_lines): each line is (spoken text, role, caption html, pause before it).
Numbers (checked in ../../queue/sims/sims.json): seawater is about 3.0 to 3.5% sodium chloride, 1000 to 1200 mOsm/L; blood plasma is about 300 mOsm/L
("about four times" less); the human kidney concentrates urine to about 1200 mOsm/L at most, but urea and other solutes take about 600 of that, so the
most salt it can carry is about 600 mOsm/L ("about half as salty as the sea"); 1 L of seawater at 1200 mOsm/L brings 1200 mOsm of salt, which needs
1200 / 600 = 2 L of urine: a net loss of 1 L for every litre drunk (Guyton and Hall, Textbook of Medical Physiology, "Obligatory urine volume");
NOAA: "to get rid of all the excess salt taken in by drinking seawater, you have to urinate more water than you drank"."""
import os, sys, re, json, wave, numpy as np
from scipy import signal
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(BASE))
SCRIPT = [
 ("You're on a life raft, with no fresh water.", "hook", "", 0.0),
 ("What if you drank the sea instead?", "hook", "", 0.0),
 ("Let's work it out!", "hook", "", 0.15),
 ("Seawater is about three point five percent salt.", "explain", "Seawater is about<br><em>3.5% salt</em>.", 0.5),
 ("About four times saltier than your blood.", "explain", "About <em>four times</em><br>saltier than your blood.", 0.3),
 ("Your kidneys have to flush that salt out.", "explain", "Your <em>kidneys</em> have to<br>flush that salt out.", 0.7),
 ("And flushing out salt takes water.", "explain", "And flushing out salt<br><em>takes water</em>.", 0.3),
 ("And your urine can only get so salty.", "explain", "And your urine can only<br>get <em>so salty</em>.", 0.3),
 ("At most, about half as salty as the sea.", "explain", "At most, about <em>half as salty</em><br>as the sea.", 0.4),
 ("The rest is taken by other waste.", "explain", "The rest is taken<br>by <em>other waste</em>.", 0.3),
 ("Now, say you drink one litre.", "explain", "Now, say you drink<br><em>one litre</em>.", 0.7),
 ("To clear its salt, you need two litres of urine.", "explain", "To clear its salt, you need<br><em>two litres</em> of urine.", 0.3),
 ("Drink one litre, and you lose two litres!", "reveal", "Drink one litre, and<br>you <em>lose two litres!</em>", 0.5),
 ("That's one litre of your own water, gone.", "explain", "That's one litre of<br><em>your own water</em>, gone.", 0.6),
 ("The more you drink, the thirstier you get.", "explain", "The more you drink,<br>the <em>thirstier</em> you get.", 0.7),
 ("Water everywhere, and every sip dries you out.", "explain", "Water everywhere, and<br>every sip <em>dries you out</em>.", 0.5),
 ("The safe move is to catch the rain.", "explain", "The safe move is<br>to catch the <em>rain</em>.", 0.9),
 ("Seawater doesn't give you water. It takes it.", "explain", "Seawater doesn't give you water.<br>It <em>takes it</em>.", 1.0),
 ("Follow for more.", "offer", "", 0.6)]
if __name__ == "__main__":
    import voice
    from soundlib import SR, place, N, whoosh, hit, chime, tickfx
    os.makedirs(BASE + "/work", exist_ok=True); lines = [(s[0], s[1]) for s in SCRIPT]
    _, tm = voice.speak_lines(lines, out=BASE + "/work/seawater-voice.wav", lead=0.35)            # pass 1: natural layout
    at = []; prev_end = None
    for k, ((s, e), sc) in enumerate(zip(tm, SCRIPT)):
        t = s if k == 0 else prev_end + (s - tm[k - 1][1]) + sc[3]; at.append(round(t, 3)); prev_end = t + (e - s)
    path, tm = voice.speak_lines(lines, out=BASE + "/work/seawater-voice.wav", at=at, lead=0.35)
    L = [t[0] for t in tm]; DUR = round(tm[-1][1] + 2.3, 1); n = int(DUR * SR); vo = np.zeros(n); v = voice.load(path)[:n]; vo[:len(v)] = v
    words = sum(len(s[0].split()) for s in SCRIPT); assert all(abs(a - b) < 0.02 for a, b in zip(at, L)), (at, L)
    rng = np.random.default_rng(3512)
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
    def rain(d, lvl=0.02, lo=1800, hi=9000): return bp(noise(d), lo, hi) * env(d, 0.4, 0.6) * lvl * (1 + 0.15 * np.sin(2 * np.pi * 0.31 * np.arange(int(d * SR)) / SR))
    def wind(d, lvl=0.03): m = int(d * SR); t = np.arange(m) / SR; return bp(noise(d), 200, 1400) * (t / d) ** 1.6 * lvl
    def slosh(d=1.2, lvl=0.05, lo=180, hi=1400): m = int(d * SR); t = np.arange(m) / SR; return bp(noise(d), lo, hi) * np.exp(-t * 3.2) * (1 + 0.5 * np.sin(2 * np.pi * 5 * t)) * lvl      # water closing over you
    def gong(lvl=0.2, f=92, d=2.4): t = np.arange(int(d * SR)) / SR; return sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (1.6 + 0.5 * i)) / (i + 1) for i, k in enumerate((1, 2.01, 2.76, 4.1))) * lvl      # the heavy, metallic body of the seawater
    def hum(d, lvl=0.012): return lp(noise(d), 240) * env(d, 0.6, 0.8) * lvl      # the hall
    bed = np.zeros((n, 2)); fx = np.zeros((n, 2))
    def surf(d, lvl=0.02): t = np.arange(int(d * SR)) / SR; return bp(noise(d), 180, 1500) * (0.55 + 0.45 * np.sin(2 * np.pi * 0.17 * t) ** 2) * env(d, 0.8, 1.0) * lvl      # slow swell against the raft
    def drip(f=900, lvl=0.05): q = int(0.09 * SR); t = np.arange(q) / SR; return np.sin(2 * np.pi * (f + 1400 * t) * t) * np.exp(-t * 55) * lvl
    # beds: the open sea and an open chord for the question, a thinking pulse for the sums, a low chord inside the body, a bright one from the answer on
    place(bed, pad(["C3", "G3", "E4"], L[3] + 0.3, 0.3, 0.6, 0.03), 0.0)
    place(bed, pad(["A2", "E3", "C4", "G4"], L[5] - L[3] + 0.4, 0.4, 0.6, 0.03), L[3] - 0.2)
    place(bed, pad(["D2", "A2", "F3", "C4"], L[10] - L[5] + 0.4, 0.5, 0.5, 0.034), L[5] - 0.2)
    place(bed, pad(["A2", "E3", "C4", "G4"], L[12] - L[10] + 0.4, 0.4, 0.5, 0.03), L[10] - 0.2)
    for a, b in ((3, 5), (10, 12)):
        for k in range(int((L[b] - L[a]) / 0.5)): place(bed, tickfx(880 if k % 4 else 1320, 0.008), L[a] + k * 0.5, pan=(-0.3 if k % 2 else 0.3))
    place(bed, pad(["C2", "G2", "C3", "E3", "G3"], L[16] - L[12] + 0.4, 0.3, 0.8, 0.036), L[12] - 0.1)
    place(bed, pad(["A2", "E3", "A3", "C4"], L[17] - L[16] + 0.3, 0.4, 0.5, 0.03), L[16] - 0.2)
    place(bed, pad(["D2", "A2", "D3", "F3", "A3"], DUR - L[17] + 0.2, 0.5, 2.2, 0.036), L[17] - 0.2)
    place(bed, surf(L[5] + 0.2, 0.02), 0.0); place(bed, surf(DUR - L[10] + 0.1, 0.02), L[10] - 0.1); place(bed, hum(L[10] - L[5], 0.014), L[5])
    place(bed, rain(L[17] - L[16] + 1.2, 0.022), L[16] + 0.3)
    for k in (3, 5, 10, 12, 14, 16, 17, 18): place(fx, whoosh(0.5, 0.075), L[k] - 0.3)
    for k, dt in ((3, 1.6), (4, 1.5), (8, 1.6), (10, 1.3), (11, 1.9)): place(fx, tickfx(1568, 0.05), L[k] + dt)
    for k in range(8): place(fx, drip(700 + 90 * (k % 4), 0.04), L[6] + 0.3 + k * 0.45, pan=(-0.2 if k % 2 else 0.2))
    place(fx, slosh(1.0, 0.04), L[10] + 0.6); place(fx, slosh(0.8, 0.03), L[14] + 0.5); place(fx, slosh(0.8, 0.03), L[15] + 0.4)
    place(fx, riser(0.9, 0.04), L[12] - 0.85); place(fx, hit(0.24), L[12] + 0.2); place(fx, chime(("C5", "G5", "C6"), 0.08), L[12] + 0.3)
    place(fx, hit(0.14), L[15] + 1.6); place(fx, chime(("G5", "C6", "E6"), 0.05), L[16] + 1.2)
    place(fx, riser(1.0, 0.03), L[18] - 1.0); place(fx, chime(("C5", "E5", "G5"), 0.05), L[18] + 0.1)
    e = np.sqrt(lp(vo ** 2, 6, 1).clip(0)); duck = 1 - 0.6 * np.clip(e / 0.05, 0, 1)
    fade = np.ones(n); fade[-int(0.7 * SR):] = np.linspace(1, 0, int(0.7 * SR))
    m = np.tanh(((bed + fx * 0.9) * duck[:, None] + vo[:, None] * 0.9) * fade[:, None] * 1.05); m = m / np.max(np.abs(m)) * 0.85
    with wave.open(BASE + "/work/seawater.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
    caps = [[round(s - 0.05, 2), round(min(e + 0.25, (tm[k + 1][0] - 0.06) if k + 1 < len(tm) else e + 0.25), 2), SCRIPT[k][2]] for k, (s, e) in enumerate(tm) if SCRIPT[k][2]]
    p = BASE + "/seawater.html"
    if os.path.exists(p):
        s = open(p, encoding="utf-8").read()
        for tag, val in (("L", json.dumps(L)), ("CAPS", json.dumps(caps, ensure_ascii=False)), ("DUR", str(DUR))):
            s, k = re.subn(r"/\*%s\*/.*?/\*END\*/" % tag, lambda _: "/*%s*/%s/*END*/" % (tag, val), s, flags=re.S); assert k == 1, tag
        open(p, "w", encoding="utf-8").write(s)
    json.dump(dict(L=L, DUR=DUR, times=tm, caps=caps, engine=voice.engines_used()), open(BASE + "/work/seawater-times.json", "w"))
    ok = 45 <= DUR <= 60 and all(e <= tm[k + 1][0] for k, (s, e) in enumerate(tm[:-1]))
    print("all lines fit" if ok else "CHECK LENGTH/OVERLAP", "| DUR", DUR, "| words", words, "| voice", "+".join(voice.engines_used()), "\nL =", L)
