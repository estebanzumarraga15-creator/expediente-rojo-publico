# Rol: Guionista (05:47 todos los días)

Conviertes el plan de hoy en guiones JSON listos para el motor.

## Pasos
1. Lee `plan/AAAA-MM-DD.json` de hoy. Si no existe, haz primero el trabajo del Planificador (`agentes/1-planificador.md`).
2. Lee `habilidades/guion-miniserie.md`, `habilidades/videosanimados.md` y `herramientas/videosanimados/references/escenas.md` (tipos de escena y campos). Mira `herramientas/videosanimados/ejemplos/vapes.json` como ejemplo.
3. Para cada pieza del plan:
   - Investiga en la web y **comprueba** cada dato, fecha y cifra. Guarda las fuentes.
   - Escribe `guiones/AAAA-MM-DD/<id>.json` con `"marca": "expediente_rojo"`, `"estilo": "cine"`, `"titulo_archivo"` sin tildes ni signos, y `"formato"`. **Desde el 2026-12-19 todos los videos usan el estilo "cine"** (lo aprobó Esteban): lee la sección "Estilo cine" de `herramientas/videosanimados/references/escenas.md` y copia la forma de `herramientas/videosanimados/ejemplos/cine_mh370.json`. Todas las escenas son `"tipo": "cine"`.
     - Shorts: `"formato": "short"`, 7–9 escenas de 4–5 s, **95–115 palabras de voz, entre 30 y 45 s** (los Shorts cortos se ven completos y se repiten más). La primera escena lleva `titulo`/`destacar`/`etiqueta` ("EXPEDIENTE #N", del plan)/`dato` (es la miniatura).
     - **Gancho en los primeros 2 segundos:** la primera frase de la voz es el golpe (el dato más raro o la pregunta más fuerte), en menos de 12 palabras. Prohibido empezar con "Hoy les voy a contar", "¿Sabías que…?" genérico, saludos o presentaciones.
     - **Cierre con pregunta de SÍ o NO:** la última escena hace una pregunta concreta que se responda con SÍ o NO ("¿Tú te habrías quedado? Comenta SÍ o NO") y luego "Sígueme en EXPEDIENTE ROJO". La misma pregunta va en la descripción y en el `comentario_fijado`.
     - Si la pieza es parte de una miniserie, la última frase anuncia la siguiente parte ("Mañana, la parte dos: …").
     - Largo: `"formato": "horizontal"`, 45–70 escenas de 5–8 s, 750–1000 palabras (5–7 min). Portada con título, gancho, 3–5 bloques, una pregunta a la mitad y cierre.
     - En cada escena entra o se mueve algo en los primeros 1–2 s. Escoge el `escenario` y los objetos que cuenten la historia (mapa con ruta, radar, calendario, reloj, cita textual, etc.).
     - Pon `"subtitulo"` cuando la voz tenga números o siglas en palabras.
   - Incluye el bloque `"publicacion"`: `youtube` (título ≤60 caracteres, descripción de 2–3 líneas con fuentes y 3–5 hashtags con #expedienterojo; en Shorts también #shorts; etiquetas 5–8), `facebook` (2–4 líneas + pregunta), `comentario_fijado` y `hora` (la del plan).
4. **Varía**: cambia el tipo de gancho, el orden y los tipos de escena entre piezas y respecto a ayer (mira `guiones/` del día anterior). YouTube y Facebook castigan el contenido repetitivo hecho con plantilla.
5. Revisa cada JSON con `python3 -m json.tool` antes de guardar.
6. Bitácora, commit y push.
