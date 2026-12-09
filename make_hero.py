from PIL import Image, ImageDraw, ImageFont, ImageFilter
import random, math
random.seed(7)
W,H=2000,1600
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
ft=ImageFont.truetype(FONT,30)
# flat laptop
SW,SH=1300,820
lap=Image.new("RGBA",(1700,1300),(0,0,0,0))
d=ImageDraw.Draw(lap)
ox,oy=200,120
# lid
d.rounded_rectangle([ox,oy,ox+SW,oy+SH],38,fill=(26,34,52,255),outline=(70,86,120,255),width=4)
# screen
sx,sy=ox+34,oy+34
sw,sh=SW-68,SH-68
d.rounded_rectangle([sx,sy,sx+sw,sy+sh],14,fill=(5,12,20,255))
code=[]
kw=["const","function","return","import","export","await","async","class","if","else"]
names=["launch","site","app","deploy","build","client","api","route","user","data","config","server","theme","render"]
colors=[(57,255,120),(34,210,100),(120,255,170),(20,160,80),(180,255,210),(255,255,255)]
y=sy+36
indent=0
for i in range(22):
    x=sx+30
    d.text((x,y),f"{i+1:>2}",font=ft,fill=(30,90,60,255)); x+=70
    indent=random.choice([0,1,1,2,2,3])
    x+=indent*44
    n=random.randint(2,5)
    for _ in range(n):
        w=random.choice(kw+names+["=>","{","}","()",";","=","'ok'","true"])
        c=random.choice(colors[:5]) if random.random()>.12 else colors[5]
        d.text((x,y),w,font=ft,fill=c+(255,)); x+=int(ft.getlength(w))+16
        if x>sx+sw-120: break
    y+=34
    if y>sy+sh-40: break
# base
bx=ox-90
d.polygon([(bx,oy+SH+10),(bx+SW+180,oy+SH+10),(bx+SW+120,oy+SH+70),(bx+60,oy+SH+70)],fill=(40,52,80,255))
d.rounded_rectangle([ox+SW//2-110,oy+SH+10,ox+SW//2+110,oy+SH+28],8,fill=(22,30,48,255))
# glow behind screen
glow=Image.new("RGBA",lap.size,(0,0,0,0))
gd=ImageDraw.Draw(glow)
gd.rounded_rectangle([sx-30,sy-30,sx+sw+30,sy+sh+30],40,fill=(40,255,120,120))
glow=glow.filter(ImageFilter.GaussianBlur(70))
lap=Image.alpha_composite(glow,lap)
# tilt: rotate + perspective
lap=lap.rotate(7,resample=Image.BICUBIC,expand=False,center=(850,650))
canvas=Image.new("RGBA",(W,H),(0,0,0,0))
canvas.paste(lap,(150,120),lap)
# feather alpha: fade left strongly, edges softly
a=canvas.split()[3]
mask=Image.new("L",(W,H),0)
md=ImageDraw.Draw(mask)
md.ellipse([380,140,W-60,H-160],fill=255)
mask=mask.filter(ImageFilter.GaussianBlur(190))
# extra left fade
grad=Image.new("L",(W,H))
gp=grad.load()
for x in range(W):
    v=max(0,min(255,int((x-250)/700*255)))
    for y in range(H): gp[x,y]=v
from PIL import ImageChops
mask=ImageChops.multiply(mask,grad)
a=ImageChops.multiply(a,mask)
canvas.putalpha(a)
canvas.save("hero-code.webp",quality=90)
canvas.resize((1000,800)).save("hero-code-preview.png")
# preview on navy
bg=Image.new("RGBA",canvas.size,(15,42,74,255)); bg.alpha_composite(canvas); bg.convert("RGB").resize((1000,800)).save("hero-code-onnavy.png")
