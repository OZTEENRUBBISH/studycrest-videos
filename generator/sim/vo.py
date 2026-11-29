"""Voice lines for the simulation videos: now the one StudyCrest narrator in ../voice.py
(Kokoro blend am_puck 0.7 + am_fenrir 0.3, or Chatterbox when huggingface.co can be reached; every line checked by transcription).
speak(text, role=...) -> mono float array at 48 kHz, cached. Roles: hook, explain, reveal, offer.
New simulations should build the whole narration with voice.speak_lines (see audio_hammer.py); speak() keeps the older audio_*.py and caps.py working."""
import os, sys, numpy as np
BASE = os.path.dirname(os.path.abspath(__file__)); GEN = os.path.dirname(BASE); SR = 48000
sys.path.insert(0, GEN)
import voice as V
def speak(text, voice=None, speed=None, role=None):
    if role is None: role = "hook" if text.rstrip().endswith("?") else ("offer" if text.startswith("Follow for") else "explain")
    a, eng, ok, heard = V.speak(text, role)
    if not ok: print(f"VOICE CHECK FAILED ({eng}): wrote {text!r}, heard {heard!r}: rewrite it more simply", flush=True)
    return a
polish = V.polish
