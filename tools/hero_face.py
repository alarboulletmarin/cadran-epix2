"""Draws the watch face at 5x for hero_render.py, with the same coordinates as preview.py. Usage: hero_face.py OUT.png"""
import sys, math
sys.dont_write_bytecode=True
import cairocffi as C
from PIL import Image, ImageDraw, ImageFont
import gen_assets as G
from gen_assets import rgb, pil, INK, SOFT, FAINT, RED
K=5; N=416*K
im=Image.new('RGB',(N,N)); 
def over(fn):
    s=C.ImageSurface(C.FORMAT_ARGB32,N,N); c=C.Context(s); c.scale(K,K); fn(c); t=pil(s); im.paste(t,(0,0),t)
def ticks(c):
    c.set_line_cap(C.LINE_CAP_ROUND)
    for i in range(60):
        a=math.radians(i*6); five=i%5==0; r0=191 if five else 195
        c.set_line_width(3 if five else 2); c.set_source_rgb(*rgb(INK if five else FAINT))
        c.move_to(208+r0*math.sin(a),208-r0*math.cos(a)); c.line_to(208+200*math.sin(a),208-200*math.cos(a)); c.stroke()
over(ticks)
F=lambda w,s: ImageFont.truetype(f'{G.SRC}/Jost-{w}.ttf',s*K)
f=F(400,27)
for i,n in enumerate('XII I II III IV V VI VII VIII IX X XI'.split()):
    m=Image.new('L',(N,N)); d=ImageDraw.Draw(m); w=sum(f.getlength(ch)+1.5*K for ch in n)-1.5*K; x=208*K-w/2; flip=4<=i<=8; y=(208+171 if flip else 37)*K
    for ch in n: d.text((x,y),ch,font=f,fill=255,anchor='lm'); x+=f.getlength(ch)+1.5*K
    m=m.rotate(-(i*30+(180 if flip else 0)),Image.BICUBIC); im.paste(Image.new('RGB',im.size,INK),(0,0),m)
V,D,M=F(500,33),F(400,26),F(400,21)
def t(x,y,s,ft,col,an='ms'): ImageDraw.Draw(im).text((x*K,y*K),s,font=ft,fill=col,anchor=an)
now=609; p=(now-518)/(1014-518)
def arc(c):
    c.set_line_width(2); c.set_source_rgb(*rgb(FAINT)); c.arc(208,160,90,math.radians(210),math.radians(330)); c.stroke()
    q=math.radians(210+120*p); c.set_source_rgb(*rgb(SOFT)); c.arc(208,160,90,math.radians(210),q); c.stroke()
    x,y=208+90*math.cos(q),160+90*math.sin(q)
    for r,col in ((9,'#000000'),(6,RED)): c.new_path(); c.arc(x,y,r,0,7); c.set_source_rgb(*rgb(col)); c.fill()
over(arc)
s='14°'; w=V.getlength(s)/K; x=208-(38+w)/2
def ic(c):
    c.translate(x,91); c.set_line_width(2.4); c.set_line_cap(C.LINE_CAP_ROUND); c.set_line_join(C.LINE_JOIN_ROUND); c.set_source_rgb(*rgb(INK)); G.sun(c)
over(ic); t(x+38,120,s,V,INK,'ls'); t(208,160,'Dim 20 déc',D,INK)
for x,y,v,l in ((124,220,'8 432','pas'),(292,220,'62','bpm'),(158,290,'6,2','km'),(258,290,'12','étages')): t(x,y,v,V,INK); t(x,y+22,l,M,SOFT)
s='76 %'; x=208-(32+M.getlength(s)/K)/2
def bat(c):
    c.set_source_rgb(*rgb(SOFT)); c.set_line_width(2)
    a,b,w,h,r=x+1,336,20,10,2.5
    c.new_path(); c.arc(a+w-r,b+r,r,-math.pi/2,0); c.arc(a+w-r,b+h-r,r,0,math.pi/2); c.arc(a+r,b+h-r,r,math.pi/2,math.pi); c.arc(a+r,b+r,r,math.pi,1.5*math.pi); c.close_path(); c.stroke()
    c.rectangle(x+23,338,2,6); c.rectangle(x+3,338,12,6); c.fill()
over(bat); t(x+32,348,s,M,SOFT,'ls')
def hand(c,a,r0,r1,w,col):
    c.set_line_cap(C.LINE_CAP_ROUND); c.set_line_width(w); c.set_source_rgb(*rgb(col)); c.move_to(208+r0*math.sin(a),208-r0*math.cos(a)); c.line_to(208+r1*math.sin(a),208-r1*math.cos(a)); c.stroke()
def hands(c):
    for a,r1,w in ((math.radians(now/2),82,10),(math.radians(now%60*6),140,7)): hand(c,a,26,r1,w+6,'#000000'); hand(c,a,0,26,3,INK); hand(c,a,26,r1,w,INK)
    hand(c,math.radians(20*6),-24,150,2,RED)
    for r,col in ((7,RED),(2,'#000000')): c.new_path(); c.arc(208,208,r,0,7); c.set_source_rgb(*rgb(col)); c.fill()
over(hands); im.save(sys.argv[1])
