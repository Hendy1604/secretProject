import qrcode, random, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
URL="https://hendy1604.github.io/secretProject/"
q=qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_H,border=0); q.add_data(URL); q.make(fit=True)
M=q.get_matrix(); n=len(M)
G=int(n*2.15)|1                    # grid size
def heart(gx,gy):                  # gx,gy in grid coords -> inside heart?
    x=(gx+.5-G/2)/(G/2)*1.22; y=-((gy+.5-G/2)/(G/2))*1.22+0.18
    return (x*x+y*y-1)**3 - x*x*y**3 <= 0
# place QR as high-center as fits with a 2-module quiet zone
qz=2; best=None
for oy in range(0,G-n):
    ox=(G-n)//2
    if all(heart(ox+i,oy+j) for i in range(-qz,n+qz) for j in range(-qz,n+qz)):
        best=(ox,oy); break
assert best, "QR does not fit"
ox,oy=best
random.seed(26122003)
S=28; pad=S*3; W=G*S+pad*2
img=Image.new("RGB",(W,W),"white"); d=ImageDraw.Draw(img)
plum=(125,16,96); blush=(255,228,242)
# smooth heart fill, evaluated per pixel
import numpy as np
yy,xx=np.mgrid[0:W,0:W].astype(float)
gx=(xx-pad)/S-.5; gy=(yy-pad)/S-.5
X=(gx+.5-G/2)/(G/2)*1.22; Y=-((gy+.5-G/2)/(G/2))*1.22+0.18
mask=((X*X+Y*Y-1)**3 - X*X*Y**3 <= 0)
arr=np.array(img); arr[mask]=blush; img=Image.fromarray(arr); d=ImageDraw.Draw(img)
def inside_all(gx,gy):
    return all(heart(gx+dx,gy+dy) for dx in (-.4,.4) for dy in (-.4,.4))
inq=lambda gx,gy: ox-qz<=gx<ox+n+qz and oy-qz<=gy<oy+n+qz
for gy in range(G):
    for gx in range(G):
        x0,y0=pad+gx*S,pad+gy*S
        if ox<=gx<ox+n and oy<=gy<oy+n:
            if M[gy-oy][gx-ox]: d.rounded_rectangle((x0,y0,x0+S,y0+S),radius=S*0.18,fill=plum)
        elif inside_all(gx,gy) and not inq(gx,gy) and random.random()<0.42:
            r=S*0.38; c=(x0+S/2,y0+S/2); d.ellipse((c[0]-r,c[1]-r,c[0]+r,c[1]+r),fill=plum)
# white box behind QR + quiet zone so scanners see a clean square
img.save("/home/user/secretproject/qr/qr-heart.png")
# card
CW,CH=1500,1900
card=Image.new("RGB",(CW,CH)); cd=ImageDraw.Draw(card)
for x in range(CW):
    t=x/CW; cd.line([(x,0),(x,CH)],fill=(int(42+213*t),int(4+27*t),int(32+148*t)))
hq=img.resize((1300,1300),Image.LANCZOS).convert("RGBA")
a=np.array(hq); white=(a[:,:,0]>250)&(a[:,:,1]>250)&(a[:,:,2]>250); a[white,3]=0
card.paste(Image.fromarray(a),(100,345),Image.fromarray(a))
F=ImageFont.truetype
for txt,y,f in [("Happy Birthday",120,F("/usr/share/fonts/truetype/crosextra/Caladea-BoldItalic.ttf",140)),
                ("scan me, My Cariad",290,F("/usr/share/fonts/truetype/crosextra/Caladea-Italic.ttf",70)),
                ("open with your camera",1735,F("/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",48))]:
    w=cd.textlength(txt,font=f); cd.text(((CW-w)/2,y),txt,font=f,fill="white")
card.save("/home/user/secretproject/qr/qr-card.png")
print(n,G,ox,oy,img.size)
