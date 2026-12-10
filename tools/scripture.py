"""經文取用的唯一入口（D-011：經文一律由程式從原文檔取出，不由人或 AI 輸入）。

引文模板：{{q:章:節:起:迄}} 代表該節第「起」到第「迄」個字（Python 切片，迄不含），
顯示時由 render() 從該卷原文檔（books/<key>/cuv.json）取出原文並加上「」。
英文（BSB，需-003）：{{qe:章:節:起:迄}} 同樣以字元位置（Python 切片）指向 books/<key>/bsb.json，
由 render_en() 取出並加上 “ ”。英文編者文字與 BSB 連續相同達 EN_MIN_WORDS 個單字即視為引文，必須改用模板。
"""
import json
import re

Q_RE = re.compile(r"\{\{q:(\d+):(\d+):(\d+):(\d+)\}\}")
MIN_RUN = 6  # 編者文字中，與經文逐字相同達此長度即視為引文，必須改用模板


def load_text(path):
    """path：原文檔路徑（books/<key>/cuv.json）；一般改用 books.Book(key).text()。"""
    return json.load(open(path, encoding="utf-8"))["chapters"]


def verse(text, ch, v):
    return text[str(ch)][str(v)]


def render(s, text, brackets=True):
    def rep(m):
        ch, v, a, b = map(int, m.groups())
        frag = verse(text, ch, v)[a:b]
        return f"「{frag}」" if brackets else frag
    return Q_RE.sub(rep, s)


def find_runs(s, text, scope_refs):
    """在編者文字 s 中找出與經文逐字相同、長度 >= MIN_RUN 的片段。
    回傳 [(start, end, ch, v, a, b)]；優先在 scope_refs（[(ch, v), ...]）中找。"""
    plain = Q_RE.sub(lambda m: "\0" * len(m.group(0)), s)  # 已是模板的部分不再處理
    allv = [(int(c), int(v)) for c, vs in text.items() for v in vs]
    order = list(scope_refs) + [x for x in allv if x not in set(scope_refs)]
    runs, i = [], 0
    while i < len(plain):
        best = None
        for ch, v in order:
            t = verse(text, ch, v)
            j = i + MIN_RUN
            if j > len(plain) or plain[i:j] not in t:
                continue
            while j < len(plain) and plain[i:j + 1] in t:
                j += 1
            if best is None or j - i > best[1] - best[0]:
                best = (i, j, ch, v, t.index(plain[i:j]))
            if (ch, v) in scope_refs and best and best[2:4] == (ch, v):
                break  # 範圍內找到就優先採用
        if best:
            i0, j0, ch, v, a = best
            runs.append((i0, j0, ch, v, a, a + (j0 - i0)))
            i = j0
        else:
            i += 1
    return runs


def templatize(s, text, scope_refs):
    out, last = [], 0
    for i, j, ch, v, a, b in find_runs(s, text, scope_refs):
        out.append(s[last:i])
        out.append(f"{{{{q:{ch}:{v}:{a}:{b}}}}}")
        last = j
    out.append(s[last:])
    return "".join(out)


# ---------- 英文（BSB，需-003 第一期） ----------
QE_RE = re.compile(r"\{\{qe:(\d+):(\d+):(\d+):(\d+)\}\}")
EN_MIN_WORDS = 5
EN_WORD = re.compile(r"[A-Za-z0-9]+(?:[’'][A-Za-z0-9]+)*")


def render_en(s, text_en, brackets=True):
    def rep(m):
        ch, v, a, b = map(int, m.groups())
        frag = verse(text_en, ch, v)[a:b]
        return f"“{frag}”" if brackets else frag
    return QE_RE.sub(rep, s)


def en_words(s):
    """英文單字（小寫）；所有格與縮寫（Lord’s、don’t）算一個字。"""
    return [w.lower().replace("'", "’") for w in EN_WORD.findall(s)]


def en_word_count(s):
    return len(EN_WORD.findall(s))


def en_shingles(text_en, n=EN_MIN_WORDS):
    """全卷每節的連續 n 字組合 → 第一個出處（章, 節）。"""
    out = {}
    for c, vs in text_en.items():
        for v, t in vs.items():
            w = en_words(t)
            for k in range(len(w) - n + 1):
                out.setdefault(tuple(w[k:k + n]), (int(c), int(v)))
    return out


def find_word_runs(s, text_en, shingles=None, n=EN_MIN_WORDS):
    """英文編者文字中，與 BSB 連續相同達 n 個單字（不分大小寫、不計標點）的片段。
    已是模板的部分不檢查。回傳 [(片段文字, 章, 節)]。"""
    shingles = shingles if shingles is not None else en_shingles(text_en, n)
    plain = QE_RE.sub(" \0 ", s)
    toks = list(EN_WORD.finditer(plain))
    w = [t.group(0).lower().replace("'", "’") for t in toks]
    runs, k = [], 0
    while k + n <= len(w):
        hit = shingles.get(tuple(w[k:k + n]))
        if hit:
            j = k + n
            while j + 1 <= len(w) and tuple(w[j - n + 1:j + 1]) in shingles:
                j += 1
            runs.append((plain[toks[k].start():toks[j - 1].end()], *hit))
            k = j
        else:
            k += 1
    return runs
