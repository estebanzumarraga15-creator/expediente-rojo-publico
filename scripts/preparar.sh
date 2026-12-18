#!/usr/bin/env bash
# Prepara la máquina para el motor de videos. Se puede correr varias veces.
set -e
command -v ffmpeg >/dev/null || { apt-get update -qq && apt-get install -y -qq ffmpeg; }
python3 -c "import cairo" 2>/dev/null || pip install -q --break-system-packages pycairo
python3 -c "import PIL, numpy" 2>/dev/null || pip install -q --break-system-packages pillow numpy
python3 - <<'PY'
import sys; sys.path.insert(0, "herramientas/videosanimados/scripts")
import audio; audio.ensure_tts()   # voz Kokoro (~350 MB la primera vez), soundfile y scipy
print("Motor listo")
PY
