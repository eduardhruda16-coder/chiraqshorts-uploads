"""Approved thumbnail style (2026-12-16). Run from the video project folder (needs web/chars/<name>/sprites). Helpers: rays, cut, text, arrow; A and B are two worked examples to adapt.
SAFE ZONE: the channel page crops covers to 2:3, so y 0-150 and y 1770-1920 are cut off. Keep all words, the face, the object and the arrow
inside x 50-1030, y 220-1700 (only background outside). Finish with check(path): it writes <name>_crop.jpg, the cover as the channel page shows it."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import math
W,H=1080,1920
def F(s):
    f=ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf',int(s)); f.set_variation_by_axes([900]); return f
def rays(c1,c2,cx,cy,glow):
    S=2; im=Image.new('RGB',(W*S//2,H*S//2),c1); d=ImageDraw.Draw(im); n=18
    for i in range(n):
        a=2*math.pi*i/n; b=a+math.pi/n; R=2600; d.polygon([(cx,cy),(cx+R*math.cos(a),cy+R*math.sin(a)),(cx+R*math.cos(b),cy+R*math.sin(b))],fill=c2)
    g=Image.new('L',(W,H)); ImageDraw.Draw(g).ellipse([cx-520,cy-520,cx+520,cy+520],fill=230); g=g.filter(ImageFilter.GaussianBlur(190))
    im.paste(Image.new('RGB',(W,H),glow),(0,0),g); return im.convert('RGBA')
def cut(path,w,crop,rot=0,out=16,tint=None,alpha=1):
    s=Image.open(path).convert('RGBA'); bb=s.getbbox(); s=s.crop(bb); s=s.crop((0,0,s.width,int(s.height*crop))); s=s.resize((w,int(s.height*w/s.width)),Image.LANCZOS)
    p=Image.new('RGBA',(s.width+120,s.height+120)); p.alpha_composite(s,(60,60)); p=p.rotate(rot,Image.BICUBIC,expand=True)
    a=p.split()[3]; m=a.filter(ImageFilter.GaussianBlur(out*0.7)).point(lambda v:255 if v>28 else 0).filter(ImageFilter.GaussianBlur(1.5))
    o=Image.new('RGBA',p.size,(255,255,255,0)); sh=Image.new('RGBA',p.size); sh.paste((0,0,0,170),(0,0),m); sh=sh.filter(ImageFilter.GaussianBlur(22))
    o.alpha_composite(sh); o.paste((255,255,255,255),(0,0),m); o.alpha_composite(p); return o
def text(im,t,cx,cy,s,fill,rot=0,mw=1000,st=20):
    while F(s).getlength(t)>mw-2*st: s-=4
    L=Image.new('RGBA',(W+400,500)); d=ImageDraw.Draw(L); d.text((W/2+200+6,262),t,font=F(s),anchor='mm',fill=(0,0,0,255),stroke_width=st+4,stroke_fill=(0,0,0,255)); d.text((W/2+200,250),t,font=F(s),anchor='mm',fill=fill,stroke_width=st,stroke_fill=(8,6,12,255))
    L=L.rotate(rot,Image.BICUBIC,expand=True); im.alpha_composite(L.crop(L.getbbox()),(int(cx-L.crop(L.getbbox()).width/2),int(cy-L.crop(L.getbbox()).height/2)))
def arrow(im,p0,p1,w=46,c=(255,30,40,255)):
    d=ImageDraw.Draw(im); a=math.atan2(p1[1]-p0[1],p1[0]-p0[0]); 
    for e,col in ((16,(255,255,255,255)),(0,c)):
        hx,hy=p1[0]-120*math.cos(a),p1[1]-120*math.sin(a); n=(-math.sin(a),math.cos(a)); ww=w/2+e; hh=100+e*1.6
        s=(p0[0]-e*math.cos(a),p0[1]-e*math.sin(a)); t=(p1[0]+e*1.8*math.cos(a),p1[1]+e*1.8*math.sin(a)); bx,by=hx-e*math.cos(a),hy-e*math.sin(a)
        d.polygon([(s[0]+n[0]*ww,s[1]+n[1]*ww),(bx+n[0]*ww,by+n[1]*ww),(bx+n[0]*hh,by+n[1]*hh),t,(bx-n[0]*hh,by-n[1]*hh),(bx-n[0]*ww,by-n[1]*ww),(s[0]-n[0]*ww,s[1]-n[1]*ww)],fill=col)
def check(path):
    im=Image.open(path).crop((0,150,1080,1770)); c=Image.new('RGB',(1330,1620),(15,15,15)); c.paste(im,(0,0)); c.paste(im.resize((208,312),Image.LANCZOS),(1100,600)); c.save(path.replace('.jpg','_crop.jpg'),quality=88)
D='web/chars/draco/sprites/draco_'
# A: the delete button
im=rays((190,12,30),(235,36,44),540,820,(255,196,60)); c=cut(D+'stand_shock.png',1230,0.75,4); im.alpha_composite(c.crop((0,0,c.width,min(c.height,H-430))),(int(540-c.width/2),430)) if c.width<=W else im.alpha_composite(c.crop(((c.width-W)//2,0,(c.width+W)//2,min(c.height,H-430))),(0,430))
text(im,'5 MIN LEFT...',540,310,170,(255,255,255),-3)
b=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(b); d.rounded_rectangle([110,1330,970,1610],60,fill=(0,0,0,200)); b=b.filter(ImageFilter.GaussianBlur(18)); im.alpha_composite(b); d=ImageDraw.Draw(im)
d.rounded_rectangle([100,1300,980,1580],60,fill=(255,255,255)); d.rounded_rectangle([120,1320,960,1560],46,fill=(150,0,12)); d.rounded_rectangle([120,1320,960,1535],46,fill=(240,20,34)); d.text((540,1428),'DELETE',font=F(170),anchor='mm',fill='white')
x,y=790,1470; pts=[(0,0),(0,230),(54,180),(92,268),(136,248),(98,164),(172,160)]; d.polygon([(x+a,y+b) for a,b in pts],fill='white'); d.line([(x+a,y+b) for a,b in pts+[pts[0],pts[1]]],fill=(8,6,12),width=14,joint='curve')
im.convert('RGB').save('out/Thumb_A_delete.jpg',quality=90)
# B: who is in the song?
im=rays((52,16,120),(84,28,180),540,760,(255,70,160)); c=cut(D+'stand_shock.png',900,0.5,-4); cw=c.crop(((c.width-W)//2,0,(c.width+W)//2,min(c.height,850))); im.alpha_composite(cw,(0,420))
text(im,"WHO'S IN",540,305,170,(255,255,255),-3); text(im,'HIS SONG?!',540,470,170,(255,221,40),-3)
d=ImageDraw.Draw(im); d.rounded_rectangle([40,1180,1040,1530],50,fill=(255,255,255)); d.rounded_rectangle([58,1198,1022,1512],38,fill=(16,17,26))
for i in range(38):
    X=92+i*24; pk=24<=i<=31; h=(125 if pk else 70)*abs(math.sin(i*1.7+1))*0.75+(40 if pk else 18); d.rounded_rectangle([X-7,1355-h,X+7,1355+h],7,fill=(255,60,110) if pk else (90,130,245))
for r,col in ((22,(255,255,255)),(0,(255,30,40))): d.ellipse([625-r/2,1192-r/2,895+r/2,1518+r/2],outline=col,width=24+r) if r else d.ellipse([625+2,1192+2,895-2,1518-2],outline=col,width=22)
arrow(im,(350,1672),(620,1492))
im.convert('RGB').save('out/Thumb_B_who.jpg',quality=90)
for n in ('Thumb_A_delete','Thumb_B_who'): check(f'out/{n}.jpg')
