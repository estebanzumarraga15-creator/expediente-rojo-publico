"""Extras del estilo cine para los guiones del 2026-12-22 (Andes, JonBenét Ramsey, El Mencho).
Base: guiones/2026-12-21/extras_cine.py + escenarios nieve, rio, casa_nevada, bosque, carretera, archivo
y objetos fuselaje, caminantes, jinete, papel, tubo_adn, helicoptero, recompensa, vela, radio, barrotes.
Escena "tipo": "python" con este archivo: agrega escenarios (montanas, cuarto_inca, tunel, boveda,
ciudad) y objetos (oro, pergamino, celular, tarjeta, billetes, pala, casa, sello, cable) al motor cine
sin modificarlo, y dibuja con cine.sc_cine. Sirve para vertical y horizontal (usa E.W y E.H)."""
import math, random
import cine
from cine import _lin, _rad, _draw_stars, _rgb

GOLD = (0.98, 0.78, 0.22)
GOLD_D = (0.72, 0.50, 0.08)


# ------------------------------------------------------------ escenarios
def bg_montanas(c, t, sc, B):
    """páramo andino de noche: cordilleras en capas y niebla que se mueve"""
    E = cine.E
    _lin(c, 0, 0, 0, E.H, [(0, (0.03, 0.04, 0.09), 1), (0.55, (0.10, 0.09, 0.17), 1), (1, (0.20, 0.10, 0.10), 1)]); c.paint()
    _draw_stars(c, t, ymax=E.H * 0.45, a=0.7)
    r = random.Random(11)
    capas = [(0.48, (0.10, 0.11, 0.19), 0.8), (0.58, (0.07, 0.09, 0.14), 1.0), (0.70, (0.05, 0.07, 0.09), 1.2), (0.82, (0.03, 0.05, 0.05), 1.5)]
    for i, (yf, col, amp) in enumerate(capas):
        base = E.H * yf
        c.move_to(0, E.H)
        pts = []
        x = -40
        while x <= E.W + 80:
            h = r.uniform(60, 230) * amp * (E.H / 1920)
            pts.append((x, base - h)); x += r.uniform(90, 180) * (E.W / 1080)
        for p in pts: c.line_to(*p)
        c.line_to(E.W + 80, E.H); c.close_path(); c.set_source_rgb(*col); c.fill()
        if i == 0:  # nieve en las cumbres lejanas
            for (px, py) in pts:
                if py < base - 150 * amp * (E.H / 1920):
                    c.move_to(px - 40, py + 45); c.line_to(px, py); c.line_to(px + 40, py + 45)
                    c.close_path(); c.set_source_rgba(0.85, 0.88, 0.95, 0.55); c.fill()
        # niebla entre capas
        fy = base + 30
        for k in range(5):
            fx = ((k * E.W / 2.6 + t * (18 + i * 9)) % (E.W + 700)) - 350
            _rad(c, fx, fy, 10, 360, [(0, (0.65, 0.68, 0.78), 0.10), (1, (0.65, 0.68, 0.78), 0)]); c.paint()


def bg_cuarto_inca(c, t, sc, B):
    """muro de piedra inca con hornacinas trapezoidales y la marca roja de la mano"""
    E = cine.E
    _lin(c, 0, 0, 0, E.H, [(0, (0.16, 0.12, 0.09), 1), (1, (0.06, 0.04, 0.03), 1)]); c.paint()
    r = random.Random(5)
    bh = 110
    y = 0; row = 0
    while y < E.H:
        x = -r.uniform(0, 120)
        while x < E.W:
            w = r.uniform(150, 260)
            E.rrect(c, x + 4, y + 4, w - 8, bh - 8, 18)
            g = r.uniform(0.20, 0.30)
            c.set_source_rgb(g + 0.05, g, g - 0.04); c.fill()
            x += w
        y += bh; row += 1
    # hornacinas trapezoidales
    n = 3 if not E.HZ else 5
    for i in range(n):
        cx = E.W * (i + 0.5) / n; top = E.H * 0.30; bot = E.H * 0.30 + (420 if not E.HZ else 330)
        c.move_to(cx - 70, top); c.line_to(cx + 70, top); c.line_to(cx + 100, bot); c.line_to(cx - 100, bot)
        c.close_path(); c.set_source_rgb(0.05, 0.035, 0.03); c.fill()
    if sc.get("marca_mano", True):
        my = sc.get("y_mano", E.H * 0.25)
        k = E.ease(t / 1.2)
        c.set_source_rgba(*B["accent"], 0.9); c.set_line_width(10)
        c.move_to(40, my); c.line_to(40 + (E.W - 80) * k, my); c.stroke()
    # luz de antorcha
    fl = 0.85 + 0.15 * math.sin(t * 13) * math.sin(t * 7.3)
    _rad(c, E.W * 0.15, E.H * 0.55, 20, E.W * 0.9, [(0, (1, 0.6, 0.25), 0.22 * fl), (1, (1, 0.6, 0.25), 0)]); c.paint()


def bg_tunel(c, t, sc, B):
    """corte de tierra con un túnel apuntalado, focos y calle arriba"""
    E = cine.E
    sy = E.H * (0.22 if not E.HZ else 0.18)
    _lin(c, 0, 0, 0, sy, [(0, (0.03, 0.04, 0.08), 1), (1, (0.10, 0.08, 0.14), 1)]); c.rectangle(0, 0, E.W, sy); c.fill()
    c.rectangle(0, sy, E.W, 26); c.set_source_rgb(0.22, 0.22, 0.24); c.fill()  # asfalto
    c.set_source_rgba(1, 0.85, 0.3, 0.8); c.set_line_width(6); c.set_dash([50, 40]); c.move_to(0, sy + 13); c.line_to(E.W, sy + 13); c.stroke(); c.set_dash([])
    _lin(c, 0, sy + 26, 0, E.H, [(0, (0.36, 0.24, 0.14), 1), (1, (0.16, 0.10, 0.06), 1)]); c.rectangle(0, sy + 26, E.W, E.H); c.fill()
    r = random.Random(9)
    for i in range(160):
        c.arc(r.uniform(0, E.W), r.uniform(sy + 40, E.H), r.uniform(3, 12), 0, 6.283)
        c.set_source_rgba(0.12, 0.07, 0.04, 0.45); c.fill()
    ty = sc.get("y_tunel", E.H * (0.62 if not E.HZ else 0.58)); th = 260 if not E.HZ else 220
    c.rectangle(0, ty - th / 2, E.W, th); c.set_source_rgb(0.07, 0.05, 0.04); c.fill()
    off = (t * 60) % 240
    for k in range(-1, int(E.W / 240) + 2):
        x = k * 240 - off
        c.rectangle(x, ty - th / 2, 22, th); c.set_source_rgb(0.48, 0.32, 0.16); c.fill()
        c.rectangle(x - 10, ty - th / 2, 140, 20); c.fill()
        bx = x + 120; by = ty - th / 2 + 60
        c.move_to(bx, ty - th / 2 + 20); c.line_to(bx, by - 14); c.set_source_rgb(0.1, 0.1, 0.1); c.set_line_width(3); c.stroke()
        _rad(c, bx, by, 4, 150, [(0, (1, 0.85, 0.5), 0.45), (1, (1, 0.85, 0.5), 0)]); c.paint()
        c.arc(bx, by, 14, 0, 6.283); c.set_source_rgb(1, 0.92, 0.65); c.fill()
    # tubo de ventilación
    c.rectangle(0, ty + th / 2 - 46, E.W, 22); c.set_source_rgb(0.55, 0.58, 0.62); c.fill()


def bg_boveda(c, t, sc, B):
    """bóveda de banco: pared de acero, puerta redonda y luz fría"""
    E = cine.E
    _lin(c, 0, 0, 0, E.H, [(0, (0.10, 0.12, 0.15), 1), (1, (0.03, 0.04, 0.05), 1)]); c.paint()
    c.set_line_width(3)
    for k in range(0, int(E.W) + 1, 120):
        c.move_to(k, 0); c.line_to(k, E.H); c.set_source_rgba(1, 1, 1, 0.04); c.stroke()
    for k in range(0, int(E.H) + 1, 120):
        c.move_to(0, k); c.line_to(E.W, k); c.set_source_rgba(1, 1, 1, 0.04); c.stroke()
    px, py = sc.get("puerta", [E.W * 0.5, E.H * 0.36] if not E.HZ else [E.W * 0.86, E.H * 0.44])
    R = 300 if not E.HZ else 200
    if sc.get("sin_puerta"):
        _rad(c, E.W / 2, 0, 20, E.H * 0.9, [(0, (0.7, 0.85, 1), 0.16), (1, (0.7, 0.85, 1), 0)]); c.paint()
        c.rectangle(0, E.H * 0.80, E.W, E.H * 0.2); c.set_source_rgba(0, 0, 0, 0.35); c.fill(); return
    c.arc(px, py, R + 30, 0, 6.283); c.set_source_rgb(0.28, 0.30, 0.33); c.fill()
    c.arc(px, py, R, 0, 6.283); c.set_source_rgb(0.42, 0.45, 0.49); c.fill()
    c.arc(px, py, R * 0.78, 0, 6.283); c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(10); c.stroke()
    rot = t * 0.6
    for i in range(3):
        an = rot + i * 2.094
        c.move_to(px, py); c.line_to(px + math.cos(an) * R * 0.6, py + math.sin(an) * R * 0.6)
        c.set_source_rgb(0.75, 0.77, 0.80); c.set_line_width(22); c.stroke()
    c.arc(px, py, 50, 0, 6.283); c.set_source_rgb(0.80, 0.82, 0.85); c.fill()
    _rad(c, E.W / 2, 0, 20, E.H * 0.9, [(0, (0.7, 0.85, 1), 0.16), (1, (0.7, 0.85, 1), 0)]); c.paint()
    c.rectangle(0, E.H * 0.80, E.W, E.H * 0.2); c.set_source_rgba(0, 0, 0, 0.35); c.fill()


def bg_ciudad(c, t, sc, B):
    """ciudad de noche; con "apagon": segundo en que se apagan las ventanas"""
    E = cine.E
    _lin(c, 0, 0, 0, E.H, [(0, (0.02, 0.03, 0.08), 1), (1, (0.08, 0.06, 0.14), 1)]); c.paint()
    _draw_stars(c, t, ymax=E.H * 0.4, a=0.6)
    ap = sc.get("apagon")
    off = 0.0 if ap is None else E.clamp((t - ap) / 0.5)
    r = random.Random(21)
    gy = E.H * (0.80 if not E.HZ else 0.86)
    x = -20
    while x < E.W:
        w = r.uniform(110, 200); h = r.uniform(250, 780) * (E.H / 1920)
        c.rectangle(x, gy - h, w, h); c.set_source_rgb(0.09, 0.10, 0.15); c.fill()
        c.rectangle(x, gy - h, w, 4); c.set_source_rgba(0.5, 0.55, 0.75, 0.35); c.fill()
        for wy in range(int(gy - h + 30), int(gy - 20), 46):
            for wx in range(int(x + 16), int(x + w - 26), 36):
                if r.random() < 0.55:
                    flick = 1 if r.random() > 0.08 else (0.5 + 0.5 * math.sin(t * 6 + wx))
                    c.rectangle(wx, wy, 18, 24); c.set_source_rgba(1, 0.86, 0.48, 0.75 * flick * (1 - off)); c.fill()
        x += w + r.uniform(6, 24)
    c.rectangle(0, gy, E.W, E.H - gy); c.set_source_rgb(0.03, 0.03, 0.05); c.fill()
    if off < 1:
        _rad(c, E.W / 2, gy, 20, E.W * 0.8, [(0, (1, 0.75, 0.4), 0.16 * (1 - off)), (1, (1, 0.75, 0.4), 0)]); c.paint()


# ------------------------------------------------------------ objetos
def ob_oro(c, t, el, B, a):
    """montón de lingotes y piezas de oro con brillo"""
    E = cine.E
    n = el.get("cantidad", 6)
    filas = [3, 2, 1] if n >= 6 else [2, 1]
    bw, bh = 150, 62
    _rad(c, 0, 0, 10, 380, [(0, GOLD, 0.30 * a), (1, GOLD, 0)]); c.paint()
    for fi, cnt in enumerate(filas):
        y = 60 - fi * (bh - 6)
        for j in range(cnt):
            x = (j - (cnt - 1) / 2) * (bw + 8)
            c.move_to(x - bw / 2, y + bh / 2); c.line_to(x + bw / 2, y + bh / 2)
            c.line_to(x + bw / 2 - 24, y - bh / 2); c.line_to(x - bw / 2 + 24, y - bh / 2); c.close_path()
            _lin(c, 0, y - bh / 2, 0, y + bh / 2, [(0, (1, 0.90, 0.45), a), (1, GOLD_D, a)]); c.fill()
            c.move_to(x - bw / 2 + 24, y - bh / 2); c.line_to(x + bw / 2 - 24, y - bh / 2)
            c.set_source_rgba(1, 0.97, 0.75, a); c.set_line_width(4); c.stroke()
    for i in range(3):  # destellos
        ph = (t * 1.3 + i * 0.37) % 1.0
        sx, sy = (-120 + i * 120, -60 - (i % 2) * 40)
        s = 26 * math.sin(ph * math.pi)
        c.move_to(sx - s, sy); c.line_to(sx + s, sy); c.move_to(sx, sy - s); c.line_to(sx, sy + s)
        c.set_source_rgba(1, 1, 0.9, a * 0.9); c.set_line_width(4); c.stroke()


def ob_pergamino(c, t, el, B, a):
    """papel antiguo con ruta punteada que se dibuja y una X (derrotero)"""
    E = cine.E
    w, h = el.get("ancho", 640), el.get("alto", 460)
    c.move_to(-w / 2, -h / 2)
    for i in range(9): c.line_to(-w / 2 + w * i / 8, -h / 2 + (8 if i % 2 else 0))
    c.line_to(w / 2, h / 2)
    for i in range(9): c.line_to(w / 2 - w * i / 8, h / 2 - (8 if i % 2 else 0))
    c.close_path(); c.set_source_rgba(0.90, 0.82, 0.62, a); c.fill()
    _rad(c, 0, 0, 20, w * 0.7, [(0, (0.6, 0.45, 0.2), 0), (1, (0.45, 0.30, 0.12), 0.45 * a)]); c.paint()
    k = E.easeio(t / el.get("dur_mov", 2.5))
    pts = [(-w * 0.38, h * 0.30), (-w * 0.2, h * 0.05), (-w * 0.05, h * 0.18), (w * 0.08, -h * 0.08), (w * 0.22, -h * 0.02), (w * 0.32, -h * 0.25)]
    c.set_source_rgba(0.45, 0.12, 0.08, a); c.set_line_width(7); c.set_dash([16, 12])
    tot = len(pts) - 1; seg = k * tot
    c.move_to(*pts[0])
    for i in range(1, len(pts)):
        if i <= seg: c.line_to(*pts[i])
        else:
            f = seg - (i - 1)
            if f > 0: c.line_to(pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * f, pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * f)
            break
    c.stroke(); c.set_dash([])
    for mx, my in ((-w * 0.25, -h * 0.25), (w * 0.0, -h * 0.30), (-w * 0.1, h * 0.35)):  # montañas dibujadas
        c.move_to(mx - 40, my + 30); c.line_to(mx, my - 30); c.line_to(mx + 40, my + 30)
        c.set_source_rgba(0.35, 0.22, 0.1, a * 0.8); c.set_line_width(4); c.stroke()
    if k > 0.95:
        xx, yy = pts[-1]
        c.move_to(xx - 26, yy - 26); c.line_to(xx + 26, yy + 26); c.move_to(xx + 26, yy - 26); c.line_to(xx - 26, yy + 26)
        c.set_source_rgba(*B["accent"], a); c.set_line_width(10); c.stroke()
    if el.get("texto"):
        E.text(c, el["texto"], 0, h / 2 - 30, 40, (0.3, 0.18, 0.08), a=a)


def _wifi(c, x, y, s, col, a, tachar):
    for i, r in enumerate((90, 62, 34)):
        c.arc(x, y, r * s, math.pi * 1.25, math.pi * 1.75); c.set_source_rgba(*col, a); c.set_line_width(13 * s); c.stroke()
    c.arc(x, y - 4 * s, 9 * s, 0, 6.283); c.fill()
    if tachar:
        c.move_to(x - 70 * s, y - 100 * s); c.line_to(x + 70 * s, y + 20 * s)
        c.set_source_rgba(0.95, 0.2, 0.2, a); c.set_line_width(14 * s); c.stroke()


def ob_celular(c, t, el, B, a):
    """celular con pantalla: wifi tachado y un texto ("SIN CONEXIÓN")"""
    E = cine.E
    w, h = 330, 640
    E.rrect(c, -w / 2, -h / 2, w, h, 46); c.set_source_rgba(0.08, 0.08, 0.10, a); c.fill()
    E.rrect(c, -w / 2 + 16, -h / 2 + 40, w - 32, h - 80, 30)
    _lin(c, 0, -h / 2, 0, h / 2, [(0, (0.12, 0.16, 0.30), a), (1, (0.05, 0.06, 0.12), a)]); c.fill()
    E.rrect(c, -50, -h / 2 + 14, 100, 14, 7); c.set_source_rgba(0.2, 0.2, 0.22, a); c.fill()
    _wifi(c, 0, -40, 1.1, (0.85, 0.88, 0.95), a, el.get("tachar", True))
    if el.get("texto"):
        sz = E.fit_size(c, el["texto"], 40, w - 60, 1)
        E.text(c, el["texto"], 0, 90, sz, (1, 0.35, 0.35), a=a)
    if el.get("sub"):
        E.text(c, el["sub"], 0, 150, 28, (0.75, 0.78, 0.85), a=a)


def ob_wifi(c, t, el, B, a):
    _wifi(c, 0, 0, 1.6, _rgb(el.get("color"), (0.85, 0.88, 0.95)), a, el.get("tachar", True))


def ob_tarjeta(c, t, el, B, a):
    """tarjeta de pago; "rechazada": true la marca con una X roja"""
    E = cine.E
    w, h = 520, 320
    E.rrect(c, -w / 2, -h / 2, w, h, 30)
    _lin(c, -w / 2, -h / 2, w / 2, h / 2, [(0, (0.15, 0.35, 0.75), a), (1, (0.08, 0.12, 0.35), a)]); c.fill()
    E.rrect(c, -w / 2 + 40, -50, 80, 60, 10); c.set_source_rgba(*GOLD, a); c.fill()
    E.text(c, "•••• •••• •••• 2026", 0, 80, 38, (0.92, 0.94, 1), a=a)
    if el.get("rechazada", True) and t > 0.6:
        k = E.ease((t - 0.6) / 0.3)
        c.move_to(-130 * k, -130 * k); c.line_to(130 * k, 130 * k); c.move_to(130 * k, -130 * k); c.line_to(-130 * k, 130 * k)
        c.set_source_rgba(0.95, 0.15, 0.15, a); c.set_line_width(26); c.stroke()


def ob_billetes(c, t, el, B, a):
    """fajos de billetes (texto del valor, p. ej. "R$50")"""
    E = cine.E
    n = el.get("fajos", 5); s = el.get("texto", "R$50")
    for i in range(n):
        x = (i % 3 - 1) * 200 + (i // 3) * 100; y = -(i // 3) * 70
        E.rrect(c, x - 90, y - 45, 180, 90, 8); c.set_source_rgba(0.80, 0.62, 0.36, a); c.fill()
        E.rrect(c, x - 90, y - 45, 180, 90, 8); c.set_source_rgba(0.45, 0.30, 0.12, a); c.set_line_width(3); c.stroke()
        c.rectangle(x - 18, y - 45, 36, 90); c.set_source_rgba(0.95, 0.93, 0.85, a); c.fill()
        E.text(c, s, x - 52, y + 12, 28, (0.35, 0.22, 0.08), a=a)


def ob_pala(c, t, el, B, a):
    sw = math.sin(t * 5) * 0.25
    c.rotate(sw)
    c.rectangle(-9, -260, 18, 300); c.set_source_rgba(0.55, 0.38, 0.20, a); c.fill()
    E = cine.E
    E.rrect(c, -50, -300, 100, 40, 14); c.fill()
    c.move_to(-70, 40); c.line_to(70, 40); c.line_to(60, 160); c.line_to(0, 200); c.line_to(-60, 160); c.close_path()
    c.set_source_rgba(0.62, 0.65, 0.70, a); c.fill()


def ob_casa(c, t, el, B, a):
    """casa con letrero (fachada de la empresa falsa)"""
    E = cine.E
    c.rectangle(-260, -120, 520, 300); c.set_source_rgba(0.85, 0.80, 0.68, a); c.fill()
    c.move_to(-300, -120); c.line_to(0, -300); c.line_to(300, -120); c.close_path(); c.set_source_rgba(0.55, 0.20, 0.14, a); c.fill()
    c.rectangle(-60, 40, 120, 140); c.set_source_rgba(0.35, 0.22, 0.12, a); c.fill()
    for wx in (-190, 120):
        c.rectangle(wx, -40, 70, 70); c.set_source_rgba(1, 0.85, 0.45, a * (0.7 + 0.3 * math.sin(t * 3))); c.fill()
    if el.get("texto"):
        s = el["texto"]; sz = E.fit_size(c, s, 40, 560, 1); tw = E.width(c, s, sz) + 50
        E.rrect(c, -tw / 2, -100, tw, sz + 30, 10); c.set_source_rgba(0.15, 0.55, 0.25, a); c.fill()
        E.text(c, s, 0, -100 + sz * 0.8 + 12, sz, (1, 1, 1), a=a)


def ob_sello(c, t, el, B, a):
    """sello de goma ("CASO ABIERTO", "LEYENDA", "COMPROBADO")"""
    E = cine.E
    s = el.get("texto", "CASO ABIERTO"); sz = el.get("tamano", 92)
    w = E.width(c, s, sz) + 80; h = sz + 70
    colr = _rgb(el.get("color"), B["accent"])
    c.rotate(-0.12)
    E.rrect(c, -w / 2, -h / 2, w, h, 16); c.set_source_rgba(*colr, a); c.set_line_width(12); c.stroke()
    E.rrect(c, -w / 2 + 18, -h / 2 + 18, w - 36, h - 36, 10); c.set_line_width(4); c.stroke()
    E.text(c, s, 0, sz * 0.36, sz, colr, a=a)


def ob_cable(c, t, el, B, a):
    """cable submarino con pulsos de luz que viajan"""
    lw = el.get("largo", 900)
    c.move_to(-lw / 2, 0)
    for x in range(int(-lw / 2), int(lw / 2) + 1, 30): c.line_to(x, 18 * math.sin(x / 90))
    c.set_source_rgba(0.15, 0.17, 0.2, a); c.set_line_width(22); c.stroke_preserve()
    c.set_source_rgba(0.45, 0.5, 0.58, a); c.set_line_width(6); c.stroke()
    for i in range(4):
        x = -lw / 2 + ((t * 320 + i * lw / 4) % lw)
        cine._rad(c, x, 18 * math.sin(x / 90), 2, 40, [(0, (0.5, 0.9, 1), a), (1, (0.5, 0.9, 1), 0)]); c.paint()



# ------------------------------------------------------------ nuevos del 2026-12-21
def _pasillo(c, x0, y0, w, h, t, parp=True):
    """pasillo de oficina vacío en perspectiva: paredes amarillas, alfombra y tubos fluorescentes"""
    vx, vy = x0 + w * 0.5, y0 + h * 0.48
    fw, fh = w * 0.16, h * 0.20
    fx0, fy0, fx1, fy1 = vx - fw / 2, vy - fh / 2, vx + fw / 2, vy + fh / 2
    # techo
    c.move_to(x0, y0); c.line_to(x0 + w, y0); c.line_to(fx1, fy0); c.line_to(fx0, fy0); c.close_path()
    c.set_source_rgb(0.80, 0.76, 0.52); c.fill()
    # paredes
    for (a0, a1, b1, b0, col) in (((x0, y0), (fx0, fy0), (fx0, fy1), (x0, y0 + h), (0.78, 0.70, 0.36)),
                                  ((x0 + w, y0), (fx1, fy0), (fx1, fy1), (x0 + w, y0 + h), (0.72, 0.64, 0.32))):
        c.move_to(*a0); c.line_to(*a1); c.line_to(*b1); c.line_to(*b0); c.close_path(); c.set_source_rgb(*col); c.fill()
    # fondo
    c.rectangle(fx0, fy0, fw, fh); c.set_source_rgb(0.86, 0.80, 0.50); c.fill()
    c.rectangle(vx - fw * 0.18, fy0 + fh * 0.2, fw * 0.36, fh * 0.8); c.set_source_rgb(0.62, 0.55, 0.30); c.fill()  # vano
    # alfombra
    c.move_to(x0, y0 + h); c.line_to(x0 + w, y0 + h); c.line_to(fx1, fy1); c.line_to(fx0, fy1); c.close_path()
    c.set_source_rgb(0.62, 0.55, 0.34); c.fill()
    # rayas del papel tapiz
    c.set_line_width(2)
    for k in range(1, 14):
        f = k / 14.0
        for (ax, ay, bx, by) in ((x0, y0, fx0, fy0), (x0 + w, y0, fx1, fy0)):
            px = ax + (bx - ax) * f
            top = ay + (by - ay) * f; bot = (y0 + h) + (fy1 - (y0 + h)) * f
            c.move_to(px, top); c.line_to(px, bot); c.set_source_rgba(0.55, 0.48, 0.20, 0.35); c.stroke()
    # tubos fluorescentes en el techo
    for k in range(4):
        f = 0.12 + k * 0.2
        cy = y0 + (fy0 - y0) * f; cw = (w - (w - fw) * f) * 0.22; ch = 18 * (1 - f) + 5
        on = 1.0
        if parp and k == 1: on = 0.55 + 0.45 * (1 if math.sin(t * 23) > -0.7 else 0)
        _rad(c, vx, cy, 4, cw * 1.6, [(0, (1, 1, 0.85), 0.35 * on), (1, (1, 1, 0.85), 0)]); c.paint()
        cine.E.rrect(c, vx - cw / 2, cy - ch / 2, cw, ch, 4); c.set_source_rgba(1, 1, 0.92, 0.95 * on); c.fill()
    # mancha de humedad
    _rad(c, x0 + w * 0.82, y0 + h * 0.7, 10, w * 0.12, [(0, (0.35, 0.30, 0.12), 0.35), (1, (0.35, 0.30, 0.12), 0)]); c.paint()


def bg_pasillo_amarillo(c, t, sc, B):
    """los 'Backrooms': pasillo amarillo infinito con luz que zumba (parpadeo leve)"""
    E = cine.E
    _pasillo(c, 0, 0, E.W, E.H, t, parp=sc.get("parpadeo", True))
    # zumbido: leve vibración de brillo
    c.rectangle(0, 0, E.W, E.H); c.set_source_rgba(1, 1, 0.7, 0.03 + 0.02 * math.sin(t * 40)); c.fill()


def ob_foto(c, t, el, B, a):
    """foto instantánea del pasillo amarillo con pie de foto (texto)"""
    E = cine.E
    w, h = el.get("ancho", 560), el.get("alto", 460)
    c.rotate(math.radians(el.get("inclinar", -4)))
    E.rrect(c, -w / 2 - 6, -h / 2 - 6, w + 12, h + 92, 10); c.set_source_rgba(0, 0, 0, 0.35 * a); c.fill()
    c.rectangle(-w / 2, -h / 2, w, h + 80); c.set_source_rgba(0.96, 0.95, 0.90, a); c.fill()
    c.save(); c.rectangle(-w / 2 + 22, -h / 2 + 22, w - 44, h - 44); c.clip()
    c.push_group(); _pasillo(c, -w / 2 + 22, -h / 2 + 22, w - 44, h - 44, t, parp=False); c.pop_group_to_source(); c.paint_with_alpha(a)
    c.restore()
    if el.get("texto"):
        sz = E.fit_size(c, el["texto"], 34, w - 40, 1)
        E.text(c, el["texto"], 0, h / 2 + 46, sz, (0.2, 0.2, 0.22), a=a)


def ob_monitor(c, t, el, B, a):
    """monitor viejo con un post de foro: 'titulo' (cabecera) y 'texto' (línea que se escribe)"""
    E = cine.E
    w, h = el.get("ancho", 760), el.get("alto", 560)
    E.rrect(c, -w / 2, -h / 2, w, h, 30); c.set_source_rgba(0.78, 0.76, 0.70, a); c.fill()
    E.rrect(c, -w / 2 + 34, -h / 2 + 34, w - 68, h - 110, 16); c.set_source_rgba(0.94, 0.90, 0.86, a); c.fill()
    c.rectangle(-60, h / 2, 120, 60); c.set_source_rgba(0.6, 0.58, 0.54, a); c.fill()
    E.rrect(c, -180, h / 2 + 50, 360, 30, 10); c.fill()
    top = -h / 2 + 34
    c.rectangle(-w / 2 + 34, top, w - 68, 64); c.set_source_rgba(0.50, 0.12, 0.10, a); c.fill()
    if el.get("titulo"):
        sz = E.fit_size(c, el["titulo"], 36, w - 110, 1)
        E.text(c, el["titulo"], 0, top + 45, sz, (1, 1, 1), a=a)
    s = el.get("texto", "")
    n = int(len(s) * E.clamp(t / el.get("dur_mov", 2.0)))
    lines = E.wrap(c, s[:n] + ("|" if int(t * 3) % 2 == 0 else ""), 38, w - 120) if s else []
    for i, ln in enumerate(lines[:5]):
        E.text(c, ln, -w / 2 + 64, top + 130 + i * 52, 38, (0.12, 0.2, 0.5), align="l", a=a)


def ob_chincheta(c, t, el, B, a):
    """marcador de mapa (gota roja) que cae con el nombre del lugar debajo"""
    E = cine.E
    s = el.get("tamano", 1.0)
    c.save(); c.scale(s, s)
    c.move_to(0, 0); c.curve_to(-70, -90, -80, -160, 0, -190); c.curve_to(80, -160, 70, -90, 0, 0)
    c.set_source_rgba(*B["accent"], a); c.fill()
    c.arc(0, -135, 28, 0, 6.283); c.set_source_rgba(1, 1, 1, a); c.fill()
    c.restore()
    k = E.ease((t - 0.3) / 0.6)
    c.save(); c.scale(1 + 1.5 * k, 0.35 + 0.5 * k); c.arc(0, 0, 40, 0, 6.283); c.set_source_rgba(*B["accent"], a * 0.35 * (1 - k)); c.set_line_width(6); c.stroke(); c.restore()
    if el.get("texto"):
        E.text(c, el["texto"], 0, 80, el.get("tamano_texto", 52), (1, 1, 1), a=a)


cine.ESCENARIOS.update(montanas=bg_montanas, cuarto_inca=bg_cuarto_inca, tunel=bg_tunel, boveda=bg_boveda, ciudad=bg_ciudad,
                       pasillo_amarillo=bg_pasillo_amarillo)
cine.OBJETOS.update(oro=ob_oro, pergamino=ob_pergamino, celular=ob_celular, wifi=ob_wifi, tarjeta=ob_tarjeta,
                    billetes=ob_billetes, pala=ob_pala, casa=ob_casa, sello=ob_sello, cable=ob_cable,
                    foto=ob_foto, monitor=ob_monitor, chincheta=ob_chincheta)


def draw(c, t, d, sc, B, E):
    cine.sc_cine(c, t, d, sc, B)


# ------------------------------------------------------------ nuevos del 2026-12-22
def _copos(c, t, n=110, a=0.8):
    E = cine.E
    r = random.Random(31)
    for i in range(n):
        v = r.uniform(60, 190); x0 = r.uniform(0, E.W); y0 = r.uniform(0, E.H); s = r.uniform(2, 6)
        x = (x0 + 40 * math.sin(t * 0.9 + i) + t * 30) % E.W; y = (y0 + v * t) % E.H
        c.arc(x, y, s, 0, 6.283); c.set_source_rgba(1, 1, 1, a * r.uniform(0.4, 1)); c.fill()


def _cordillera(c, capas, seed):
    """capas: (fracción de altura, color de roca, amplitud, nieve 0-1)"""
    E = cine.E
    r = random.Random(seed); k = E.H / 1920 if not E.HZ else E.H / 1200
    for yf, col, amp, nv in capas:
        base = E.H * yf; pts = []; x = -120
        while x <= E.W + 200:
            pts.append((x, base - r.uniform(120, 420) * amp * k)); x += r.uniform(110, 170)
            pts.append((x, base - r.uniform(20, 90) * amp * k)); x += r.uniform(80, 140)
        c.move_to(-120, E.H)
        for p in pts: c.line_to(*p)
        c.line_to(E.W + 200, E.H); c.close_path(); c.set_source_rgb(*col); c.fill()
        for i in range(0, len(pts), 2):
            px, py = pts[i]; h = base - py
            if nv:
                w = h * 0.30
                c.move_to(px, py); c.line_to(px + w, py + h * 0.48); c.line_to(px + w * 0.35, py + h * 0.36)
                c.line_to(px, py + h * 0.55); c.line_to(px - w * 0.4, py + h * 0.34); c.line_to(px - w, py + h * 0.46)
                c.close_path(); c.set_source_rgba(0.93, 0.96, 1, nv); c.fill()


def bg_nieve(c, t, sc, B):
    """cordillera nevada con ventisca y suelo blanco"""
    E = cine.E
    _lin(c, 0, 0, 0, E.H, [(0, (0.10, 0.17, 0.30), 1), (0.6, (0.42, 0.53, 0.68), 1), (1, (0.7, 0.78, 0.88), 1)]); c.paint()
    _cordillera(c, [(0.56, (0.32, 0.40, 0.54), 1.5, 0.75), (0.68, (0.20, 0.27, 0.39), 1.25, 0.9)], 4)
    y = E.H * 0.70
    c.move_to(0, E.H); c.line_to(0, y)
    for x in range(0, E.W + 41, 40): c.line_to(x, y + 26 * math.sin(x / 210) + 12 * math.sin(x / 77))
    c.line_to(E.W, E.H); c.close_path()
    _lin(c, 0, y, 0, E.H, [(0, (0.86, 0.91, 0.97), 1), (1, (0.50, 0.60, 0.74), 1)]); c.fill()
    _copos(c, t)
    c.rectangle(0, 0, E.W, E.H * 0.26); _lin(c, 0, 0, 0, E.H * 0.26, [(0, (0, 0.02, 0.08), 0.55), (1, (0, 0.02, 0.08), 0)]); c.fill()


def bg_rio(c, t, sc, B):
    """valle verde de precordillera cruzado por un río ancho y rápido"""
    E = cine.E
    _lin(c, 0, 0, 0, E.H, [(0, (0.16, 0.20, 0.36), 1), (0.5, (0.75, 0.50, 0.38), 1)]); c.paint()
    _cordillera(c, [(0.46, (0.30, 0.30, 0.42), 1.2, 0.8)], 8)
    c.rectangle(0, E.H * 0.46, E.W, E.H); c.set_source_rgb(0.22, 0.29, 0.17); c.fill()
    y0, y1 = E.H * 0.60, E.H * 0.73
    c.rectangle(0, y1 - 6, E.W, E.H); c.set_source_rgb(0.15, 0.20, 0.12); c.fill()
    _lin(c, 0, y0, 0, y1, [(0, (0.35, 0.55, 0.65), 1), (1, (0.13, 0.30, 0.42), 1)]); c.rectangle(0, y0, E.W, y1 - y0); c.fill()
    r = random.Random(2)
    for i in range(60):
        x = (r.uniform(0, E.W) + t * r.uniform(260, 420)) % (E.W + 160) - 80; y = r.uniform(y0 + 10, y1 - 10)
        c.move_to(x, y); c.curve_to(x + 20, y - 9, x + 45, y + 9, x + r.uniform(60, 110), y)
        c.set_source_rgba(1, 1, 1, 0.5); c.set_line_width(5); c.stroke()


def _pino(c, x, y, h, col):
    for k in range(4):
        w = h * (0.13 + 0.065 * k); yy = y - h + k * h * 0.2
        c.move_to(x, yy); c.line_to(x + w, yy + h * 0.33); c.line_to(x - w, yy + h * 0.33); c.close_path()
    c.set_source_rgb(*col); c.fill()
    c.rectangle(x - h * 0.03, y - h * 0.09, h * 0.06, h * 0.1); c.fill()


def bg_bosque(c, t, sc, B):
    """bosque de pinos en la sierra, al amanecer, con neblina; "cabanas": true dibuja cabañas"""
    E = cine.E
    _lin(c, 0, 0, 0, E.H, [(0, (0.04, 0.06, 0.13), 1), (0.6, (0.30, 0.20, 0.22), 1), (1, (0.1, 0.08, 0.08), 1)]); c.paint()
    _draw_stars(c, t, ymax=E.H * 0.3, a=0.5)
    r = random.Random(14)
    for yf, col, hh in ((0.70, (0.10, 0.15, 0.17), 260), (0.83, (0.06, 0.10, 0.11), 350), (0.98, (0.025, 0.045, 0.05), 430)):
        c.rectangle(0, E.H * yf - 12, E.W, E.H); c.set_source_rgb(*col); c.fill()
        x = r.uniform(-40, 40)
        while x < E.W + 60:
            _pino(c, x, E.H * yf, hh * r.uniform(0.65, 1.1), col)
            x += r.uniform(70, 150)
        for k in range(4):
            fx = ((k * E.W / 2.5 + t * 26) % (E.W + 800)) - 400
            _rad(c, fx, E.H * yf - 60, 10, 380, [(0, (0.7, 0.7, 0.78), 0.12), (1, (0.7, 0.7, 0.78), 0)]); c.paint()
    if sc.get("cabanas"):
        for cx in (E.W * 0.28, E.W * 0.72):
            cy = E.H * 0.85
            c.rectangle(cx - 130, cy - 120, 260, 125); c.set_source_rgb(0.36, 0.23, 0.14); c.fill()
            c.move_to(cx - 170, cy - 112); c.line_to(cx, cy - 235); c.line_to(cx + 170, cy - 112); c.close_path(); c.set_source_rgb(0.20, 0.11, 0.08); c.fill()
            for wx in (cx - 85, cx + 30):
                _rad(c, wx + 27, cy - 60, 5, 110, [(0, (1, 0.8, 0.4), 0.3), (1, (1, 0.8, 0.4), 0)]); c.paint()
                c.rectangle(wx, cy - 85, 55, 48); c.set_source_rgba(1, 0.8, 0.4, 0.85 + 0.1 * math.sin(t * 4)); c.fill()


def bg_carretera(c, t, sc, B):
    """carretera vacía de noche; "bloqueo": true pone barreras con luces y humo lejano"""
    E = cine.E
    hy = E.H * 0.46
    _lin(c, 0, 0, 0, hy, [(0, (0.03, 0.03, 0.07), 1), (1, (0.30, 0.13, 0.10), 1)]); c.rectangle(0, 0, E.W, hy); c.fill()
    _draw_stars(c, t, ymax=hy * 0.6, a=0.5)
    if sc.get("bloqueo"):
        for k in range(3):
            for j in range(9):
                f = (j / 9 + t * 0.06) % 1
                x = E.W * (0.2 + 0.3 * k) + 50 * math.sin(f * 5 + k) + f * 90
                _rad(c, x, hy - f * hy * 0.85, 5, 50 + f * 130, [(0, (0.13, 0.12, 0.13), 0.6 * (1 - f)), (1, (0.13, 0.12, 0.13), 0)]); c.paint()
    _lin(c, 0, hy, 0, E.H, [(0, (0.10, 0.08, 0.08), 1), (1, (0.04, 0.04, 0.04), 1)]); c.rectangle(0, hy, E.W, E.H); c.fill()
    c.move_to(E.W * 0.47, hy); c.line_to(E.W * 0.53, hy); c.line_to(E.W * 0.95, E.H); c.line_to(E.W * 0.05, E.H); c.close_path(); c.set_source_rgb(0.15, 0.15, 0.17); c.fill()
    for k in range(7):
        f0 = ((k / 7 + (0 if sc.get("bloqueo") else t * 0.22)) % 1) ** 2; f1 = min(1, f0 + 0.03 + f0 * 0.12)
        ya, yb = hy + f0 * (E.H - hy), hy + f1 * (E.H - hy); wa, wb = 2 + 14 * f0, 2 + 14 * f1
        c.move_to(E.W / 2 - wa, ya); c.line_to(E.W / 2 + wa, ya); c.line_to(E.W / 2 + wb, yb); c.line_to(E.W / 2 - wb, yb); c.close_path()
        c.set_source_rgba(0.95, 0.8, 0.3, 0.85); c.fill()
    if sc.get("bloqueo"):
        by = E.H * 0.72; bw = E.W * 0.62; bx = E.W / 2 - bw / 2
        for lx in (bx + 60, bx + bw - 80): c.rectangle(lx, by, 20, 130); c.set_source_rgb(0.3, 0.3, 0.32); c.fill()
        c.save(); c.rectangle(bx, by, bw, 60); c.clip(); c.set_source_rgb(0.93, 0.93, 0.9); c.paint()
        for k in range(-1, int(bw / 90) + 2):
            x = bx + k * 90; c.move_to(x, by + 60); c.line_to(x + 45, by + 60); c.line_to(x + 90, by); c.line_to(x + 45, by); c.close_path(); c.set_source_rgb(*B["accent"]); c.fill()
        c.restore()
        for i, lx in enumerate((bx + 70, bx + bw - 70)):
            on = 1 if (t * 1.6 + i * 0.5) % 1 < 0.5 else 0.2
            _rad(c, lx, by - 22, 4, 120, [(0, (1, 0.6, 0.1), 0.7 * on), (1, (1, 0.6, 0.1), 0)]); c.paint()
            c.arc(lx, by - 22, 20, 0, 6.283); c.set_source_rgba(1, 0.65, 0.15, 0.4 + 0.6 * on); c.fill()


def bg_casa_nevada(c, t, sc, B):
    """casa de ladrillo de noche, con nieve; una sola ventana encendida"""
    E = cine.E
    _lin(c, 0, 0, 0, E.H, [(0, (0.02, 0.03, 0.09), 1), (1, (0.11, 0.13, 0.26), 1)]); c.paint()
    _draw_stars(c, t, ymax=E.H * 0.35, a=0.5)
    gy = E.H * 0.80; s = 1.0 if not E.HZ else 0.85
    c.save(); c.translate(E.W / 2, gy); c.scale(s, s)
    c.rectangle(-400, -430, 800, 440); c.set_source_rgb(0.23, 0.12, 0.11); c.fill()
    for k in range(18): c.rectangle(-400, -430 + k * 25, 800, 2); c.set_source_rgba(0, 0, 0, 0.25); c.fill()
    for x0, x1, top in ((-450, 90, -760), (0, 450, -680)):
        m = (x0 + x1) / 2
        c.move_to(x0 + 40, -430); c.line_to(m, top + 40); c.line_to(x1 - 40, -430); c.close_path(); c.set_source_rgb(0.20, 0.10, 0.10); c.fill()
        c.move_to(x0, -415); c.line_to(m, top); c.line_to(x1, -415); c.set_source_rgb(0.88, 0.92, 1); c.set_line_width(34); c.set_line_join(1); c.stroke()
    for i, (wx, wy) in enumerate(((-300, -350), (-130, -350), (110, -350), (270, -350), (-300, -170), (270, -170), (110, -170))):
        lit = i == sc.get("ventana", 1)
        c.rectangle(wx - 45, wy, 90, 110); c.set_source_rgb(*((1, 0.82, 0.42) if lit else (0.06, 0.07, 0.13))); c.fill()
        c.rectangle(wx - 45, wy, 90, 110); c.move_to(wx, wy); c.line_to(wx, wy + 110); c.move_to(wx - 45, wy + 55); c.line_to(wx + 45, wy + 55)
        c.set_source_rgb(0.75, 0.75, 0.78); c.set_line_width(6); c.stroke()
        if lit: _rad(c, wx, wy + 55, 20, 260, [(0, (1, 0.8, 0.4), 0.35 + 0.05 * math.sin(t * 5)), (1, (1, 0.8, 0.4), 0)]); c.paint()
    c.rectangle(-110, -190, 100, 200); c.set_source_rgb(0.32, 0.20, 0.13); c.fill()
    c.arc(-30, -90, 7, 0, 6.283); c.set_source_rgb(0.9, 0.75, 0.3); c.fill()
    c.restore()
    c.move_to(0, E.H); c.line_to(0, gy)
    for x in range(0, E.W + 41, 40): c.line_to(x, gy + 14 * math.sin(x / 130))
    c.line_to(E.W, E.H); c.close_path(); _lin(c, 0, gy, 0, E.H, [(0, (0.78, 0.84, 0.95), 1), (1, (0.35, 0.42, 0.60), 1)]); c.fill()
    _copos(c, t, 80, 0.7)


def bg_archivo(c, t, sc, B):
    """archivo policial / laboratorio en penumbra: estantes con cajas y una lámpara que oscila"""
    E = cine.E
    _lin(c, 0, 0, 0, E.H, [(0, (0.06, 0.08, 0.11), 1), (1, (0.03, 0.03, 0.05), 1)]); c.paint()
    r = random.Random(6); rh = 250
    for ry in range(0, E.H + rh, rh):
        x = 10
        while x < E.W:
            w = r.uniform(110, 170); h = r.uniform(130, 190); g = r.uniform(0.11, 0.19)
            c.rectangle(x, ry + rh - 20 - h, w, h); c.set_source_rgb(g + 0.05, g + 0.02, g * 0.85); c.fill()
            c.rectangle(x + w * 0.2, ry + rh - 20 - h * 0.65, w * 0.6, 34); c.set_source_rgba(0.8, 0.78, 0.7, 0.35); c.fill()
            x += w + r.uniform(6, 26)
        c.rectangle(0, ry + rh - 20, E.W, 20); c.set_source_rgb(0.18, 0.20, 0.23); c.fill()
    lx = E.W / 2 + 70 * math.sin(t * 1.1)
    _rad(c, lx, E.H * 0.42, 40, max(E.W, E.H) * 0.55, [(0, (1, 0.88, 0.62), 0.28), (1, (1, 0.88, 0.62), 0)]); c.paint()


def ob_fuselaje(c, t, el, B, a):
    """fuselaje blanco sin alas, medio enterrado en la nieve"""
    E = cine.E
    c.save(); c.rotate(-0.06)
    E.rrect(c, -330, -95, 640, 190, 90); c.set_source_rgba(0.90, 0.91, 0.93, a); c.fill()
    c.rectangle(-330, 10, 620, 16); c.set_source_rgba(0.25, 0.35, 0.55, a); c.fill()
    for i in range(8): E.rrect(c, -210 + i * 58, -45, 30, 36, 12); c.set_source_rgba(0.10, 0.13, 0.2, a); c.fill()
    c.move_to(-335, -80); c.line_to(-285, -100); c.line_to(-300, -40); c.line_to(-270, 0); c.line_to(-300, 50); c.line_to(-335, 95); c.close_path()
    c.set_source_rgba(0.08, 0.08, 0.1, a); c.fill(); c.restore()
    c.move_to(-460, 130); c.curve_to(-260, 20, -120, 95, 40, 55); c.curve_to(200, 25, 330, 60, 470, 130); c.close_path(); c.set_source_rgba(0.88, 0.93, 0.98, a); c.fill()


def _persona(c, x, t, col, a, s=1.0):
    p = math.sin(t * 5 + x) * 0.35
    c.save(); c.translate(x, 0); c.scale(s, s); c.set_line_cap(1); c.set_source_rgba(*col, a)
    c.set_line_width(20)
    for q in (p, -p): c.move_to(0, -80); c.line_to(80 * math.sin(q), 0); c.stroke()
    c.set_line_width(46); c.move_to(0, -95); c.line_to(6, -165); c.stroke()
    c.set_line_width(14); c.move_to(8, -160); c.line_to(48, -100 + 12 * p); c.stroke()
    c.move_to(50, -120); c.line_to(56, 0); c.set_line_width(6); c.stroke()
    c.arc(10, -215, 25, 0, 6.283); c.fill(); c.restore()


def ob_caminantes(c, t, el, B, a):
    """dos siluetas que avanzan con bastón"""
    _persona(c, -80, t, (0.10, 0.12, 0.2), a); _persona(c, 80, t + 0.6, (0.42, 0.12, 0.12), a)


def ob_jinete(c, t, el, B, a):
    """arriero a caballo, en silueta"""
    col = (0.10, 0.07, 0.06); c.set_source_rgba(*col, a); c.set_line_cap(1)
    c.save(); c.scale(1.5, 0.62); c.arc(0, -160, 82, 0, 6.283); c.restore(); c.fill()
    for i, x in enumerate((-90, -65, 70, 95)):
        q = 0.28 * math.sin(t * 4 + i * 1.6); c.set_line_width(20); c.move_to(x, -80); c.line_to(x + 90 * math.sin(q), 25); c.stroke()
    c.set_line_width(48); c.move_to(95, -115); c.line_to(150, -205); c.stroke()
    c.set_line_width(32); c.move_to(150, -215); c.line_to(205, -180); c.stroke()
    c.set_line_width(14); c.move_to(145, -230); c.line_to(150, -250); c.stroke()
    c.set_line_width(16); c.move_to(-115, -120); c.curve_to(-165, -100, -160, -50, -150 + 8 * math.sin(t * 3), -20); c.stroke()
    c.set_source_rgba(0.62, 0.16, 0.13, a)  # poncho
    c.move_to(-5, -290); c.line_to(55, -160); c.line_to(-60, -160); c.close_path(); c.fill()
    c.set_source_rgba(0.55, 0.38, 0.26, a); c.arc(-4, -305, 24, 0, 6.283); c.fill()
    c.set_source_rgba(*col, a); c.rectangle(-52, -326, 96, 10); c.rectangle(-26, -356, 44, 32); c.fill()


def ob_papel(c, t, el, B, a):
    """hoja escrita a mano: 'texto' se va escribiendo ('completo': true lo muestra entero)"""
    E = cine.E
    w, h = el.get("ancho", 640), el.get("alto", 460); c.rotate(math.radians(el.get("inclinar", -3)))
    c.rectangle(-w / 2 + 10, -h / 2 + 14, w, h); c.set_source_rgba(0, 0, 0, 0.35 * a); c.fill()
    c.rectangle(-w / 2, -h / 2, w, h); c.set_source_rgba(0.95, 0.92, 0.82, a); c.fill()
    c.set_line_width(2)
    for y in range(int(-h / 2) + 80, int(h / 2) - 10, 66): c.move_to(-w / 2, y); c.line_to(w / 2, y); c.set_source_rgba(0.4, 0.5, 0.7, 0.35 * a); c.stroke()
    s = el.get("texto", ""); sz = el.get("tamano", 50)
    n = len(s) if el.get("completo") else int(len(s) * E.clamp((t - 0.3) / el.get("dur_mov", 2.6)))
    acc = 0
    for i, ln in enumerate(E.wrap(c, s, sz, w - 90) if s else []):
        E.text(c, ln[:max(0, n - acc)], -w / 2 + 45, -h / 2 + 70 + i * 66, sz, (0.12, 0.14, 0.32), align="l", a=a); acc += len(ln) + 1


def ob_tubo_adn(c, t, el, B, a):
    """tubo de laboratorio con doble hélice que gira"""
    E = cine.E
    E.rrect(c, -95, -300, 190, 600, 92); c.set_source_rgba(0.55, 0.8, 0.95, 0.16 * a); c.fill_preserve()
    c.set_source_rgba(0.85, 0.95, 1, 0.8 * a); c.set_line_width(7); c.stroke()
    E.rrect(c, -115, -335, 230, 75, 18); c.set_source_rgba(*B["accent"], a); c.fill()
    for i in range(20):
        y = -220 + i * 23; q = t * 2 + i * 0.42; x = 58 * math.sin(q)
        c.move_to(-x, y); c.line_to(x, y); c.set_source_rgba(0.8, 0.9, 1, 0.45 * a); c.set_line_width(5); c.stroke()
        c.arc(x, y, 11, 0, 6.283); c.set_source_rgba(0.35, 0.8, 1, a); c.fill()
        c.arc(-x, y, 11, 0, 6.283); c.set_source_rgba(1, 0.8, 0.3, a); c.fill()


def ob_helicoptero(c, t, el, B, a):
    """helicóptero de lado con rotor girando; "faro": true enciende la luz de búsqueda"""
    col = _rgb(el.get("color"), (0.30, 0.36, 0.30))
    if el.get("faro"):
        q = 0.25 * math.sin(t * 1.2); c.save(); c.translate(90, 70); c.rotate(q)
        c.move_to(0, 0); c.line_to(-130, 520); c.line_to(130, 520); c.close_path(); _lin(c, 0, 0, 0, 520, [(0, (1, 1, 0.8), 0.5 * a), (1, (1, 1, 0.8), 0)]); c.fill(); c.restore()
    c.set_source_rgba(*col, a)
    c.move_to(-60, -45); c.line_to(-360, -40); c.line_to(-360, -20); c.line_to(-60, 35); c.close_path(); c.fill()
    c.move_to(-340, -30); c.line_to(-395, -115); c.line_to(-360, -115); c.line_to(-310, -30); c.close_path(); c.fill()
    c.save(); c.scale(1.7, 0.85); c.arc(40, 0, 88, 0, 6.283); c.restore(); c.fill()
    c.move_to(110, -60); c.curve_to(190, -55, 215, -5, 210, 5); c.line_to(115, 5); c.close_path(); c.set_source_rgba(0.55, 0.75, 0.85, a); c.fill()
    for x in (-30, 40): c.rectangle(x, -45, 48, 42); c.set_source_rgba(0.12, 0.15, 0.18, a); c.fill()
    c.set_source_rgba(0.12, 0.12, 0.13, a); c.set_line_width(9)
    c.move_to(-60, 110); c.line_to(190, 110); c.move_to(0, 70); c.line_to(-10, 110); c.move_to(120, 70); c.line_to(130, 110); c.stroke()
    c.rectangle(60, -115, 14, 45); c.fill()
    w = 330 * abs(math.cos(t * 17)) + 30
    c.save(); c.translate(67, -118); c.scale(1, 0.05); c.arc(0, 0, 340, 0, 6.283); c.restore(); c.set_source_rgba(0.7, 0.7, 0.75, 0.18 * a); c.fill()
    c.move_to(67 - w, -118); c.line_to(67 + w, -118); c.set_source_rgba(0.12, 0.12, 0.13, a); c.set_line_width(9); c.stroke()
    c.arc(-377, -80, 42, 0, 6.283); c.set_source_rgba(0.7, 0.7, 0.75, 0.3 * a); c.fill()


def ob_recompensa(c, t, el, B, a):
    """ficha de búsqueda con silueta anónima: 'titulo' arriba, 'texto' (monto) abajo"""
    E = cine.E
    w, h = 430, 590; c.rotate(math.radians(el.get("inclinar", -3)))
    c.rectangle(-w / 2 + 10, -h / 2 + 12, w, h); c.set_source_rgba(0, 0, 0, 0.4 * a); c.fill()
    c.rectangle(-w / 2, -h / 2, w, h); c.set_source_rgba(0.92, 0.88, 0.78, a); c.fill()
    s = el.get("titulo", "SE BUSCA"); E.text(c, s, 0, -h / 2 + 75, E.fit_size(c, s, 66, w - 50, 1), B["accent"], a=a)
    c.save(); c.rectangle(-140, -190, 280, 300); c.set_source_rgba(0.62, 0.60, 0.55, a); c.fill_preserve(); c.clip()
    c.set_source_rgba(0.13, 0.12, 0.13, a); c.arc(0, -70, 66, 0, 6.283); c.fill(); c.save(); c.translate(0, 130); c.scale(1.25, 1); c.arc(0, 0, 105, 0, 6.283); c.restore(); c.fill(); c.restore()
    s = el.get("texto", "15 M USD"); E.text(c, s, 0, h / 2 - 90, E.fit_size(c, s, 76, w - 50, 1), (0.1, 0.09, 0.09), a=a)
    if el.get("sub"): E.text(c, el["sub"], 0, h / 2 - 38, E.fit_size(c, el["sub"], 32, w - 50, 1), (0.3, 0.27, 0.25), a=a)


def ob_vela(c, t, el, B, a):
    """velas encendidas en memoria de las víctimas ('cantidad')"""
    E = cine.E
    n = el.get("cantidad", 5)
    for i in range(n):
        x = (i - (n - 1) / 2) * 120; h = 150 + 40 * ((i * 7) % 3)
        E.rrect(c, x - 28, 100 - h, 56, h, 8); c.set_source_rgba(0.93, 0.90, 0.82, a); c.fill()
        fl = 1 + 0.12 * math.sin(t * 9 + i * 2); y = 100 - h - 12
        _rad(c, x, y - 25, 3, 130, [(0, (1, 0.7, 0.3), 0.5 * a), (1, (1, 0.7, 0.3), 0)]); c.paint()
        c.move_to(x, y - 70 * fl); c.curve_to(x + 24, y - 25, x + 18, y + 4, x, y + 6); c.curve_to(x - 18, y + 4, x - 24, y - 25, x, y - 70 * fl); c.set_source_rgba(1, 0.82, 0.38, a); c.fill()


def ob_radio(c, t, el, B, a):
    """radio portátil de los 70"""
    E = cine.E
    c.move_to(150, -130); c.line_to(230, -330); c.set_source_rgba(0.75, 0.77, 0.8, a); c.set_line_width(8); c.stroke()
    E.rrect(c, -230, -130, 460, 270, 26); c.set_source_rgba(0.42, 0.20, 0.13, a); c.fill()
    c.arc(-110, 5, 88, 0, 6.283); c.set_source_rgba(0.12, 0.10, 0.1, a); c.fill()
    for k in range(4): c.arc(-110, 5, 20 + k * 19 + 3 * math.sin(t * 14), 0, 6.283); c.set_source_rgba(0.6, 0.55, 0.5, 0.7 * a); c.set_line_width(4); c.stroke()
    E.rrect(c, 10, -90, 190, 70, 8); c.set_source_rgba(1, 0.85, 0.5, a); c.fill()
    nx = 105 + 70 * math.sin(t * 0.9); c.rectangle(nx, -90, 5, 70); c.set_source_rgba(0.8, 0.1, 0.1, a); c.fill()
    for x in (55, 155): c.arc(x, 60, 34, 0, 6.283); c.set_source_rgba(0.85, 0.8, 0.7, a); c.fill()


def ob_barrotes(c, t, el, B, a):
    """barrotes de celda que bajan delante de una silueta"""
    E = cine.E
    c.rectangle(-240, -300, 480, 600); c.set_source_rgba(0.07, 0.08, 0.10, a); c.fill()
    c.save(); c.rectangle(-240, -300, 480, 600); c.clip()
    c.set_source_rgba(0.30, 0.31, 0.35, a); c.arc(0, -40, 78, 0, 6.283); c.fill(); c.arc(0, 220, 150, 0, 6.283); c.fill()
    k = E.ease(t / 0.8)
    for i in range(7): E.rrect(c, -222 + i * 70, -300 - 620 * (1 - k), 24, 620, 6); c.set_source_rgba(0.60, 0.63, 0.68, a); c.fill()
    c.restore()
    c.rectangle(-240, -300, 480, 600); c.set_source_rgba(0.45, 0.47, 0.52, a); c.set_line_width(16); c.stroke()


cine.ESCENARIOS.update(nieve=bg_nieve, rio=bg_rio, bosque=bg_bosque, carretera=bg_carretera, casa_nevada=bg_casa_nevada, archivo=bg_archivo)
cine.OBJETOS.update(fuselaje=ob_fuselaje, caminantes=ob_caminantes, jinete=ob_jinete, papel=ob_papel, tubo_adn=ob_tubo_adn,
                    helicoptero=ob_helicoptero, recompensa=ob_recompensa, vela=ob_vela, radio=ob_radio, barrotes=ob_barrotes)
