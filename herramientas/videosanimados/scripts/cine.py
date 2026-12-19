"""Estilo "cine" (prueba, 2026-12-19): escenas a pantalla completa con escenario dibujado,
objetos que entran y se mueven, cámara que se acerca, viñeta y grano, y subtítulos
palabra por palabra con la palabra que se está diciendo resaltada.

Se activa con "estilo": "cine" en el guion y escenas "tipo": "cine". Ver references/escenas.md.
"""
import cairo, math, random
import engine as E

# ---------------------------------------------------------------- utilidades
def _rgb(v, d=(1, 1, 1)):
    if v is None: return d
    if isinstance(v, (list, tuple)): return tuple(v)
    return E.col(v)

def _lin(c, x0, y0, x1, y1, stops):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for o, col_, a in stops: g.add_color_stop_rgba(o, *col_, a)
    c.set_source(g)

def _rad(c, x, y, r0, r1, stops):
    g = cairo.RadialGradient(x, y, r0, x, y, r1)
    for o, col_, a in stops: g.add_color_stop_rgba(o, *col_, a)
    c.set_source(g)

_STARS = {}
def _stars(n, seed=7):
    k = (n, seed, E.W, E.H)
    if k not in _STARS:
        r = random.Random(seed)
        _STARS[k] = [(r.uniform(0, E.W), r.uniform(0, E.H), r.uniform(1, 3.2), r.uniform(0, 6.28), r.uniform(1, 3)) for _ in range(n)]
    return _STARS[k]

def _draw_stars(c, t, n=160, ymax=None, a=1.0):
    for x, y, s, ph, sp in _stars(n):
        if ymax and y > ymax: continue
        tw = 0.45 + 0.55 * (0.5 + 0.5 * math.sin(t * sp + ph))
        c.arc(x, y, s, 0, 6.283); c.set_source_rgba(1, 1, 1, tw * a * 0.85); c.fill()

# ---------------------------------------------------------------- escenarios (fondo completo)
def bg_cielo_noche(c, t, sc, B):
    _lin(c, 0, 0, 0, E.H, [(0, (0.02, 0.03, 0.08), 1), (0.6, (0.05, 0.06, 0.14), 1), (1, (0.10, 0.06, 0.10), 1)]); c.paint()
    _draw_stars(c, t)
    mx, my = sc.get("luna", [E.W * 0.80, E.H * 0.13] if not sc.get("titulo") else [E.W * 0.80, E.H * 0.45])
    _rad(c, mx, my, 40, 360, [(0, (0.9, 0.9, 1), 0.25), (1, (0.9, 0.9, 1), 0)]); c.paint()
    c.arc(mx, my, 70, 0, 6.283); c.set_source_rgb(0.93, 0.93, 0.88); c.fill()
    c.arc(mx + 25, my - 15, 62, 0, 6.283); c.set_source_rgba(0.02, 0.03, 0.08, 0.0); c.fill()
    _clouds(c, t, E.H * 0.55, (0.10, 0.10, 0.18), 0.55)
    _clouds(c, t * 1.6, E.H * 0.82, (0.07, 0.07, 0.13), 0.8)

def _clouds(c, t, y, color, a):
    for i in range(6):
        x = ((i * 380 + t * 25) % (E.W + 600)) - 300
        for j, (dx, dy, r) in enumerate(((0, 0, 110), (100, -40, 90), (190, 5, 100), (-90, 15, 80))):
            c.arc(x + dx, y + dy + (i % 2) * 70, r, 0, 6.283)
        c.set_source_rgba(*color, a); c.fill()

def bg_oceano(c, t, sc, B):
    hy = E.H * 0.52
    _lin(c, 0, 0, 0, hy, [(0, (0.02, 0.03, 0.08), 1), (1, (0.08, 0.10, 0.20), 1)]); c.rectangle(0, 0, E.W, hy); c.fill()
    _draw_stars(c, t, ymax=hy - 40)
    _lin(c, 0, hy, 0, E.H, [(0, (0.03, 0.08, 0.16), 1), (1, (0.0, 0.02, 0.05), 1)]); c.rectangle(0, hy, E.W, E.H - hy); c.fill()
    c.set_line_width(4)
    for k in range(14):
        y = hy + 30 + k * k * 6.5
        amp = 6 + k * 1.4; ph = t * (1.2 + k * 0.05) + k
        c.move_to(0, y)
        for x in range(0, E.W + 40, 40):
            c.line_to(x, y + amp * math.sin(x / (90 + k * 6) + ph))
        c.set_source_rgba(0.45, 0.65, 0.9, 0.10 + 0.01 * k); c.stroke()
    _rad(c, E.W * 0.5, hy, 10, E.W * 0.7, [(0, (0.35, 0.45, 0.8), 0.18), (1, (0.35, 0.45, 0.8), 0)]); c.paint()

def bg_radar(c, t, sc, B):
    c.set_source_rgb(0.01, 0.04, 0.03); c.paint()
    cx, cy, R = E.W / 2, E.H * 0.52, min(E.W, E.H) * 0.44
    _rad(c, cx, cy, 0, R, [(0, (0.05, 0.25, 0.14), 1), (1, (0.02, 0.10, 0.06), 1)]); c.arc(cx, cy, R, 0, 6.283); c.fill()
    c.set_line_width(2.5)
    for k in range(1, 5):
        c.arc(cx, cy, R * k / 4, 0, 6.283); c.set_source_rgba(0.3, 1, 0.55, 0.25); c.stroke()
    for ang in range(0, 360, 30):
        a = math.radians(ang); c.move_to(cx, cy); c.line_to(cx + R * math.cos(a), cy + R * math.sin(a))
    c.set_source_rgba(0.3, 1, 0.55, 0.12); c.stroke()
    sw = t * 1.6
    for k in range(40):
        a = sw - k * 0.02
        c.move_to(cx, cy); c.arc(cx, cy, R, a - 0.02, a); c.close_path()
        c.set_source_rgba(0.3, 1, 0.55, 0.30 * (1 - k / 40)); c.fill()
    c.arc(cx, cy, R, 0, 6.283); c.set_source_rgba(0.3, 1, 0.55, 0.7); c.set_line_width(6); c.stroke()
    sc["_radar"] = (cx, cy, R, sw)

def bg_espacio(c, t, sc, B):
    c.set_source_rgb(0.0, 0.0, 0.02); c.paint()
    _draw_stars(c, t, n=240)
    R = E.W * 1.6; cx, cy = E.W * 0.5, E.H + R * 0.78
    _rad(c, cx, cy, R * 0.98, R * 1.06, [(0, (0.3, 0.6, 1), 0.6), (1, (0.3, 0.6, 1), 0)]); c.paint()
    _rad(c, cx, cy - R * 0.4, R * 0.2, R, [(0, (0.10, 0.30, 0.55), 1), (1, (0.02, 0.08, 0.20), 1)])
    c.arc(cx, cy, R, 0, 6.283); c.fill()

def bg_playa(c, t, sc, B):
    hy = E.H * 0.50; sy = E.H * 0.70
    _lin(c, 0, 0, 0, hy, [(0, (0.10, 0.06, 0.20), 1), (0.7, (0.55, 0.22, 0.25), 1), (1, (0.95, 0.55, 0.30), 1)]); c.rectangle(0, 0, E.W, hy); c.fill()
    c.arc(E.W * 0.3, hy, 120, math.pi, 0); c.set_source_rgba(1, 0.75, 0.45, 0.9); c.fill()
    _lin(c, 0, hy, 0, sy, [(0, (0.25, 0.20, 0.35), 1), (1, (0.10, 0.18, 0.30), 1)]); c.rectangle(0, hy, E.W, sy - hy); c.fill()
    for k in range(6):
        y = hy + 20 + k * 40
        c.move_to(0, y)
        for x in range(0, E.W + 40, 40): c.line_to(x, y + 5 * math.sin(x / 70 + t * 1.5 + k))
        c.set_source_rgba(1, 0.8, 0.6, 0.12); c.set_line_width(3); c.stroke()
    wv = sy + 18 * math.sin(t * 1.3)
    c.move_to(0, wv)
    for x in range(0, E.W + 40, 40): c.line_to(x, wv + 12 * math.sin(x / 110 + t * 2))
    c.line_to(E.W, E.H); c.line_to(0, E.H); c.close_path()
    _lin(c, 0, sy, 0, E.H, [(0, (0.80, 0.66, 0.48), 1), (1, (0.55, 0.42, 0.30), 1)]); c.fill()
    c.move_to(0, wv)
    for x in range(0, E.W + 40, 40): c.line_to(x, wv + 12 * math.sin(x / 110 + t * 2))
    c.set_source_rgba(1, 1, 1, 0.6); c.set_line_width(6); c.stroke()

def bg_cabina(c, t, sc, B):
    _lin(c, 0, 0, 0, E.H, [(0, (0.02, 0.03, 0.08), 1), (1, (0.04, 0.05, 0.10), 1)]); c.paint()
    _draw_stars(c, t, ymax=E.H * 0.42)
    # parabrisas
    c.move_to(0, E.H * 0.47); c.line_to(E.W * 0.12, E.H * 0.18); c.line_to(E.W * 0.88, E.H * 0.18); c.line_to(E.W, E.H * 0.47)
    c.line_to(E.W, E.H); c.line_to(0, E.H); c.close_path()
    c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    c.rectangle(0, 0, E.W, E.H); c.set_source_rgb(0.07, 0.07, 0.09); c.fill(); c.set_fill_rule(cairo.FILL_RULE_WINDING)
    c.move_to(0, E.H * 0.47); c.line_to(E.W, E.H * 0.47); c.line_to(E.W, E.H); c.line_to(0, E.H); c.close_path()
    _lin(c, 0, E.H * 0.47, 0, E.H, [(0, (0.12, 0.12, 0.15), 1), (1, (0.04, 0.04, 0.06), 1)]); c.fill()
    r = random.Random(3)
    for i in range(14):
        x = 90 + (i % 7) * (E.W - 180) / 6; y = E.H * 0.53 + (i // 7) * 190
        c.arc(x, y, 62, 0, 6.283); c.set_source_rgb(0.02, 0.02, 0.03); c.fill()
        c.arc(x, y, 62, 0, 6.283); c.set_source_rgba(0.4, 0.4, 0.45, 1); c.set_line_width(5); c.stroke()
        a = r.uniform(0, 6.28) + 0.3 * math.sin(t * r.uniform(0.5, 2))
        c.move_to(x, y); c.line_to(x + 48 * math.cos(a), y + 48 * math.sin(a)); c.set_source_rgb(1, 0.55, 0.2); c.set_line_width(4); c.stroke()
    for i in range(3):
        x = 140 + i * (E.W - 280) / 2; y = E.H * 0.80
        E.rrect(c, x - 120, y - 80, 240, 160, 14); c.set_source_rgb(0.02, 0.06, 0.05); c.fill()
        c.set_source_rgba(0.3, 1, 0.55, 0.7); c.set_line_width(3)
        for k in range(4): c.move_to(x - 100, y - 50 + k * 30); c.line_to(x - 100 + r.uniform(60, 200), y - 50 + k * 30)
        c.stroke()

def bg_mapa(c, t, sc, B):
    c.set_source_rgb(0.02, 0.06, 0.12); c.paint()
    c.set_source_rgba(0.4, 0.7, 1, 0.07); c.set_line_width(2)
    for x in range(0, E.W, 60): c.move_to(x, 0); c.line_to(x, E.H)
    for y in range(0, E.H, 60): c.move_to(0, y); c.line_to(E.W, y)
    c.stroke()
    for shape in sc.get("tierras", []):  # polígonos simples [[x,y],...]
        c.move_to(*shape[0])
        for p in shape[1:]: c.line_to(*p)
        c.close_path(); c.set_source_rgb(0.08, 0.16, 0.22); c.fill_preserve()
        c.set_source_rgba(0.4, 0.8, 1, 0.35); c.set_line_width(3); c.stroke()

ESCENARIOS = dict(cielo_noche=bg_cielo_noche, oceano=bg_oceano, radar=bg_radar, espacio=bg_espacio,
                  playa=bg_playa, cabina=bg_cabina, mapa=bg_mapa)

# ---------------------------------------------------------------- objetos
def ob_avion(c, t, el, B, a):
    """avión de lado (mirando a la derecha) con luces que parpadean"""
    body = _rgb(el.get("color"), (0.85, 0.87, 0.92))
    c.save()
    if el.get("voltear"): c.scale(-1, 1)
    # alas y cola
    c.move_to(-40, 0); c.line_to(-150, 120); c.line_to(-90, 120); c.line_to(40, 10); c.close_path()
    c.set_source_rgba(*E.mix(body, (0, 0, 0), 0.25), a); c.fill()
    c.move_to(-230, -10); c.line_to(-290, -110); c.line_to(-250, -110); c.line_to(-180, -15); c.close_path()
    c.set_source_rgba(*E.mix(body, (0, 0, 0), 0.15), a); c.fill()
    E.rrect(c, -300, -35, 560, 70, 35); c.set_source_rgba(*body, a); c.fill()
    c.move_to(230, -35); c.curve_to(300, -35, 320, 0, 320, 0); c.curve_to(300, 35, 260, 35, 230, 35); c.close_path(); c.fill()
    c.rectangle(-300, 8, 560, 10); c.set_source_rgba(*B["accent"], a); c.fill()
    for i in range(9):
        E.rrect(c, -200 + i * 45, -18, 22, 16, 6); c.set_source_rgba(0.15, 0.2, 0.3, a); c.fill()
    c.move_to(262, -18); c.line_to(300, -14); c.line_to(296, -2); c.line_to(258, -4); c.close_path(); c.set_source_rgba(0.15, 0.2, 0.3, a); c.fill()
    c.move_to(-10, 20); c.line_to(150, 70); c.line_to(100, 70); c.line_to(-50, 25); c.close_path()
    c.set_source_rgba(*E.mix(body, (1, 1, 1), 0.2), a); c.fill()
    if (t * 1.4) % 1 < 0.15 and el.get("luces", True):
        for px, py, colr in ((-285, -105, (1, 0.2, 0.2)), (145, 72, (0.3, 1, 0.4))):
            _rad(c, px, py, 0, 40, [(0, colr, 0.9 * a), (1, colr, 0)]); c.paint()
    c.restore()

def ob_avion_arriba(c, t, el, B, a):
    """avión visto desde arriba (para mapas), apunta hacia la derecha; usa 'giro' en grados"""
    colr = _rgb(el.get("color"), (1, 1, 1))
    c.move_to(90, 0); c.line_to(60, -12); c.line_to(10, -12); c.line_to(-20, -90); c.line_to(-45, -90); c.line_to(-25, -12)
    c.line_to(-70, -12); c.line_to(-85, -40); c.line_to(-100, -40); c.line_to(-92, 0)
    c.line_to(-100, 40); c.line_to(-85, 40); c.line_to(-70, 12); c.line_to(-25, 12); c.line_to(-45, 90); c.line_to(-20, 90)
    c.line_to(10, 12); c.line_to(60, 12); c.close_path(); c.set_source_rgba(*colr, a); c.fill()

def ob_punto(c, t, el, B, a):
    colr = _rgb(el.get("color"), (0.3, 1, 0.55))
    p = 0.5 + 0.5 * math.sin(t * 6)
    _rad(c, 0, 0, 0, 70, [(0, colr, 0.7 * a * p), (1, colr, 0)]); c.paint()
    c.arc(0, 0, 18, 0, 6.283); c.set_source_rgba(*colr, a); c.fill()
    if el.get("texto"):
        E.text(c, el["texto"], 0, -40, 40, colr, a=a)

def ob_ondas(c, t, el, B, a):
    colr = _rgb(el.get("color"), B["accent2"])
    for k in range(4):
        r = ((t * 0.8 + k / 4) % 1)
        c.arc(0, 0, 40 + r * 260, -0.9, 0.9); c.set_source_rgba(*colr, a * (1 - r)); c.set_line_width(10); c.stroke()

def ob_satelite(c, t, el, B, a):
    c.save(); c.rotate(0.15 * math.sin(t * 0.8))
    for s in (-1, 1):
        c.rectangle(s * 70 if s > 0 else -250, -45, 180, 90); c.set_source_rgba(0.15, 0.25, 0.55, a); c.fill()
        c.set_source_rgba(0.5, 0.7, 1, a * 0.6); c.set_line_width(3)
        x0 = 70 if s > 0 else -250
        for k in range(1, 6): c.move_to(x0 + k * 30, -45); c.line_to(x0 + k * 30, 45)
        c.move_to(x0, 0); c.line_to(x0 + 180, 0); c.stroke()
    E.rrect(c, -70, -60, 140, 120, 16); c.set_source_rgba(0.85, 0.75, 0.40, a); c.fill()
    c.arc(0, 75, 30, 0, math.pi); c.set_source_rgba(0.9, 0.9, 0.95, a); c.fill()
    c.restore()

def ob_barco(c, t, el, B, a):
    c.save(); c.rotate(0.03 * math.sin(t * 1.5)); c.translate(0, 8 * math.sin(t * 1.5))
    c.move_to(-260, -40); c.line_to(260, -40); c.line_to(200, 60); c.line_to(-220, 60); c.close_path()
    c.set_source_rgba(0.85, 0.30, 0.15, a); c.fill()
    c.rectangle(-260, -40, 520, 18); c.set_source_rgba(0.95, 0.95, 0.95, a); c.fill()
    E.rrect(c, -150, -150, 200, 110, 10); c.set_source_rgba(0.92, 0.92, 0.92, a); c.fill()
    for i in range(4): c.rectangle(-135 + i * 45, -130, 30, 22); c.set_source_rgba(0.15, 0.2, 0.3, a); c.fill()
    c.rectangle(110, -110, 18, 70); c.set_source_rgba(0.3, 0.3, 0.3, a); c.fill()
    c.restore()

def ob_sonar(c, t, el, B, a):
    colr = _rgb(el.get("color"), (0.3, 1, 0.55))
    h = el.get("alto", 700)
    c.move_to(0, 0); c.line_to(-h * 0.45, h); c.line_to(h * 0.45, h); c.close_path()
    _lin(c, 0, 0, 0, h, [(0, colr, 0.35 * a), (1, colr, 0.02)]); c.fill()
    for k in range(3):
        r = ((t * 0.6 + k / 3) % 1) * h
        c.arc(0, 0, r, math.pi / 2 - 0.42, math.pi / 2 + 0.42); c.set_source_rgba(*colr, a * (1 - r / h)); c.set_line_width(5); c.stroke()

def ob_pieza(c, t, el, B, a):
    """trozo de ala (flaperón) en la arena"""
    c.save(); c.rotate(-0.25)
    c.move_to(-200, -40); c.line_to(200, -55); c.curve_to(230, -20, 230, 20, 200, 40); c.line_to(-200, 45); c.close_path()
    c.set_source_rgba(0.85, 0.85, 0.82, a); c.fill()
    c.set_source_rgba(0.55, 0.55, 0.52, a); c.set_line_width(4)
    for k in range(1, 6): c.move_to(-200 + k * 66, -42 - k * 2); c.line_to(-200 + k * 66, 44)
    c.stroke()
    c.move_to(-200, -40); c.line_to(-230, -10); c.line_to(-205, 10); c.line_to(-230, 30); c.line_to(-200, 45); c.close_path()
    c.set_source_rgba(0.45, 0.42, 0.38, a); c.fill()
    c.restore()

def ob_signo(c, t, el, B, a):
    s = 1 + 0.05 * math.sin(t * 4)
    c.save(); c.scale(s, s)
    _rad(c, 0, 0, 0, 260, [(0, B["accent"], 0.5 * a), (1, B["accent"], 0)]); c.paint()
    E.text(c, el.get("texto", "?"), 0, 110, 320, B["accent2"], a=a)
    c.restore()

def ob_texto(c, t, el, B, a):
    """texto grande en pantalla (cifras, horas, nombres)"""
    sz = el.get("tamano", 150); colr = _rgb(el.get("color"), (1, 1, 1))
    E.text(c, el.get("texto", ""), 6, 8, sz, (0, 0, 0), a=a * 0.6)
    E.text(c, el.get("texto", ""), 0, 0, sz, colr, a=a)
    if el.get("sub"):
        E.text(c, el["sub"], 0, sz * 0.55, sz * 0.32, (0.85, 0.85, 0.9), a=a)

def ob_etiqueta(c, t, el, B, a):
    s = el.get("texto", ""); sz = el.get("tamano", 46)
    w = E.width(c, s, sz) + 60; h = sz + 34
    colr = _rgb(el.get("color"), B["accent2"])
    E.rrect(c, -w / 2, -h / 2, w, h, h / 2); c.set_source_rgba(*colr, a); c.fill()
    E.text(c, s, 0, sz * 0.36, sz, (0.08, 0.06, 0.06), a=a)

def ob_cita(c, t, el, B, a):
    """tarjeta con una frase textual"""
    s = el.get("texto", ""); sz = el.get("tamano", 54); w = el.get("ancho", 860)
    lines = E.wrap(c, s, sz, w - 100)
    h = len(lines) * sz * 1.3 + 110
    E.rrect(c, -w / 2, -h / 2, w, h, 26); c.set_source_rgba(0.96, 0.94, 0.88, a); c.fill()
    E.text(c, "“", -w / 2 + 50, -h / 2 + 110, 140, B["accent"], a=a)
    for i, ln in enumerate(lines):
        E.text(c, ln, 0, -h / 2 + 90 + i * sz * 1.3, sz, (0.1, 0.08, 0.08), a=a)
    if el.get("autor"):
        E.text(c, el["autor"], w / 2 - 40, h / 2 + 50, 34, (0.85, 0.85, 0.85), align="r", a=a)

def ob_calendario(c, t, el, B, a):
    E.rrect(c, -170, -190, 340, 380, 22); c.set_source_rgba(0.96, 0.95, 0.92, a); c.fill()
    E.rrect(c, -170, -190, 340, 95, 22); c.set_source_rgba(*B["accent"], a); c.fill()
    c.rectangle(-170, -120, 340, 25); c.fill()
    E.text(c, el.get("mes", "MARZO").upper(), 0, -125, 46, (1, 1, 1), a=a)
    E.text(c, str(el.get("dia", "8")), 0, 75, 190, (0.12, 0.1, 0.1), a=a)
    E.text(c, str(el.get("anio", "")), 0, 150, 44, (0.4, 0.38, 0.38), a=a)

def ob_reloj(c, t, el, B, a):
    s = el.get("texto", "01:19")
    E.rrect(c, -230, -95, 460, 190, 24); c.set_source_rgba(0.02, 0.02, 0.03, a); c.fill()
    E.rrect(c, -230, -95, 460, 190, 24); c.set_source_rgba(*B["accent"], a * 0.8); c.set_line_width(5); c.stroke()
    on = el.get("parpadeo", True) and (t * 2) % 1 < 0.5
    E.text(c, s if not on else s.replace(":", " "), 0, 50, 140, (1, 0.25, 0.25), a=a)

def ob_ruta(c, t, el, B, a, k=1.0):
    """línea punteada que se va dibujando por los puntos 'puntos' (coordenadas absolutas)"""
    pts = el.get("puntos", [])
    if len(pts) < 2: return
    segs = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    tot = sum(segs); goal = tot * k
    c.set_dash([24, 18]); c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(*pts[0]); acc = 0; end = pts[0]
    for i, s in enumerate(segs):
        if acc + s >= goal:
            f = (goal - acc) / s if s else 0
            end = (pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f)
            c.line_to(*end); break
        acc += s; c.line_to(*pts[i + 1]); end = pts[i + 1]
    c.set_source_rgba(*_rgb(el.get("color"), B["accent2"]), a); c.stroke(); c.set_dash([])
    c.arc(end[0], end[1], 16, 0, 6.283); c.set_source_rgba(*_rgb(el.get("color"), B["accent2"]), a); c.fill()

def ob_personaje(c, t, el, B, a):
    """personaje del canal (detective, chispa, palito…): campos como en 'personaje' del motor"""
    spec = {k: v for k, v in el.items() if k in ("tipo", "animo", "color", "lupa", "pose", "sudor", "vapor", "color_cuerpo", "nivel", "calor")}
    spec.setdefault("tipo", "detective")
    E.character(c, spec, 0, 0, 1.0, t, B, a=a)

OBJETOS = dict(personaje=ob_personaje, avion=ob_avion, avion_arriba=ob_avion_arriba, punto=ob_punto, ondas=ob_ondas, satelite=ob_satelite,
               barco=ob_barco, sonar=ob_sonar, pieza=ob_pieza, signo=ob_signo, texto=ob_texto, etiqueta=ob_etiqueta,
               cita=ob_cita, calendario=ob_calendario, reloj=ob_reloj, ruta=ob_ruta)

def _draw_el(c, t, d, el, B):
    t0 = el.get("en", 0.0)
    if t < t0: return
    lt = t - t0
    a = 1.0
    if el.get("fin") is not None:
        a *= E.clamp((el["fin"] - t) / 0.35 + 1) if t > el["fin"] else 1
        if t > el["fin"] + 0.35: return
    anim = el.get("anim", "aparecer")
    x, y = el.get("x", E.W / 2), el.get("y", E.H / 2)
    s = el.get("escala", 1.0); rot = math.radians(el.get("giro", 0))
    if el.get("cosa") == "ruta":
        dur = el.get("dur_mov", max(0.5, d - t0 - 0.4))
        ob_ruta(c, lt, el, B, 1.0, E.easeio(lt / dur)); return
    if anim == "aparecer":
        k = E.back(lt / 0.45); s *= max(0.01, k); a *= E.clamp(lt / 0.2)
    elif anim == "subir":
        k = E.ease(lt / 0.5); y += (1 - k) * 160; a *= k
    elif anim == "caer":
        k = E.ease(lt / 0.5); y -= (1 - k) * 300; a *= E.clamp(lt / 0.15)
    elif anim == "desvanecer":
        a *= E.clamp(lt / 0.6)
    elif anim == "cruzar":
        dur = el.get("dur_mov", max(0.5, d - t0))
        k = E.easeio(lt / dur) if el.get("suave", True) else E.clamp(lt / dur)
        (x0, y0), (x1, y1) = el.get("desde", [x, y]), el.get("hasta", [x, y])
        x, y = x0 + (x1 - x0) * k, y0 + (y1 - y0) * k
        if not el.get("visible_desde_inicio"): a *= E.clamp(lt / 0.2)
    if el.get("flotar"): y += 14 * math.sin(lt * 2.2)
    if el.get("parpadear"): a *= 0.6 + 0.4 * (0.5 + 0.5 * math.sin(lt * 9))
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    OBJETOS[el["cosa"]](c, lt, el, B, a)
    c.restore()

# ---------------------------------------------------------------- acabado de cine
_GRAIN = None
def _grain():
    global _GRAIN
    if _GRAIN is None:
        import numpy as np
        w, h = 540, 960
        n = (np.random.default_rng(5).random((h, w)) * 255).astype("uint8")
        arr = np.zeros((h, w, 4), dtype="uint8"); arr[..., 0] = arr[..., 1] = arr[..., 2] = n; arr[..., 3] = 255
        _GRAIN = cairo.ImageSurface.create_for_data(bytearray(arr.tobytes()), cairo.FORMAT_ARGB32, w, h, w * 4)
    return _GRAIN

def finish(c, t):
    _rad(c, E.W / 2, E.H / 2, min(E.W, E.H) * 0.35, max(E.W, E.H) * 0.75,
         [(0, (0, 0, 0), 0), (1, (0, 0, 0), 0.75)]); c.paint()
    g = _grain(); f = int(t * 30)
    c.save(); c.scale(max(E.W, E.H) / 960 * 1.1, max(E.W, E.H) / 960 * 1.1)
    c.set_source_surface(g, 0, 0); c.paint_with_alpha(0.03); c.restore()  # grano fijo: si cambia en cada cuadro infla el archivo

def chrome_cine(c, B, gt, total, bar=True):
    tw = E.width(c, B["tag"], 26) + 50
    E.rrect(c, 60, 110, tw, 52, 26); c.set_source_rgba(*B["accent"], 0.92); c.fill()
    E.text(c, B["tag"], 60 + tw / 2, 145, 26, E.WHITE)
    if bar:
        c.set_source_rgba(1, 1, 1, 0.15); E.rrect(c, 60, 186, E.W - 120, 6, 3); c.fill()
        c.set_source_rgb(*B["accent"]); E.rrect(c, 60, 186, max(6, (E.W - 120) * gt / total), 6, 3); c.fill()

# ---------------------------------------------------------------- subtítulos palabra por palabra
def _chunks(words, n=3):
    out, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= n or w[-1:] in ".,;:?!…":
            out.append(cur); cur = []
    if cur: out.append(cur)
    return out

def subtitles(c, t, sc, B):
    voz = sc.get("voz"); lead = sc.get("_vlead"); vd = sc.get("_vdur")
    if not voz or lead is None or not vd: return
    words = sc.get("subtitulo", voz).split()
    weights = [len(w) + 2.5 + (5 if w[-1:] in ".?!…" else 2.5 if w[-1:] in ",;:" else 0) for w in words]
    tot = sum(weights); vt = (t - lead) / vd * tot
    if vt < 0 or vt > tot + 2: return
    starts, acc = [], 0
    for w in weights: starts.append(acc); acc += w
    cur = max(0, min(len(words) - 1, sum(1 for s in starts if s <= vt) - 1))
    groups = _chunks(words); gi = 0; cnt = 0
    for i, g in enumerate(groups):
        if cur < cnt + len(g): gi = i; break
        cnt += len(g)
    g = groups[gi]; base = cnt
    sz = 64; y = sc.get("y_subtitulo", 360 if not E.HZ else 950)
    space = E.width(c, " ", sz)
    ws = [E.width(c, w, sz) for w in g]
    tw = sum(ws) + space * (len(g) - 1)
    if tw > E.W - 140:
        sz = int(sz * (E.W - 140) / tw); space = E.width(c, " ", sz); ws = [E.width(c, w, sz) for w in g]; tw = sum(ws) + space * (len(g) - 1)
    x = E.W / 2 - tw / 2
    for j, w in enumerate(g):
        idx = base + j
        if idx == cur:
            pad = 14
            E.rrect(c, x - pad, y - sz * 0.86, ws[j] + 2 * pad, sz * 1.18, 14); c.set_source_rgb(*B["accent"]); c.fill()
            E.text(c, w, x, y, sz, E.WHITE, align="l")
        else:
            col_ = E.WHITE if idx < cur else (0.80, 0.80, 0.84)
            E.text(c, w, x + 3, y + 4, sz, (0, 0, 0), align="l", a=0.7)
            E.text(c, w, x, y, sz, col_, align="l")
        x += ws[j] + space

# ---------------------------------------------------------------- escena
def sc_cine(c, t, d, sc, B):
    cam = sc.get("camara", "acercar")
    k = E.easeio(t / max(d, 0.1))
    z = {"acercar": 1 + 0.10 * k, "alejar": 1.10 - 0.10 * k, "fija": 1.0}.get(cam, 1 + 0.06 * k)
    fx, fy = sc.get("foco", [E.W / 2, E.H / 2])
    c.save(); c.translate(fx, fy); c.scale(z, z); c.translate(-fx, -fy)
    ESCENARIOS.get(sc.get("escenario", "cielo_noche"), bg_cielo_noche)(c, t, sc, B)
    for el in sc.get("elementos", []):
        _draw_el(c, t, d, el, B)
    c.restore()
    if sc.get("titulo"):  # portada / título grande sobre la escena
        _rad(c, E.W / 2, 620, 50, 700, [(0, (0, 0, 0), 0.55), (1, (0, 0, 0), 0)]); c.paint()
        lines = sc["titulo"] if isinstance(sc["titulo"], list) else [sc["titulo"]]
        hi = sc.get("destacar", [len(lines) - 1])
        if sc.get("etiqueta"):
            et = sc["etiqueta"].upper(); tw = E.width(c, et, 34) + 60
            ex, ey = (110 + tw / 2, 200) if E.HZ else (E.W / 2, 270)
            E.rrect(c, ex - tw / 2, ey, tw, 66, 33); c.set_source_rgb(*B["accent2"]); c.set_line_width(4); c.stroke()
            E.text(c, et, ex, ey + 46, 34, B["accent2"])
        if E.HZ:  # horizontal: título a la izquierda
            _rad(c, 520, E.H / 2, 50, 900, [(0, (0, 0, 0), 0.6), (1, (0, 0, 0), 0)]); c.paint()
            n = max(1, len(lines)); size = min(sc.get("tamano", 120), 640 / (n * 1.25))
            E._title_block(c, lines, hi, 110, E.H / 2 - (n - 1) * size * 0.62 + size * 0.35, size, 980, B, align="l", tilt=-0.02)
            if sc.get("dato"):
                dt = sc["dato"]; sz = 52; tw = E.width(c, dt, sz) + 70
                E.rrect(c, 110, E.H - 230, tw, sz + 44, (sz + 44) / 2); c.set_source_rgb(*B["accent2"]); c.fill()
                E.text(c, dt, 110 + tw / 2, E.H - 230 + sz * 0.78 + 22, sz, (0.08, 0.06, 0.06))
            finish(c, t); return
        E._title_block(c, lines, hi, E.W / 2, 480, sc.get("tamano", 112), 900, B)
        if sc.get("dato"):
            dt = sc["dato"]; sz = E.fit_size(c, dt, 60, 860, 1); tw = E.width(c, dt, sz) + 80
            E.rrect(c, E.W / 2 - tw / 2, 1440, tw, sz + 50, (sz + 50) / 2); c.set_source_rgb(*B["accent2"]); c.fill()
            E.text(c, dt, E.W / 2, 1440 + sz * 0.78 + 25, sz, (0.08, 0.06, 0.06))
    finish(c, t)
