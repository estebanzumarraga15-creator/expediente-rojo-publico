import sys, math
sys.path.insert(0, "/home/claude/expediente-rojo-publico/herramientas/videosanimados/scripts")
sys.path.insert(0, "/home/claude/expediente-rojo-publico/guiones/2026-12-19")
import cairo, engine as E
E.set_formato({"formato": "short"})
import cine, alcatraz_cine as A
B = E.brand({"marca": "expediente_rojo"})
W, H = 1080, 1920
s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
cine._lin(c, 0, 0, W, H, [(0, (0.05, 0.16, 0.16), 1), (1, (0.01, 0.04, 0.05), 1)]); c.paint()
# reflector
c.move_to(1150, -50); c.line_to(250, 1500); c.line_to(900, 1700); c.close_path()
cine._lin(c, 1100, 0, 500, 1500, [(0, (1, 0.85, 0.35), 0.45), (1, (1, 0.85, 0.35), 0.0)]); c.fill()
# barrotes (uno doblado)
for i, x in enumerate(range(40, 1080, 150)):
    cine._lin(c, x, 0, x + 46, 0, [(0, (0.18, 0.2, 0.2), 1), (0.5, (0.62, 0.66, 0.66), 1), (1, (0.15, 0.16, 0.16), 1)])
    if i in (3,):
        c.move_to(x, 0); c.line_to(x + 46, 0); c.line_to(x + 46, 760); c.line_to(x + 30, 790); c.line_to(x + 14, 765); c.line_to(x, 800); c.close_path(); c.fill()
        c.move_to(x, H); c.line_to(x + 46, H); c.line_to(x + 46, 1420); c.line_to(x + 28, 1395); c.line_to(x + 12, 1425); c.line_to(x, 1400); c.close_path(); c.fill()
    else:
        c.rectangle(x, 0, 46, H); c.fill()
# cuchara gigante
c.save(); c.translate(540, 1170); c.rotate(math.radians(30)); c.scale(1.95, 1.95)
A.ob_cuchara(c, 0, {}, B, 1.0); c.restore()
cine._rad(c, 640, 930, 10, 240, [(0, (1, 1, 1), 0.35), (1, (1, 1, 1), 0)]); c.paint()
# texto
E.text(c, "ESCAPARON", W / 2 + 6, 420 + 8, 150, (0, 0, 0), a=0.6)
E.text(c, "ESCAPARON", W / 2, 420, 150, E.WHITE)
t = "CON CUCHARAS"; sz = 108; tw = E.width(c, t, sz) + 70
c.save(); c.translate(W / 2, 520); c.rotate(-0.04)
E.rrect(c, -tw / 2, 0, tw, sz + 50, 18); c.set_source_rgb(1, 0.82, 0.1); c.fill()
E.text(c, t, 0, sz * 0.8 + 25, sz, (0.06, 0.05, 0.05)); c.restore()
# sello
c.save(); c.translate(560, 1480); c.rotate(-0.12); E.rrect(c, -400, -78, 800, 156, 18); c.set_source_rgba(0.04, 0.05, 0.05, 0.85); c.fill(); c.restore()
c.save(); c.translate(560, 1480); c.scale(1.15, 1.15)
A.ob_sello(c, 0, {"texto": "ALCATRAZ · 1962", "tamano": 76, "color": "rojo"}, B, 1.0); c.restore()
cine.finish(c, 0)
s.write_to_png("/tmp/mini.png")
from PIL import Image
Image.open("/tmp/mini.png").convert("RGB").save(sys.argv[1], quality=92)
