# Formato del guion JSON

```json
{
  "titulo_archivo": "Nombre sin tildes ni signos",
  "marca": "expediente_rojo",   // por defecto; "general" (azul) queda solo como alternativa
  "formato": "short | horizontal | largo",   // short = 1080x1920; horizontal = 1920x1080 (largos 5–7 min); largo = largo vertical
  "voz": "expediente",       // NO lo cambies: "expediente" es la voz oficial del canal (por defecto). Otras: em_alex, em_santa, ef_dora
  "velocidad": 1.1,          // opcional; si no se pone, usa la de la voz
  "musica": "misterio | general",   // opcional; por defecto la de la marca
  "marca_extra": {"accent": "#E2262E"},  // opcional: cambiar colores puntuales
  "escenas": [ { "tipo": "portada", ... }, { "tipo": "...", "voz": "texto narrado", ... } ],
  "publicacion": {
    "youtube": {"titulo": "...", "descripcion": "...", "etiquetas": ["...", "..."]},
    "facebook": "...", "tiktok": "...", "instagram": "...",
    "comentario_fijado": "...", "hora": "Sábado 19 de diciembre a las 16:00 (hora de Ecuador)"
  }
}
```

Cada escena dura lo que dura su `voz` + un margen. Sin `voz`, usa `"duracion"` (segundos).
`"duracion_min"` alarga una escena si hace falta más tiempo de lectura.
Escribe los números de la voz en palabras ("quinientos"), y en pantalla en cifras ("500").

## Personajes (`"personaje": {...}`)
- `tipo`: `detective` (personaje principal de Expediente Rojo), `chispa` (mascota redonda), `bateria`, `dispositivo` (aparato alargado con cara: vape, USB, control…; extras `vapor` true/false, `color_cuerpo`), `palito` (monito de palitos).
- `animo`: `feliz`, `cansado`, `preocupado`, `sorprendido`, `pensando`, `calor`, `enojado`.
- `color`: `acento`, `rojo`, `azul`, `verde`, `amarillo`, `gris` o `#RRGGBB`.
- `escala` (1.0), y extras: bateria → `nivel` (0–1), `calor` (0–1); palito → `pose` (`normal`, `brazos_arriba`, `senalando`); detective → `lupa` (true/false); cualquiera → `sudor` (0–1).

## Tipos de escena
| tipo | campos | para qué |
|---|---|---|
| `portada` | `etiqueta` (p. ej. "Historia real", "Caso sin resolver"), `titulo` (2–3 líneas cortas), `destacar` (índices de líneas en caja roja; por defecto la última), `personaje`, `escala_personaje`, `dato` (etiqueta amarilla, p. ej. "1 DE CADA 4 ESTUDIANTES"), `tamano` | SIEMPRE la primera escena: es la miniatura y se ve desde el cuadro 0 |
| `gancho` | `texto` (lista de líneas), `destacado` (última línea en color), `personaje`, `contador` {`desde`,`hasta`,`sufijo`,`etiqueta`,`animo_final`,`color`} | Primeros 3–5 s |
| `dato` | `titulo`, `numero`, `color`, `texto`, `personaje`, `fuente` | Un número impactante |
| `barras` | `titulo`, `subtitulo`, `barras` [{`etiqueta`,`valor`,`color`,`sufijo`,`texto_valor`}], `sufijo`, `fuente` | Comparar cifras (2–5 barras) |
| `lista` | `titulo`, `items` (2–6), `icono` (`check`, `x`, `numero`) | Consejos, pasos, razones |
| `comparacion` | `titulo`, `izq` y `der` {`etiqueta`,`texto`,`color`,`personaje`} | Esto vs. aquello |
| `personaje` | `titulo` (opcional), `texto` (globo de diálogo), `personaje` | El personaje habla |
| `linea_tiempo` | `titulo`, `eventos` [{`fecha`,`texto`}] (2–5) | Historias, casos |
| `expediente` | `titulo`, `codigo`, `campos` [[etiqueta, valor]] (2–5), `sello` | Ficha del caso (Expediente Rojo) |
| `pregunta` | `texto`, `opciones` (opcional, 2–3) | Pedir comentarios |
| `cierre` | `titulo`, `texto`, `pill`, `personaje`, `siguiente` | Final + seguir el canal |
| `python` | `archivo` (ruta .py con `draw(c, t, d, sc, B, E)`) | Diagrama a medida |

## Salidas de build.py
- `<titulo_archivo>.mp4`: el video.
- `Miniatura Short.jpg` (1080x1920): cuadro 0 de la portada, sin barra de progreso.
- `Miniatura horizontal.jpg` (1280x720): misma portada en horizontal (para videos largos o YouTube en general).
- `Textos para publicar.txt`: armado desde el bloque `publicacion`.
- `revision/hoja_fotogramas.png`: dos cuadros por escena para revisar.

## Escena `python` a medida
Para algo que ningún tipo cubre (un mapa, un diagrama técnico), crea un .py junto al guion:

```python
def draw(c, t, d, sc, B, E):
    # c: contexto cairo (E.W x E.H: 1080x1920 o 1920x1080); t: segundo dentro de la escena; d: duración
    # B: colores de la marca (B["accent"], B["accent2"], B["bg"]); E: el módulo engine
    E.heading(c, sc.get("titulo"), t, B)
    k = E.ease((t - 0.5) / 0.6)
    c.arc(540, 900, 200 * k, 0, 6.283); c.set_source_rgb(*B["accent"]); c.fill()
    E.text(c, "Hola", 540, 1300, 60, E.WHITE)
    E.character(c, {"tipo": "chispa", "animo": "sorprendido"}, 540, 1100, 0.6, t, B)
```

Útiles de `E`: `text`, `para`, `rich`, `wrap`, `fit_size`, `rrect`, `heading`, `character`, `bubble`, `ease`, `easeio`, `back`, `stagger`, colores `WHITE GREY GREEN YELLOW RED BLUE CARD`.

## Zona segura
- Vertical: todo lo importante entre y=300 y y=1550 y a lo ancho entre x=80 y x=1000. Más abajo y a la derecha van los botones y la descripción de TikTok, Reels y Shorts.
- Horizontal (1920x1080): todo lo importante entre y=60 y y=1000; abajo van los controles del reproductor.

## Horizontal
Mismos tipos de escena y campos. Cambia la distribución: portada con título a la izquierda y personaje a la derecha; `lista` en dos columnas desde 4 ítems; `linea_tiempo` como línea horizontal; `comparacion` con dos tarjetas lado a lado; `personaje` y `pregunta` con el personaje o el signo a la izquierda y el texto a la derecha.
En una escena `python`, usa `E.W` y `E.H` (1920x1080 en horizontal) en lugar de números fijos.
