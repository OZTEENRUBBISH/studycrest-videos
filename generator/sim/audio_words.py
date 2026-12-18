"""Narration + soundtrack for "How many words will you say in your life?"  Writes work/words.wav,
and writes the line times, captions and length into words.html (between /*L*/, /*CAPS*/, /*DUR*/ markers).
The narration is built with ../voice.py (speak_lines): each line is (spoken text, role, caption html, pause before it).
Numbers (checked in ../../queue/sims/sims.json): Tidwell, Danvers, Pfeifer ... Mehl, J Pers Soc Psychol 2025;128(2):367-391: 2,197 people
wearing a small recorder (the EAR) that samples short clips of the day; men averaged 11,950 and women 13,349 words a day, and the University
of Arizona release says the average "fell from about 16,000 to about 13,000". Said as "about thirteen thousand": 13,000 x 365 = 4,745,000 a
year ("about four point seven million"); x 80 years = 379,600,000 ("about three hundred and eighty million"). A novel is taken as 90,000
words (Writer's Digest: novels run from about 71,000 to 109,000 words): 13,000 x 7 = 91,000 a week, so about one novel a week, and
379,600,000 / 90,000 = 4,218 novels ("over four thousand"). The same study's least talkative person spoke an estimated 100 words a day and
the most talkative more than 120,000."""
import os, sys, re, json, wave, numpy as np
from scipy import signal
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BASE); sys.path.insert(0, os.path.dirname(BASE))
DAY = 13000; YEAR = DAY * 365; LIFE = YEAR * 80; NOVEL = 90000; WEEK = DAY * 7; NOVELS = LIFE / NOVEL
assert YEAR == 4745000 and LIFE == 379600000 and WEEK == 91000 and 4200 < NOVELS < 4230 and round(NOVELS) == 4218 and 11950 < DAY < 13349 + 1 and 71000 <= NOVEL <= 109000
assert abs(YEAR / 1e6 - 4.7) < 0.05 and abs(LIFE / 1e6 - 380) < 0.5 and abs(WEEK / NOVEL - 1) < 0.02 and 51 < YEAR / NOVEL < 54
SCRIPT = [
 ("How many words will you say in your life?", "hook", "", 0.0),
 ("Go on, take a guess!", "hook", "", 0.0),
 ("Let's work it out, from one day.", "explain", "Let's <em>work it out</em>,<br>from one day.", 0.7),
 ("Scientists recorded over two thousand people.", "explain", "Scientists recorded over<br><em>two thousand people</em>.", 0.3),
 ("A small recorder caught bits of their day.", "explain", "A small <em>recorder</em> caught<br>bits of their day.", 0.3),
 ("The average was about thirteen thousand words a day.", "explain", "The average was about<br><em>thirteen thousand words</em> a day.", 0.3),
 ("Now multiply by three hundred and sixty-five days.", "explain", "Now multiply by<br><em>three hundred and sixty-five</em> days.", 0.6),
 ("That's about four point seven million a year.", "explain", "That's about <em>four point<br>seven million</em> a year.", 0.3),
 ("Now keep talking for eighty years.", "explain", "Now keep talking<br>for <em>eighty years</em>.", 0.8),
 ("That's about three hundred and eighty million words!", "reveal", "That's about <em>three hundred<br>and eighty million</em> words!", 0.6),
 ("A novel is about ninety thousand words.", "explain", "A novel is about<br><em>ninety thousand</em> words.", 0.8),
 ("You say that much every single week.", "explain", "You say that much<br><em>every single week</em>.", 0.3),
 ("A lifetime is over four thousand novels.", "explain", "A lifetime is over<br><em>four thousand novels</em>.", 0.4),
 ("But nobody is exactly average.", "explain", "But nobody is<br>exactly <em>average</em>.", 0.7),
 ("The quietest person said about a hundred words a day.", "explain", "The quietest person said about<br><em>a hundred words</em> a day.", 0.3),
 ("The most talkative said over a hundred and twenty thousand.", "explain", "The most talkative said over<br><em>a hundred and twenty thousand</em>.", 0.3),
 ("One day of talk. One lifetime fills a library.", "explain", "One day of talk.<br>One lifetime fills a <em>library</em>.", 0.8),
 ("Follow for more.", "offer", "", 0.6)]
if __name__ == "__main__":
    import voice
    from soundlib import SR, place, N, whoosh, hit, chime, tickfx
    os.makedirs(BASE + "/work", exist_ok=True); lines = [(s[0], s[1]) for s in SCRIPT]
    _, tm = voice.speak_lines(lines, out=BASE + "/work/words-voice.wav", lead=0.35)            # pass 1: natural layout
    at = []; shift = 0.0
    for (s, e), sc in zip(tm, SCRIPT): shift += sc[3]; at.append(round(s + shift, 3))              # pass 2: extra air at each scene change
    path, tm = voice.speak_lines(lines, out=BASE + "/work/words-voice.wav", at=at, lead=0.35)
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
    CUT = [0.0, L[2], L[6], L[8], L[10], L[13], L[16], DUR]
    CH = [["C3", "G3", "E4"], ["A2", "E3", "C4", "G4"], ["F2", "C3", "A3", "E4"], ["G2", "D3", "B3", "F#4"], ["D2", "A2", "F3", "C4"], ["A2", "E3", "B3", "D4"], ["C2", "G2", "C3", "E3", "G3", "D4"]]
    for k in range(7): place(bed, pad(CH[k], CUT[k + 1] - CUT[k] + 0.4, 0.4, 2.2 if k == 6 else 0.6, 0.033), max(0, CUT[k] - 0.2))
    place(bed, shimmer(L[10] - L[9], 0.011), L[9] + 0.3); place(bed, shimmer(DUR - L[16] - 0.5, 0.010, ("C5", "E5", "G5")), L[16])
    for k in range(12): place(bed, pop(520 + 30 * k, 0.012), L[2] + 0.5 + k * (L[6] - L[2] - 1.0) / 12, pan=rng.uniform(-0.4, 0.4))        # hairs popping up
    for k in range(int((L[10] - L[6]) / 0.5)): place(bed, tickfx(880 if k % 2 else 1320, 0.009), L[6] + k * 0.5, pan=(-0.3 if k % 2 else 0.3))    # the distance counter
    # effects: scissors in the shop, a whoosh on each cut, a tick as each number lands, a riser, hit and chime on the answer
    for j, tb in enumerate((0.5, 1.0, 1.5, L[1] + 0.3, L[1] + 0.8, L[13] + 0.6, L[15] + 0.4, L[15] + 0.8, L[15] + 1.2, L[15] + 1.6, L[16] + 0.5)): place(fx, pop(600 + 70 * (j % 5), 0.04), tb)
    for k in (2, 6, 8, 10, 13, 16): place(fx, whoosh(0.5, 0.075), L[k] - 0.3)
    for k in (3, 5, 7, 11, 12, 14, 15): place(fx, tickfx(1568 if k not in (12, 15) else 2093, 0.05), L[k] + 0.45)
    place(fx, riser(1.0, 0.045), L[9] - 0.8); place(fx, hit(0.24), L[9] + 0.25); place(fx, chime(("C5", "G5", "C6"), 0.08), L[9] + 0.3)
    place(fx, chime(("G5", "C6", "E6"), 0.05), L[12] + 1.2); place(fx, chime(("E5", "B5", "E6"), 0.06), L[15] + 1.6)
    place(fx, riser(1.0, 0.03), L[17] - 1.0); place(fx, chime(("C5", "E5", "G5"), 0.05), L[17] + 0.1)
    e = np.sqrt(lp(vo ** 2, 6, 1).clip(0)); duck = 1 - 0.6 * np.clip(e / 0.05, 0, 1)
    fade = np.ones(n); fade[-int(0.7 * SR):] = np.linspace(1, 0, int(0.7 * SR))
    m = np.tanh(((bed + fx * 0.9) * duck[:, None] + vo[:, None] * 0.9) * fade[:, None] * 1.05); m = m / np.max(np.abs(m)) * 0.85
    with wave.open(BASE + "/work/words.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
    caps = [[round(s - 0.05, 2), round(min(e + 0.25, (tm[k + 1][0] - 0.06) if k + 1 < len(tm) else e + 0.25), 2), SCRIPT[k][2]] for k, (s, e) in enumerate(tm) if SCRIPT[k][2]]
    p = BASE + "/words.html"
    if os.path.exists(p):
        s = open(p, encoding="utf-8").read()
        for tag, val in (("L", json.dumps(L)), ("CAPS", json.dumps(caps, ensure_ascii=False)), ("DUR", str(DUR))):
            s, k = re.subn(r"/\*%s\*/.*?/\*END\*/" % tag, lambda _: "/*%s*/%s/*END*/" % (tag, val), s, flags=re.S); assert k == 1, tag
        open(p, "w", encoding="utf-8").write(s)
    json.dump(dict(L=L, DUR=DUR, times=tm, caps=caps, engine=voice.engines_used()), open(BASE + "/work/words-times.json", "w"))
    ok = 45 <= DUR <= 60 and all(e <= tm[k + 1][0] for k, (s, e) in enumerate(tm[:-1]))
    print("all lines fit" if ok else "CHECK LENGTH/OVERLAP", "| DUR", DUR, "| words", words, "| voice", "+".join(voice.engines_used()), "\nL =", L)

