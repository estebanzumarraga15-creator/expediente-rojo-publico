---
name: videosanimados
description: "Crear videos animados con voz en español para el canal Expediente Rojo (Shorts verticales 9:16 de hasta 1 min y videos largos horizontales 16:9 de 5–7 min), entregando el paquete completo: video, miniaturas, título, descripción y textos para publicar."
---

# Videos animados con voz para Expediente Rojo

> **Desde el 2026-12-19 todos los videos usan el estilo "cine"** (`"estilo": "cine"`, escenas `"tipo": "cine"`): ver la sección "Estilo cine" de `references/escenas.md` y el ejemplo `ejemplos/cine_mh370.json`. Las reglas de abajo sobre tipos de escena clásicos quedan solo como respaldo.

El usuario (Esteban, Ecuador) da un tema y recibe el **paquete completo** para publicar, nunca solo el video:
1. el .mp4 vertical con voz, música y animación;
2. la miniatura para Shorts (vertical) y una horizontal;
3. título, descripción, etiquetas y hashtags para YouTube, más los textos de TikTok e Instagram;
4. comentario fijado sugerido y la mejor hora para publicar.

Esta skill trae un motor propio en `scripts/`: tú solo escribes un guion JSON y él hace la voz, las animaciones, la música, las miniaturas y el archivo de textos. No reescribas el motor para cada video.

**Voz del canal:** el motor usa por defecto la voz oficial **"expediente"** (mezcla de Alex y Nicola, amigable y un poco chistosa, elegida por Esteban). No pongas `"voz"` ni `"velocidad"` en el guion, salvo que Esteban pida otra voz. Escribe la narración en ese tono: cercano, con alguna broma ligera, sin burlarse de las víctimas.

## 1. Canal y temas
- **Un solo canal: Expediente Rojo** (`"marca": "expediente_rojo"`, que es la marca por defecto). Todos los videos van ahí.
- El fuerte del canal son los misterios, tragedias, historia oscura y casos sin resolver, a veces en miniseries ("Parte 1 de 3"). Se mezclan **discretamente** otros temas (curiosidades, tecnología, historias de productos o marcas, "¿qué pasaría si…?") contados con el mismo tono de investigación ("el expediente de…"), para ver qué pega más.
- Personaje principal: `detective`. Para temas de objetos se puede sumar `dispositivo`, `bateria` o `chispa` con el color de la marca.
- Tono serio y respetuoso; sin gore ni imágenes fuertes. En temas de salud o sustancias, informar sin hacerlos atractivos y mencionar el riesgo.
- Si el usuario pide un episodio de una miniserie, usa también la skill `guion-miniserie` si está disponible.

## Formatos
- **Short** (`"formato": "short"`): vertical 1080x1920, 30–45 s.
- **Video largo horizontal** (`"formato": "horizontal"`): 1920x1080, de 5 a 7 minutos (unas 750–1000 palabras de narración, 25–40 escenas). Es el formato para los videos largos de YouTube y Facebook. Usa los mismos tipos de escena; el motor los acomoda a lo ancho. La portada sale a la izquierda con el personaje a la derecha y es la miniatura horizontal. Estructura: portada, gancho, 3–5 bloques (cada uno abre con un `expediente`, `linea_tiempo` o `dato` y sigue con 4–7 escenas), `pregunta` a mitad del video y `cierre`. No hay miniatura vertical.
- `"formato": "largo"` sigue siendo el largo vertical de antes; úsalo solo si el usuario lo pide.

## 2. Investigar y escribir
- Busca en la web y comprueba cada dato, fecha y cifra que use el video. Usa los datos más importantes y llamativos del tema. Si algo es leyenda o no está confirmado, dilo así ("cuenta la leyenda…").
- Estructura de un Short (30–45 s, 6–8 escenas):
  1. **`portada`**: la primera escena ES la miniatura. Se ve completa desde el primer cuadro (sin fundido), con el gancho en letras grandes, una línea destacada en rojo, el personaje y, si hay, un dato fuerte en la etiqueta amarilla. La voz arranca con algo llamativo en la primera frase.
  2. 4–5 escenas de desarrollo, una idea por escena, cada una con algo visual (`linea_tiempo`, `dato`, `barras`, `comparacion`, `expediente`, `personaje`, `lista`).
  3. `cierre`: llamada a seguir a Expediente Rojo y, en miniseries, `"siguiente"`. Puedes usar `pregunta` antes para pedir comentarios.
- Gancho de portada: 2–3 líneas cortas (máx. ~22 caracteres cada una) que abran una pregunta o contradicción ("Lo crearon para dejar de fumar… / y enganchó a millones"). Nada de "Hola" ni del nombre del canal al inicio.
- Narración en español latino natural, frases cortas, números en palabras. Unas 95–115 palabras para 30–45 s. La primera frase es el gancho (menos de 12 palabras) y el cierre es una pregunta de SÍ o NO.
- No repitas la misma estructura en todos los videos: cambia el tipo de gancho, el orden y los tipos de escena. YouTube desmonetiza el contenido repetitivo hecho con plantilla.

## 3. Textos para publicar (bloque `"publicacion"` del guion)
- **YouTube**: título de máximo ~60 caracteres, igual o parecido al gancho de la portada; descripción de 2–3 líneas con el dato principal + pregunta para comentarios + fuentes en una línea + 3–5 hashtags (incluye #shorts y #expedienterojo); 5–8 etiquetas.
- **TikTok**: 1–2 líneas con gancho + pregunta y 3–5 hashtags; recordar activar "Contenido generado por IA".
- **Instagram**: 2–4 líneas, pregunta al final, 5–8 hashtags.
- **Comentario fijado**: una pregunta que invite a comentar o a pedir el próximo caso.
- **Hora**: si el conector de Metricool está disponible, consulta la mejor hora para YouTube (getBestTimeToPostByNetwork) en la zona America/Guayaquil y pon día y hora concretos.

## 4. Armar el video
Lee `references/escenas.md` para ver todos los tipos de escena, personajes y campos. Hay un ejemplo completo en `ejemplos/vapes.json`.

1. Lee la skill de video (`anthropic-skills:video-making`) si está disponible.
2. Escribe el guion JSON (con `publicacion`) en la carpeta de trabajo.
3. Vista previa (voz, miniaturas, textos y hoja de fotogramas, sin render):
   `python3 <skill>/scripts/build.py guion.json --out salida --previa`
   La primera vez descarga la voz desde GitHub (~350 MB) e instala pycairo y kokoro-onnx.
4. **Revisa** `salida/Miniatura Short.jpg` (solo en Shorts), `salida/Miniatura horizontal.jpg` y `salida/revision/hoja_fotogramas.png`. Corrige y repite si ves:
   - una miniatura que no se lee de un vistazo (texto largo, personaje tapado, ojos cerrados);
   - textos cortados, encimados o fuera de la zona segura;
   - escenas vacías o con demasiado texto;
   - un Short de más de 45 s (el script avisa): recorta la narración.
5. Render completo: `python3 <skill>/scripts/build.py guion.json --out salida`
   Para corregir solo algunas escenas: `--escenas 2 3`.
6. Revisa el primer cuadro del .mp4 (debe ser la portada, no negro) y 1–2 cuadros más con ffmpeg.

Si necesitas un visual que ningún tipo de escena cubre, crea una escena `python` (ver `references/escenas.md`) en lugar de tocar el motor.

## 5. Entregar
- Envía con SendUserFile, en una sola llamada: el .mp4, `Miniatura Short.jpg` (si es Short), `Miniatura horizontal.jpg` y `Textos para publicar.txt`. Nombres sin tildes ni signos raros.
- En la respuesta: duración y una línea de qué cubre; título y descripción de YouTube listos para copiar; la hora recomendada; y la narración completa por si quiere editarla. Di que no pudiste escuchar el audio, para que lo revise antes de publicar.
- Nota para subirlo: en YouTube Shorts la portada ya es el primer cuadro del video; al programar en Metricool usa `videoCoverMilliseconds: 0`.
- Ofrece programarlo con la skill `publicar-contenido` (necesita el video en un enlace, por ejemplo Google Drive vinculado en Metricool).
