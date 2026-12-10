# 產生每個網頁的瀏覽器分頁小圖示（favicon）：實心色塊＋白色大字，16px 也認得出來
from PIL import Image, ImageDraw, ImageFont
import os
REPO=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FONT="/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
# 資料夾: (字, 底色)
ICONS={"":("義","#e07b1f"),"rome":("羅","#b3262d"),"lucca":("盧","#4f7a2c"),"venice":("威","#1f78c1"),"vatican":("梵","#e8b400")}  # rome-art 的圖示改由 _src/rome-art/icons.py 產生（2026-12-10 博物館展牌風）
def make(ch,bg,size):
    S=size*8; im=Image.new("RGBA",(S,S),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([0,0,S-1,S-1],radius=S*0.22,fill=bg)
    f=ImageFont.truetype(FONT,int(S*0.78),index=2)  # TC
    fg="#222" if bg=="#e8b400" else "white"
    d.text((S/2,S/2),ch,font=f,fill=fg,anchor="mm")
    return im.resize((size,size),Image.LANCZOS)
for folder,(ch,bg) in ICONS.items():
    out=os.path.join(REPO,folder)
    big=make(ch,bg,64); big.save(os.path.join(out,"favicon.png"))
    make(ch,bg,48).save(os.path.join(out,"favicon.ico"),sizes=[(16,16),(32,32),(48,48)])
print("ok")
