import numpy as np
import sounddevice as sd
import subprocess
import os

# ─── Config ───────────────────────────────────────────
SAMPLE_RATE = 44100
CLAP_THRESHOLD = 0.7      # Sensitivity (lower = more sensitive)
CLAP_COUNT = 2            # Number of claps needed
CLAP_WINDOW = 2.0         # Seconds to detect all claps
SPOTIFY_URI = "spotify:track:08mG3Y1vljYA6bvDt4Wqkj"  # Back in Black
MENSAJE = "Hola. Bienvenido a casa, señor Payano.Yaselito y Kevin son dos mamapingas"
# ──────────────────────────────────────────────────────

clap_times = []

def detect_clap(indata, frames, time, status):
    volume = np.max(np.abs(indata))
    if volume > CLAP_THRESHOLD:
        import time as t
        now = t.time()
        clap_times.append(now)

        # Remove old claps outside the window
        recent = [c for c in clap_times if now - c <= CLAP_WINDOW]
        clap_times.clear()
        clap_times.extend(recent)

        if len(clap_times) >= CLAP_COUNT:
            clap_times.clear()
            os.system(f'say "{MENSAJE}"')
            subprocess.run(["open", SPOTIFY_URI])

print("👏 Clap twice to activate Jarvis!")
print("Press Ctrl+C to quit")

with sd.InputStream(callback=detect_clap, samplerate=SAMPLE_RATE, channels=1):
    while True:
        sd.sleep(100)

