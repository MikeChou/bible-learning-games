"""把題庫打包成單一網頁（MVP：經文定位＋事件排序）。

D-011：網頁中所有經文（題目片段、排序卡片、前後文）一律由程式從
data/matthew_cuv.json 取出；本程式不含、也不接受任何手打經文。
打包前逐筆核對片段是否逐字位於所標的節，任一不符即中止。

用法：python3 tools/build_web.py   → 產生 web/index.html 與 web/sw.js
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from scripture import render  # noqa: E402

text = json.load(open(ROOT / "data/matthew_cuv.json", encoding="utf-8"))["chapters"]
q = json.load(open(ROOT / "data/questions_matthew.json", encoding="utf-8"))
SHOW_EXT = True  # Q20：使用者決定顯示「經外／詮釋」（B3）

errors = []


def locate_in_verse(frag, ref, qid):
    c, v = ref.split(":")
    t = text[c][v]
    i = t.find(frag)
    if i < 0:
        errors.append(f"{qid}: 片段不在 {ref}")
        return None
    return c, v, t, i


def context(c, v):
    """前一節、本節、後一節（只在同一章內），文字直接取自原文檔。"""
    vs = text[c]
    out = []
    for n in (int(v) - 1, int(v), int(v) + 1):
        if str(n) in vs:
            out.append({"v": n, "t": vs[str(n)]})
    return out


locate = []
for x in q["locate"]:
    r = locate_in_verse(x["prompt"], x["ref"], x["qid"])
    if not r:
        continue
    c, v, t, i = r
    locate.append({
        "id": x["qid"],
        "frag": t[i:i + len(x["prompt"])],  # 從原文切出，不用題庫中的字串
        "ch": int(c), "v": int(v), "hl": [i, i + len(x["prompt"])],
        "sec": x["section"], "diff": x["difficulty"],
        "note": render(x["explanation"], text),
        "ext": render(x.get("explanation_ext", ""), text) if SHOW_EXT else "",
        "ctx": context(c, v),
    })

order = []
for o in q["order"]:
    cards = []
    for it in o["items"]:
        r = locate_in_verse(it["card"], it["ref"], o["qid"])
        if not r:
            continue
        c, v, t, i = r
        cards.append({"frag": t[i:i + len(it["card"])], "ch": int(c), "v": int(v)})
    order.append({"id": o["qid"], "scope": o["scope"], "cards": cards})

if errors:
    print("打包中止：", *errors, sep="\n")
    sys.exit(1)

data = {
    "book": q["book"], "version": q["kb_version"],
    "chapters": len(text),
    "sections": q["sections"], "scoring": q["locate_scoring"],
    "locate": locate, "order": order,
}
tpl = (ROOT / "web/template.html").read_text(encoding="utf-8")
blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
out = tpl.replace("/*__DATA__*/null", blob)
(ROOT / "web/index.html").write_text(out, encoding="utf-8")
# PWA：Service Worker 版本＝網頁、manifest、圖示的雜湊；內容改變時已安裝的 App 會更新（D-042）
import hashlib
hsh = hashlib.sha256(out.encode("utf-8"))
for f in ["web/manifest.webmanifest", *sorted(str(x.relative_to(ROOT)) for x in (ROOT / "web/icons").glob("*.png"))]:
    hsh.update((ROOT / f).read_bytes())
sw = (ROOT / "web/sw.template.js").read_text(encoding="utf-8").replace("__VERSION__", hsh.hexdigest()[:12])
(ROOT / "web/sw.js").write_text(sw, encoding="utf-8")
n_frag = len(locate) + sum(len(o["cards"]) for o in order)
print(f"web/index.html：經文定位 {len(locate)} 題、事件排序 {len(order)} 組；"
      f"片段 {n_frag} 處全部取自原文並核對通過")
