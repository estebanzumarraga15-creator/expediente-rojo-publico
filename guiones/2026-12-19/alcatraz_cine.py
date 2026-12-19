"""Extras del estilo cine para el Short de la fuga de Alcatraz (2026-12-19).
Escena "tipo": "python" con este archivo: agrega escenarios (isla, celda) y objetos
(cuchara, cabeza, balsa, sello) al motor cine sin modificarlo, y dibuja con cine.sc_cine."""
import math, random
import cine
from cine import _lin, _rad, _draw_stars, _rgb


# ------------------------------------------------------------ escenarios
def bg_isla(c, t, sc, B):
    E = cine.E
    hy = E.H * 0.66
    _lin(c, 0, 0, 0, hy, [(0, (0.02, 0.03, 0.07), 1), (0.7, (0.06, 0.07, 0.14), 1), (1, (0.16, 0.10, 0.14), 1)])
    c.rectangle(0, 0, E.W, hy); c.fill()
    _draw_stars(c, t, ymax=hy - 300, a=0.8)
    # luces lejanas de San Francisco
    r = random.Random(3)
    for i in range(70):
        x = r.uniform(0, E.W); y = hy - r.uniform(2, 14)
        c.arc(x, y, r.uniform(1.5, 3.2), 0, 6.283)
        c.set_source_rgba(1, 0.85, 0.5, 0.35 + 0.25 * math.sin(t * 2 + i)); c.fill()
    # agua
    _lin(c, 0, hy, 0, E.H, [(0, (0.03, 0.07, 0.13), 1), (1, (0.0, 0.01, 0.03), 1)])
    c.rectangle(0, hy, E.W, E.H - hy); c.fill()
    c.set_line_width(4)
    for k in range(12):
        y = hy + 40 + k * k * 4.6; amp = 5 + k * 1.3; ph = t * (1.3 + k * 0.05) + k
        c.move_to(0, y)
        for x in range(0, E.W + 40, 40): c.line_to(x, y + amp * math.sin(x / (80 + k * 6) + ph))
        c.set_source_rgba(0.45, 0.65, 0.9, 0.08 + 0.012 * k); c.stroke()
    # isla (roca) y prisión
    cx = E.W / 2; base = hy + 10
    c.move_to(cx - 470, base); c.curve_to(cx - 420, base - 150, cx - 300, base - 230, cx - 160, base - 250)
    c.line_to(cx + 200, base - 260); c.curve_to(cx + 330, base - 240, cx + 430, base - 140, cx + 480, base)
    c.close_path(); c.set_source_rgb(0.05, 0.05, 0.07); c.fill()
    c.rectangle(cx - 270, base - 400, 470, 160); c.set_source_rgb(0.09, 0.09, 0.12); c.fill()
    c.rectangle(cx - 200, base - 460, 300, 70); c.set_source_rgb(0.08, 0.08, 0.11); c.fill()
    for row in range(3):
        for col_ in range(10):
            on = (col_ * 7 + row * 3) % 5 != 0
            c.rectangle(cx - 250 + col_ * 45, base - 380 + row * 45, 18, 24)
            c.set_source_rgba(1, 0.82, 0.4, 0.75 if on else 0.12); c.fill()
    # faro con haz giratorio
    lx, ly = cx + 280, base - 520
    c.rectangle(lx - 18, ly, 36, 270); c.set_source_rgb(0.12, 0.12, 0.15); c.fill()
    ang = t * 0.9
    for sgn in (1, -1):
        a0 = ang if sgn == 1 else ang + math.pi
        c.move_to(lx, ly); c.line_to(lx + 1400 * math.cos(a0 - 0.06), ly + 260 * math.sin(a0 - 0.06))
        c.line_to(lx + 1400 * math.cos(a0 + 0.06), ly + 260 * math.sin(a0 + 0.06)); c.close_path()
        c.set_source_rgba(1, 0.95, 0.75, 0.10); c.fill()
    _rad(c, lx, ly, 2, 90, [(0, (1, 0.95, 0.7), 0.9), (1, (1, 0.95, 0.7), 0)]); c.paint()
    # neblina
    for i in range(5):
        x = ((i * 300 + t * 30) % (E.W + 600)) - 300
        _rad(c, x, hy - 30, 10, 260, [(0, (0.6, 0.65, 0.75), 0.10), (1, (0.6, 0.65, 0.75), 0)]); c.paint()


def bg_celda(c, t, sc, B):
    E = cine.E
    _lin(c, 0, 0, 0, E.H, [(0, (0.16, 0.17, 0.19), 1), (1, (0.08, 0.08, 0.10), 1)]); c.paint()
    c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(3)
    for i, y in enumerate(range(240, 1560, 110)):
        c.move_to(0, y); c.line_to(E.W, y)
        off = 0 if i % 2 else 120
        for x in range(off, E.W, 240): c.move_to(x, y); c.line_to(x, y + 110)
    c.stroke()
    c.rectangle(0, 1560, E.W, E.H - 1560); c.set_source_rgb(0.06, 0.06, 0.07); c.fill()
    fl = 0.85 + 0.15 * math.sin(t * 13) * math.sin(t * 3.1)
    _rad(c, E.W / 2, 260, 10, 900, [(0, (1, 0.9, 0.6), 0.28 * fl), (1, (1, 0.9, 0.6), 0)]); c.paint()
    # rejilla de ventilación (la que raspaban)
    vx, vy = sc.get("rejilla", [760, 1250])
    abierta = sc.get("rejilla_abierta", False)
    E.rrect(c, vx - 130, vy - 85, 260, 170, 8); c.set_source_rgb(0.03, 0.03, 0.03) if abierta else c.set_source_rgb(0.30, 0.31, 0.33); c.fill()
    if not abierta:
        c.set_source_rgb(0.12, 0.12, 0.14); c.set_line_width(7)
        for k in range(-100, 120, 28): c.move_to(vx + k, vy - 70); c.line_to(vx + k, vy + 70)
        c.stroke()
    # catre
    if sc.get("catre", True):
        E.rrect(c, 60, 1400, 560, 70, 10); c.set_source_rgb(0.32, 0.30, 0.27); c.fill()
        c.rectangle(80, 1470, 20, 90); c.rectangle(580, 1470, 20, 90); c.set_source_rgb(0.2, 0.2, 0.22); c.fill()
    # barrotes a los lados
    for x in list(range(-10, 120, 62)) + list(range(960, 1100, 62)):
        _lin(c, x, 0, x + 22, 0, [(0, (0.25, 0.26, 0.28), 1), (0.5, (0.55, 0.56, 0.6), 1), (1, (0.2, 0.2, 0.22), 1)])
        c.rectangle(x, 0, 22, E.H); c.fill()


# ------------------------------------------------------------ objetos
def ob_cuchara(c, t, el, B, a):
    if el.get("raspar"):
        c.translate(16 * math.sin(t * 16), 6 * math.sin(t * 32))
        r = random.Random(int(t * 10))
        for i in range(8):
            ph = (t * 1.6 + i / 8) % 1
            c.arc(-10 + r.uniform(-40, 40), -150 + ph * 260, r.uniform(3, 7), 0, 6.283)
            c.set_source_rgba(0.75, 0.72, 0.66, a * (1 - ph)); c.fill()
    _lin(c, -22, 0, 22, 0, [(0, (0.55, 0.57, 0.62), a), (0.5, (0.95, 0.96, 1.0), a), (1, (0.5, 0.52, 0.58), a)])
    cine.E.rrect(c, -16, -40, 32, 300, 16); c.fill()
    c.save(); c.translate(0, -120); c.scale(1, 1.45)
    c.arc(0, 0, 62, 0, 6.283); c.restore()
    _lin(c, -60, 0, 60, 0, [(0, (0.5, 0.52, 0.58), a), (0.45, (1, 1, 1), a), (1, (0.45, 0.47, 0.52), a)]); c.fill()
    c.save(); c.translate(-14, -140); c.scale(1, 1.6); c.arc(0, 0, 14, 0, 6.283); c.restore()
    c.set_source_rgba(1, 1, 1, 0.6 * a); c.fill()
    # punta afilada
    c.move_to(-30, -200); c.line_to(0, -235); c.line_to(30, -200); c.close_path()
    c.set_source_rgba(0.9, 0.92, 0.96, a); c.fill()


def ob_cabeza(c, t, el, B, a):
    """cabeza falsa en la almohada, tapada con la cobija"""
    E = cine.E
    E.rrect(c, -230, -70, 300, 110, 40); c.set_source_rgba(0.92, 0.92, 0.9, a); c.fill()
    c.save(); c.scale(1.0, 1.15); c.arc(-60, -40, 95, 0, 6.283); c.restore()
    c.set_source_rgba(0.86, 0.70, 0.58, a); c.fill()
    c.save(); c.scale(1.0, 1.15); c.arc(-60, -60, 98, math.pi * 1.05, math.pi * 1.95); c.restore()
    c.set_source_rgba(0.28, 0.18, 0.10, a); c.set_line_width(46); c.stroke()
    c.set_source_rgba(0.2, 0.12, 0.08, a); c.set_line_width(5)
    for dx in (-100, -20):
        c.move_to(-60 + dx / 2 - 22, -38); c.curve_to(-60 + dx / 2 - 10, -28, -60 + dx / 2 + 10, -28, -60 + dx / 2 + 22, -38)
    c.stroke()
    E.rrect(c, -250, 10, 560, 140, 30); c.set_source_rgba(0.35, 0.38, 0.45, a); c.fill()
    c.set_source_rgba(0.25, 0.27, 0.33, a); c.set_line_width(4)
    for k in range(4): c.move_to(-200 + k * 130, 20); c.line_to(-160 + k * 130, 140)
    c.stroke()
    if el.get("zzz"):
        for i in range(3):
            ph = (t * 0.7 + i / 3) % 1
            E.text(c, "z", 40 + ph * 90, -120 - ph * 180, 44 + 20 * ph, (1, 1, 1), a=a * (1 - ph))


def ob_balsa(c, t, el, B, a):
    E = cine.E
    c.save(); c.rotate(0.04 * math.sin(t * 1.8)); c.translate(0, 8 * math.sin(t * 1.8))
    E.rrect(c, -280, -70, 560, 140, 70); c.set_source_rgba(0.30, 0.34, 0.20, a); c.fill()
    E.rrect(c, -240, -42, 480, 84, 42); c.set_source_rgba(0.20, 0.23, 0.13, a); c.fill()
    c.set_source_rgba(0.55, 0.58, 0.40, a); c.set_line_width(4); c.set_dash([14, 10])
    for k in range(-180, 220, 90): c.move_to(k, -66); c.line_to(k + 20, 66)
    c.stroke(); c.set_dash([])
    c.move_to(120, -10); c.line_to(330, -170); c.set_source_rgba(0.45, 0.32, 0.18, a); c.set_line_width(12); c.stroke()
    E.rrect(c, 300, -230, 50, 90, 20); c.fill()
    c.restore()


def ob_sello(c, t, el, B, a):
    E = cine.E
    s = el.get("texto", "CASO ABIERTO"); sz = el.get("tamano", 92)
    w = E.width(c, s, sz) + 80; h = sz + 70
    colr = _rgb(el.get("color"), B["accent"])
    c.rotate(-0.12)
    E.rrect(c, -w / 2, -h / 2, w, h, 16); c.set_source_rgba(*colr, a); c.set_line_width(12); c.stroke()
    E.rrect(c, -w / 2 + 18, -h / 2 + 18, w - 36, h - 36, 10); c.set_line_width(4); c.stroke()
    E.text(c, s, 0, sz * 0.36, sz, colr, a=a)


cine.ESCENARIOS.update(isla=bg_isla, celda=bg_celda)
cine.OBJETOS.update(cuchara=ob_cuchara, cabeza=ob_cabeza, balsa=ob_balsa, sello=ob_sello)


def draw(c, t, d, sc, B, E):
    cine.sc_cine(c, t, d, sc, B)
