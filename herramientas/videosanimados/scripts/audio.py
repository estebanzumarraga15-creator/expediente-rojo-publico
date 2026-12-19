"""Voz (Kokoro, offline) y música de fondo generada con numpy."""
import os, subprocess, numpy as np

CACHE = os.path.expanduser("~/.cache/videosanimados")
MODEL_URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
SR = 44100

def ensure_tts():
    os.makedirs(CACHE, exist_ok=True)
    for f, name in (("kokoro.onnx", "kokoro-v1.0.onnx"), ("voices.bin", "voices-v1.0.bin")):
        p = os.path.join(CACHE, f)
        if not os.path.exists(p) or os.path.getsize(p) < 1_000_000:
            subprocess.run(["curl", "-sSL", "--fail", "-o", p + ".part", MODEL_URL + name], check=True)
            os.replace(p + ".part", p)
    try:
        import kokoro_onnx, soundfile, scipy  # noqa
    except ImportError:
        subprocess.run(["pip", "install", "-q", "--break-system-packages", "kokoro-onnx", "soundfile", "scipy"], check=True)

# Voces con nombre. "expediente" es la voz oficial del canal (la n.º 10 que eligió Esteban el 2026-12-18):
# mezcla de em_alex e im_nicola, un poco más rápida y con el tono subido un 4 %.
VOCES = {
    "expediente": {"mezcla": {"em_alex": 0.5, "im_nicola": 0.5}, "velocidad": 1.1, "tono": 1.04},
}
VOZ_POR_DEFECTO = "expediente"

_K = None
def tts(text, out_wav, voice=VOZ_POR_DEFECTO, speed=None):
    """genera la voz de una escena; devuelve duración en segundos.
    voice: nombre de VOCES o una voz de Kokoro (p. ej. "em_alex"); speed None = la de la voz."""
    global _K
    if _K is None:
        ensure_tts()  # instala kokoro-onnx y soundfile antes de importarlos
    import soundfile as sf
    from kokoro_onnx import Kokoro
    if _K is None:
        _K = Kokoro(os.path.join(CACHE, "kokoro.onnx"), os.path.join(CACHE, "voices.bin"))
    preset = VOCES.get(voice)
    tono = 1.0
    if preset:
        style = sum(w * _K.get_voice_style(n) for n, w in preset["mezcla"].items())
        speed = speed or preset["velocidad"]; tono = preset.get("tono", 1.0)
    else:
        style = voice; speed = speed or 1.18
    s, sr = _K.create(text, voice=style, speed=speed, lang="es")
    sf.write(out_wav, s, sr)
    if abs(tono - 1.0) > 1e-3:  # sube/baja el tono sin cambiar la duración
        tmp = out_wav + ".tono.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out_wav, "-af",
                        f"asetrate={sr}*{tono},aresample={sr},atempo={1/tono:.6f}", tmp], check=True)
        os.replace(tmp, out_wav)
        s, sr = sf.read(out_wav)
    return len(s) / sr

def _read(path):
    import soundfile as sf
    a, r = sf.read(path)
    if a.ndim > 1: a = a.mean(1)
    if r != SR:
        from math import gcd
        from scipy.signal import resample_poly
        g = gcd(SR, r); a = resample_poly(a, SR // g, r // g)
    return a

def note(m): return 440 * 2 ** ((m - 69) / 12)

def music(T, preset, cuts, seed=1):
    rng = np.random.default_rng(seed)
    n = int(SR * T) + SR; t = np.arange(n) / SR; out = np.zeros(n)
    if preset == "misterio":
        chords, bar, bpm = [[50, 53, 57], [46, 50, 53], [48, 51, 55], [45, 49, 52]], 6.0, 70
    else:
        chords, bar, bpm = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]], 4.0, 100
    for i in range(int(T // bar) + 2):
        s = int(i * bar * SR); e = min(n, int((i + 1) * bar * SR))
        if s >= n: break
        tt = t[s:e] - i * bar
        env = np.minimum(1, tt / 0.8) * np.minimum(1, np.maximum(0, bar - tt) / 0.8)
        for m in chords[i % 4]:
            f = note(m)
            if preset == "misterio":
                out[s:e] += 0.05 * env * (np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 1.003 * tt))
            else:
                out[s:e] += 0.06 * env * (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt))
        out[s:e] += 0.09 * env * np.sin(2 * np.pi * note(chords[i % 4][0] - 12) * tt)
    beat = 60 / bpm
    for k in np.arange(0, T, beat):
        s = int(k * SR); e = min(n, s + int(0.3 * SR)); tt = np.arange(e - s) / SR
        amp = 0.30 if preset == "misterio" else 0.25
        out[s:e] += amp * np.exp(-tt * (10 if preset == "misterio" else 18)) * np.sin(2 * np.pi * (45 + 50 * np.exp(-tt * 30)) * tt)
    tick = beat if preset == "misterio" else beat
    for k in np.arange(tick / 2, T, tick):
        s = int(k * SR); e = min(n, s + int(0.04 * SR))
        if preset == "misterio":
            out[s:e] += 0.05 * np.sin(2 * np.pi * 2200 * np.arange(e - s) / SR) * np.exp(-np.arange(e - s) / SR * 120)
        else:
            out[s:e] += 0.03 * rng.standard_normal(e - s) * np.exp(-np.arange(e - s) / SR * 80)
    for k in cuts:
        s = int(max(0, k - 0.3) * SR); L = int(0.6 * SR)
        if s + L > n: continue
        tt = np.arange(L) / SR
        w = np.convolve(rng.standard_normal(L), np.ones(30) / 30, "same")
        out[s:s + L] += 0.25 * w * np.sin(np.pi * tt / 0.6) ** 2
    out *= np.minimum(1, t / 1.0) * np.clip((T - t) / 2.0, 0, 1)
    out /= max(1e-9, np.abs(out).max())
    return out[:int(SR * T)]

def mixdown(T, voices, preset, cuts, out_wav, music_vol=(0.13, 0.25)):
    """voices: lista de (inicio_seg, ruta_wav)"""
    import soundfile as sf
    n = int(SR * T); voice = np.zeros(n)
    for st, p in voices:
        a = _read(p); s = int(st * SR); e = min(n, s + len(a)); voice[s:e] += a[:e - s]
    if np.abs(voice).max() > 0: voice /= np.abs(voice).max() / 0.85
    mus = music(T, preset, cuts)
    env = np.convolve(np.abs(voice), np.ones(4410) / 4410, "same")
    duck = np.where(env > 0.02, music_vol[0], music_vol[1])
    duck = np.convolve(duck, np.ones(8820) / 8820, "same")
    out = voice + mus * duck
    out /= np.abs(out).max() / 0.9
    sf.write(out_wav, np.stack([out, out], 1), SR)
