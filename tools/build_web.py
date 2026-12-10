"""把題庫打包成單一網頁＋PWA（經文定位＋事件排序），每卷一份。

D-011：網頁中所有經文（題目片段、排序卡片、前後文）一律由程式從
books/<key>/cuv.json 取出；本程式不含、也不接受任何手打經文。
打包前逐筆核對片段是否逐字位於所標的節，任一不符即中止。

用法：python3 tools/build_web.py [--book matthew]
輸出（位置由 book.json 的 out_dir 決定；馬太福音為 web/，使徒行傳為 web/acts/）：
  index.html、sw.js、manifest.webmanifest、icons/*.png
模板：web/template.html、web/sw.template.js 共用；書卷相關文字以佔位符代入：
  %%BOOK%% 書名｜%%N%% 章數｜%%PFX%% 本機存檔與離線快取的前綴（規格 v2.0 第 5.3 節）
  %%GC%% 統計事件前綴（book.json stats_code）｜%%FEEDBACK%% 意見回饋表單（book.json feedback_url）
"""
import hashlib
import json
import os
import shutil
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(__file__))
from scripture import render  # noqa: E402
from books import ROOT, get_book  # noqa: E402

book = get_book(description="產生網頁")
text = book.text()
q = book.load("questions.json")
SHOW_EXT = True  # Q20：使用者決定顯示「經外／詮釋」（B3）

errors = []
if len(text) != book.cfg["chapters"]:
    errors.append(f"原文章數 {len(text)} 與 book.json 的 chapters {book.cfg['chapters']} 不符")


def locate_in_verse(frag, ref, qid):
    c, v = ref.split(":")
    t = text[c][v]
    i = t.find(frag)
    if i < 0:
        errors.append(f"{qid}: 片段不在 {ref}")
        return None
    return c, v, t, i


def bracket_open(t):
    """全形括號未閉合數：正＝有「（」未閉合，負＝有多出的「）」。"""
    return t.count("（") - t.count("）")


def context(c, v):
    """前一節、本節、後一節（只在同一章內），文字直接取自原文檔。
    古卷異文的括號跨節時（例：使徒行傳 8:36–37、28:28–29），把配對的那一節也取進來，
    讓前後文的括號成對；只增加原文節數，不加任何文字（第 4 階段，L 對話審核發現）。"""
    vs = text[c]
    ns = [n for n in (int(v) - 1, int(v), int(v) + 1) if str(n) in vs]
    while sum(bracket_open(vs[str(n)]) for n in ns) < 0 and str(ns[0] - 1) in vs:
        ns.insert(0, ns[0] - 1)
    while sum(bracket_open(vs[str(n)]) for n in ns) > 0 and str(ns[-1] + 1) in vs:
        ns.append(ns[-1] + 1)
    if sum(bracket_open(vs[str(n)]) for n in ns) != 0:
        errors.append(f"{c}:{v} 前後文括號無法配對")
    return [{"v": n, "t": vs[str(n)]} for n in ns]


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


STATS = book.cfg.get("stats_code") or book.key          # 統計事件前綴（共用/上線管理規範 v1.0 第 2 節）
FEEDBACK = book.cfg.get("feedback_url", "")            # 意見回饋表單（共用規範第 5 節）；空白時關於頁不顯示連結
if not all(ch.isalnum() and ch.isascii() and not ch.isupper() for ch in STATS):
    sys.exit(f"stats_code 只能用小寫英文與數字：{STATS!r}")
if FEEDBACK and not FEEDBACK.startswith("https://forms.gle/"):
    sys.exit(f"feedback_url 須為 https://forms.gle/ 短網址：{FEEDBACK!r}")
if not FEEDBACK:
    print(f"注意：{book.key} 的 book.json 沒有 feedback_url，關於頁不顯示意見回饋連結（不可部署；t_stats 會失敗）")


def fill(tpl):
    """代入書卷佔位符；代入後不得殘留任何 %%…%%。"""
    out = (tpl.replace("%%BOOK%%", book.name)
              .replace("%%N%%", str(book.cfg["chapters"]))
              .replace("%%PFX%%", book.prefix)
              .replace("%%GC%%", STATS)
              .replace("%%FEEDBACK%%", FEEDBACK))
    if "%%" in out:
        sys.exit("模板有未代入的佔位符")
    return out


out_dir = book.out_dir
(out_dir / "icons").mkdir(parents=True, exist_ok=True)
tpl = fill((ROOT / "web/template.html").read_text(encoding="utf-8"))
blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
out = tpl.replace("/*__DATA__*/null", blob)
(out_dir / "index.html").write_text(out, encoding="utf-8")

# PWA：manifest 與圖示由 books/<key>/pwa/ 複製到輸出位置
pwa = book.path("pwa")
shutil.copyfile(pwa / "manifest.webmanifest", out_dir / "manifest.webmanifest")
icons = sorted((pwa / "icons").glob("*.png"))
for f in icons:
    shutil.copyfile(f, out_dir / "icons" / f.name)

# Service Worker 版本＝網頁、manifest、圖示的雜湊；內容改變時已安裝的 App 會更新（D-042）
hsh = hashlib.sha256(out.encode("utf-8"))
for f in [out_dir / "manifest.webmanifest", *sorted(out_dir / "icons" / x.name for x in icons)]:
    hsh.update(f.read_bytes())
sw = fill((ROOT / "web/sw.template.js").read_text(encoding="utf-8")).replace("__VERSION__", hsh.hexdigest()[:12])
(out_dir / "sw.js").write_text(sw, encoding="utf-8")
n_frag = len(locate) + sum(len(o["cards"]) for o in order)
rel = out_dir.relative_to(ROOT)
print(f"{rel}/index.html（{book.name}）：經文定位 {len(locate)} 題、事件排序 {len(order)} 組；"
      f"片段 {n_frag} 處全部取自原文並核對通過；Service Worker 版本 {hsh.hexdigest()[:12]}")
