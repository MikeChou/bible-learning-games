"""產生 PWA 圖示（原創）：書與十字，磚紅底、米白線條、金色書脊（Q48：C 款造型＋A 款配色）
用法：python3 tools/make_icons.py [--book matthew]   → books/<key>/pwa/icons/*.png（build_web.py 再複製到網頁輸出位置）
目前只有馬太福音的圖案；使徒行傳「徒」字版（D-051）於第 4 階段加入。"""
import os
import sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from books import get_book  # noqa: E402
BOOK = get_book(description="產生 PWA 圖示")
if BOOK.key != "matthew":
    sys.exit(f"{BOOK.name} 的圖示尚未設計（D-051，第 4 階段）")
OUT = BOOK.path("pwa/icons"); OUT.mkdir(parents=True, exist_ok=True)
TERRA, CREAM, GOLD = (191, 94, 53), (255, 249, 242), (214, 172, 92)

def bez(p0, p1, p2, n=80):
    return [((1-t)**2*p0[0]+2*(1-t)*t*p1[0]+t*t*p2[0], (1-t)**2*p0[1]+2*(1-t)*t*p1[1]+t*t*p2[1]) for t in [i/n for i in range(n+1)]]

def draw(size, scale=1.0, rounded=True):
    """scale：圖案相對大小（可裁切版與 iPhone 版縮小，讓圖案落在安全區內）"""
    S = 2048; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if rounded: d.rounded_rectangle([0, 0, S-1, S-1], radius=int(S*0.22), fill=TERRA)
    else: d.rectangle([0, 0, S, S], fill=TERRA)
    c = S/2; u = lambda v: c + (v - 0.5) * S * scale          # 以中心為準縮放座標
    lw = int(S*0.022*scale)
    # 展開的書（線條）
    cx, cy, w, h, sag = c, u(0.665), S*0.62*scale, S*0.16*scale, 0.40
    for side in (-1, 1):
        ox = cx + side*w/2
        top = bez((cx, cy - h/2 + h*sag), (cx + side*w*0.25, cy - h/2 - h*0.02), (ox, cy - h/2))
        bot = bez((ox, cy + h/2), (cx + side*w*0.25, cy + h/2 - h*0.02), (cx, cy + h/2 + h*sag))
        poly = top + bot
        d.line(poly + [poly[0]], fill=CREAM, width=lw, joint="curve")
    d.line([(c, u(0.65)), (c, u(0.81))], fill=GOLD, width=int(S*0.02*scale))          # 金色書脊
    # 十字
    cw = S*0.055*scale
    d.rounded_rectangle([c-cw/2, u(0.17), c+cw/2, u(0.58)], radius=cw*0.3, fill=CREAM)
    d.rounded_rectangle([u(0.36), u(0.28)-cw/2, u(0.64), u(0.28)+cw/2], radius=cw*0.3, fill=CREAM)
    return im.resize((size, size), Image.LANCZOS)

draw(192).save(OUT / "icon-192.png")
draw(512).save(OUT / "icon-512.png")
draw(512, scale=0.80, rounded=False).save(OUT / "maskable-512.png")
draw(180, scale=0.90, rounded=False).convert("RGB").save(OUT / "apple-touch-icon.png")
print(f"{OUT}：icon-192、icon-512、maskable-512、apple-touch-icon")
