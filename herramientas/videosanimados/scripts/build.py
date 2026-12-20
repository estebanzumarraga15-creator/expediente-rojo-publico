#!/usr/bin/env python3
"""Arma un video completo a partir de un guion JSON.

Uso:
  python3 build.py guion.json --out carpeta            # video completo
  python3 build.py guion.json --out carpeta --previa   # solo voz + hoja de fotogramas para revisar
  python3 build.py guion.json --out carpeta --escenas 2 3   # vuelve a renderizar solo esas escenas y re-une

Con "formato": "horizontal" en el guion el video sale en 1920x1080 (videos largos de YouTube y Facebook).
"""
import argparse, json, os, sys, subprocess
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import engine, audio  # noqa: E402

def ensure_deps():
    try:
        import cairo  # noqa
    except ImportError:
        subprocess.run(["pip", "install", "-q", "--break-system-packages", "pycairo"], check=True)

def plan(spec, out):
    """voz por escena y duraciones"""
    os.makedirs(os.path.join(out, "voz"), exist_ok=True)
    voice = spec.get("voz", audio.VOZ_POR_DEFECTO); speed = spec.get("velocidad")
    durs, vstarts, vfiles = [], [], []
    n = len(spec["escenas"])
    cache_p = os.path.join(out, "voz", "cache.json")
    cache = json.load(open(cache_p)) if os.path.exists(cache_p) else {}
    for i, sc in enumerate(spec["escenas"]):
        lead = 0.35 if i == 0 else (0.1 if spec.get("estilo") == "cine" else 0.25)
        tail = 1.5 if i == n - 1 else 0.6
        if sc.get("voz"):
            wav = os.path.join(out, "voz", f"v{i}.wav")
            key = f"{voice}|{speed}|{sc['voz']}"
            if cache.get(str(i), {}).get("key") == key and os.path.exists(wav):
                vd = cache[str(i)]["dur"]
            else:
                vd = audio.tts(sc["voz"], wav, voice, speed)
                cache[str(i)] = {"key": key, "dur": vd}
            sc["_vlead"], sc["_vdur"] = lead, vd  # para los subtítulos palabra por palabra
            if spec.get("estilo") == "cine": tail = 1.2 if i == n - 1 else 0.25
            d = max(sc.get("duracion_min", 0), lead + vd + tail)
            vfiles.append((wav, lead))
        else:
            d = sc.get("duracion", 4.0); vfiles.append((None, 0))
        durs.append(round(d * engine.FPS) / engine.FPS)
    json.dump(cache, open(cache_p, "w"))
    start = 0
    for (wav, lead), d in zip(vfiles, durs):
        if wav: vstarts.append((start + lead, wav))
        start += d
    return durs, vstarts

def contact_sheet(spec, durs, out):
    from PIL import Image
    tw, th, cols = (640, 360, 4) if engine.es_horizontal(spec) else (360, 640, 6)
    ims = []
    for i, d in enumerate(durs):
        for frac in ((0.0, 0.92) if i == 0 else (0.5, 0.92)):
            s = engine.frame(spec, durs, i, d * frac)
            p = os.path.join(out, "revision", f"escena{i}_{int(frac*100)}.png")
            s.write_to_png(p); ims.append(Image.open(p).convert("RGB").resize((tw, th)))
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw, rows * th), (40, 40, 40))
    for k, im in enumerate(ims): sheet.paste(im, ((k % cols) * tw, (k // cols) * th))
    p = os.path.join(out, "revision", "hoja_fotogramas.png"); sheet.save(p)
    return p

def miniaturas(spec, durs, out):
    from PIL import Image
    v = os.path.join(out, "revision", "_mini_v.png"); h = os.path.join(out, "revision", "_mini_h.png")
    engine.miniatura_horizontal(spec, h)
    ph = os.path.join(out, "Miniatura horizontal.jpg")
    Image.open(h).convert("RGB").save(ph, quality=92)
    if engine.es_horizontal(spec):
        return None, ph  # en horizontal no hay miniatura vertical
    engine.frame(spec, durs, 0, 0.0, thumb=True).write_to_png(v)
    pv = os.path.join(out, "Miniatura Short.jpg")
    Image.open(v).convert("RGB").save(pv, quality=92)
    return pv, ph

def publicacion(spec, out):
    p = spec.get("publicacion")
    if not p: return None
    L = []
    yt = p.get("youtube", {})
    if yt:
        cab = "=== YOUTUBE (VIDEO HORIZONTAL) ===" if engine.es_horizontal(spec) else "=== YOUTUBE SHORTS ==="
        L += [cab, "Título:", yt.get("titulo", ""), "", "Descripción:", yt.get("descripcion", ""), ""]
        if yt.get("etiquetas"): L += ["Etiquetas:", ", ".join(yt["etiquetas"]), ""]
    for k, name in (("facebook", "FACEBOOK"), ("tiktok", "TIKTOK"), ("instagram", "INSTAGRAM REELS")):
        if p.get(k): L += [f"=== {name} ===", p[k], ""]
    if p.get("comentario_fijado"): L += ["=== COMENTARIO FIJADO ===", p["comentario_fijado"], ""]
    if p.get("hora"): L += ["=== CUÁNDO PUBLICAR ===", p["hora"], ""]
    path = os.path.join(out, "Textos para publicar.txt")
    open(path, "w", encoding="utf-8").write("\n".join(L))
    return path

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("guion"); ap.add_argument("--out", required=True)
    ap.add_argument("--previa", action="store_true")
    ap.add_argument("--escenas", type=int, nargs="*")
    a = ap.parse_args()
    ensure_deps()
    spec = json.load(open(a.guion, encoding="utf-8"))
    for sc in spec["escenas"]:
        if sc["tipo"] == "python" and not os.path.isabs(sc["archivo"]):
            sc["archivo"] = os.path.join(os.path.dirname(os.path.abspath(a.guion)), sc["archivo"])
        if sc["tipo"] not in engine.SCENES:
            sys.exit(f"Tipo de escena desconocido: {sc['tipo']}")
    out = a.out; os.makedirs(os.path.join(out, "revision"), exist_ok=True)
    os.makedirs(os.path.join(out, "escenas"), exist_ok=True)
    durs, vstarts = plan(spec, out)
    total = sum(durs)
    json.dump({"duraciones": durs, "total": total}, open(os.path.join(out, "tiempos.json"), "w"), indent=1)
    sheet = contact_sheet(spec, durs, out)
    pv, ph = miniaturas(spec, durs, out)
    txt = publicacion(spec, out)
    print("Miniaturas:", " | ".join(x for x in (pv, ph) if x))
    if txt: print("Textos:", txt)
    elif not spec.get("publicacion"): print("AVISO: falta el bloque 'publicacion' (título, descripción, textos).")
    print(f"Duración total: {total:.1f} s  | escenas: {[round(d,1) for d in durs]}")
    fmt = spec.get("formato", "short")
    if fmt == "short" and total > 45: print("AVISO: el Short pasa de 45 s; recorta la narración (objetivo 30–45 s).")
    if fmt == "short" and total < 30: print("AVISO: el Short dura menos de 30 s; alarga un poco la narración.")
    if fmt in ("horizontal", "largo") and not (300 <= total <= 420):
        print(f"AVISO: el video largo dura {total/60:.1f} min; la meta es de 5 a 7 minutos.")
    print("Hoja de fotogramas:", sheet)
    if a.previa: return
    todo = a.escenas if a.escenas else list(range(len(durs)))
    jobs = [(spec, durs, i, os.path.join(out, "escenas", f"escena{i:02d}.mp4")) for i in todo]
    with Pool(min(len(jobs), max(1, os.cpu_count() or 2))) as pool:
        pool.map(engine.render_scene, jobs)
    lst = os.path.join(out, "escenas", "lista.txt")
    with open(lst, "w") as f:
        for i in range(len(durs)): f.write(f"file 'escena{i:02d}.mp4'\n")
    joined = os.path.join(out, "escenas", "unido.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", joined], check=True)
    brand = engine.brand(spec)
    cuts, s = [], 0
    for d in durs[:-1]: s += d; cuts.append(s)
    mixw = os.path.join(out, "mezcla.wav")
    audio.mixdown(total, vstarts, spec.get("musica", brand["music"]), cuts, mixw)
    name = spec.get("titulo_archivo", "video") + ".mp4"
    final = os.path.join(out, name)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", joined, "-i", mixw, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", final], check=True)
    print("LISTO:", final)

if __name__ == "__main__":
    main()
