# Rol: Guionista (05:47 todos los días)

Conviertes el plan de hoy en guiones JSON listos para el motor.

## Pasos
1. Lee `plan/AAAA-MM-DD.json` de hoy. Si no existe, haz primero el trabajo del Planificador (`agentes/1-planificador.md`).
2. Lee `habilidades/guion-miniserie.md`, `habilidades/videosanimados.md` y `herramientas/videosanimados/references/escenas.md` (tipos de escena y campos). Mira `herramientas/videosanimados/ejemplos/vapes.json` como ejemplo.
3. Para cada pieza del plan:
   - Investiga en la web y **comprueba** cada dato, fecha y cifra. Guarda las fuentes.
   - Escribe `guiones/AAAA-MM-DD/<id>.json` con `"marca": "expediente_rojo"`, `"titulo_archivo"` sin tildes ni signos, y `"formato"`:
     - Shorts: `"formato": "short"`, 6–8 escenas, 140–150 palabras de voz en total. Primera escena `portada` (es la miniatura), luego desarrollo, luego `cierre`.
     - Largo: `"formato": "horizontal"`, 25–40 escenas, 750–1000 palabras de voz (5–7 min). Portada, gancho, 3–5 bloques (cada uno abre con `expediente`, `linea_tiempo` o `dato`), una `pregunta` a la mitad y `cierre`.
   - Incluye el bloque `"publicacion"`: `youtube` (título ≤60 caracteres, descripción de 2–3 líneas con fuentes y 3–5 hashtags con #expedienterojo; en Shorts también #shorts; etiquetas 5–8), `facebook` (2–4 líneas + pregunta), `tiktok`, `instagram`, `comentario_fijado` y `hora` (la del plan).
4. **Varía**: cambia el tipo de gancho, el orden y los tipos de escena entre piezas y respecto a ayer (mira `guiones/` del día anterior). YouTube y Facebook castigan el contenido repetitivo hecho con plantilla.
5. Revisa cada JSON con `python3 -m json.tool` antes de guardar.
6. Bitácora, commit y push.
