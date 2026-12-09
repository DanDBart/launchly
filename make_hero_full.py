from PIL import Image, ImageFilter
import numpy as np
W,H=2600,1200
src=Image.open('src-bright.png').convert('RGB')
sm=lambda t:(lambda c:c*c*(3-2*c))(np.clip(t,0,1))
# blurred room background from monitor-free strips (window left, wall right, desk bottom)
left=src.crop((0,0,340,1024)).resize((W,H),Image.BICUBIC)
right=src.crop((1370,0,1536,1024)).resize((W,H),Image.BICUBIC)
xx=np.linspace(0,1,W)[None,:,None]
bg=np.array(left).astype(float)*(1-sm((xx-0.45)/0.4))+np.array(right).astype(float)*sm((xx-0.45)/0.4)
bg=Image.fromarray(bg.astype('uint8')).filter(ImageFilter.GaussianBlur(45))
bg=np.array(bg).astype(float)
# sharp monitor layer
s=0.75; ms=src.resize((int(1536*s),int(1024*s)),Image.LANCZOS)
ox,oy=936,184
mw,mh=ms.size
yy,xg=np.mgrid[0:mh,0:mw]
u=xg/mw; v=yy/mh
d=np.sqrt(((u-0.55)/0.5)**2+((v-0.5)/0.5)**2)
m=sm((1-d)/0.45)
m*=sm(u/0.2)*sm((1-u)/0.12)*sm(v/0.18)*sm((1-v)/0.15)
layer=np.zeros((H,W,3)); mask=np.zeros((H,W))
layer[oy:oy+mh,ox:ox+mw]=np.array(ms); mask[oy:oy+mh,ox:ox+mw]=m
# extra: soft blur-in of mid sharpness
out=bg*(1-mask[...,None])+layer*mask[...,None]
# navy tint + gradients
navy=np.array([15,42,74.])
t=(0.55*(1-mask)+0.32*mask)[...,None]
out=out*(1-t)+navy*t
x=np.linspace(0,1,W)[None,:]; y=np.linspace(0,1,H)[:,None]
left_g=np.clip(1-x/0.78,0,1)**1.0*0.95
edge=np.clip(1-y/0.22,0,1)**1.3*0.9+np.clip((y-0.78)/0.22,0,1)**1.3*0.9
a=np.clip(left_g+edge,0,1)[...,None]
out=out*(1-a)+navy*a
Image.fromarray(out.clip(0,255).astype('uint8')).save('hero-full2.jpg',quality=86)
Image.open('hero-full2.jpg').resize((1300,600)).save('prev3.png')
