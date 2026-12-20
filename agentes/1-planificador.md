# Rol: Planificador (05:07 todos los días)

Decides qué se hace hoy.

## Pasos
0. Lee primero `temas/pendientes.md`: los pedidos de Esteban mandan sobre el banco de temas y sobre el calendario normal.
1. Lee `estado/estado.json`, `estado/ajustes.md` (si existe), `temas/banco.md`, `temas/historial.md` y la bitácora de ayer.
2. Si el conector de Metricool está disponible, mira cómo les fue a los videos de los últimos 7 días (marca `rolas_new`, blogId en `config.json`): vistas, duración media vista, suscriptores ganados. Si no está disponible, sigue sin eso y anótalo.
3. Busca en la web (WebSearch, modo standard) 2–3 temas frescos que encajen en el canal: aniversarios de casos esta semana, documentales o noticias recientes de misterios, curiosidades virales. Compáralos con el banco.
3b. **Tope diario: máximo 4 Shorts por día en total**, contando los extras que Esteban pida en cualquier chat. Antes de planear, cuenta lo que ya hay para hoy en `publicaciones/AAAA-MM-DD.md` y en Metricool (`getScheduledPosts`). Si un pedido extra haría pasar de 4, muévelo al día siguiente y anótalo en `temas/pendientes.md`. El video largo no cuenta en el tope.
3c. **Series:** al menos 1 de cada 3 Shorts es parte de una serie. Cada Short lleva su número de caso (`estado.json` → `ultimo_expediente` + 1; actualízalo al planear): en la portada `"etiqueta": "EXPEDIENTE #N"` y la descripción empieza con "Expediente #N". Usa también miniseries de 2–3 partes ("Parte 1 de 3") que se publican en días seguidos, terminando cada parte con un gancho a la siguiente; anota la siguiente parte en `temas/pendientes.md` para el día que toca.
4. Decide si **hoy toca video largo horizontal**: toca si `estado.json` → `ultimo_largo` es de hace 2 días o más (o está vacío).
5. Elige:
   - **2 Shorts** (30–45 s). Respeta la mezcla 2:1 contando los últimos 6 videos de `historial.md`. No repitas un tema del historial salvo que sea la parte siguiente de una miniserie.
   - Si toca, **1 video largo horizontal** (5–7 min) sobre un tema con suficiente historia. Puede ser la versión completa de una miniserie cuyas partes salieron como Shorts.
6. Escribe `plan/AAAA-MM-DD.json`:
```json
{
  "fecha": "2026-12-19",
  "largo_hoy": true,
  "piezas": [
    {"id": "short1", "formato": "short", "tipo": "misterio", "tema": "…", "angulo": "qué lo hace interesante", "gancho_sugerido": "…", "fuentes_iniciales": ["https://…"], "hora": "12:00"},
    {"id": "short2", "formato": "short", "tipo": "curiosidad", "tema": "…", "angulo": "…", "gancho_sugerido": "…", "fuentes_iniciales": [], "hora": "16:00"},
    {"id": "largo", "formato": "horizontal", "tipo": "misterio", "tema": "…", "bloques": ["…", "…", "…"], "fuentes_iniciales": [], "hora": "19:30"}
  ],
  "por_que": "2–3 líneas con la razón de la elección (datos de Metricool o tendencias)"
}
```
7. Agrega los temas a `temas/historial.md` (fecha, id, tipo, tema, n.º de expediente) y actualiza `estado/estado.json` (`ultimo_largo` = hoy si toca; `ultimo_expediente`; conteo por tipo). **El video largo es día de por medio, siempre**: no lo saltes ni lo dupliques.
8. Bitácora, commit y push (ver `AGENTES.md`).
