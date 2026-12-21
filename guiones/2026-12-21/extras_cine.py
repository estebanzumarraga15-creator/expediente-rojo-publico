"""Extras del estilo cine para los guiones del 2026-12-21 (Llanganates parte 2, The Backrooms).
Base: guiones/2026-12-20/extras_cine.py + escenario pasillo_amarillo y objetos foto, monitor, chincheta.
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
