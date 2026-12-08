"""產生 PWA 圖示（原創幾何圖案：七段彩色章節條，配色同網頁 D-039）
用法：python3 tools/make_icons.py   → web/icons/*.png"""
from pathlib import Path
from PIL import Image, ImageDraw
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "web/icons"; OUT.mkdir(parents=True, exist_ok=True)
BG, ACCENT = (255, 249, 242), (191, 94, 53)
SECS = [(224,145,106),(111,163,204),(160,138,203),(211,169,78),(94,170,158),(211,134,159),(127,146,201)]
HEIGHTS = [0.55, 0.85, 0.65, 1.0, 0.75, 0.9, 0.6]

def draw(size, safe=0.72, rounded=True):
    S = size * 4                                      # 先畫大圖再縮小，邊緣較平滑
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if rounded: d.rounded_rectangle([0, 0, S-1, S-1], radius=int(S*0.22), fill=BG)
    else: d.rectangle([0, 0, S, S], fill=BG)
    box = S * safe; x0 = (S - box) / 2; y0 = (S - box) / 2
    # 底線（磚紅）
    base_h = box * 0.07
    d.rounded_rectangle([x0, y0 + box - base_h, x0 + box, y0 + box], radius=base_h/2, fill=ACCENT)
    # 七條段落色柱
    gap = box * 0.035; w = (box - gap * 6) / 7; top_area = box - base_h - box * 0.06
    for k, (c, h) in enumerate(zip(SECS, HEIGHTS)):
        bx = x0 + k * (w + gap); bh = top_area * h; by = y0 + box - base_h - box * 0.06 - bh
        d.rounded_rectangle([bx, by, bx + w, by + bh], radius=w * 0.35, fill=c)
    return im.resize((size, size), Image.LANCZOS)

draw(192).save(OUT / "icon-192.png")
draw(512).save(OUT / "icon-512.png")
draw(512, safe=0.56, rounded=False).save(OUT / "maskable-512.png")       # 可裁切圖示：內容在安全區內
draw(180, safe=0.66, rounded=False).convert("RGB").save(OUT / "apple-touch-icon.png")
print("web/icons：icon-192、icon-512、maskable-512、apple-touch-icon")
