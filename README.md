# Expediente Rojo — agencia de agentes

Seis agentes que trabajan solos cada día para el canal **Expediente Rojo**: eligen temas, escriben guiones, hacen los videos, los programan en Metricool, revisan que todo salió y analizan qué funciona.

## El equipo (hora de Ecuador)

| Agente | Cuándo | Qué hace | Instrucciones |
|---|---|---|---|
| Planificador | 05:07 diario | Elige 2 Shorts y, día por medio, 1 video largo horizontal | `agentes/1-planificador.md` |
| Guionista | 05:47 diario | Investiga, comprueba datos y escribe los guiones | `agentes/2-guionista.md` |
| Productor | 06:43 diario | Hace los videos con el motor y los revisa | `agentes/3-productor.md` |
| Publicador | 08:41 diario | Programa en Metricool: Shorts a las 12:00 y 16:00, largo a las 19:30 | `agentes/4-publicador.md` |
| Supervisor | 21:17 diario | Comprueba el día y te manda un resumen al celular | `agentes/5-supervisor.md` |
| Analista | Domingo 20:13 | Reporte semanal y ajustes para la semana siguiente | `agentes/6-analista.md` |

Reglas comunes: `AGENTES.md`. Horarios y cantidades: `config.json`.

## Cómo cambiar algo
- **Más o menos videos, otras horas:** edita `config.json` (y avisa a Claude para mover la hora de los agentes).
- **Que hagan algo distinto:** edita el archivo del agente en `agentes/`. Al día siguiente ya lo siguen.
- **Ideas de temas:** agrégalas a `temas/banco.md`.
- **Qué pasó hoy:** `bitacora/AAAA-MM-DD.md`.

## Requisitos
- Metricool conectado a Claude, con las redes conectadas en la marca `rolas_new`.
- Para que Metricool tome los videos solo, este repositorio tiene que ser **público** (los videos se publican igual en YouTube). Si es privado, el Publicador deja los textos listos y te avisa para subirlos a mano.
