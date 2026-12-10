"""把經文切成編號子句，供選片段用（D-011：選片段不手打經文）。

切法：以 fragment_rules.json 的 clause_boundary_chars 為界，每個子句＝一段文字＋其後的標點。
片段以 [章, 節, 起句, 迄句]（含迄句）指定，由 fragment_text() 組成文字並轉成引文模板，
保證起點在句首、終點在句尾。

英文（BSB，需-003）：pieces_en()／span_en()／to_tmpl_en() 以 fragment_rules.json 的 en.clause_boundary_chars 為界，
片段轉成 {{qe:章:節:起:迄}}；起點去掉沒有配對的左引號，終點去掉逗號類標點、空白與沒有配對的右引號。

用法：
  python3 tools/clauses.py --book acts 1        印出第 1 章（每節的子句加編號）
  python3 tools/clauses.py --book acts 1 5      印出第 1～5 章
  python3 tools/clauses.py --book matthew --translation bsb 2     印出英文 BSB 第 2 章（標明每句單字數）
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from books import get_book  # noqa: E402

RULES = json.load(open(os.path.join(os.path.dirname(__file__), "fragment_rules.json"), encoding="utf-8"))
BC = RULES["clause_boundary_chars"]
TRAIL_STRIP = "，、；：「『─"


def pieces(t):
    """回傳 [(起, 迄)]：每個子句在該節中的字元位置（含其後的標點）。"""
    out, i, n = [], 0, len(t)
    while i < n:
        j = i
        while j < n and t[j] not in BC:
            j += 1
        while j < n and t[j] in BC:
            j += 1
        if out and all(c in BC for c in t[i:j]):
            out[-1] = (out[-1][0], j)      # 只有標點的片段併入前一句
        else:
            out.append((i, j))
        i = j
    return out


def span(t, i, j):
    """第 i～j 句（含）的字元位置；去掉尾端的逗號類標點與沒有配對的右引號。"""
    ps = pieces(t)
    if not (0 <= i <= j < len(ps)):
        raise ValueError(f"子句編號 {i}-{j} 超出範圍（共 {len(ps)} 句）")
    a, b = ps[i][0], ps[j][1]
    while True:
        frag = t[a:b]
        if frag and frag[-1] in TRAIL_STRIP:
            b -= 1
        elif frag and frag[-1] == "」" and "「" not in frag:
            b -= 1
        elif frag and frag[-1] == "』" and "『" not in frag:
            b -= 1
        else:
            break
    return a, b


def to_tmpl(text, ch, v, i, j):
    t = text[str(ch)][str(v)]
    a, b = span(t, i, j)
    return f"{{{{q:{ch}:{v}:{a}:{b}}}}}"


# ---------- 英文（BSB） ----------
EN = RULES["en"]
EN_BC = EN["clause_boundary_chars"]
EN_CLOSE = "”’)"
EN_OPEN = "“‘("
EN_TRAIL_STRIP = ",;:—"


def pieces_en(t):
    """英文子句位置 [(起, 迄)]：到界線標點為止，併入緊接的右引號；子句之間的空白不含在內。"""
    out, i, n = [], 0, len(t)
    while i < n:
        while i < n and t[i] == " ":
            i += 1
        if i >= n:
            break
        j = i
        while j < n and t[j] not in EN_BC:
            j += 1
        while j < n and (t[j] in EN_BC or (t[j] in EN_CLOSE and t[j - 1] in EN_BC + EN_CLOSE)):
            j += 1
        out.append((i, j))
        i = j
    return out


def _unmatched_close(frag):
    last = frag[-1]
    if last == "”":
        return frag.count("“") < frag.count("”")
    if last == "’":   # 只把緊接在標點後的 ’ 當右引號（其他是所有格）
        return len(frag) > 1 and frag[-2] in EN_BC + EN_CLOSE and frag.count("‘") < frag.count("’")
    if last == ")":
        return frag.count("(") < frag.count(")")
    return False


def span_en(t, i, j):
    """第 i～j 句（含）的字元位置；去掉頭尾沒有配對的引號、尾端的逗號類標點與空白。"""
    ps = pieces_en(t)
    if not (0 <= i <= j < len(ps)):
        raise ValueError(f"子句編號 {i}-{j} 超出範圍（共 {len(ps)} 句）")
    a, b = ps[i][0], ps[j][1]
    while True:
        frag = t[a:b]
        if frag and frag[-1] in EN_TRAIL_STRIP + " ":
            b -= 1
        elif frag and _unmatched_close(frag):
            b -= 1
        elif frag and frag[0] == "“" and frag.count("“") > frag.count("”"):
            a += 1
        elif frag and frag[0] == "‘" and frag.count("‘") > frag.count("’"):
            a += 1
        elif frag and frag[0] == "(" and frag.count("(") > frag.count(")"):
            a += 1
        else:
            break
    return a, b


def to_tmpl_en(text_en, ch, v, i, j):
    t = text_en[str(ch)][str(v)]
    a, b = span_en(t, i, j)
    return f"{{{{qe:{ch}:{v}:{a}:{b}}}}}"


def main():
    book = get_book(description="印出編號子句")
    args = list(book.args)
    english = False
    if "--translation" in args:
        k = args.index("--translation")
        english = args[k + 1] == "bsb"
        del args[k:k + 2]
    text = book.text_en() if english else book.text()
    if text is None:
        raise SystemExit(f"books/{book.key}/bsb.json 不存在（先執行 extract_book.py --translation bsb）")
    nums = [int(x) for x in args]
    lo, hi = (nums + nums)[:2] if nums else (1, len(text))
    from scripture import en_word_count  # noqa: E402
    for ch in range(lo, hi + 1):
        print(f"=== 第 {ch} 章")
        for v, t in text[str(ch)].items():
            if english:
                print(f"{v}: " + " ".join(f"[{k}]{t[a:b]}({en_word_count(t[a:b])})" for k, (a, b) in enumerate(pieces_en(t))))
            else:
                print(f"{v}: " + " ".join(f"[{k}]{t[a:b]}" for k, (a, b) in enumerate(pieces(t))))


if __name__ == "__main__":
    main()
