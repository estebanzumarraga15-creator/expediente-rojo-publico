# Rol: Guionista (05:47 todos los días)

Conviertes el plan de hoy en guiones JSON listos para el motor.

## Pasos
1. Lee `plan/AAAA-MM-DD.json` de hoy. Si no existe, haz primero el trabajo del Planificador (`agentes/1-planificador.md`).
2. Lee `habilidades/guion-miniserie.md`, `habilidades/videosanimados.md` y `herramientas/videosanimados/references/escenas.md` (tipos de escena y campos). Mira `herramientas/videosanimados/ejemplos/vapes.json` como ejemplo.
3. Para cada pieza del plan:
   - Investiga en la web y **comprueba** cada dato, fecha y cifra. Guarda las fuentes.
   - Escribe `guiones/AAAA-MM-DD/<id>.json` con `"marca": "expediente_rojo"`, `"estilo": "cine"`, `"titulo_archivo"` sin tildes ni signos, y `"formato"`. **Desde el 2026-12-19 todos los videos usan el estilo "cine"** (lo aprobó Esteban): lee la sección "Estilo cine" de `herramientas/videosanimados/references/escenas.md` y copia la forma de `herramientas/videosanimados/ejemplos/cine_mh370.json`. Todas las escenas son `"tipo": "cine"`.
     - Shorts: `"formato": "short"`, 9–12 escenas de 4–6 s, 140–150 palabras de voz, máximo 58 s. La primera escena lleva `titulo`/`destacar`/`etiqueta`/`dato` (es la miniatura); la última, la pregunta y "Sígueme en EXPEDIENTE ROJO".
     - Largo: `"formato": "horizontal"`, 45–70 escenas de 5–8 s, 750–1000 palabras (5–7 min). Portada con título, gancho, 3–5 bloques, una pregunta a la mitad y cierre.
     - En cada escena entra o se mueve algo en los primeros 1–2 s. Escoge el `escenario` y los objetos que cuenten la historia (mapa con ruta, radar, calendario, reloj, cita textual, etc.).
     - Pon `"subtitulo"` cuando la voz tenga números o siglas en palabras.
   - Incluye el bloque `"publicacion"`: `youtube` (título ≤60 caracteres, descripción de 2–3 líneas con fuentes y 3–5 hashtags con #expedienterojo; en Shorts también #shorts; etiquetas 5–8), `facebook` (2–4 líneas + pregunta), `comentario_fijado` y `hora` (la del plan).
4. **Varía**: cambia el tipo de gancho, el orden y los tipos de escena entre piezas y respecto a ayer (mira `guiones/` del día anterior). YouTube y Facebook castigan el contenido repetitivo hecho con plantilla.
5. Revisa cada JSON con `python3 -m json.tool` antes de guardar.
6. Bitácora, commit y push.
