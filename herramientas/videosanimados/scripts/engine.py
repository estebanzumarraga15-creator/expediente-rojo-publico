"""Motor de dibujo para videos animados con pycairo: verticales 1080x1920 (Shorts y largos)
y horizontales 1920x1080 ("formato": "horizontal", videos largos de YouTube y Facebook).

Cada escena se describe en el guion JSON (ver references/escenas.md) y se dibuja
aquí en función del tiempo local t (segundos) y su duración d.
"""
import cairo, math, random, subprocess, os, importlib.util

W, H, FPS = 1080, 1920, 30
HZ = False  # True cuando el guion es horizontal (1920x1080)

def es_horizontal(spec):
    return spec.get("formato") == "horizontal" or spec.get("orientacion") == "horizontal"

def set_formato(spec):
    """ajusta el lienzo según el guion; se llama antes de dibujar cada cuadro"""
    global W, H, HZ
    HZ = es_horizontal(spec)
    W, H = (1920, 1080) if HZ else (1080, 1920)

# ---------------------------------------------------------------- marcas
BRANDS = {
    "expediente_rojo": dict(
        bg=(0.045, 0.040, 0.050), accent=(0.886, 0.149, 0.180), accent2=(1.0, 0.78, 0.18),
        tag="EXPEDIENTE ROJO", cta1="Sígueme en", cta2=[("EXPEDIENTE ", (1, 1, 1)), ("ROJO", None)],
        music="misterio", grid=True, glow=0.30),
    "general": dict(
        bg=(0.050, 0.060, 0.085), accent=(0.18, 0.55, 1.0), accent2=(1.0, 0.78, 0.18),
        tag="¿SABÍAS QUE…?", cta1="Sígueme para más", cta2=[("datos como ", (1, 1, 1)), ("este", None)],
        music="general", grid=True, glow=0.26),
}

WHITE = (1, 1, 1)
GREY = (0.64, 0.65, 0.70)
DARK = (0.12, 0.12, 0.16)
CARD = (0.11, 0.11, 0.15)
GREEN = (0.20, 0.80, 0.45)
YELLOW = (1.0, 0.78, 0.18)
RED = (0.886, 0.149, 0.180)
BLUE = (0.30, 0.65, 1.0)
NAMED = dict(blanco=WHITE, gris=GREY, verde=GREEN, amarillo=YELLOW, rojo=RED, azul=BLUE)

def _pick_font():
    try:
        out = subprocess.run(["fc-list", ":family"], capture_output=True, text=True).stdout
        for f in ("Poppins", "Montserrat", "Inter", "DejaVu Sans"):
            if f in out:
                return f
    except Exception:
        pass
    return "Sans"
FONT = _pick_font()

def col(name, B=None):
    if name is None: return WHITE
    if isinstance(name, (list, tuple)): return tuple(name)
    if name in ("acento", "accent") and B: return B["accent"]
    if name in ("acento2",) and B: return B["accent2"]
    if isinstance(name, str) and name.startswith("#"):
        h = name.lstrip("#"); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return NAMED.get(name, WHITE)

# ---------------------------------------------------------------- utilidades
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def easeio(x): x = clamp(x); return x * x * (3 - 2 * x)
def back(x):
    x = clamp(x); c = 1.7
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def mix(a, b, t): return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))

def rrect(c, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    c.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    c.close_path()

def font(c, size, bold=True):
    c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL,
                       cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)

def text(c, s, x, y, size, color=WHITE, align="c", bold=True, a=1.0):
    font(c, size, bold)
    e = c.text_extents(s)
    if align == "c": tx = x - (e.width / 2 + e.x_bearing)
    elif align == "r": tx = x - e.x_advance
    else: tx = x
    c.set_source_rgba(*color, a)
    c.move_to(tx, y); c.show_text(s); c.new_path()
    return e.x_advance

def width(c, s, size, bold=True):
    font(c, size, bold); return c.text_extents(s).x_advance

def wrap(c, s, size, maxw, bold=True):
    font(c, size, bold)
    lines = []
    for raw in str(s).split("\n"):
        cur = ""
        for w_ in raw.split():
            t = (cur + " " + w_).strip()
            if c.text_extents(t).x_advance > maxw and cur:
                lines.append(cur); cur = w_
            else:
                cur = t
        lines.append(cur)
    return lines

def fit_size(c, s, size, maxw, max_lines, bold=True, min_size=30):
    while size > min_size and len(wrap(c, s, size, maxw, bold)) > max_lines:
        size -= 2
    return size

def para(c, s, x, y, size, color=WHITE, align="c", maxw=900, lh=1.25, bold=True, a=1.0):
    lines = wrap(c, s, size, maxw, bold)
    for i, ln in enumerate(lines):
        text(c, ln, x, y + i * size * lh, size, color, align, bold, a)
    return len(lines) * size * lh

def rich(c, parts, x, y, size, a=1.0):
    font(c, size)
    tot = sum(c.text_extents(p).x_advance for p, _ in parts)
    cx = x - tot / 2
    for p, color in parts:
        cx += text(c, p, cx, y, size, color, "l", True, a)

def stagger(t, d, i, n, start=0.12, end=0.72):
    """momento de aparición del elemento i de n repartido en la escena"""
    if n <= 1: return start * d
    return (start + (end - start) * i / (n - 1)) * d

# ---------------------------------------------------------------- personajes
def face(c, mood, t, eye_dx=55, eye_y=-40, mouth_y=40, eye_r=26, s=1.0):
    blink = 1.0 if ((t + 1.6) % 3.3) > 0.12 else 0.15
    for ex in (-eye_dx, eye_dx):
        c.save(); c.translate(ex, eye_y)
        if mood == "cansado":
            c.set_source_rgb(1, 1, 1); c.set_line_width(12); c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.move_to(-eye_r * 0.85, 0); c.line_to(eye_r * 0.85, 0); c.stroke()
            c.arc(0, 4, eye_r * 0.75, 0.15 * math.pi, 0.85 * math.pi); c.stroke()
        else:
            r = eye_r * (1.2 if mood == "sorprendido" else 1.0)
            c.scale(1, blink)
            c.arc(0, 0, r, 0, 2 * math.pi); c.set_source_rgb(1, 1, 1); c.fill()
            px = 5 + (6 * math.sin(t * 1.3) if mood == "pensando" else 0)
            py = -8 if mood == "pensando" else 3
            c.arc(px, py, r * 0.5, 0, 2 * math.pi); c.set_source_rgb(0.05, 0.05, 0.08); c.fill()
        c.restore()
        if mood in ("preocupado", "enojado"):
            c.save(); c.set_source_rgb(0.05, 0.05, 0.08); c.set_line_width(10); c.set_line_cap(cairo.LINE_CAP_ROUND)
            sgn = 1 if ex > 0 else -1
            k = -1 if mood == "preocupado" else 1
            c.move_to(ex - 24 * sgn, eye_y - 42 + 10 * k); c.line_to(ex + 18 * sgn, eye_y - 42 - 10 * k); c.stroke(); c.restore()
    c.set_source_rgb(1, 1, 1); c.set_line_width(12); c.set_line_cap(cairo.LINE_CAP_ROUND)
    if mood == "feliz":
        c.arc(0, mouth_y, 40, 0.15 * math.pi, 0.85 * math.pi); c.stroke()
    elif mood in ("cansado", "preocupado"):
        c.move_to(-30, mouth_y + 30); c.curve_to(-10, mouth_y + 15, 10, mouth_y + 15, 30, mouth_y + 30); c.stroke()
    elif mood == "sorprendido":
        c.save(); c.translate(0, mouth_y + 22); c.scale(1, 1.25); c.arc(0, 0, 18, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(0.05, 0.05, 0.08); c.fill_preserve(); c.set_source_rgb(1, 1, 1); c.set_line_width(8); c.stroke()
    elif mood == "calor":
        c.move_to(-34, mouth_y + 22)
        for i in range(1, 7): c.line_to(-34 + i * 11.3, mouth_y + 22 + (10 if i % 2 else -2))
        c.stroke()
    elif mood == "enojado":
        c.move_to(-30, mouth_y + 28); c.line_to(30, mouth_y + 28); c.stroke()
    else:  # pensando / neutro
        c.move_to(-22, mouth_y + 24); c.line_to(22, mouth_y + 20); c.stroke()

def sweat(c, t, amount, xs=(-150, 150, -130)):
    if amount <= 0: return
    for i, sx in enumerate(xs):
        p = (t * 0.9 + i * 0.33) % 1.0
        c.save(); c.translate(sx, -120 + p * 200)
        c.move_to(0, -26); c.curve_to(18, 0, 16, 22, 0, 22); c.curve_to(-16, 22, -18, 0, 0, -26)
        c.set_source_rgba(0.45, 0.78, 1, amount * (1 - p)); c.fill(); c.restore()

def ch_chispa(c, t, mood, color, opts):
    sq = 1 + 0.03 * math.sin(t * 5)
    c.save(); c.scale(1 / sq, sq)
    # antena
    c.set_source_rgb(*mix(color, WHITE, 0.3)); c.set_line_width(10); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(0, -190); c.curve_to(10, -230, -10, -250, 0, -275); c.stroke()
    glow = 0.6 + 0.4 * math.sin(t * 6)
    c.arc(0, -285, 22, 0, 2 * math.pi); c.set_source_rgba(*YELLOW, glow); c.fill()
    # cuerpo
    g = cairo.RadialGradient(-60, -80, 20, 0, 0, 230)
    g.add_color_stop_rgb(0, *mix(color, WHITE, 0.35)); g.add_color_stop_rgb(1, *color)
    c.arc(0, 0, 200, 0, 2 * math.pi); c.set_source(g); c.fill()
    # mejillas
    if mood == "feliz":
        for ex in (-105, 105):
            c.arc(ex, 25, 22, 0, 2 * math.pi); c.set_source_rgba(1, 0.45, 0.55, 0.5); c.fill()
    c.restore()
    face(c, mood, t, eye_dx=62, eye_y=-35, mouth_y=35, eye_r=30)
    sweat(c, t, opts.get("sudor", 1.0 if mood == "calor" else 0), xs=(-190, 190, -160))

def ch_detective(c, t, mood, color, opts):
    coat = mix((0.55, 0.45, 0.33), color, 0.0)
    # abrigo
    c.move_to(-120, 110); c.line_to(120, 110); c.line_to(170, 420); c.line_to(-170, 420); c.close_path()
    c.set_source_rgb(*coat); c.fill()
    c.move_to(0, 110); c.line_to(-40, 200); c.line_to(0, 420); c.line_to(40, 200); c.close_path()
    c.set_source_rgb(*mix(coat, (0, 0, 0), 0.35)); c.fill()
    c.set_source_rgb(*mix(coat, (0, 0, 0), 0.5)); c.rectangle(-165, 300, 330, 22); c.fill()
    # cabeza
    c.arc(0, -20, 150, 0, 2 * math.pi); c.set_source_rgb(0.96, 0.80, 0.66); c.fill()
    # sombrero
    hat = (0.16, 0.14, 0.15)
    rrect(c, -210, -150, 420, 40, 20); c.set_source_rgb(*hat); c.fill()
    c.move_to(-120, -140); c.curve_to(-120, -260, 120, -260, 120, -140); c.close_path(); c.fill()
    c.set_source_rgb(*color); c.rectangle(-118, -175, 236, 26); c.fill()
    c.save(); c.translate(0, 10)
    # ojos oscuros sobre piel
    blink = 1.0 if ((t + 1.6) % 3.3) > 0.12 else 0.15
    for ex in (-52, 52):
        c.save(); c.translate(ex, -40); c.scale(1, blink)
        r = 22 if mood == "sorprendido" else 16
        c.arc(0, 0, r, 0, 2 * math.pi); c.set_source_rgb(0.1, 0.08, 0.08); c.fill(); c.restore()
        if mood in ("preocupado", "enojado", "pensando"):
            sgn = 1 if ex > 0 else -1; k = -1 if mood in ("preocupado", "pensando") else 1
            c.set_source_rgb(0.25, 0.18, 0.14); c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.move_to(ex - 22 * sgn, -78 + 8 * k); c.line_to(ex + 18 * sgn, -78 - 8 * k); c.stroke()
    c.set_source_rgb(0.25, 0.12, 0.1); c.set_line_width(10); c.set_line_cap(cairo.LINE_CAP_ROUND)
    if mood == "feliz": c.arc(0, 20, 34, 0.2 * math.pi, 0.8 * math.pi); c.stroke()
    elif mood == "sorprendido": c.arc(0, 50, 16, 0, 2 * math.pi); c.fill()
    else: c.move_to(-26, 48); c.line_to(26, 44); c.stroke()
    c.restore()
    # lupa
    if opts.get("lupa", True):
        a = math.sin(t * 2) * 0.12
        c.save(); c.translate(190, 160); c.rotate(-0.6 + a)
        c.set_source_rgb(0.3, 0.2, 0.12); rrect(c, -14, 40, 28, 130, 12); c.fill()
        c.arc(0, 0, 62, 0, 2 * math.pi); c.set_source_rgba(0.7, 0.85, 1, 0.35); c.fill_preserve()
        c.set_source_rgb(0.75, 0.76, 0.8); c.set_line_width(14); c.stroke(); c.restore()

def ch_bateria(c, t, mood, color, opts):
    level = clamp(opts.get("nivel", 0.8)); heat = opts.get("calor", 0.0)
    bw, bh = 260, 420
    rrect(c, -50, -bh / 2 - 34, 100, 46, 14); c.set_source_rgb(*mix((0.85, 0.86, 0.9), RED, heat)); c.fill()
    rrect(c, -bw / 2, -bh / 2, bw, bh, 48); c.set_source_rgb(*mix((0.93, 0.94, 0.97), (1, 0.75, 0.72), heat)); c.fill()
    pad = 22
    rrect(c, -bw / 2 + pad, -bh / 2 + pad, bw - 2 * pad, bh - 2 * pad, 30); c.set_source_rgb(*DARK); c.fill()
    lc = GREEN if level > 0.5 else (YELLOW if level > 0.2 else RED)
    fh = (bh - 2 * pad - 16) * level
    if fh > 2:
        rrect(c, -bw / 2 + pad + 8, bh / 2 - pad - 8 - fh, bw - 2 * pad - 16, fh, 22); c.set_source_rgb(*lc); c.fill()
    face(c, mood, t)
    sweat(c, t, opts.get("sudor", 1.0 if mood == "calor" else 0))

def ch_palito(c, t, mood, color, opts):
    pose = opts.get("pose", "normal")
    c.set_source_rgb(*WHITE); c.set_line_width(16); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    sw = math.sin(t * 3) * 8
    c.move_to(0, 20); c.line_to(0, 260); c.stroke()
    c.move_to(0, 260); c.line_to(-70, 430); c.move_to(0, 260); c.line_to(70, 430); c.stroke()
    if pose == "brazos_arriba":
        c.move_to(0, 90); c.line_to(-110, -40 + sw); c.move_to(0, 90); c.line_to(110, -40 - sw)
    elif pose == "senalando":
        c.move_to(0, 90); c.line_to(-80, 220); c.move_to(0, 90); c.line_to(170, 40 + sw)
    else:
        c.move_to(0, 90); c.line_to(-90, 220 + sw); c.move_to(0, 90); c.line_to(90, 220 - sw)
    c.stroke()
    c.arc(0, -110, 130, 0, 2 * math.pi); c.set_source_rgb(*color); c.fill()
    c.save(); c.translate(0, -100); c.scale(0.8, 0.8); face(c, mood, t); c.restore()

def ch_dispositivo(c, t, mood, color, opts):
    """aparato alargado con cara (vape, USB, control, gadget)"""
    body = col(opts.get("color_cuerpo", (0.20, 0.21, 0.26)))
    rrect(c, -55, -300, 110, 90, 40); c.set_source_rgb(*mix(body, (0, 0, 0), 0.4)); c.fill()
    g = cairo.LinearGradient(-130, 0, 130, 0)
    g.add_color_stop_rgb(0, *mix(body, (1, 1, 1), 0.25)); g.add_color_stop_rgb(1, *body)
    rrect(c, -130, -240, 260, 560, 70); c.set_source(g); c.fill()
    rrect(c, -95, 150, 190, 120, 30); c.set_source_rgb(*color); c.fill()
    glow = 0.55 + 0.45 * math.sin(t * 4)
    c.arc(0, 210, 18, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, glow); c.fill()
    if opts.get("vapor", False):
        for i in range(4):
            p = (t * 0.5 + i * 0.25) % 1.0
            c.arc(math.sin(i * 2 + t) * 30, -330 - p * 220, 30 + p * 50, 0, 2 * math.pi)
            c.set_source_rgba(0.85, 0.85, 0.9, 0.35 * (1 - p)); c.fill()
    c.save(); c.translate(0, -40); c.scale(0.85, 0.85); face(c, mood, t); c.restore()
    sweat(c, t, opts.get("sudor", 0))

CHARACTERS = dict(chispa=ch_chispa, detective=ch_detective, bateria=ch_bateria, palito=ch_palito,
                  dispositivo=ch_dispositivo)

def character(c, spec, x, y, scale, t, B, a=1.0, pop=None):
    if not spec: return
    kind = spec.get("tipo", "chispa")
    fn = CHARACTERS.get(kind, ch_chispa)
    mood = spec.get("animo", "feliz")
    color = col(spec.get("color", "acento"), B)
    s = scale * spec.get("escala", 1.0) * (back(pop) if pop is not None else 1.0)
    if s <= 0.001: return
    bob = math.sin(t * 3) * 8
    c.save(); c.translate(x, y + bob); c.scale(s, s)
    c.push_group(); fn(c, t, mood, color, spec); c.pop_group_to_source(); c.paint_with_alpha(a)
    c.restore()

def bubble(c, s, x, y, w, size, B, a=1.0, tail_x=None):
    lines = wrap(c, s, size, w - 80)
    h = len(lines) * size * 1.3 + 60
    c.save(); c.push_group()
    rrect(c, x - w / 2, y, w, h, 40); c.set_source_rgb(1, 1, 1); c.fill()
    tx = x if tail_x is None else tail_x
    c.move_to(tx - 30, y + h - 2); c.line_to(tx + 30, y + h - 2); c.line_to(tx, y + h + 50); c.close_path(); c.fill()
    for i, ln in enumerate(lines):
        text(c, ln, x, y + 30 + size + i * size * 1.3 - 8, size, (0.08, 0.08, 0.1))
    c.pop_group_to_source(); c.paint_with_alpha(a); c.restore()
    return h

# ---------------------------------------------------------------- marco común
def chrome(c, B, gt, total, bar=True):
    if HZ: return chrome_h(c, B, gt, total, bar)
    c.set_source_rgb(*B["bg"]); c.paint()
    if B.get("grid"):
        c.set_source_rgba(1, 1, 1, 0.035); c.set_line_width(2)
        for x in range(0, W, 90): c.move_to(x, 0); c.line_to(x, H)
        for y in range(0, H, 90): c.move_to(0, y); c.line_to(W, y)
        c.stroke()
    g = cairo.RadialGradient(W / 2, -200, 50, W / 2, -200, 1100)
    g.add_color_stop_rgba(0, *B["accent"], B["glow"]); g.add_color_stop_rgba(1, *B["accent"], 0)
    c.set_source(g); c.paint()
    tw = width(c, B["tag"], 30) + 70
    rrect(c, 70, 110, tw, 64, 32); c.set_source_rgb(*B["accent"]); c.fill()
    text(c, B["tag"], 70 + tw / 2, 153, 30, WHITE)
    if not bar: return
    c.set_source_rgba(1, 1, 1, 0.12); rrect(c, 70, 200, W - 140, 8, 4); c.fill()
    c.set_source_rgb(*B["accent"]); rrect(c, 70, 200, max(8, (W - 140) * gt / total), 8, 4); c.fill()

def heading(c, s, t, B, y=None, size=None, color=None, maxw=None):
    if not s: return 0
    if y is None: y = 190 if HZ else 380
    if size is None: size = 60 if HZ else 66
    if maxw is None: maxw = 1640 if HZ else 920
    k = ease(t / 0.5)
    size = fit_size(c, s, size, maxw, 2 if HZ else 3)
    return para(c, s, W / 2, y + (1 - k) * 40, size, color or WHITE, a=k, maxw=maxw)

# ---------------------------------------------------------------- escenas
def _title_block(c, lines, hi, x, y, size, maxw, B, align="c", tilt=-0.03):
    """líneas grandes en mayúsculas; la línea `hi` va en caja de color.
    El espacio entre líneas depende del tamaño de ambas (cada línea se ajusta a su ancho)."""
    lines = [ln.upper() for ln in lines]
    sizes = [fit_size(c, ln, size, maxw, 1, min_size=40) for ln in lines]
    yy = y
    for i, ln in enumerate(lines):
        sz = sizes[i]
        if i > 0:
            prev = sizes[i - 1]
            yy += prev * (0.32 if (i - 1) in hi else 0.22) + sz * (1.14 if i in hi else 0.98)
        if i in hi:
            w_ = width(c, ln, sz) + 60
            bx = x - w_ / 2 if align == "c" else x - 30
            c.save(); c.translate(bx + w_ / 2, yy - sz * 0.35); c.rotate(tilt)
            rrect(c, -w_ / 2, -sz * 0.72, w_, sz * 1.25, 18); c.set_source_rgb(*B["accent"]); c.fill()
            c.restore()
            text(c, ln, x, yy, sz, WHITE, align)
        else:
            c.save()
            font(c, sz)
            text(c, ln, x + 4, yy + 5, sz, (0, 0, 0), align, a=0.5)
            text(c, ln, x, yy, sz, WHITE, align)
            c.restore()
    if lines:
        yy += sizes[-1] * (1.35 if (len(lines) - 1) in hi else 1.15)
    return yy

def sc_portada(c, t, d, sc, B):
    """Primera escena: es también la miniatura. Todo visible desde el cuadro 0."""
    z = 1 + 0.03 * clamp(t / max(d, 0.1))
    c.save(); c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-W / 2, -H / 2)
    # foco de luz detrás del personaje
    pulse = 0.8 + 0.2 * math.sin(t * 3)
    g = cairo.RadialGradient(W / 2, 1180, 40, W / 2, 1180, 560)
    g.add_color_stop_rgba(0, *B["accent"], 0.55 * pulse); g.add_color_stop_rgba(1, *B["accent"], 0)
    c.set_source(g); c.paint()
    # etiqueta
    if sc.get("etiqueta"):
        et = sc["etiqueta"].upper(); tw = width(c, et, 34) + 60
        rrect(c, W / 2 - tw / 2, 270, tw, 66, 33); c.set_source_rgb(*B["accent2"]); c.set_line_width(4); c.stroke()
        text(c, et, W / 2, 316, 34, B["accent2"])
    lines = sc.get("titulo", [])
    if isinstance(lines, str): lines = [lines]
    hi = sc.get("destacar", [len(lines) - 1])
    _title_block(c, lines, hi, W / 2, 480, sc.get("tamano", 112), 900, B)
    if sc.get("personaje"):
        character(c, sc["personaje"], W / 2, 1090, sc.get("escala_personaje", 0.85), t, B)
    if sc.get("dato"):
        dt = sc["dato"]; sz = fit_size(c, dt, 64, 860, 1)
        tw = width(c, dt, sz) + 80
        rrect(c, W / 2 - tw / 2, 1470, tw, sz + 50, (sz + 50) / 2); c.set_source_rgb(*B["accent2"]); c.fill()
        text(c, dt, W / 2, 1470 + sz * 0.78 + 25, sz, (0.08, 0.06, 0.06))
    c.restore()

def sc_gancho(c, t, d, sc, B):
    lines = sc.get("texto", [])
    if isinstance(lines, str): lines = [lines]
    hi = sc.get("destacado")
    allines = lines + ([hi] if hi else [])
    size = sc.get("tamano", 76)
    for ln in allines: size = min(size, fit_size(c, ln, size, 940, 1))
    y = 420
    for i, ln in enumerate(allines):
        k = ease((t - i * 0.25) / 0.6)
        text(c, ln, W / 2, y + i * size * 1.2 + (1 - k) * 40, size, B["accent"] if (hi and i == len(allines) - 1) else WHITE, a=k)
    cnt = sc.get("contador")
    pspec = dict(sc.get("personaje") or {})
    yc = 1080
    if cnt:
        v0, v1 = cnt.get("desde", 100), cnt.get("hasta", 0)
        p = easeio((t - 0.25 * d) / (0.6 * d))
        v = v0 + (v1 - v0) * p
        if pspec.get("tipo") == "bateria": pspec["nivel"] = v / 100
        if cnt.get("animo_final") and p > 0.6: pspec["animo"] = cnt["animo_final"]
        ka = ease((t - 0.6) / 0.4)
        text(c, f"{round(v)}{cnt.get('sufijo', '')}", W / 2, 1450, 110, col(cnt.get("color", "acento2"), B), a=ka)
        if cnt.get("etiqueta"): text(c, cnt["etiqueta"], W / 2, 1510, 38, GREY, bold=False, a=ka)
    if pspec: character(c, pspec, W / 2, yc, 1.0, t, B, pop=t / 0.7)

def sc_dato(c, t, d, sc, B):
    heading(c, sc.get("titulo"), t, B)
    k = back((t - 0.4) / 0.6)
    num = str(sc.get("numero", ""))
    size = fit_size(c, num, sc.get("tamano_numero", 190), 950, 1, min_size=60)
    c.save(); c.translate(W / 2, 820); c.scale(max(0.01, k), max(0.01, k))
    text(c, num, 0, size * 0.35, size, col(sc.get("color", "acento"), B)); c.restore()
    k2 = ease((t - 0.9) / 0.5)
    if sc.get("texto"): para(c, sc["texto"], W / 2, 1040, 48, WHITE, a=k2, maxw=880)
    if sc.get("personaje"): character(c, sc["personaje"], W / 2, 1330, 0.55, t, B, pop=(t - 1.0) / 0.7)
    if sc.get("fuente"): text(c, sc["fuente"], W / 2, 1520, 32, GREY, bold=False, a=k2)

def sc_barras(c, t, d, sc, B):
    heading(c, sc.get("titulo"), t, B)
    k = ease((t - 0.3) / 0.5)
    if sc.get("subtitulo"): para(c, sc["subtitulo"], W / 2, 600, 40, GREY, a=k, maxw=900)
    bars = sc.get("barras", [])
    vmax = max([b["valor"] for b in bars] + [1e-9])
    n = len(bars); gap = min(260, 760 / max(1, n))
    bh = min(110, gap * 0.45)
    for i, b in enumerate(bars):
        by = 720 + i * gap
        g = ease((t - stagger(t, d, i, n, 0.12, 0.45)) / 1.0)
        text(c, b["etiqueta"], 110, by, 42, WHITE, "l", a=k)
        rrect(c, 110, by + 30, 860, bh, 24); c.set_source_rgba(1, 1, 1, 0.08 * k); c.fill()
        bw = max(40, 860 * (b["valor"] / vmax) * g)
        cc = col(b.get("color", "acento" if i == n - 1 else "acento2"), B)
        rrect(c, 110, by + 30, bw, bh, 24); c.set_source_rgba(*cc, k); c.fill()
        val = b["valor"] * g
        lab = b.get("texto_valor") if g >= 0.999 and b.get("texto_valor") else (
            f"{val:.1f}" if (abs(b['valor']) < 10 or b['valor'] != int(b['valor'])) else f"{val:.0f}") + b.get("sufijo", sc.get("sufijo", ""))
        inside = bw > width(c, lab, 46) + 60
        text(c, lab, 110 + bw - 24 if inside else 110 + bw + 20, by + 30 + bh / 2 + 16, 46,
             (0.05, 0.05, 0.08) if inside and sum(cc) > 1.6 else WHITE, "r" if inside else "l", a=k)
    if sc.get("fuente"): text(c, sc["fuente"], W / 2, 1480, 32, GREY, bold=False, a=k)

def _icon(c, kind, x, y, B, i):
    c.arc(x, y, 46, 0, 2 * math.pi); c.set_source_rgb(*(RED if kind == "x" else B["accent"])); c.fill()
    c.set_source_rgb(1, 1, 1); c.set_line_width(11); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    if kind == "check":
        c.move_to(x - 21, y + 2); c.line_to(x - 5, y + 18); c.line_to(x + 22, y - 16); c.stroke()
    elif kind == "x":
        c.move_to(x - 16, y - 16); c.line_to(x + 16, y + 16); c.move_to(x + 16, y - 16); c.line_to(x - 16, y + 16); c.stroke()
    else:
        text(c, str(i + 1), x, y + 16, 46, WHITE)

def sc_lista(c, t, d, sc, B):
    heading(c, sc.get("titulo"), t, B, size=74)
    items = sc.get("items", [])
    n = len(items); icon = sc.get("icono", "check")
    avail = 1500 - 520
    ch = min(220, avail / max(1, n) - 25)
    size = 40 if ch >= 180 else 36
    for i, s in enumerate(items):
        k = ease((t - stagger(t, d, i, n, 0.08, 0.6)) / 0.45)
        y = 520 + i * (ch + 25) + (1 - k) * 50
        c.save(); c.push_group()
        rrect(c, 80, y, 920, ch, 34); c.set_source_rgb(*CARD); c.fill_preserve()
        c.set_source_rgba(*B["accent"], 0.5); c.set_line_width(3); c.stroke()
        _icon(c, icon, 170, y + ch / 2, B, i)
        sz = fit_size(c, s, size, 720, max(1, int(ch // (size * 1.3))))
        lines = wrap(c, s, sz, 720)
        y0 = y + ch / 2 - (len(lines) - 1) * sz * 0.65 + sz * 0.35
        for j, ln in enumerate(lines): text(c, ln, 250, y0 + j * sz * 1.3, sz, WHITE, "l")
        c.pop_group_to_source(); c.paint_with_alpha(k); c.restore()

def sc_comparacion(c, t, d, sc, B):
    heading(c, sc.get("titulo"), t, B)
    sides = [sc.get("izq", {}), sc.get("der", {})]
    for i, sd in enumerate(sides):
        k = ease((t - 0.4 - i * 0.6) / 0.5)
        x = 80 + i * 480; y = 620 + (1 - k) * 60
        cc = col(sd.get("color", "rojo" if i == 0 else "verde"), B)
        c.save(); c.push_group()
        rrect(c, x, y, 440, 820, 40); c.set_source_rgb(*CARD); c.fill_preserve()
        c.set_source_rgba(*cc, 0.8); c.set_line_width(5); c.stroke()
        rrect(c, x + 30, y + 30, 380, 90, 45); c.set_source_rgb(*cc); c.fill()
        text(c, sd.get("etiqueta", ""), x + 220, y + 92, fit_size(c, sd.get("etiqueta", ""), 44, 340, 1), WHITE)
        if sd.get("personaje"): character(c, sd["personaje"], x + 220, y + 380, 0.45, t, B)
        para(c, sd.get("texto", ""), x + 220, y + (620 if sd.get("personaje") else 220), 38, WHITE, maxw=370)
        c.pop_group_to_source(); c.paint_with_alpha(k); c.restore()
    kv = back((t - 1.2) / 0.5)
    if kv > 0.01:
        c.save(); c.translate(W / 2, 1030); c.scale(kv, kv)
        c.arc(0, 0, 62, 0, 2 * math.pi); c.set_source_rgb(*B["bg"]); c.fill_preserve()
        c.set_source_rgb(1, 1, 1); c.set_line_width(5); c.stroke()
        text(c, "VS", 0, 16, 46, WHITE); c.restore()

def sc_personaje(c, t, d, sc, B):
    heading(c, sc.get("titulo"), t, B)
    pspec = sc.get("personaje", {"tipo": "chispa"})
    has_title = bool(sc.get("titulo"))
    character(c, pspec, W / 2, 1180, 0.95, t, B, pop=t / 0.7)
    k = ease((t - 0.5) / 0.4)
    if sc.get("texto"):
        bubble(c, sc["texto"], W / 2, 560 if has_title else 430, 900, 46, B, a=k, tail_x=W / 2 + 120)

def sc_linea_tiempo(c, t, d, sc, B):
    heading(c, sc.get("titulo"), t, B)
    ev = sc.get("eventos", [])
    n = len(ev); top, bot = 600, 1480
    step = (bot - top) / max(1, n)
    k0 = ease((t - 0.2) / 0.4)
    prog = clamp((t - 0.3) / (0.7 * d))
    c.set_source_rgba(1, 1, 1, 0.15 * k0); c.set_line_width(8)
    c.move_to(200, top); c.line_to(200, bot - step / 2); c.stroke()
    c.set_source_rgb(*B["accent"]); c.move_to(200, top); c.line_to(200, top + (bot - step / 2 - top) * prog); c.stroke()
    for i, e in enumerate(ev):
        k = ease((t - stagger(t, d, i, n, 0.08, 0.7)) / 0.4)
        y = top + i * step + 20
        c.arc(200, y, 22, 0, 2 * math.pi); c.set_source_rgba(*B["accent"], k); c.fill()
        text(c, str(e.get("fecha", "")), 250, y + 14, 46, B["accent2"], "l", a=k)
        para(c, e.get("texto", ""), 250, y + 70, 36, WHITE, "l", maxw=720, a=k)

def sc_expediente(c, t, d, sc, B):
    heading(c, sc.get("titulo"), t, B)
    k = ease((t - 0.3) / 0.6)
    x, y, w, h = 90, 600 + (1 - k) * 80, 900, 820
    c.save(); c.push_group()
    paper = (0.93, 0.89, 0.80)
    rrect(c, x, y - 50, 320, 90, 24); c.set_source_rgb(*mix(paper, (0.5, 0.4, 0.3), 0.25)); c.fill()
    rrect(c, x, y, w, h, 26); c.set_source_rgb(*paper); c.fill()
    text(c, sc.get("codigo", "EXPEDIENTE N.º 001"), x + 50, y + 90, 40, (0.35, 0.1, 0.1), "l")
    c.set_source_rgba(0.35, 0.1, 0.1, 0.4); c.set_line_width(3); c.move_to(x + 50, y + 120); c.line_to(x + w - 50, y + 120); c.stroke()
    campos = sc.get("campos", [])
    for i, (lab, val) in enumerate(campos):
        kk = ease((t - stagger(t, d, i, len(campos), 0.15, 0.6)) / 0.4)
        yy = y + 200 + i * 120
        text(c, str(lab).upper(), x + 50, yy, 30, (0.45, 0.35, 0.3), "l", a=kk)
        para(c, str(val), x + 50, yy + 50, 40, (0.1, 0.08, 0.08), "l", maxw=w - 100, a=kk)
    c.pop_group_to_source(); c.paint_with_alpha(k); c.restore()
    if sc.get("sello"):
        ks = clamp((t - 0.72 * d) / 0.25)
        if ks > 0:
            sc_ = 1.8 - 0.8 * ease(ks)
            c.save(); c.translate(x + w - 250, y + h - 100); c.rotate(-0.25); c.scale(sc_, sc_)
            sw = width(c, sc["sello"], 56) + 60
            rrect(c, -sw / 2, -55, sw, 100, 14); c.set_source_rgba(*RED, 0.9 * ks); c.set_line_width(9); c.stroke()
            text(c, sc["sello"], 0, 18, 56, RED, a=0.9 * ks); c.restore()

def sc_pregunta(c, t, d, sc, B):
    k = back(t / 0.6)
    c.save(); c.translate(W / 2, 650); c.scale(max(k, 0.01), max(k, 0.01))
    c.arc(0, 0, 160, 0, 2 * math.pi); c.set_source_rgb(*B["accent"]); c.fill()
    text(c, "?", 0, 70, 220, WHITE); c.restore()
    k2 = ease((t - 0.4) / 0.5)
    size = fit_size(c, sc.get("texto", ""), 64, 920, 4)
    para(c, sc.get("texto", ""), W / 2, 960, size, WHITE, a=k2, maxw=920)
    if sc.get("opciones"):
        for i, o in enumerate(sc["opciones"]):
            kk = ease((t - 1.0 - i * 0.4) / 0.4)
            y = 1250 + i * 120
            rrect(c, 140, y, 800, 95, 48); c.set_source_rgba(1, 1, 1, 0.1 * kk); c.fill()
            text(c, o, W / 2, y + 63, 42, WHITE, a=kk)

def sc_cierre(c, t, d, sc, B):
    heading(c, sc.get("titulo"), t, B, size=70)
    k = ease((t - 0.4) / 0.5)
    y = 520
    if sc.get("texto"):
        h = para(c, sc["texto"], W / 2, y + 60, 46, GREY, bold=False, a=k, maxw=880)
    if sc.get("pill"):
        rrect(c, 110, 520, 860, 130, 65); c.set_source_rgba(1, 1, 1, 0.1 * k); c.fill()
        size = fit_size(c, sc["pill"], 54, 800, 1)
        text(c, sc["pill"], W / 2, 605, size, WHITE, a=k)
    pspec = sc.get("personaje")
    if pspec: character(c, pspec, W / 2, 1060, 0.75, t, B, pop=(t - 0.6) / 0.7)
    if sc.get("siguiente"):
        ks = ease((t - 1.2) / 0.5)
        rrect(c, 110, 1290, 860, 110, 55); c.set_source_rgba(*B["accent"], ks); c.fill()
        txt = "Siguiente: " + sc["siguiente"]
        text(c, txt, W / 2, 1362, fit_size(c, txt, 44, 800, 1), WHITE, a=ks)
    k2 = ease((t - 1.6) / 0.5)
    text(c, B["cta1"], W / 2, 1480, 52, WHITE, a=k2)
    rich(c, [(p, cc or B["accent"]) for p, cc in B["cta2"]], W / 2, 1555, 58, a=k2)

def sc_python(c, t, d, sc, B):
    path = sc["archivo"]
    key = os.path.abspath(path)
    mod = _MODS.get(key)
    if mod is None:
        spec = importlib.util.spec_from_file_location("escena_" + str(len(_MODS)), key)
        mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); _MODS[key] = mod
    import sys
    mod.draw(c, t, d, sc, B, sys.modules[__name__])
_MODS = {}

SCENES = dict(portada=sc_portada, gancho=sc_gancho, dato=sc_dato, barras=sc_barras, lista=sc_lista, comparacion=sc_comparacion,
              personaje=sc_personaje, linea_tiempo=sc_linea_tiempo, expediente=sc_expediente,
              pregunta=sc_pregunta, cierre=sc_cierre, python=sc_python)

# ---------------------------------------------------------------- render
def brand(spec):
    B = dict(BRANDS[spec.get("marca", "expediente_rojo")])
    B.update(spec.get("marca_extra", {}))
    for k_ in ("accent", "accent2", "bg"):
        if isinstance(B.get(k_), str): B[k_] = col(B[k_])
    return B

def frame(spec, durs, idx, t, thumb=False):
    set_formato(spec)
    B = brand(spec)
    sc = spec["escenas"][idx]
    d = durs[idx]; total = sum(durs); start = sum(durs[:idx])
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    cine_ = spec.get("estilo") == "cine"
    if cine_:
        c.set_source_rgb(0, 0, 0); c.paint()
    else:
        chrome(c, B, start + t, total, bar=not thumb)
    c.push_group()
    (SCENES_H if HZ else SCENES)[sc["tipo"]](c, t, d, sc, B)
    if cine_:
        import cine
        cine.chrome_cine(c, B, start + t, total, bar=not thumb)
        if not thumb and not sc.get("titulo") and spec.get("subtitulos", True):
            cine.subtitles(c, t, sc, B)
    c.pop_group_to_source()
    last = idx == len(durs) - 1
    fin = (min(1, (d - t) / 0.6) if last else min(1, (d - t) / 0.25))
    fade = (1 if idx == 0 else min(1, t / (0.12 if cine_ else 0.25))) * (1 if thumb else fin)
    if cine_ and not last: fade = (1 if idx == 0 else min(1, t / 0.12))
    c.paint_with_alpha(clamp(fade))
    return surf

def render_scene(args):
    spec, durs, idx, out = args
    set_formato(spec)
    n = int(round(durs[idx] * FPS))
    tmp = out[:-4] + ".part.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                          "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS), tmp], stdin=subprocess.PIPE)
    for i in range(n):
        s = frame(spec, durs, idx, i / FPS); s.flush()
        p.stdin.write(bytes(s.get_data()))
    p.stdin.close()
    if p.wait() != 0: raise RuntimeError(f"ffmpeg falló en la escena {idx}")
    os.replace(tmp, out)
    return out


def miniatura_horizontal(spec, out_png):
    """miniatura 1280x720 (videos largos / YouTube) a partir de la escena portada"""
    if es_horizontal(spec):
        # en horizontal la portada ya es la miniatura: cuadro 0 reducido a 1280x720
        surf = frame(spec, [1.0] * len(spec["escenas"]), 0, 0.0, thumb=True)
        tmp = out_png + ".full.png"; surf.write_to_png(tmp)
        from PIL import Image
        Image.open(tmp).resize((1280, 720), Image.LANCZOS).save(out_png); os.remove(tmp)
        return
    set_formato({})
    B = brand(spec)
    sc = next((e for e in spec["escenas"] if e["tipo"] == "portada"), spec["escenas"][0])
    w, h = 1280, 720
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); c = cairo.Context(surf)
    c.set_source_rgb(*B["bg"]); c.paint()
    c.set_source_rgba(1, 1, 1, 0.035); c.set_line_width(2)
    for x in range(0, w, 60): c.move_to(x, 0); c.line_to(x, h)
    for y in range(0, h, 60): c.move_to(0, y); c.line_to(w, y)
    c.stroke()
    g = cairo.RadialGradient(990, 400, 30, 990, 400, 420)
    g.add_color_stop_rgba(0, *B["accent"], 0.6); g.add_color_stop_rgba(1, *B["accent"], 0)
    c.set_source(g); c.paint()
    tw = width(c, B["tag"], 24) + 50
    rrect(c, 40, 34, tw, 48, 24); c.set_source_rgb(*B["accent"]); c.fill()
    text(c, B["tag"], 40 + tw / 2, 66, 24, WHITE)
    lines = sc.get("titulo", sc.get("texto", []))
    if isinstance(lines, str): lines = [lines]
    hi = sc.get("destacar", [len(lines) - 1])
    n = max(1, len(lines)); size = min(96, 480 / (n * 1.25))
    y0 = 360 - (n - 1) * size * 0.62 + size * 0.35
    _title_block(c, lines, hi, 70, y0, size, 680, B, align="l", tilt=-0.025)
    if sc.get("personaje"):
        character(c, sc["personaje"], 990, 420, 0.62, 0.0, B)
    surf.write_to_png(out_png)


# ================================================================ HORIZONTAL 1920x1080
# Mismos tipos de escena y campos que en vertical, con su propio diseño a lo ancho.
# Zona segura: todo lo importante entre y=60 y y=1000 (abajo van los controles del reproductor).

def chrome_h(c, B, gt, total, bar=True):
    c.set_source_rgb(*B["bg"]); c.paint()
    if B.get("grid"):
        c.set_source_rgba(1, 1, 1, 0.035); c.set_line_width(2)
        for x in range(0, W, 90): c.move_to(x, 0); c.line_to(x, H)
        for y in range(0, H, 90): c.move_to(0, y); c.line_to(W, y)
        c.stroke()
    g = cairo.RadialGradient(W * 0.3, -300, 60, W * 0.3, -300, 1400)
    g.add_color_stop_rgba(0, *B["accent"], B["glow"]); g.add_color_stop_rgba(1, *B["accent"], 0)
    c.set_source(g); c.paint()
    tw = width(c, B["tag"], 26) + 60
    rrect(c, 60, 40, tw, 56, 28); c.set_source_rgb(*B["accent"]); c.fill()
    text(c, B["tag"], 60 + tw / 2, 78, 26, WHITE)
    if not bar: return
    x0 = 60 + tw + 30; bw = W - 60 - x0
    c.set_source_rgba(1, 1, 1, 0.12); rrect(c, x0, 64, bw, 8, 4); c.fill()
    c.set_source_rgb(*B["accent"]); rrect(c, x0, 64, max(8, bw * gt / total), 8, 4); c.fill()

def sc_portada_h(c, t, d, sc, B):
    z = 1 + 0.03 * clamp(t / max(d, 0.1))
    c.save(); c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-W / 2, -H / 2)
    has_p = bool(sc.get("personaje"))
    if has_p:
        pulse = 0.8 + 0.2 * math.sin(t * 3)
        g = cairo.RadialGradient(1450, 600, 40, 1450, 600, 540)
        g.add_color_stop_rgba(0, *B["accent"], 0.55 * pulse); g.add_color_stop_rgba(1, *B["accent"], 0)
        c.set_source(g); c.paint()
    lines = sc.get("titulo", [])
    if isinstance(lines, str): lines = [lines]
    hi = sc.get("destacar", [len(lines) - 1])
    n = max(1, len(lines)); size = sc.get("tamano", 124 if n <= 3 else 100)
    x = 110; maxw = 1000 if has_p else 1650
    for ln in lines: size = min(size, fit_size(c, ln.upper(), size, maxw, 1, min_size=40))  # mismo tamaño en todas las líneas
    y0 = 560 - n * size * 1.22 / 2 + size * 0.75
    if sc.get("dato"): y0 -= 50
    if sc.get("etiqueta"):
        et = sc["etiqueta"].upper(); tw = width(c, et, 32) + 56
        ey = y0 - size * 0.95 - 82
        rrect(c, x - 30, ey, tw, 62, 31); c.set_source_rgb(*B["accent2"]); c.set_line_width(4); c.stroke()
        text(c, et, x - 30 + tw / 2, ey + 43, 32, B["accent2"])
    yy = _title_block(c, lines, hi, x, y0, size, maxw, B, align="l", tilt=-0.025)
    if sc.get("dato"):
        dt = sc["dato"]; sz = fit_size(c, dt, 56, 900, 1)
        tw = width(c, dt, sz) + 70
        rrect(c, x - 30, yy + 4, tw, sz + 46, (sz + 46) / 2); c.set_source_rgb(*B["accent2"]); c.fill()
        text(c, dt, x - 30 + tw / 2, yy + 4 + sz * 0.78 + 23, sz, (0.08, 0.06, 0.06))
    if has_p:
        character(c, sc["personaje"], 1450, 560, sc.get("escala_personaje", 0.8), t, B)
    c.restore()

def sc_gancho_h(c, t, d, sc, B):
    lines = sc.get("texto", [])
    if isinstance(lines, str): lines = [lines]
    hi = sc.get("destacado")
    allines = lines + ([hi] if hi else [])
    cnt = sc.get("contador"); pspec = dict(sc.get("personaje") or {})
    side = bool(pspec)
    maxw = 1080 if side else 1700
    size = sc.get("tamano", 84)
    for ln in allines: size = min(size, fit_size(c, ln, size, maxw, 1))
    x, al = (120, "l") if side else (W / 2, "c")
    block = len(allines) * size * 1.2 + (190 if cnt else 0)
    y = 560 - block / 2 + size * 0.8
    for i, ln in enumerate(allines):
        k = ease((t - i * 0.25) / 0.6)
        text(c, ln, x, y + i * size * 1.2 + (1 - k) * 40, size, B["accent"] if (hi and i == len(allines) - 1) else WHITE, al, a=k)
    if cnt:
        v0, v1 = cnt.get("desde", 100), cnt.get("hasta", 0)
        p = easeio((t - 0.25 * d) / (0.6 * d))
        v = v0 + (v1 - v0) * p
        if pspec.get("tipo") == "bateria": pspec["nivel"] = v / 100
        if cnt.get("animo_final") and p > 0.6: pspec["animo"] = cnt["animo_final"]
        ka = ease((t - 0.6) / 0.4)
        yc = y + len(allines) * size * 1.2 + 90
        text(c, f"{round(v)}{cnt.get('sufijo', '')}", x, yc, 120, col(cnt.get("color", "acento2"), B), al, a=ka)
        if cnt.get("etiqueta"): text(c, cnt["etiqueta"], x, yc + 60, 36, GREY, al, bold=False, a=ka)
    if pspec: character(c, pspec, 1460, 540, 0.82, t, B, pop=t / 0.7)

def sc_dato_h(c, t, d, sc, B):
    heading(c, sc.get("titulo"), t, B)
    has_p = bool(sc.get("personaje"))
    cx = 760 if has_p else W / 2; maxw = 1150 if has_p else 1500
    k = back((t - 0.4) / 0.6)
    num = str(sc.get("numero", ""))
    size = fit_size(c, num, sc.get("tamano_numero", 200), maxw, 1, min_size=60)
    c.save(); c.translate(cx, 540); c.scale(max(0.01, k), max(0.01, k))
    text(c, num, 0, size * 0.35, size, col(sc.get("color", "acento"), B)); c.restore()
    k2 = ease((t - 0.9) / 0.5)
    if sc.get("texto"): para(c, sc["texto"], cx, 740, 46, WHITE, a=k2, maxw=maxw)
    if has_p: character(c, sc["personaje"], 1520, 620, 0.6, t, B, pop=(t - 1.0) / 0.7)
    if sc.get("fuente"): text(c, sc["fuente"], W / 2, 1010, 30, GREY, bold=False, a=k2)

def sc_barras_h(c, t, d, sc, B):
    heading(c, sc.get("titulo"), t, B)
    k = ease((t - 0.3) / 0.5)
    top = 330
    if sc.get("subtitulo"):
        para(c, sc["subtitulo"], W / 2, 300, 36, GREY, a=k, maxw=1600); top = 380
    bars = sc.get("barras", [])
    vmax = max([b["valor"] for b in bars] + [1e-9])
    n = len(bars); gap = min(170, (960 - top) / max(1, n))
    bh = min(90, gap * 0.55)
    x0, tw_ = 580, 1220
    for i, b in enumerate(bars):
        by = top + i * gap
        g = ease((t - stagger(t, d, i, n, 0.12, 0.45)) / 1.0)
        lsz = fit_size(c, b["etiqueta"], 40, 420, 1, min_size=26)
        text(c, b["etiqueta"], 120, by + bh / 2 + lsz * 0.35, lsz, WHITE, "l", a=k)
        rrect(c, x0, by, tw_, bh, 22); c.set_source_rgba(1, 1, 1, 0.08 * k); c.fill()
        bw = max(40, tw_ * (b["valor"] / vmax) * g)
        cc = col(b.get("color", "acento" if i == n - 1 else "acento2"), B)
        rrect(c, x0, by, bw, bh, 22); c.set_source_rgba(*cc, k); c.fill()
        val = b["valor"] * g
        entero = float(b["valor"]) == int(b["valor"])
        lab = b.get("texto_valor") if g >= 0.999 and b.get("texto_valor") else (
            f"{val:.0f}" if entero else f"{val:.1f}") + b.get("sufijo", sc.get("sufijo", ""))
        inside = bw > width(c, lab, 42) + 60
        text(c, lab, x0 + bw - 24 if inside else x0 + bw + 20, by + bh / 2 + 15, 42,
             (0.05, 0.05, 0.08) if inside and sum(cc) > 1.6 else WHITE, "r" if inside else "l", a=k)
    if sc.get("fuente"): text(c, sc["fuente"], W / 2, 1015, 30, GREY, bold=False, a=k)

def sc_lista_h(c, t, d, sc, B):
    heading(c, sc.get("titulo"), t, B, size=64)
    items = sc.get("items", [])
    n = len(items); icon = sc.get("icono", "check")
    cols = 2 if n >= 4 else 1
    rows = (n + cols - 1) // cols
    top, bottom, gv, gh = 300, 990, 24, 40
    ch = min(190, (bottom - top) / max(1, rows) - gv)
    cw = 860 if cols == 2 else 1500
    x0 = (W - (cols * cw + (cols - 1) * gh)) / 2
    top += ((bottom - top) - rows * (ch + gv) + gv) / 2  # centra el bloque en el espacio libre
    size = 40 if ch >= 150 else 36
    for i, s_ in enumerate(items):
        k = ease((t - stagger(t, d, i, n, 0.08, 0.6)) / 0.45)
        x = x0 + (i % cols) * (cw + gh); y = top + (i // cols) * (ch + gv) + (1 - k) * 40
        c.save(); c.push_group()
        rrect(c, x, y, cw, ch, 30); c.set_source_rgb(*CARD); c.fill_preserve()
        c.set_source_rgba(*B["accent"], 0.5); c.set_line_width(3); c.stroke()
        _icon(c, icon, x + 90, y + ch / 2, B, i)
        tw_ = cw - 210
        sz = fit_size(c, s_, size, tw_, max(1, int(ch // (size * 1.3))), min_size=26)
        lines = wrap(c, s_, sz, tw_)
        yt = y + ch / 2 - (len(lines) - 1) * sz * 0.65 + sz * 0.35
        for j, ln in enumerate(lines): text(c, ln, x + 170, yt + j * sz * 1.3, sz, WHITE, "l")
        c.pop_group_to_source(); c.paint_with_alpha(k); c.restore()

def sc_comparacion_h(c, t, d, sc, B):
    heading(c, sc.get("titulo"), t, B)
    sides = [sc.get("izq", {}), sc.get("der", {})]
    cw, chh = 760, 680
    for i, sd in enumerate(sides):
        k = ease((t - 0.4 - i * 0.6) / 0.5)
        x = 130 + i * 900; y = 300 + (1 - k) * 50
        cc = col(sd.get("color", "rojo" if i == 0 else "verde"), B)
        c.save(); c.push_group()
        rrect(c, x, y, cw, chh, 40); c.set_source_rgb(*CARD); c.fill_preserve()
        c.set_source_rgba(*cc, 0.8); c.set_line_width(5); c.stroke()
        rrect(c, x + 30, y + 30, cw - 60, 86, 43); c.set_source_rgb(*cc); c.fill()
        et = sd.get("etiqueta", "")
        text(c, et, x + cw / 2, y + 89, fit_size(c, et, 44, cw - 120, 1), WHITE)
        if sd.get("personaje"): character(c, sd["personaje"], x + cw / 2, y + 330, 0.42, t, B)
        tx = sd.get("texto", "")
        top_t = y + (545 if sd.get("personaje") else 200)
        lines_max = 3 if sd.get("personaje") else 9
        para(c, tx, x + cw / 2, top_t, fit_size(c, tx, 38, cw - 80, lines_max, min_size=26), WHITE, maxw=cw - 80)
        c.pop_group_to_source(); c.paint_with_alpha(k); c.restore()
    kv = back((t - 1.2) / 0.5)
    if kv > 0.01:
        c.save(); c.translate(W / 2, 640); c.scale(kv, kv)
        c.arc(0, 0, 62, 0, 2 * math.pi); c.set_source_rgb(*B["bg"]); c.fill_preserve()
        c.set_source_rgb(1, 1, 1); c.set_line_width(5); c.stroke()
        text(c, "VS", 0, 16, 46, WHITE); c.restore()

def sc_personaje_h(c, t, d, sc, B):
    heading(c, sc.get("titulo"), t, B)
    has_title = bool(sc.get("titulo"))
    character(c, sc.get("personaje", {"tipo": "chispa"}), 520, 670 if has_title else 620, 0.78, t, B, pop=t / 0.7)
    k = ease((t - 0.5) / 0.4)
    if sc.get("texto"):
        bubble(c, sc["texto"], 1260, 330 if has_title else 240, 1050, 46, B, a=k, tail_x=930)

def sc_linea_tiempo_h(c, t, d, sc, B):
    heading(c, sc.get("titulo"), t, B)
    ev = sc.get("eventos", [])
    n = len(ev); x0, x1, yl = 220, 1700, 520
    xs = [W / 2] if n == 1 else [x0 + (x1 - x0) * i / (n - 1) for i in range(n)]
    step = (x1 - x0) / max(1, n - 1)
    k0 = ease((t - 0.2) / 0.4)
    prog = clamp((t - 0.3) / (0.7 * d))
    c.set_source_rgba(1, 1, 1, 0.15 * k0); c.set_line_width(8)
    c.move_to(x0, yl); c.line_to(x1, yl); c.stroke()
    c.set_source_rgb(*B["accent"]); c.move_to(x0, yl); c.line_to(x0 + (x1 - x0) * prog, yl); c.stroke()
    tw_ = min(460, step - 40) if n > 1 else 900
    for i, e in enumerate(ev):
        k = ease((t - stagger(t, d, i, n, 0.08, 0.7)) / 0.4)
        x = xs[i]
        c.arc(x, yl, 22, 0, 2 * math.pi); c.set_source_rgba(*B["accent"], k); c.fill()
        f = str(e.get("fecha", ""))
        text(c, f, x, yl - 50, fit_size(c, f, 46, tw_, 1, min_size=28), B["accent2"], a=k)
        tx = e.get("texto", "")
        para(c, tx, x, yl + 95, fit_size(c, tx, 36, tw_, 6, min_size=26), WHITE, maxw=tw_, a=k)

def sc_expediente_h(c, t, d, sc, B):
    heading(c, sc.get("titulo"), t, B)
    k = ease((t - 0.3) / 0.6)
    x, y, w, h = 260, 310 + (1 - k) * 60, 1400, 680
    c.save(); c.push_group()
    paper = (0.93, 0.89, 0.80)
    rrect(c, x, y - 46, 360, 86, 24); c.set_source_rgb(*mix(paper, (0.5, 0.4, 0.3), 0.25)); c.fill()
    rrect(c, x, y, w, h, 26); c.set_source_rgb(*paper); c.fill()
    text(c, sc.get("codigo", "EXPEDIENTE N.º 001"), x + 60, y + 80, 40, (0.35, 0.1, 0.1), "l")
    c.set_source_rgba(0.35, 0.1, 0.1, 0.4); c.set_line_width(3); c.move_to(x + 60, y + 110); c.line_to(x + w - 60, y + 110); c.stroke()
    campos = sc.get("campos", [])
    cols = 2 if len(campos) > 3 else 1
    cwid = (w - 120 - (cols - 1) * 60) / cols
    for i, (lab, val) in enumerate(campos):
        kk = ease((t - stagger(t, d, i, len(campos), 0.15, 0.6)) / 0.4)
        cx_ = x + 60 + (i % cols) * (cwid + 60); yy = y + 185 + (i // cols) * 165
        text(c, str(lab).upper(), cx_, yy, 28, (0.45, 0.35, 0.3), "l", a=kk)
        para(c, str(val), cx_, yy + 48, fit_size(c, str(val), 38, cwid, 2, min_size=26), (0.1, 0.08, 0.08), "l", maxw=cwid, a=kk)
    c.pop_group_to_source(); c.paint_with_alpha(k); c.restore()
    if sc.get("sello"):
        ks = clamp((t - 0.72 * d) / 0.25)
        if ks > 0:
            sc_ = 1.8 - 0.8 * ease(ks)
            c.save(); c.translate(x + w - 260, y + h - 110); c.rotate(-0.25); c.scale(sc_, sc_)
            sw = width(c, sc["sello"], 56) + 60
            rrect(c, -sw / 2, -55, sw, 100, 14); c.set_source_rgba(*RED, 0.9 * ks); c.set_line_width(9); c.stroke()
            text(c, sc["sello"], 0, 18, 56, RED, a=0.9 * ks); c.restore()

def sc_pregunta_h(c, t, d, sc, B):
    k = back(t / 0.6)
    c.save(); c.translate(480, 540); c.scale(max(k, 0.01), max(k, 0.01))
    c.arc(0, 0, 170, 0, 2 * math.pi); c.set_source_rgb(*B["accent"]); c.fill()
    text(c, "?", 0, 80, 240, WHITE); c.restore()
    k2 = ease((t - 0.4) / 0.5)
    cx = 1250; tx = sc.get("texto", "")
    size = fit_size(c, tx, 64, 1100, 4)
    ops = sc.get("opciones") or []
    nl = len(wrap(c, tx, size, 1100))
    block = nl * size * 1.25 + (40 + len(ops) * 110 if ops else 0)
    y = 540 - block / 2 + size * 0.8
    h = para(c, tx, cx, y, size, WHITE, a=k2, maxw=1100)
    for i, o in enumerate(ops):
        kk = ease((t - 1.0 - i * 0.4) / 0.4)
        yo = y - size * 0.8 + h + 40 + i * 110
        rrect(c, cx - 450, yo, 900, 90, 45); c.set_source_rgba(1, 1, 1, 0.1 * kk); c.fill()
        text(c, o, cx, yo + 60, fit_size(c, o, 42, 840, 1), WHITE, a=kk)

def sc_cierre_h(c, t, d, sc, B):
    heading(c, sc.get("titulo"), t, B, size=64)
    k = ease((t - 0.4) / 0.5)
    pspec = sc.get("personaje")
    cx = 1220 if pspec else W / 2
    if pspec: character(c, pspec, 470, 660, 0.62, t, B, pop=(t - 0.6) / 0.7)
    if sc.get("pill"):
        rrect(c, cx - 520, 300, 1040, 120, 60); c.set_source_rgba(1, 1, 1, 0.1 * k); c.fill()
        text(c, sc["pill"], cx, 378, fit_size(c, sc["pill"], 52, 960, 1), WHITE, a=k)
    elif sc.get("texto"):
        para(c, sc["texto"], cx, 340, fit_size(c, sc["texto"], 44, 1100, 3), GREY, bold=False, a=k, maxw=1100)
    if sc.get("siguiente"):
        ks = ease((t - 1.2) / 0.5)
        rrect(c, cx - 520, 540, 1040, 100, 50); c.set_source_rgba(*B["accent"], ks); c.fill()
        txt = "Siguiente: " + sc["siguiente"]
        text(c, txt, cx, 606, fit_size(c, txt, 42, 960, 1), WHITE, a=ks)
    k2 = ease((t - 1.6) / 0.5)
    text(c, B["cta1"], cx, 790, 52, WHITE, a=k2)
    rich(c, [(p, cc or B["accent"]) for p, cc in B["cta2"]], cx, 870, 62, a=k2)

SCENES_H = dict(portada=sc_portada_h, gancho=sc_gancho_h, dato=sc_dato_h, barras=sc_barras_h, lista=sc_lista_h,
                comparacion=sc_comparacion_h, personaje=sc_personaje_h, linea_tiempo=sc_linea_tiempo_h,
                expediente=sc_expediente_h, pregunta=sc_pregunta_h, cierre=sc_cierre_h, python=sc_python)

# estilo "cine" (escenas a pantalla completa): ver cine.py
from cine import sc_cine as _sc_cine  # noqa: E402
SCENES["cine"] = _sc_cine; SCENES_H["cine"] = _sc_cine
