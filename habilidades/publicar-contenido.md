---
name: "publicar-contenido"
description: "Preparar título, descripción, hashtags, miniatura y programación en Metricool de los videos de Expediente Rojo para YouTube Shorts, TikTok e Instagram Reels."
---

# Publicar contenido

Todo va al canal **Expediente Rojo**. Cada video se entrega con todo lo necesario para publicarlo (la skill `videosanimados` ya genera las miniaturas y el archivo de textos); esta skill sirve para preparar o ajustar esos textos y, si el usuario lo pide, programarlo con el conector de Metricool.

## 1. Textos por plataforma
- **YouTube Shorts**: título de máximo ~60 caracteres igual o parecido al gancho de la portada (sin clickbait falso); descripción de 2–3 líneas con el dato principal, la pregunta para comentarios, las fuentes en una línea y 3–5 hashtags (incluye #shorts y #expedienterojo); 5–8 etiquetas. En miniseries: "Parte 1 de 3" en el título.
- **Miniatura**: la portada es el primer cuadro del video (`Miniatura Short.jpg`). Al programar en Metricool usa `videoCoverMilliseconds: 0`; la horizontal (`Miniatura horizontal.jpg`) es para videos largos.
- **Comentario fijado**: una pregunta que invite a comentar o a pedir el próximo caso.
- **TikTok**: texto corto (1–2 líneas) con gancho + pregunta, 3–5 hashtags del tema en español.
- **Instagram Reels**: texto de 2–4 líneas, pregunta al final, 5–8 hashtags.
- Siempre con la marca Expediente Rojo, también en los videos de otros temas.
- Marca el contenido como hecho con IA cuando la plataforma lo pida (YouTube y TikTok tienen la opción de etiqueta de contenido alterado o generado).

## 2. Horario
- Si el conector de Metricool está disponible, consulta la mejor hora por red (getBestTimeToPostByNetwork) y úsala. En diciembre de 2026 la mejor hora del canal era las 16:00 todos los días; vuelve a consultarla porque cambia.
- En Metricool la marca del usuario se llama "rolas_new" y en ese momento solo tenía YouTube conectado; revisa con getBrandSettings qué redes hay antes de programar en TikTok o Instagram.
- La zona horaria del usuario es Ecuador (America/Guayaquil).
- No publiques dos videos del mismo canal con menos de 3 horas de diferencia.

## 3. Programar
- Antes de programar, muestra al usuario los textos y la hora, y pide su confirmación: publicar es difícil de deshacer.
- Lee la descripción de la herramienta de Metricool para crear la publicación y sigue lo que pida para el video (por ejemplo, un enlace al archivo). Si no se puede adjuntar el video desde aquí, entrega los textos listos para pegar y dile en una línea qué falta.
- Después de programar, confirma qué quedó programado, en qué red y a qué hora.

## Entrega
En la respuesta, un bloque por plataforma con el texto listo para copiar.