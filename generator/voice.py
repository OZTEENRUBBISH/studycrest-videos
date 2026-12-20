"""The StudyCrest narrator: one voice for every reel, ad and simulation.

    from voice import speak_lines, load, SR
    path, times = speak_lines([("Lost marks on a question you knew?", "hook"), ("Here's the slip.", "explain"), ...])
    # path  -> a polished 48 kHz mono wav of the whole narration
    # times -> [(start, end), ...] one pair per line, in seconds

Roles: hook, explain, reveal, offer. Each line is read on its own, trimmed, then laid out with short gaps
(the longest pause comes just before the reveal), and the whole track is polished with ffmpeg.
`at=[t0, t1, ...]` pins lines to a timeline: line k starts at at[k], or straight after line k-1 if that is later.

Engines (first one available wins)
  gemini      Google Gemini TTS on the free Google AI Studio tier (owner's choice, 9 Dec 2026): needs GEMINI_API_KEY in the
              environment (never in this repo) and generativelanguage.googleapis.com reachable. The narrator voice and
              style are in voice/gemini.json. One request per narration (free tier: about 10 a day per model).
  kokoro      kokoro-onnx (Apache-2.0), a blend of am_puck 0.7 + am_fenrir 0.3. Always available after setup.sh.
  chatterbox  Resemble AI Chatterbox (MIT), used only when huggingface.co can be reached from the workspace.
              It is prompted with voice/ref.wav, a SYNTHETIC clip made once with the Kokoro blend, so every video
              has the same voice. Never point it at a recording of a real person.
Every line is transcribed with sherpa-onnx Whisper base.en and compared with its text. A Chatterbox line that comes
back with a missing or wrong word is redone once, then read by Kokoro instead. A Kokoro line that fails is reported:
rewrite it more simply (shorter, plainer words, numbers as words) and run again.

    python3 voice.py "Line one?|hook" "Line two.|explain"     # quick test -> voice/test.wav
"""
import os, re, sys, json, wave, hashlib, subprocess, difflib
import numpy as np
from scipy import signal

BASE = os.path.dirname(os.path.abspath(__file__)); VDIR = BASE + "/voice"; CACHE = VDIR + "/cache"; REF = VDIR + "/ref.wav"; SR = 48000
BLEND = [("am_puck", 0.7), ("am_fenrir", 0.3)]
SPEED = {"hook": (1.20, 1.18, 1.22), "offer": (1.20, 1.18, 1.22), "explain": (1.14, 1.12, 1.16), "reveal": (1.06, 1.05, 1.08)}   # first choice, then the rest of the allowed range
GAP = {"hook": 0.20, "explain": 0.16, "reveal": 0.26, "offer": 0.14}      # pause AFTER a line of this role
GAP_BEFORE_REVEAL = 0.35                                                    # the longest pause in any track
POLISH = ("highpass=f=80,equalizer=f=220:t=q:w=1:g=1.5,equalizer=f=3200:t=q:w=1.2:g=3,"
          "acompressor=threshold=-20dB:ratio=3:attack=5:release=80:makeup=3,loudnorm=I=-14:TP=-1.5:LRA=7")
REF_LINE = "Okay, here's the thing! One tiny slip can cost you the whole question. So let's find it, fix it, and get those marks back!"
ASR_URL = "https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-whisper-base.en.tar.bz2"
last_report = []      # [(line number, engine, ok, text, heard)] from the latest speak_lines call

# ---------------------------------------------------------------- engines
_k = None
def _kokoro(text, speed):
    global _k
    from kokoro_onnx import Kokoro
    if _k is None: _k = Kokoro(BASE + "/kokoro/kokoro-v1.0.onnx", BASE + "/kokoro/voices-v1.0.bin")
    style = sum(_k.get_voice_style(n) * w for n, w in BLEND)
    a, sr = _k.create(text, voice=style, speed=speed, lang="en-us")
    return signal.resample_poly(a.astype(np.float64), SR, sr)

_hf = None
def chatterbox_available():
    """True only when huggingface.co answers (the model is downloaded from there) and the package can be installed."""
    global _hf
    if _hf is None:
        if os.environ.get("VOICE_ENGINE") == "kokoro": _hf = False; return _hf
        r = subprocess.run(["curl", "-sI", "--max-time", "10", "-o", "/dev/null", "-w", "%{http_code}", "https://huggingface.co"], capture_output=True, text=True)
        _hf = r.returncode == 0 and r.stdout.strip()[:1] in ("2", "3")
        if _hf:
            try: import chatterbox  # noqa
            except ImportError:
                _hf = subprocess.run([sys.executable, "-m", "pip", "install", "--break-system-packages", "-q", "chatterbox-tts"]).returncode == 0
    return _hf

def ref_clip():
    """The synthetic reference clip (Kokoro blend, 6 to 8 s). Made once, then reused for ever."""
    if not os.path.exists(REF):
        os.makedirs(VDIR, exist_ok=True); a = _trim(_kokoro(REF_LINE, 1.12)); a = a / np.max(np.abs(a)) * 0.89; _write(REF, a)
    return REF

_cb = None
def _chatterbox(text):
    global _cb
    from chatterbox.tts import ChatterboxTTS
    if _cb is None: _cb = ChatterboxTTS.from_pretrained(device="cpu")
    w = _cb.generate(text, audio_prompt_path=ref_clip(), exaggeration=0.7, cfg_weight=0.35)
    a = np.asarray(w.detach().cpu().numpy() if hasattr(w, "detach") else w, dtype=np.float64).reshape(-1)
    return signal.resample_poly(a, SR, int(_cb.sr))

# ---- Gemini TTS (Google AI Studio free tier; owner's choice, 9 Dec 2026) ----
# The key comes from the environment (GEMINI_API_KEY) and is NEVER written into this public repo.
# The free tier allows about 10 requests a day per model, so a whole narration is ONE request: the lines are read
# with pauses between them and cut apart at the longest silences, then every line is checked with Whisper.
GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/interactions"
GEMINI_MODELS = ["gemini-3.8-flash-tts", "gemini-3.8-flash-lite-tts", "gemini-3.1-flash-tts-preview"]   # each model has its own daily quota
if os.environ.get("GEMINI_MODELS"): GEMINI_MODELS[:] = os.environ["GEMINI_MODELS"].split(",")      # e.g. limit a run to the models that take the style
GEMINI_CFG = VDIR + "/gemini.json"          # {"voice": ..., "style": ...}: the StudyCrest narrator the owner picked
def gemini_cfg():
    c = {"voice": "Fenrir", "style": "high-energy social media ad narrator: excited, punchy, quick and confident, talking straight to students"}
    if os.path.exists(GEMINI_CFG): c.update(json.load(open(GEMINI_CFG)))
    if os.environ.get("GEMINI_VOICE"): c["voice"] = os.environ["GEMINI_VOICE"]
    if os.environ.get("GEMINI_STYLE"): c["style"] = os.environ["GEMINI_STYLE"]
    return c

KEY_FILES = [os.path.expanduser("~/.gemini_tts_key"), os.path.expanduser("~/.studycrest_gemini_key")]      # written by each scheduled run, outside the repo
for KEY_FILE in KEY_FILES:
    if not os.environ.get("GEMINI_API_KEY") and os.path.exists(KEY_FILE): os.environ["GEMINI_API_KEY"] = open(KEY_FILE).read().strip()

_gm = None
def gemini_available():
    """True when a key is set and generativelanguage.googleapis.com can be reached from this workspace."""
    global _gm
    if _gm is None:
        _gm = False
        if os.environ.get("VOICE_ENGINE") in ("kokoro", "chatterbox") or not os.environ.get("GEMINI_API_KEY"): return _gm
        r = subprocess.run(["curl", "-s", "--max-time", "10", "-o", "/dev/null", "-w", "%{http_code}", "https://generativelanguage.googleapis.com/"], capture_output=True, text=True)
        _gm = r.returncode == 0 and r.stdout.strip() not in ("", "000")
        if not _gm: print("gemini: generativelanguage.googleapis.com cannot be reached from here; using the fallback voice", flush=True)
    return _gm

def _gemini_request(text, voice, style, model):
    """One request -> mono float array at 48 kHz (raises on any error)."""
    import base64, io
    rk = hashlib.md5(json.dumps([text, voice, style, model]).encode()).hexdigest()[:16]; rp = f"{CACHE}/graw-{rk}.npy"
    if os.path.exists(rp): return np.load(rp)      # every answer is kept: re-cutting a narration never costs another request
    content = {"type": "text", "text": text}
    if style and model.startswith("gemini-3.8"): content["annotations"] = [{"type": "speech_metadata", "style": style}]   # 3.1 rejects style
    body = {"model": model, "input": [{"type": "user_input", "content": [content]}], "response_format": {"type": "audio"},
            "generation_config": {"speech_config": [{"voice": voice}]}}
    r = subprocess.run(["curl", "-sS", "--max-time", "240", "-X", "POST", GEMINI_URL, "-H", "Content-Type: application/json",
                        "-H", "x-goog-api-key: " + os.environ["GEMINI_API_KEY"], "--data-binary", "@-", "-w", "\n%{http_code}"],
                       input=json.dumps(body), capture_output=True, text=True)
    out, _, code = r.stdout.rpartition("\n")
    if r.returncode != 0 or code.strip() != "200": raise RuntimeError(f"HTTP {code.strip()} {r.stderr[:120]} {out[:300]}")
    resp = json.loads(out)
    def find(o):
        if isinstance(o, dict):
            if o.get("type") == "audio" and o.get("data"): return o["data"]
            o = list(o.values())
        if isinstance(o, list):
            for v in o:
                x = find(v)
                if x: return x
    data = find(resp)
    if not data: raise RuntimeError("no audio in the response: " + out[:300])
    raw = base64.b64decode(data)
    if raw[:4] == b"RIFF":
        with wave.open(io.BytesIO(raw)) as w:
            sr, ch = w.getframerate(), w.getnchannels(); a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64).reshape(-1, ch).mean(axis=1) / 32768.0
    else: sr = 24000; a = np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768.0
    a = signal.resample_poly(a, SR, sr); os.makedirs(CACHE, exist_ok=True); np.save(rp, a); return a

def _split(a, texts, min_gap=0.06):
    """Cut a narration of len(texts) lines into one clip per line. Gemini pauses inside lines too ("Time's up! ... It's
    line two"), so each cut is chosen among the pauses near where that line should end (by text length) by transcribing
    the candidate clip and keeping the one that matches the line best."""
    n = len(texts); hop = int(0.01 * SR); fr = len(a) // hop
    if fr < 10: return None
    e = np.sqrt(np.mean(a[:fr * hop].reshape(fr, hop) ** 2, axis=1)); thr = max(1e-4, np.percentile(e, 95) * 0.06)
    quiet = e < thr; cands = []; i = 0
    while i < fr:
        if not quiet[i]: i += 1; continue
        j = i
        while j < fr and quiet[j]: j += 1
        if i > 0 and j < fr and (j - i) * 0.01 >= min_gap: cands.append(((i + j) // 2 * hop, (j - i) * 0.01))
        i = j
    if len(cands) < n - 1: return None
    spoken = np.cumsum(~quiet); tot = max(1, spoken[-1]); F = lambda pos: spoken[min(fr - 1, pos // hop)] / tot
    w = [len(re.sub(r"[^a-z0-9]", "", say_text(t).lower())) + 3 for t in texts]; E = np.cumsum(w)[:-1] / float(sum(w))
    pts = [0]
    for k in range(n - 1):
        left = n - 2 - k      # cuts still needed after this one
        opts = [c for c in cands if c[0] > pts[-1] + int(0.25 * SR) and sum(1 for d in cands if d[0] > c[0]) >= left]
        near = [c for c in opts if abs(F(c[0]) - E[k]) <= 0.16] or sorted(opts, key=lambda c: abs(F(c[0]) - E[k]))[:3]
        if not near: return None
        want = _norm(texts[k]); best = None
        for pos, gap in near:
            h = _norm(transcribe(a[pts[-1]:pos]))
            sc = difflib.SequenceMatcher(None, " ".join(want), " ".join(h)).ratio() + 0.04 * min(gap, 0.8) - 0.3 * abs(F(pos) - E[k])
            if best is None or sc > best[0]: best = (sc, pos)
        pts.append(best[1])
    pts.append(len(a))
    return [a[pts[k]:pts[k + 1]] for k in range(n)]

def _gemini_lines(texts, verify=True):
    """All lines in one request -> (clips, heard, model) with every line checked, or None (then the fallback voice reads it)."""
    c = gemini_cfg(); spoken = [say_text(t) for t in texts]
    key = hashlib.md5(json.dumps([spoken, c["voice"], c["style"], "g2"]).encode()).hexdigest()[:16]; p = f"{CACHE}/g-{key}"
    if os.path.exists(p + ".npz"):
        z = np.load(p + ".npz"); m = json.load(open(p + ".json")); return [z[f"a{k}"] for k in range(len(texts))], m["heard"], m["model"]
    for model in GEMINI_MODELS:
        text = (" <long pause> " if model.startswith("gemini-3.8") else " ... ").join(spoken)
        try: a = _gemini_request(text, c["voice"], c["style"], model)
        except Exception as e: print(f"gemini {model} failed: {str(e)[:240]}", flush=True); continue
        parts = _split(a, texts)
        if parts is None: print(f"gemini {model}: could not find the pauses between the {len(texts)} lines", flush=True); continue
        clips = [_trim(x) for x in parts]; heard = []; ok_all = True
        for t, x in zip(texts, clips):
            ok, h = check(x, t, tol=0.84) if verify else (True, ""); heard.append(h); ok_all = ok_all and ok
        if ok_all:
            clips = [x / max(1e-9, np.max(np.abs(x))) * 0.9 for x in clips]; os.makedirs(CACHE, exist_ok=True)
            np.savez(p + ".npz", **{f"a{k}": x for k, x in enumerate(clips)}); json.dump(dict(model=model, voice=c["voice"], heard=heard, texts=texts), open(p + ".json", "w"))
            return clips, heard, model
        print(f"gemini {model}: not every line was heard correctly: {[(t, h) for t, h in zip(texts, heard)]}", flush=True)
    return None

def tighten(a, keep=0.22):
    """Shorten every pause inside a line to `keep` seconds (the deadpan read leaves long beats)."""
    hop = int(0.01 * SR); fr = len(a) // hop
    if fr < 5: return a
    e = np.sqrt(np.mean(a[:fr * hop].reshape(fr, hop) ** 2, axis=1)); quiet = e < max(1e-4, np.percentile(e, 95) * 0.05)
    out = []; i = 0; last = 0
    while i < fr:
        if not quiet[i]: i += 1; continue
        j = i
        while j < fr and quiet[j]: j += 1
        if i > 0 and j < fr and (j - i) * 0.01 > keep: out.append(a[last:i * hop + int(keep / 2 * SR)]); last = j * hop - int(keep / 2 * SR)
        i = j
    out.append(a[last:]); return np.concatenate(out)

def atempo(a, f):
    """Play a clip f times faster without changing its pitch."""
    if abs(f - 1) < 1e-3: return a
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "f64le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", "atempo=%.4f" % f, "-f", "f64le", "-ar", str(SR), "-ac", "1", "-"],
                       input=np.asarray(a, dtype="<f8").tobytes(), capture_output=True, check=True)
    return np.frombuffer(r.stdout, dtype="<f8").copy()

def engine():
    if gemini_available(): return "gemini"
    return "chatterbox" if chatterbox_available() else "kokoro"

# ---------------------------------------------------------------- helpers
def _trim(a, thr=0.006, lead=0.03, tail=0.06):
    """Cut the silence at both ends, keeping a few milliseconds so no consonant is clipped."""
    idx = np.where(np.abs(a) > thr * max(1e-9, np.max(np.abs(a))))[0]
    if not len(idx): return a
    i, j = max(0, idx[0] - int(lead * SR)), min(len(a), idx[-1] + int(tail * SR)); a = a[i:j].copy()
    f = int(0.006 * SR); a[:f] *= np.linspace(0, 1, f); a[-f:] *= np.linspace(1, 0, f); return a

def _write(path, a):
    with wave.open(path, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())

def load(path):
    """A wav written by speak_lines -> mono float array at 48 kHz."""
    with wave.open(path, "rb") as w:
        assert w.getframerate() == SR; a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64) / 32768.0
        return a.reshape(-1, w.getnchannels()).mean(axis=1)

def say_text(text):
    """What is sent to the voice: the brand name as two words, symbols the way they are said."""
    t = text.replace("StudyCrest", "Study Crest").replace("$0", "zero dollars").replace("%", " percent").replace("&", " and ")
    return re.sub(r"\s+", " ", t).strip()

_ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
_TENS = "x x twenty thirty forty fifty sixty seventy eighty ninety".split()
def _num(n):
    if n < 20: return _ONES[n]
    if n < 100: return _TENS[n // 10] + ("" if n % 10 == 0 else " " + _ONES[n % 10])
    if n < 1000: return _ONES[n // 100] + " hundred" + ("" if n % 100 == 0 else " and " + _num(n % 100))
    if n < 1000000: return _num(n // 1000) + " thousand" + ("" if n % 1000 == 0 else " " + _num(n % 1000))
    return _num(n // 1000000) + " million" + ("" if n % 1000000 == 0 else " " + _num(n % 1000000))
_SAME = {"studycrest": "study crest", "crust": "crest", "cress": "crest", "studycress": "study crest", "seawater": "sea water", "ok": "okay", "percent": "per cent", "centre": "center", "metres": "meters", "metre": "meter", "litres": "liters", "litre": "liter", "kilometres": "kilometers", "centimetres": "centimeters", "centimetre": "centimeter", "millimetres": "millimeters", "millilitres": "milliliters", "kg": "kilograms", "millilitre": "milliliter", "kilometre": "kilometers", "kilometer": "kilometers", "dollars": "dollar", "tonnes": "tons", "tonne": "ton", "millimetre": "millimeter",
         "its": "it's", "youre": "you're", "dont": "don't", "cant": "can't", "thats": "that's", "heres": "here's", "whats": "what's", "theres": "there's"}
def _year(m):
    n = int(m.group(0)); a, b = n // 100, n % 100
    return " " + _num(a) + " " + ("hundred" if b == 0 else ("oh " + _num(b) if b < 10 else _num(b))) + " "
def _norm(text, years=False):
    t = text.lower()
    if years: t = re.sub(r"(?<![\d.,$])(1[1-9]|20)\d\d(?!\d)", _year, t)      # 1971 -> nineteen seventy one
    t = t.replace("study crest", "studycrest").replace("start up", "startup").replace("%", " percent ").replace("$", " dollars ").replace("’", "'")
    t = re.sub(r"(\d),(\d{3})", r"\1\2", t); t = re.sub(r"(\d)\s*[x×]\s*(\d)", r"\1 times \2", t);      # Whisper can write a spoken sum as "60 x 0.377"
    t = re.sub(r"dollars\s+([\d.]+)(\s+(?:hundred|thousand|million|billion|trillion)\b)?", r"\1\2 dollars", t);      # "$1.5 trillion" is read "one point five trillion dollars"
    t = re.sub(r"(\d)\s*kwh\b", r"\1 kilowatt hours", t); t = re.sub(r"(\d)\s*wh\b", r"\1 watt hours", t)      # Whisper writes "5.5 kWh" and "15 Wh"
    t = re.sub(r"(\d)\s*mg/kg\b", r"\1 milligrams per kilogram", t); t = re.sub(r"(\d)\s*mg\b", r"\1 milligrams", t)      # Whisper writes doses short: 10 mg/kg, 35mg
    t = re.sub(r"(\d)\s*mm/month\b", r"\1 millimeters a month", t); t = re.sub(r"(\d)\s*mm\b", r"\1 millimeters", t); t = re.sub(r"(\d)\s*km/s\b", r"\1 kilometers a second", t); t = re.sub(r"(\d)\s*m/s\b", r"\1 meters a second", t); t = re.sub(r"(\d)\s*km/h\b", r"\1 kilometers an hour", t); t = re.sub(r"(\d)\s*km\b", r"\1 kilometers", t); t = re.sub(r"(\d)\s*m\b", r"\1 meters", t)      # Whisper writes units short: 8 km, 5 m, 28,000 km/h (done before the decimals, so "4.7 km" is read too)
    t = re.sub(r"(\d+)\.(\d+)", lambda m: _num(int(m.group(1))) + " point " + " ".join(_ONES[int(c)] for c in m.group(2)), t)
    t = re.sub(r"\d+", lambda m: " " + _num(int(m.group(0))) + " ", t); t = re.sub(r"[^a-z' ]", " ", t)
    words = [w.strip("'") for w in t.split()]; out = []
    for w in words:
        w = _SAME.get(w.replace("'", ""), w).replace("'", "")
        out += w.split()
    return [w for w in out if w not in ("and", "a", "the")]

_asr = None
def transcribe(a):
    """Whisper base.en through sherpa-onnx (downloaded on first use)."""
    global _asr
    import sherpa_onnx
    d = BASE + "/asr/sherpa-onnx-whisper-base.en"
    if not os.path.exists(d + "/base.en-tokens.txt"):
        os.makedirs(BASE + "/asr", exist_ok=True)
        subprocess.run(f'curl -sSL "{ASR_URL}" | tar xj -C "{BASE}/asr"', shell=True, check=True)
    if _asr is None:
        _asr = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=d + "/base.en-encoder.int8.onnx", decoder=d + "/base.en-decoder.int8.onnx", tokens=d + "/base.en-tokens.txt", num_threads=2)
    x = signal.resample_poly(a, 16000, SR).astype(np.float32); x = np.concatenate([np.zeros(3200, np.float32), x / max(1e-9, np.max(np.abs(x))) * 0.8, np.zeros(8000, np.float32)])
    s = _asr.create_stream(); s.accept_waveform(16000, x); _asr.decode_stream(s); return s.result.text.strip()

_NUMWORDS = {"hundred", "thousand", "dollar", "dollars", "and"}
def _in_order(w, h):
    """Every scripted word heard in order, the only extras being number words: Whisper writes a spoken "five twenty" as "$520"."""
    i = 0; extra = 0
    for x in h:
        if i < len(w) and x == w[i]: i += 1
        elif x in _NUMWORDS: extra += 1
        else: return False
    return i == len(w) and extra <= 3

def check(a, text, tol=0.93):
    """(ok, heard): ok when every word of the line is heard, in order (numbers and spellings normalised)."""
    heard = transcribe(a); w = _norm(text)
    if len(w) == 1 and set(_norm(heard)) == set(w): return True, heard      # a one-word line ("Four."): Whisper can loop on a very short clip and write the word several times
    if tol < 0.9:      # Gemini reads (natural delivery, accents): compare letters, so "apps" for "amps" is a near miss, a missing word is not
        return any(difflib.SequenceMatcher(None, " ".join(w), " ".join(h)).ratio() >= 0.88 or _in_order(w, h) for h in (_norm(heard), _norm(heard, years=True))), heard
    return any(w == h or difflib.SequenceMatcher(None, w, h).ratio() >= tol for h in (_norm(heard), _norm(heard, years=True))), heard

def speak(text, role="explain", verify=True):
    """One line -> (trimmed mono array at 48 kHz, engine used, ok, heard). Cached on disk."""
    assert role in SPEED, role
    eng = "chatterbox" if chatterbox_available() else "kokoro"; key = hashlib.md5(f"{text}|{role}|{eng}|v5".encode()).hexdigest()[:16]; p = f"{CACHE}/{key}"
    if os.path.exists(p + ".npy"):
        m = json.load(open(p + ".json")); return np.load(p + ".npy"), m["engine"], m["ok"], m["heard"]
    os.makedirs(CACHE, exist_ok=True); st = say_text(text); used = eng; ok, heard = True, ""
    if eng == "chatterbox":
        for attempt in range(2):
            try: a = _trim(_chatterbox(st))
            except Exception as e: print("chatterbox failed:", e, flush=True); ok = False; break
            ok, heard = check(a, text) if verify else (True, "")
            if ok: break
        if not ok: used = "kokoro"
    if used == "kokoro":
        for sp in SPEED[role]:      # a fast line can swallow its first consonant: try the other speeds allowed for the role
            a = _trim(_kokoro(st, sp)); ok, heard = check(a, text) if verify else (True, "")
            if ok: break
    a = a / max(1e-9, np.max(np.abs(a))) * 0.9
    np.save(p + ".npy", a); json.dump(dict(engine=used, ok=bool(ok), heard=heard, text=text, role=role), open(p + ".json", "w")); return a, used, ok, heard

def polish(a):
    """The finishing chain, run over the whole narration track."""
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "f64le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", POLISH, "-ar", str(SR), "-ac", "1", "-f", "f64le", "-"],
                       input=np.asarray(a, dtype="<f8").tobytes(), capture_output=True, check=True)
    b = np.frombuffer(r.stdout, dtype="<f8"); b = b[:len(a)] if len(b) >= len(a) else np.concatenate([b, np.zeros(len(a) - len(b))]); return b

def speak_lines(lines, out=None, at=None, lead=0.12, tail=0.4, strict=True, verify=True):
    """lines = [(text, role), ...] -> (wav path, [(start, end), ...]).
    at: optional list of earliest start times (None entries just follow on). strict: stop if a line fails its check."""
    global last_report
    clips = None; last_report = []
    if engine() == "gemini":      # the whole narration in one request; on any failure the lines go to the fallback voice
        g = _gemini_lines([t for t, _ in lines], verify)
        if g:
            sp = float(gemini_cfg().get("speed", 1.0)); clips = [atempo(tighten(c), sp) for c in g[0]]; last_report = [(k + 1, "gemini", True, t, h) for k, ((t, _), h) in enumerate(zip(lines, g[1]))]
    if clips is None:
        clips = []
        for k, (text, role) in enumerate(lines):
            a, eng, ok, heard = speak(text, role, verify); clips.append(a); last_report.append((k + 1, eng, ok, text, heard))
    times = []; t = lead
    for k, ((text, role), a) in enumerate(zip(lines, clips)):
        if k:
            prev = lines[k - 1][1]; gap = GAP_BEFORE_REVEAL if role == "reveal" else GAP[prev]; t = times[-1][1] + min(0.35, max(0.12, gap))
        if at and at[k] is not None: t = max(t, at[k])
        times.append((round(t, 3), round(t + len(a) / SR, 3)))
    n = int((times[-1][1] + tail) * SR); track = np.zeros(n)
    for (s, e), a in zip(times, clips): i = int(s * SR); track[i:i + len(a)] += a[: n - i]
    track = polish(track)
    out = out or f"{VDIR}/track-{hashlib.md5(json.dumps(lines).encode()).hexdigest()[:10]}.wav"; os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); _write(out, track)
    bad = [r for r in last_report if not r[2]]; engs = sorted({r[1] for r in last_report})
    for r in bad: print(f"VOICE CHECK FAILED line {r[0]} ({r[1]}): wrote {r[3]!r}, heard {r[4]!r}", flush=True)
    print("voice:", "+".join(engs), "|", len(lines), "lines |", "all lines clear" if not bad else f"{len(bad)} to rewrite", "|", round(times[-1][1], 2), "s", flush=True)
    if bad and strict: raise SystemExit("rewrite the failed lines more simply and run again")
    return out, times

def engines_used():
    return sorted({r[1] for r in last_report})

def word_times(text, start, end):
    """Spread a line's words over its spoken time in proportion to their length: [(word, t0, t1), ...] for word-by-word captions."""
    words = text.split(); w = [len(re.sub(r"[^\w]", "", x)) + 1.6 for x in words]; tot = sum(w); t = start; out = []
    for x, k in zip(words, w): d = (end - start) * k / tot; out.append((x, round(t, 3), round(t + d, 3))); t += d
    return out

if __name__ == "__main__" and sys.argv[1:2] == ["sample"]:
    # python3 voice.py sample Fenrir Puck ...  -> voice/sample-<Voice>.wav, the same challenge narration in each voice
    demo = [("Only one line is wrong. Find it!", "hook"), ("Three seconds. Go!", "hook"), ("Time's up! It's line two.", "reveal"),
            ("The current's in milliamps, not amps.", "explain"), ("Fix it, and it's ninety-four volts.", "explain"),
            ("Comment below. Did you get it before StudyCrest?", "offer"), ("Try StudyCrest free. Link in bio.", "offer")]
    GEMINI_MODELS[:] = [os.environ.get("GEMINI_MODEL", GEMINI_MODELS[0])]      # samples: one model, one request per voice (answers are cached)
    for v in sys.argv[2:]:
        os.environ["GEMINI_VOICE"] = v
        p, tm = speak_lines(demo, out=f"{VDIR}/sample-{v}.wav", strict=False); print(v, engines_used(), p)
    sys.exit(0)

if __name__ == "__main__":
    ls = [tuple(x.rsplit("|", 1)) if "|" in x else (x, "explain") for x in sys.argv[1:]] or [("Lost marks on a question you actually understood?", "hook"), ("Here's what went wrong.", "explain"), ("It was line two!", "reveal"), ("Try StudyCrest free for thirty days.", "offer")]
    p, tm = speak_lines(ls, out=VDIR + "/test.wav", strict=False); print(p, tm, [(r[1], r[2], r[4]) for r in last_report])
