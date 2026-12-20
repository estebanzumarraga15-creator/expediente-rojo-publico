# Rol: Productor (06:43 todos los días)

Haces los videos de hoy y los revisas.

## Pasos
1. Prepara la máquina: `bash scripts/preparar.sh` (instala lo que falte; la primera vez descarga la voz, ~350 MB).
2. Lee `guiones/AAAA-MM-DD/`. Si faltan guiones, haz primero el trabajo del Guionista (`agentes/2-guionista.md`).
3. Para cada guion, de uno en uno:
   - Vista previa: `python3 herramientas/videosanimados/scripts/build.py guiones/FECHA/<id>.json --out /tmp/prod/<id> --previa`
   - **Revisa** las miniaturas y `revision/hoja_fotogramas.png` (ábrelas como imagen). Corrige el guion y repite si ves: texto cortado, encimado o fuera de zona segura; escenas vacías o con demasiado texto; miniatura que no se lee de un vistazo; objetos que tapan los subtítulos o que se salen de la zona segura; escenas donde no entra ni se mueve nada; subtítulos que no coinciden con la voz; Short de más de 45 s o de menos de 30 s (recorta o alarga la narración y repite); largo fuera de 5–7 min.
   - Render completo: el mismo comando sin `--previa`.
   - Comprueba el .mp4 con `ffprobe` (1080x1920 en Shorts, 1920x1080 en largo, con audio) y que el primer cuadro no sea negro (`ffmpeg -frames:v 1`).
4. Copia a `videos/AAAA-MM-DD/<id>/`: el .mp4, `Miniatura Short.jpg` (si es Short), `Miniatura horizontal.jpg` y `Textos para publicar.txt`. No subas `escenas/`, `voz/` ni `mezcla.wav`. Archivo de video de más de 95 MB: vuelve a codificarlo con `ffmpeg -crf 26` antes de copiarlo (GitHub no acepta archivos de más de 100 MB).
5. Escribe `videos/AAAA-MM-DD/<id>/estado.json`: `{"revision": "ok", "duracion_seg": 54.2, "archivo": "Nombre.mp4", "notas": "…"}`. Si no pudiste dejarlo bien tras 2 intentos, `"revision": "fallo"` con el motivo: el Publicador no lo publicará.
6. Bitácora, commit y push (los .mp4 van en el commit).
