"""產生 PWA 圖示（原創）：書與十字，磚紅底、米白線條、金色書脊（Q48：C 款造型＋A 款配色）
用法：python3 tools/make_icons.py [--book matthew] [--variant A|B|C] [--out 資料夾]
  → books/<key>/pwa/icons/*.png（build_web.py 再複製到網頁輸出位置）
- 馬太福音：書與十字（D-044），不得更改（D-050 逐位元組相同）。
- 使徒行傳：書與十字加「徒」字（D-051）。款式由 book.json 的 icon_variant 決定，或用 --variant 指定（做候選圖時用）：
    A 十字左移，右上角金色圓章、磚紅宋體「徒」
    B 十字移到左邊，右邊米白宋體大字「徒」
    C 十字縮小在上，金色黑體「徒」在書上方
  字型：Noto Serif CJK TC Bold／Noto Sans CJK TC Bold（SIL Open Font License），需安裝於系統（fonts-noto-cjk）。
"""
import os
import sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(__file__))
from books import get_book  # noqa: E402
BOOK = get_book(description="產生 PWA 圖示")
opt = dict(zip(BOOK.args[::2], BOOK.args[1::2]))
VARIANT = opt.get("--variant") or BOOK.cfg.get("icon_variant")
if BOOK.key != "matthew" and VARIANT not in ("A", "B", "C"):
    sys.exit(f"{BOOK.name} 的圖示款式未定：請在 book.json 設 icon_variant，或用 --variant A|B|C")
if BOOK.key == "matthew":
    VARIANT = None
OUT = BOOK.path("pwa/icons") if "--out" not in opt else __import__("pathlib").Path(opt["--out"])
OUT.mkdir(parents=True, exist_ok=True)
TERRA, CREAM, GOLD = (191, 94, 53), (255, 249, 242), (214, 172, 92)
FONT_DIR = "/usr/share/fonts/opentype/noto/"
SERIF = (FONT_DIR + "NotoSerifCJK-Bold.ttc", "Noto Serif CJK TC")
SANS = (FONT_DIR + "NotoSansCJK-Bold.ttc", "Noto Sans CJK TC")


def font(spec, size):
    """在 .ttc 中依名稱找繁體中文字型，找不到就停止（不用其他字型代替）。"""
    path, name = spec
    for i in range(10):
        try:
            f = ImageFont.truetype(path, int(size), index=i)
        except OSError:
            break
        if f.getname()[0] == name:
            return f
    sys.exit(f"找不到字型 {name}（{path}）")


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
    if VARIANT is None:   # 馬太福音（原樣，不得更改）
        d.rounded_rectangle([c-cw/2, u(0.17), c+cw/2, u(0.58)], radius=cw*0.3, fill=CREAM)
        d.rounded_rectangle([u(0.36), u(0.28)-cw/2, u(0.64), u(0.28)+cw/2], radius=cw*0.3, fill=CREAM)
        return im.resize((size, size), Image.LANCZOS)

    def cross(x, top, bot, beam_y, half):
        X = u(x)
        d.rounded_rectangle([X-cw/2, u(top), X+cw/2, u(bot)], radius=cw*0.3, fill=CREAM)
        d.rounded_rectangle([X-half*S*scale, u(beam_y)-cw/2, X+half*S*scale, u(beam_y)+cw/2], radius=cw*0.3, fill=CREAM)

    def glyph(spec, gx, gy, gsize, fill):
        f = font(spec, gsize)
        x0, y0, x1, y1 = d.textbbox((0, 0), "徒", font=f)
        d.text((gx - (x0 + x1) / 2, gy - (y0 + y1) / 2), "徒", font=f, fill=fill)

    if VARIANT == "A":
        cross(0.42, 0.17, 0.58, 0.28, 0.14)
        bx, by, r = u(0.755), u(0.245), S*0.13*scale
        d.ellipse([bx-r, by-r, bx+r, by+r], fill=GOLD)
        glyph(SERIF, bx, by + S*0.004*scale, r*1.45, TERRA)
    elif VARIANT == "B":
        cross(0.33, 0.15, 0.56, 0.26, 0.12)
        glyph(SERIF, u(0.66), u(0.355), S*0.34*scale, CREAM)
    else:
        cross(0.5, 0.10, 0.33, 0.165, 0.10)
        glyph(SANS, c, u(0.455), S*0.22*scale, GOLD)
    return im.resize((size, size), Image.LANCZOS)


draw(192).save(OUT / "icon-192.png")
draw(512).save(OUT / "icon-512.png")
draw(512, scale=0.80, rounded=False).save(OUT / "maskable-512.png")
draw(180, scale=0.90, rounded=False).convert("RGB").save(OUT / "apple-touch-icon.png")
print(f"{OUT}：icon-192、icon-512、maskable-512、apple-touch-icon" + (f"（款式 {VARIANT}）" if VARIANT else ""))
