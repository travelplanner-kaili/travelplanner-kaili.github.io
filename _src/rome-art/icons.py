# 羅馬藝術觀的圖示（2026-12-10，配合她選的「博物館展牌風」）：深色底、金色細框、米白明體「藝」
# 產生 favicon.png / favicon.ico / apple-touch-icon.png / icon-192.png / icon-512.png 到 rome-art/
from PIL import Image, ImageDraw, ImageFont
import os
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..","rome-art")
SERIF="/usr/share/fonts/opentype/noto/NotoSerifCJK-Black.ttc"
BG,GOLD,FG="#1A1714","#C9A45C","#F4EEE4"
def make(size,frame=True,square=False):
    S=size*8; im=Image.new("RGBA",(S,S),(0,0,0,0)); d=ImageDraw.Draw(im)
    if square: d.rectangle([0,0,S,S],fill=BG)
    else: d.rounded_rectangle([0,0,S-1,S-1],radius=S*0.2,fill=BG)
    if frame:
        m=S*0.085; d.rounded_rectangle([m,m,S-m,S-m],radius=S*0.12,outline=GOLD,width=int(S*0.035))
    f=ImageFont.truetype(SERIF,int(S*(0.62 if frame else 0.8)),index=3)  # TC
    d.text((S/2,S/2),"藝",font=f,fill=FG,anchor="mm")
    return im.resize((size,size),Image.LANCZOS)
make(64,frame=False).save(os.path.join(OUT,"favicon.png"))
make(48,frame=False).save(os.path.join(OUT,"favicon.ico"),sizes=[(16,16),(32,32),(48,48)])
make(180,square=True).convert("RGB").save(os.path.join(OUT,"apple-touch-icon.png"))
make(192).save(os.path.join(OUT,"icon-192.png")); make(512).save(os.path.join(OUT,"icon-512.png"))
print("ok")
