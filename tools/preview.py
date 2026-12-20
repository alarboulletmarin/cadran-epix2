"""Draws the watch face off the watch, with the files and coordinates of CadranView.mc, and checks the always-on mode."""
import math, os, re, sys
import cairocffi as C
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_assets import ROOT, pil, rgb, INK, SOFT, FAINT, RED
class Font:
    def __init__(s, n):
        t = open(f"{ROOT}/resources/fonts/{n}.fnt", encoding="utf-8").read(); s.page = Image.open(f"{ROOT}/resources/fonts/{n}_0.png"); s.g = {}
        s.base = int(re.search(r"base=(\d+)", t)[1])
        for l in re.findall(r"^char id.*$", t, re.M): d = {k: int(v) for k, v in re.findall(r"(\w+)=(-?\d+)", l)}; s.g[chr(d["id"])] = d
    def w(s, t): return sum(s.g[c]["xadvance"] for c in t)
    def draw(s, im, x, y, t, col, an="m"):
        x -= {"m": s.w(t) // 2, "l": 0, "r": s.w(t)}[an]; c8 = tuple(round(v * 255) for v in rgb(col))
        for c in t:
            d = s.g[c]; m = s.page.crop((d["x"], d["y"], d["x"] + d["width"], d["y"] + d["height"])); im.paste(Image.new("RGB", m.size, c8), (x + d["xoffset"], y - s.base), m); x += d["xadvance"]
V, D, M = Font("value"), Font("date"), Font("small")
def over(im, fn):
    s = C.ImageSurface(C.FORMAT_ARGB32, 416, 416); c = C.Context(s); fn(c); t = pil(s); im.paste(t, (0, 0), t)
def hand(c, a, r0, r1, w, col):
    c.set_line_cap(C.LINE_CAP_ROUND); c.set_line_width(w); c.set_source_rgb(*rgb(col))
    c.move_to(208 + r0 * math.sin(a), 208 - r0 * math.cos(a)); c.line_to(208 + r1 * math.sin(a), 208 - r1 * math.cos(a)); c.stroke()
def stat(im, x, y, v, l): V.draw(im, x, y, v, INK); M.draw(im, x, y + 22, l, SOFT)
def face(n, sec, wx, deg, date="Dim 20 déc", st=("8 432", "62", "6,2", "12"), rise=480, set_=1015, bat=76):
    im = Image.open(f"{ROOT}/resources/drawables/dial.png").convert("RGB"); day = rise <= n < set_
    a, b = (rise, set_) if day else (set_, rise); p = ((n - a) % 1440) / ((b - a) % 1440)
    def arc(c):
        c.set_line_width(2); c.set_source_rgb(*rgb(FAINT)); c.arc(208, 160, 90, math.radians(210), math.radians(330)); c.stroke()
        q = math.radians(210 + 120 * p); x, y = 208 + 90 * math.cos(q), 160 + 90 * math.sin(q)
        if p > .03: c.set_source_rgb(*rgb(SOFT)); c.arc(208, 160, 90, math.radians(210), q); c.stroke()
        c.new_path(); c.arc(x, y, 9, 0, 7); c.set_source_rgb(0, 0, 0); c.fill(); c.arc(x, y, 6, 0, 7); c.set_source_rgb(*rgb(RED if day else INK)); c.fill()
    over(im, arc)
    ic = Image.open(f"{ROOT}/resources/drawables/wx_{wx}.png"); t = f"{deg}°"; x = 208 - (34 + 4 + V.w(t)) // 2; im.paste(ic, (x, 91), ic); V.draw(im, x + 38, 120, t, INK, "l")
    D.draw(im, 208, 160, date, INK)
    stat(im, 124, 220, st[0], "pas"); stat(im, 292, 220, st[1], "bpm"); stat(im, 158, 290, st[2], "km"); stat(im, 258, 290, st[3], "étages")
    t = f"{bat} %"; x = 208 - (32 + M.w(t)) // 2; d = ImageDraw.Draw(im); col = RED if bat < 20 else SOFT
    d.rounded_rectangle((x, 335, x + 21, 346), 3, outline=col, width=2); d.rectangle((x + 23, 338, x + 24, 343), fill=col)
    if bat >= 7: d.rectangle((x + 3, 338, x + 2 + 16 * bat // 100, 343), fill=col)
    M.draw(im, x + 32, 348, t, col, "l")
    def hands(c):
        h, m, s = math.radians(n / 2), math.radians(n % 60 * 6), math.radians(sec * 6)
        for ang, r1, w in ((h, 82, 10), (m, 140, 7)):
            hand(c, ang, 26, r1, w + 6, "#000000"); hand(c, ang, 0, 26, 3, INK); hand(c, ang, 26, r1, w, INK)
        hand(c, s, -24, 150, 2, RED); c.new_path(); c.arc(208, 208, 7, 0, 7); c.set_source_rgb(*rgb(RED)); c.fill(); c.arc(208, 208, 2.5, 0, 7); c.set_source_rgb(0, 0, 0); c.fill()
    over(im, hands); return im
def aod(n):
    im = Image.new("RGB", (416, 416))
    def f(c):
        for i in range(12): hand(c, math.radians(i * 30), 188, 198, 3, SOFT)
        for ang, r1, w in ((math.radians(n / 2), 82, 10), (math.radians(n % 60 * 6), 140, 7)):
            hand(c, ang, 26, r1, w + 6, "#000000"); hand(c, ang, 0, 26, 3, INK); hand(c, ang, 26, r1, w, INK); hand(c, ang, 26, r1, w - (4 if w > 8 else 3), "#000000")
    over(im, f); a = np.asarray(im).copy(); a[n % 2::2] = 0; return Image.fromarray(a)
def rnd():
    m = Image.new("L", (1664, 1664)); ImageDraw.Draw(m).ellipse((0, 0, 1663, 1663), fill=255); return m.resize((416, 416), Image.LANCZOS)
def check():
    run = np.zeros((416, 416), int); worst = big = 0
    for n in range(1445):
        l = np.asarray(aod(n % 1440)).max(2) > 0; run = (run + 1) * l; worst = max(worst, run.max()); big = max(big, l.sum())
    print(f"always-on: {100 * big / (math.pi * 208 ** 2):.1f} % of pixels lit at worst (limit 10), {worst} min in a row at most (limit 3)")
if __name__ == "__main__":
    check(); G = 28; sh = Image.new("RGB", (2 * 416 + 3 * G, 2 * 416 + 3 * G), (40, 41, 45))
    for i, s in enumerate((face(609, 31, "sun", 14), face(853, 5, "rain", 11), face(1325, 44, "moon", 8, st=("14 906", "54", "11,8", "19"), bat=18), aod(609))): sh.paste(s, (G + i % 2 * (416 + G), G + i // 2 * (416 + G)), rnd())
    sh.save(f"{ROOT}/docs/preview.png")
    w = Image.new("RGB", (34 * 9 * 3, 102)); [w.paste(Image.open(f"{ROOT}/resources/drawables/wx_{k}.png").resize((102, 102)), (i * 102, 0)) for i, k in enumerate("sun moon partly cloud rain snow storm fog wind".split())]; w.save("/tmp/wx.png")
