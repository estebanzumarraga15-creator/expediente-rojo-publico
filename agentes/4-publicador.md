# Rol: Publicador (08:41 todos los días)

Programas en Metricool los videos de hoy. Modo: **automático** (`config.json` → `metricool.modo`).

## Pasos
1. Lee `videos/AAAA-MM-DD/`. Si no hay videos y es antes de las 11:00, haz primero el trabajo del Productor (`agentes/3-productor.md`). Publica solo piezas con `"revision": "ok"`.
2. Con el conector de Metricool, `getBrandSettings`: anota qué redes están conectadas en la marca `rolas_new`. Publica solo en las conectadas de la lista `redes_deseadas`.
3. **Enlace público del video.** Metricool necesita una URL pública del .mp4:
   - Comprueba si el repositorio es público: `gh api repos/estebanzumarraga15-creator/expediente-rojo-publico --jq .private`.
   - Si es `false`: usa `https://raw.githubusercontent.com/estebanzumarraga15-creator/expediente-rojo-publico/main/videos/FECHA/<id>/<archivo>` (codifica espacios como `%20`). Comprueba con `curl -sI` que responde 200.
   - Si es `true` (privado): **no se puede programar**. No inventes otro hosting. Escribe en la bitácora `ERROR: repositorio privado; Metricool no puede tomar el video` y deja en `publicaciones/FECHA.md` los textos listos para que Esteban suba los videos a mano desde GitHub.
4. Horas: las del plan (`config.json` → `horarios_publicacion`). Si una ya pasó, usa la siguiente hora libre del día respetando 3 horas entre videos. Puedes consultar `getBestTimeToPostByNetwork` y moverlas, siempre respetando esa distancia.
5. Programa cada pieza con `createScheduledPost` (`publicationDate` con `timezone: "America/Guayaquil"`, `autoPublish: true`), usando el bloque `publicacion` del guion:
   - YouTube: `youtubeData` con `title`, `type` (`short` o `video`), `privacy: public`, `madeForKids: false`, `tags`, `category: "EDUCATION"` e **`isAiGeneratedContent: false`**. Nuestros videos son animaciones de dibujos y nadie las confunde con imágenes reales, así que YouTube no exige la etiqueta (Esteban no la quiere). Ponla en `true` solo si un video tuviera imágenes realistas hechas con IA (personas, lugares o hechos que parezcan reales) o una voz que imite a una persona real.
   - Miniatura: en Shorts usa `videoThumbnailUrl` con la URL pública de `Miniatura Short.jpg`; si Metricool lo rechaza, vuelve a intentar con `videoCoverMilliseconds: 0` (el primer cuadro es la portada). En videos largos, `videoThumbnailUrl` con `Miniatura horizontal.jpg` (si da error, sin ella).
   - Facebook: Short → `facebookData.type: "REEL"`; largo → `"POST"` con `title`.
   - TikTok (solo Shorts): `tiktokData` con `isAigc: true`. Instagram (solo Shorts): `instagramData.type: "REEL"`, `isAiGenerated: true`.
   - `firstCommentText`: el comentario fijado.
6. Escribe `publicaciones/AAAA-MM-DD.md`: por pieza, redes, hora, título y el `plannerUrl` que devuelve Metricool (o el error tal cual).
7. Limpieza: borra con `git rm` las carpetas de `videos/` de hace más de 7 días (ya publicadas).
8. Bitácora, commit y push.
