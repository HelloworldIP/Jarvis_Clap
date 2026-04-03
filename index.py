#!/usr/bin/env python3
"""
Jarvis welcome script.

Listens for "hola jarvis" → speaks a welcome message → opens YouTube Music.

Dependencies:
    pip install sounddevice numpy vosk

Spanish model:
    curl -LO https://alphacephei.com/vosk/models/vosk-model-small-es-0.42.zip
    unzip vosk-model-small-es-0.42.zip
"""

import json
import os
import sys
import time
import threading
import subprocess
import webbrowser

import numpy as np
import sounddevice as sd
from vosk import Model, KaldiRecognizer

# ──────────────────────────────────────────────────────────────────────────────
#  Config
# ──────────────────────────────────────────────────────────────────────────────
SAMPLE_RATE  = 16000
MODEL_PATH   = os.path.join(os.path.dirname(__file__), "vosk-model-small-es-0.42")
WAKE_WORD    = "jarvis"

YOUTUBE_URL  = "https://music.youtube.com/watch?v=wjZMcWaniA4"
MENSAJE      = "Hola. Bienvenido a casa, señor Mariano."

# ──────────────────────────────────────────────────────────────────────────────
#  Global state
# ──────────────────────────────────────────────────────────────────────────────
triggered = False
lock = threading.Lock()


# ──────────────────────────────────────────────────────────────────────────────
#  Continuous listening
# ──────────────────────────────────────────────────────────────────────────────
def escuchar():
    global triggered

    if not os.path.isdir(MODEL_PATH):
        print(f"\n  ERROR: Model not found at {MODEL_PATH}")
        print("  Download it with:")
        print("    curl -LO https://alphacephei.com/vosk/models/vosk-model-small-es-0.42.zip")
        print("    unzip vosk-model-small-es-0.42.zip\n")
        sys.exit(1)

    model = Model(MODEL_PATH)
    rec = KaldiRecognizer(model, SAMPLE_RATE)

    print("=" * 55)
    print("  🎤  Listening… say «Hola Jarvis» (Ctrl+C to quit)")
    print("=" * 55)

    with sd.RawInputStream(samplerate=SAMPLE_RATE, blocksize=8000,
                           dtype="int16", channels=1) as stream:
        while True:
            data, _ = stream.read(4000)

            if triggered:
                time.sleep(0.1)
                continue

            if rec.AcceptWaveform(bytes(data)):
                resultado = json.loads(rec.Result())
                texto = resultado.get("text", "").lower()

                if texto:
                    print(f"  👂  Heard: «{texto}»")

                if WAKE_WORD in texto:
                    with lock:
                        if not triggered:
                            triggered = True
                            threading.Thread(target=secuencia_bienvenida, daemon=True).start()


# ──────────────────────────────────────────────────────────────────────────────
#  Welcome sequence
# ──────────────────────────────────────────────────────────────────────────────
def secuencia_bienvenida():
    global triggered

    print("\n🚀  Starting welcome sequence…\n")

    hablar(MENSAJE)
    abrir_youtube()

    print("\n✅  Sequence complete.\n")
    print("👂  Listening again…\n")

    time.sleep(5)
    triggered = False


def hablar(texto: str):
    print(f"  🔊  Speaking: «{texto}»")
    resultado = subprocess.run(["say", "-v", "Monica", texto], capture_output=True)
    if resultado.returncode != 0:
        subprocess.run(["say", texto], capture_output=True)


def abrir_youtube():
    print("  🎵  Opening YouTube Music…")
    webbrowser.open(YOUTUBE_URL)


# ──────────────────────────────────────────────────────────────────────────────
#  Entry point
# ──────────────────────────────────────────────────────────────────────────────
def main():
    try:
        escuchar()
    except KeyboardInterrupt:
        print("\n\nGoodbye! 👋")
        sys.exit(0)


if __name__ == "__main__":
    main()
