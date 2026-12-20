"""Génère le cadran, les icônes météo et les polices (cairocffi, Pillow, numpy)."""
import math, os
import cairocffi as C
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRAW, FONTS, SRC = (os.path.join(ROOT, p) for p in ("resources/drawables", "resources/fonts", "fonts-src"))
INK, SOFT, FAINT, RED = "#ECE8F8", "#9C97AC", "#57535F", "#FF4A32"
def rgb(h): return tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
def pil(s):
    w, h = s.get_width(), s.get_height()
    a = np.frombuffer(bytes(s.get_data()), np.uint8).reshape(h, s.get_stride() // 4, 4)[:, :w]
    return Image.frombytes("RGBa", (w, h), a[..., [2, 1, 0, 3]].tobytes()).convert("RGBA")

def dial():
    im = Image.new("RGB", (416, 416))
    s = C.ImageSurface(C.FORMAT_ARGB32, 416, 416); c = C.Context(s); c.set_line_cap(C.LINE_CAP_ROUND)
    for i in range(60):
        a = math.radians(i * 6); five = i % 5 == 0
        r0, r1 = (191, 200) if five else (195, 200)
        c.set_line_width(3 if five else 2); c.set_source_rgb(*rgb(INK if five else FAINT))
        c.move_to(208 + r0 * math.sin(a), 208 - r0 * math.cos(a)); c.line_to(208 + r1 * math.sin(a), 208 - r1 * math.cos(a)); c.stroke()
    t = pil(s); im.paste(t, (0, 0), t)
    S = 4; f = ImageFont.truetype(f"{SRC}/Jost-400.ttf", 27 * S)
    for i, n in enumerate("XII I II III IV V VI VII VIII IX X XI".split()):
        m = Image.new("L", (416 * S, 416 * S)); d = ImageDraw.Draw(m)
        w = sum(f.getlength(ch) + 1.5 * S for ch in n) - 1.5 * S; x = 208 * S - w / 2
        flip = 4 <= i <= 8                       # bas du cadran : chiffres tournés vers le lecteur
        y = (208 + 171 if flip else 208 - 171) * S
        for ch in n: d.text((x, y), ch, font=f, fill=255, anchor="lm"); x += f.getlength(ch) + 1.5 * S
        m = m.rotate(-(i * 30 + (180 if flip else 0)), Image.BICUBIC).resize((416, 416), Image.LANCZOS)
        im.paste(Image.new("RGB", im.size, INK), (0, 0), m)
    im.save(f"{DRAW}/dial.png")

def icon(name, fn, size=34):
    s = C.ImageSurface(C.FORMAT_ARGB32, size, size); c = C.Context(s)
    c.set_line_width(2.4); c.set_line_cap(C.LINE_CAP_ROUND); c.set_line_join(C.LINE_JOIN_ROUND); c.set_source_rgb(*rgb(INK))
    fn(c); pil(s).save(f"{DRAW}/{name}.png")
def line(c, *p):
    c.move_to(*p[0]); [c.line_to(*q) for q in p[1:]]; c.stroke()
def cloud(c, x=0, y=0):
    c.new_path(); c.arc(x + 10, y + 19, 6, math.pi / 2, math.pi * 1.45); c.arc(x + 16.5, y + 13.5, 7.5, math.pi * 1.08, math.pi * 1.86)
    c.arc(x + 25, y + 19.5, 5.5, math.pi * 1.45, math.pi * .5); c.close_path(); c.stroke()
def sun(c, x=17, y=17, r=6, a0=0, a1=8, l=(10, 13.5)):
    c.new_path(); c.arc(x, y, r, 0, 7); c.stroke()
    for i in range(a0, a1):
        a = i * math.pi / 4; line(c, (x + l[0] * math.cos(a), y + l[0] * math.sin(a)), (x + l[1] * math.cos(a), y + l[1] * math.sin(a)))
def moon(c):
    c.save(); c.translate(1.5, 2); c.scale(1.28, 1.28); c.new_path(); c.arc(12, 12, 9, math.radians(5), math.radians(265))
    c.arc_negative(16.75, 7.25, 7, math.radians(217), math.radians(53)); c.close_path(); c.restore(); c.stroke()
def partly(c):
    c.save(); sun(c, 23, 11, 4.6, 4, 9, (7.6, 10)); c.restore()
    c.set_operator(C.OPERATOR_CLEAR); c.new_path(); c.arc(10, 23, 8, 0, 7); c.arc(16.5, 17.5, 9.5, 0, 7); c.arc(25, 23.5, 7.5, 0, 7); c.fill(); c.set_operator(C.OPERATOR_OVER); cloud(c, 0, 4)
def drops(c, k):
    cloud(c, 0, -4)
    if k == "rain": [line(c, (x + 1.5, 26), (x - 1, 31)) for x in (10, 17, 24)]
    if k == "snow": [(c.new_path(), c.arc(x, y, 1.6, 0, 7), c.fill()) for x, y in ((10, 27), (17, 31), (24, 27))]
    if k == "storm":
        c.set_source_rgb(*rgb(RED)); line(c, (18.5, 23.5), (14.5, 28), (19, 28), (15.5, 32.5))
def fog(c): [line(c, (a, y), (b, y)) for a, b, y in ((7, 24, 10), (11, 29, 16), (5, 23, 22), (10, 27, 28))]
def wind(c):
    c.new_path(); c.move_to(5, 14); c.line_to(19, 14); c.arc_negative(19, 10, 4, math.pi / 2, -math.pi * .8); c.stroke()
    c.new_path(); c.move_to(5, 20); c.line_to(25, 20); c.arc(25, 24, 4, -math.pi / 2, math.pi * .8); c.stroke()

def font(name, ttf, size, chars):
    """BMFont : .fnt texte + PNG en niveaux de gris, blanc sur noir."""
    f = ImageFont.truetype(f"{SRC}/{ttf}", size); box = {ch: f.getbbox(ch, anchor="ls") for ch in chars}
    cap = -f.getbbox("0", anchor="ls")[1]; up = max(-b[1] for b in box.values()) + 1; dn = max(b[3] for b in box.values()) + 1
    page = Image.new("L", (512, 512)); d = ImageDraw.Draw(page); x = y = 0; rows = []; h = up + dn
    for ch in chars:
        x0, _, x1, _ = box[ch]; w = max(1, x1 - x0 + 2)
        if x + w >= 512: x, y = 0, y + h + 1
        d.text((x + 1 - x0, y + up), ch, font=f, fill=255, anchor="ls")
        rows.append(f"char id={ord(ch)} x={x} y={y} width={w} height={h} xoffset={x0 - 1} yoffset=0 xadvance={round(f.getlength(ch))} page=0 chnl=15"); x += w + 1
    H = 32
    while H < y + h: H *= 2
    page.crop((0, 0, 512, H)).save(f"{FONTS}/{name}_0.png")
    open(f"{FONTS}/{name}.fnt", "w", encoding="utf-8").write(
        f'info face="{name}" size={size} bold=0 italic=0 charset="" unicode=1 stretchH=100 smooth=1 aa=1 padding=0,0,0,0 spacing=1,1 outline=0\n'
        f'common lineHeight={h} base={up} scaleW=512 scaleH={H} pages=1 packed=0 alphaChnl=1 redChnl=0 greenChnl=0 blueChnl=0\n'
        f'page id=0 file="{name}_0.png"\nchars count={len(rows)}\n' + "\n".join(rows) + "\n")
    print(f"{name}: ligne de base {up}, hauteur des chiffres {cap}")

if __name__ == "__main__":
    for p in (DRAW, FONTS): os.makedirs(p, exist_ok=True)
    dial()
    for n, fn in (("sun", sun), ("moon", moon), ("partly", partly), ("cloud", cloud), ("rain", lambda c: drops(c, "rain")), ("snow", lambda c: drops(c, "snow")),
                  ("storm", lambda c: drops(c, "storm")), ("fog", fog), ("wind", wind)): icon("wx_" + n, fn)
    ic = Image.open(f"{DRAW}/dial.png").resize((60, 60), Image.LANCZOS); d = ImageDraw.Draw(ic)
    d.line((30, 30, 18, 20), fill=INK, width=4); d.line((30, 30, 46, 18), fill=INK, width=3); d.ellipse((27, 27, 33, 33), fill=RED); ic.save(f"{DRAW}/launcher.png")
    L = "abcdefghijklmnopqrstuvwxyz"
    font("value", "Jost-500.ttf", 33, "0123456789 ,.-°")
    font("date", "Jost-400.ttf", 26, " ,0123456789" + L.upper() + L + "éûÉ")
    font("small", "Jost-400.ttf", 21, L + "é 0123456789%")
