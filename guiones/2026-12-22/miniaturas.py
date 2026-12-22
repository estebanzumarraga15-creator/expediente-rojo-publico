"""Miniaturas propias del 2026-12-22 (sin detective): papel en la nieve, casa nevada con $118.000, ficha SE BUSCABA.
Uso: python3 guiones/2026-12-22/miniaturas.py CARPETA_SALIDA"""
import os, sys, math, random
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [AQUI, os.path.join(AQUI, "../../herramientas/videosanimados/scripts")]
import cairo, engine, cine, extras_cine as X
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
F = "/usr/share/fonts/opentype/inter/Inter-%s.otf"
IT = "/usr/share/fonts/truetype/liberation/LiberationSerif-BoldItalic.ttf"
AMA, ROJO, BLANCO, TINTA = (255, 208, 40), (205, 18, 32), (255, 255, 255), (28, 30, 60)

def fondo(fn, w, h, sc=None):
    engine.W, engine.H, engine.HZ = w, h, w > h
    cine.E = engine
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); fn(cairo.Context(s), 0.4, sc or {}, None)
    return Image.frombuffer("RGBA", (w, h), bytes(s.get_data()), "raw", "BGRA", 0, 1).convert("RGB")

def fuente(s, maxw, size, f=F % "Black"):
    while ImageFont.truetype(f, size).getlength(s) > maxw: size -= 2
    return ImageFont.truetype(f, size)

def texto(im, s, x, y, maxw, size, col=BLANCO, borde=10, f=F % "Black", caja=None):
    """texto centrado en x,y; caja = color del rectángulo de fondo"""
    d = ImageDraw.Draw(im); ft = fuente(s, maxw, size, f)
    if caja:
        a = d.textbbox((x, y), s, font=ft, anchor="mm")
        d.rounded_rectangle((a[0] - 34, a[1] - 24, a[2] + 34, a[3] + 24), 16, fill=caja); borde = 0
    d.text((x, y), s, font=ft, fill=col, anchor="mm", stroke_width=borde, stroke_fill=(8, 10, 20))

def pegar(im, capa, cx, cy, ang):
    capa = capa.rotate(ang, expand=True, resample=Image.BICUBIC)
    som = Image.new("RGBA", capa.size, (0, 0, 0, 0)); som.putalpha(capa.getchannel("A").point(lambda v: v * 0.55))
    p = (int(cx - capa.width / 2), int(cy - capa.height / 2))
    g = Image.new("RGBA", im.size, (0, 0, 0, 0)); g.paste(som, (p[0] + 18, p[1] + 26)); g = g.filter(ImageFilter.GaussianBlur(18))
    b = im.convert("RGBA"); b.alpha_composite(g); b.paste(capa, p, capa); im.paste(b.convert("RGB"))

def papel(w, h):
    r = random.Random(5); im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    borde = [(x, r.randint(0, 14)) for x in range(0, w, 30)] + [(w - r.randint(1, 14), y) for y in range(0, h, 30)]
    borde += [(x, h - r.randint(1, 14)) for x in range(w, 0, -30)] + [(r.randint(0, 14), y) for y in range(h, 0, -30)]
    d.polygon(borde, fill=(246, 238, 212, 255))
    paso = h / 5.6
    for i in range(1, 6): d.line((40, paso * i + 30, w - 40, paso * i + 30), fill=(150, 175, 205, 255), width=4)
    d.line((w * .5, 14, w * .5, h - 14), fill=(214, 203, 172, 255), width=5)
    for i, s in enumerate(("Vengo de un", "avión que cayó", "en las", "montañas")):
        d.text((w / 2, paso * (i + 1) + 22), s, font=fuente(s, w - 110, int(paso * .92), IT), fill=TINTA + (255,), anchor="ms")
    return im

def andes(w, h):
    im = fondo(X.bg_nieve, w, h)
    if h > w:
        texto(im, "ESTE PAPEL", w / 2, 270, 960, 170)
        texto(im, "SALVÓ A 16", w / 2, 450, 900, 160, AMA, caja=ROJO)
        pegar(im, papel(860, 760), w / 2, 1010, 5)
        texto(im, "ANDES, 1972", w / 2, 1530, 700, 90)
    else:
        texto(im, "ESTE PAPEL", 500, 300, 860, 150)
        texto(im, "SALVÓ A 16", 500, 500, 780, 140, AMA, caja=ROJO)
        texto(im, "ANDES, 1972", 500, 720, 600, 84)
        pegar(im, papel(840, 740), 1420, 540, 5)
    return im

def ramsey(w, h):
    im = fondo(X.bg_casa_nevada, w, h, {"ventana": 1})
    if h > w:
        texto(im, "$118.000", w / 2, 290, 980, 220, AMA)
        texto(im, "PEDÍAN DE RESCATE", w / 2, 460, 960, 100)
        texto(im, "NUNCA SALIÓ DE CASA", w / 2, 600, 860, 100, caja=ROJO)
        texto(im, "30 AÑOS SIN RESPUESTA", w / 2, 1690, 940, 80)
    else:
        # casa a la derecha, texto sobre la noche a la izquierda
        base = Image.new("RGB", (w, h)); base.paste(im.crop((0, 0, 400, h)).resize((w, h))); base.paste(im.crop((420, 0, w, h)), (820, 0))
        d = base.crop((0, 0, 820, h)); m = Image.new("L", (820, h), 255)
        for x in range(700, 820): m.paste(int(255 * (820 - x) / 120), (x, 0, x + 1, h))
        im = im.transform((w, h), Image.AFFINE, (1, 0, -420, 0, 1, 0)); im.paste(fondo(X.bg_casa_nevada, w, h, {"ventana": 1}).crop((0, 0, 420, h)).transpose(Image.FLIP_LEFT_RIGHT), (0, 0))
        texto(im, "$118.000", 500, 250, 860, 210, AMA)
        texto(im, "PEDÍAN DE RESCATE", 500, 420, 800, 90)
        texto(im, "NUNCA SALIÓ DE CASA", 500, 560, 740, 90, caja=ROJO)
        texto(im, "30 AÑOS SIN RESPUESTA", 500, 940, 820, 68)
    return im

def mencho(w=1920, h=1080):
    r = random.Random(2); im = Image.new("RGB", (w, h), (92, 58, 34)); d = ImageDraw.Draw(im)
    for x in range(0, w, 240):
        c = r.randint(-9, 9); d.rectangle((x, 0, x + 234, h), fill=(92 + c, 58 + c, 34 + c))
        for _ in range(9): q = x + r.randint(8, 226); d.line((q, 0, q + r.randint(-8, 8), h), fill=(78 + c, 48 + c, 27 + c), width=3)
    f = Image.new("RGBA", (760, 960), (232, 212, 168, 255)); g = ImageDraw.Draw(f)
    g.rectangle((22, 22, 738, 938), outline=(70, 40, 25), width=8)
    g.text((380, 115), "SE BUSCABA", font=fuente("SE BUSCABA", 640, 120), fill=(70, 32, 22), anchor="mm")
    g.rectangle((130, 200, 630, 730), fill=(150, 128, 96))
    g.ellipse((275, 270, 485, 540), fill=(24, 20, 20)); g.rounded_rectangle((180, 570, 580, 900), 130, fill=(24, 20, 20)); g.rectangle((335, 500, 425, 600), fill=(24, 20, 20))
    g.rectangle((130, 731, 630, 905), fill=(232, 212, 168))
    g.text((380, 460 - 60), "?", font=ImageFont.truetype(F % "Black", 190), fill=(232, 212, 168), anchor="mm")
    g.text((380, 825), "EL MENCHO", font=fuente("EL MENCHO", 620, 120), fill=(70, 32, 22), anchor="mm")
    pegar(im, f, 1450, 540, -4)
    texto(im, "15 MILLONES", 530, 290, 940, 160, AMA)
    texto(im, "DE DÓLARES…", 530, 450, 800, 110)
    texto(im, "Y LO DELATÓ", 530, 660, 820, 130, caja=ROJO)
    texto(im, "UNA VISITA", 530, 840, 820, 130, caja=ROJO)
    return im

for n, fn in (("short1", andes), ("short2", ramsey)):
    fn(1080, 1920).save(f"{OUT}/{n}_v.jpg", quality=93); fn(1920, 1080).save(f"{OUT}/{n}_h.jpg", quality=93)
mencho().save(f"{OUT}/largo_h.jpg", quality=93)
